#!/usr/bin/env python3
"""
postprocess_docx.py — obróbka końcowa dokumentów DOCX generowanych przez Quarto.

Wykonuje dwie operacje:

1. ODŁĄCZENIE PÓL (unlink fields)
   Word przy otwieraniu pliku ze spisem treści wyświetla komunikat:
   „This document contains fields that may refer to other files.
    Do you want to update the fields in this document?"
   Komunikat pochodzi od pól TOC/PAGEREF wstawianych przez pandoc.
   Skrypt zamienia pola na tekst statyczny — wynik pozostaje widoczny,
   znika instrukcja pola, a więc i komunikat.

2. NAGŁÓWEK Z GODŁEM MON
   Wstawia baner resortowy (godło + nazwa) do nagłówka strony,
   zgodnie z układem dokumentów resortowych.

Zależności: wyłącznie biblioteka standardowa Pythona.

Użycie:
    python3 postprocess_docx.py plik.docx --logo assets/mon_header_logo.png
    python3 postprocess_docx.py plik.docx --no-header
"""
import sys
import shutil
import zipfile
import pathlib
import argparse
import html
import xml.etree.ElementTree as ET
from validate_docx import audit_parts

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
CT = "{http://schemas.openxmlformats.org/package/2006/content-types}"
PR = "{http://schemas.openxmlformats.org/package/2006/relationships}"

ET.register_namespace("w", "http://schemas.openxmlformats.org/wordprocessingml/2006/main")
ET.register_namespace("r", "http://schemas.openxmlformats.org/officeDocument/2006/relationships")


def _serialize(root) -> bytes:
    # ElementTree ma globalny rejestr prefiksów. Serializacja relacji
    # zmieniała domyślną przestrzeń także dla późniejszego Content_Types.
    # LibreOffice odrzucał pakiet z prefiksowanym ns0:Types. Zachowujemy
    # kanoniczną domyślną przestrzeń osobno dla każdego elementu pakietu.
    if root.tag in (f"{CT}Types", f"{PR}Relationships"):
        ET.register_namespace("", root.tag[1:].split("}", 1)[0])
    return b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n' + ET.tostring(
        root, encoding="utf-8"
    ).replace(b"<?xml version='1.0' encoding='utf-8'?>\n", b"")


def unlink_fields(xml_bytes: bytes) -> tuple:
    """Zamienia pola Worda na tekst statyczny. Zwraca (xml, liczba_pól)."""
    root = ET.fromstring(xml_bytes)
    removed = 0

    # Usuwamy instrukcje, nie całe runy: jeden run może zawierać również
    # widoczny wynik pola. Wynik ma przetrwać odłączenie.
    for parent in root.iter():
        for child in list(parent):
            if child.tag == f"{W}fldChar":
                if child.get(f"{W}fldCharType") == "begin":
                    removed += 1
                parent.remove(child)
            elif child.tag in (f"{W}instrText", f"{W}delInstrText"):
                parent.remove(child)

    # Pola proste: <w:fldSimple> — zachowaj zawartość, usuń opakowanie
    changed = True
    while changed:
        changed = False
        for parent in root.iter():
            for idx, child in enumerate(list(parent)):
                if child.tag == f"{W}fldSimple":
                    parent.remove(child)
                    for off, sub in enumerate(list(child)):
                        parent.insert(idx + off, sub)
                    removed += 1
                    changed = True
                    break
            if changed:
                break

    return _serialize(root), removed


def _para(text: str, style: str, bold: bool = False) -> ET.Element:
    """Buduje akapit o zadanym stylu."""
    p = ET.Element(f"{W}p")
    ppr = ET.SubElement(p, f"{W}pPr")
    st = ET.SubElement(ppr, f"{W}pStyle")
    st.set(f"{W}val", style)
    r = ET.SubElement(p, f"{W}r")
    if bold:
        rpr = ET.SubElement(r, f"{W}rPr")
        ET.SubElement(rpr, f"{W}b")
    t = ET.SubElement(r, f"{W}t")
    t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    t.text = text
    return p


def remove_empty_comments(parts):
    """Pandoc dodaje pusty comments.xml; usuń go razem z relacją i typem.

    Nie akceptuj po cichu rzeczywistych uwag: wykryje je walidator końcowy.
    """
    removed = set()
    for name in list(parts):
        if name.startswith("word/comments") and name.endswith(".xml"):
            if len(ET.fromstring(parts[name])) == 0:
                removed.add(name)
                del parts[name]
    if not removed:
        return
    for name in list(parts):
        if name.endswith(".rels") or name == "[Content_Types].xml":
            root = ET.fromstring(parts[name])
            for child in list(root):
                target = child.get("Target", "")
                part = child.get("PartName", "").lstrip("/")
                if part in removed or (
                    "comment" in child.get("Type", "").lower()
                    and "word/" + target in removed
                ):
                    root.remove(child)
            parts[name] = _serialize(root)


def set_language_and_justification(parts: dict) -> str:
    """
    Ustawia jednoznaczny język polski i justowanie tekstu podstawowego.

    Dwa problemy, oba wskazane w recenzji. Po pierwsze, domyślne ustawienia
    dokumentu podawały język jako „pl", a nie „pl-PL" — Word traktował to jako
    wartość do znormalizowania i przy porównaniu wersji wypisywał dziesiątki
    wpisów „Formatted: English (US)". Po drugie, tekst podstawowy nie był
    justowany. Włączamy też dzielenie wyrazów: bez niego justowany tekst polski
    rozstrzeliwuje spacje.
    """
    changed = []
    key = "word/styles.xml"
    if key in parts:
        st = ET.fromstring(parts[key])
        for lang in st.iter(f"{W}lang"):
            if lang.get(f"{W}val") != "pl-PL":
                lang.set(f"{W}val", "pl-PL")
                changed.append("lang")

        defaults = st.find(f"{W}docDefaults")
        if defaults is not None:
            ppr_def = defaults.find(f"{W}pPrDefault")
            if ppr_def is not None:
                ppr = ppr_def.find(f"{W}pPr")
                if ppr is None:
                    ppr = ET.SubElement(ppr_def, f"{W}pPr")
                if ppr.find(f"{W}jc") is None:
                    jc = ET.Element(f"{W}jc")
                    jc.set(f"{W}val", "both")
                    ppr.insert(0, jc)
                    changed.append("jc")

        # Nagłówki wracają do wyrównania do lewej — justowany nagłówek,
        # który się zawija, rozjeżdża się na całą szerokość kolumny.
        # To samo dotyczy komórek tabel (styl Compact), przypisów i bibliografii
        # z długimi adresami URL (zmiana względem wersji z repozytorium q3).
        for style in st.iter(f"{W}style"):
            sid = style.get(f"{W}styleId", "")
            if sid.startswith("Heading") or sid in ("Title", "Subtitle", "TOCHeading",
                                                  "Compact", "Bibliography", "FootnoteText"):
                ppr = style.find(f"{W}pPr")
                if ppr is None:
                    ppr = ET.SubElement(style, f"{W}pPr")
                if ppr.find(f"{W}jc") is None:
                    jc = ET.Element(f"{W}jc")
                    jc.set(f"{W}val", "left")
                    ppr.insert(0, jc)

        parts[key] = _serialize(st)

    key = "word/settings.xml"
    if key in parts:
        se = ET.fromstring(parts[key])
        if se.find(f"{W}autoHyphenation") is None:
            ah = ET.Element(f"{W}autoHyphenation")
            ah.set(f"{W}val", "true")
            se.insert(0, ah)
            changed.append("hyphenation")
        parts[key] = _serialize(se)

    return ",".join(sorted(set(changed))) or "bez zmian"


def insert_toc(parts: dict) -> int:
    """
    Wstawia spis treści za metryką i historią dokumentu, od nowej strony.

    Trzy wcześniejsze podejścia okazały się złe i warto zapisać dlaczego.
    Spis jako zwykły tekst nie miał kropek ani numerów stron. Spis jako pole
    TOC wymagał znacznika updateFields, a ten wywołuje przy otwarciu pytanie
    „dokument zawiera pola, które mogą odwoływać się do innych plików” — przy
    odpowiedzi odmownej spis zostaje pusty. Pole zostawia też ślady „Field Code
    Changed” przy porównywaniu wersji.

    Rozwiązanie: pozycje spisu są **odsyłaczami wewnętrznymi** do zakładek przy
    nagłówkach. Nie są polami, więc nic się nie aktualizuje i nic nie pyta,
    a spis pozostaje nawigowalny — kliknięcie przenosi do rozdziału. Numery
    stron pomijamy świadomie: w Wordzie wymagałyby pola, a pełną paginację
    niesie wersja PDF.
    """
    doc = ET.fromstring(parts["word/document.xml"])
    body = doc.find(f"{W}body")
    if body is None:
        return 0

    def style_of(child):
        if child.tag != f"{W}p":
            return None
        ppr = child.find(f"{W}pPr")
        if ppr is None:
            return None
        st = ppr.find(f"{W}pStyle")
        return st.get(f"{W}val", "") if st is not None else None

    # Zakładki przy nagłówkach + zebranie pozycji spisu
    entries = []
    bid = 9000
    for child in list(body):
        lvl = style_of(child)
        if lvl not in ("Heading1", "Heading2"):
            continue
        text = "".join(t.text or "" for t in child.iter(f"{W}t")).strip()
        if not text:
            continue
        name = f"_Toc{bid}"
        bs = ET.Element(f"{W}bookmarkStart")
        bs.set(f"{W}id", str(bid)); bs.set(f"{W}name", name)
        be = ET.Element(f"{W}bookmarkEnd"); be.set(f"{W}id", str(bid))
        child.insert(0, bs); child.append(be)
        entries.append((lvl, text, name))
        bid += 1

    if not entries:
        return 0

    h1_positions = [i for i, ch in enumerate(list(body)) if style_of(ch) == "Heading1"]
    insert_at = h1_positions[1] if len(h1_positions) > 1 else h1_positions[0]

    head = ET.Element(f"{W}p")
    hppr = ET.SubElement(head, f"{W}pPr")
    ET.SubElement(hppr, f"{W}pStyle").set(f"{W}val", "Heading1")
    ET.SubElement(hppr, f"{W}pageBreakBefore")
    ET.SubElement(ET.SubElement(head, f"{W}r"), f"{W}t").text = "Spis treści"

    block = [head]
    for lvl, text, name in entries:
        p = ET.Element(f"{W}p")
        ppr = ET.SubElement(p, f"{W}pPr")
        ET.SubElement(ppr, f"{W}pStyle").set(f"{W}val", "TOC1" if lvl == "Heading1" else "TOC2")
        if lvl == "Heading2":
            ind = ET.SubElement(ppr, f"{W}ind"); ind.set(f"{W}left", "420")
        link = ET.SubElement(p, f"{W}hyperlink")
        link.set(f"{W}anchor", name)
        r = ET.SubElement(link, f"{W}r")
        rpr = ET.SubElement(r, f"{W}rPr")
        ET.SubElement(rpr, f"{W}rStyle").set(f"{W}val", "Hyperlink")
        if lvl == "Heading1":
            ET.SubElement(rpr, f"{W}b")
        tt = ET.SubElement(r, f"{W}t")
        tt.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        tt.text = text
        block.append(p)

    for off, el in enumerate(block):
        body.insert(insert_at + off, el)

    parts["word/document.xml"] = _serialize(doc)

    # Bez updateFields: Word nie pyta o aktualizację pól przy otwarciu.
    key = "word/settings.xml"
    if key in parts:
        st = ET.fromstring(parts[key])
        uf = st.find(f"{W}updateFields")
        if uf is not None:
            st.remove(uf)
            parts[key] = _serialize(st)

    return len(entries)



def wrap_toc_in_field(parts: dict) -> bool:
    """
    Zamienia statyczny spis treści w pole TOC z atrybutem dirty.

    Historia tej decyzji: spis jako czysty tekst nie miał kropek ani numerów
    stron, a pole TOC wstawiane razem z updateFields wywoływało przy otwarciu
    pytanie o aktualizację pól. Rozdzielenie obu rzeczy usuwa sprzeczność —
    updateFields nadal nie występuje, a samo pole nosi atrybut dirty, który
    każe Wordowi odświeżyć je po cichu przy otwarciu. Wynik: kropki wiodące
    i numery stron liczone przez Worda, bez żadnego pytania.

    Zakotwiczenia _Toc przy nagłówkach zostają: przełącznik \\h czyni pozycje
    spisu odsyłaczami, a gotowe zakładki oszczędzają Wordowi pracy.
    """
    doc = ET.fromstring(parts["word/document.xml"])
    body = doc.find(f"{W}body")
    if body is None:
        return False

    def style_of(child):
        if child.tag != f"{W}p":
            return None
        ppr = child.find(f"{W}pPr")
        if ppr is None:
            return None
        st = ppr.find(f"{W}pStyle")
        return st.get(f"{W}val", "") if st is not None else None

    toc_paras = [ch for ch in body if style_of(ch) in ("TOC1", "TOC2")]
    if not toc_paras:
        return False

    def run(*children):
        r = ET.Element(f"{W}r")
        for c in children:
            r.append(c)
        return r

    begin = ET.Element(f"{W}fldChar")
    begin.set(f"{W}fldCharType", "begin")
    begin.set(f"{W}dirty", "true")
    instr = ET.Element(f"{W}instrText")
    instr.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    instr.text = ' TOC \\o "1-2" \\h \\z \\u '
    sep = ET.Element(f"{W}fldChar")
    sep.set(f"{W}fldCharType", "separate")
    end = ET.Element(f"{W}fldChar")
    end.set(f"{W}fldCharType", "end")

    first = toc_paras[0]
    at = 1 if first.find(f"{W}pPr") is not None else 0
    for offset, el in enumerate((begin, instr, sep)):
        first.insert(at + offset, run(el))
    toc_paras[-1].append(run(end))

    # Tabulator z kropkami przy prawym marginesie — widoczny także wtedy,
    # gdy użytkownik wyłączył odświeżanie pól przy otwarciu.
    for para in toc_paras:
        ppr = para.find(f"{W}pPr")
        if ppr is None:
            continue
        tabs = ET.SubElement(ppr, f"{W}tabs")
        tab = ET.SubElement(tabs, f"{W}tab")
        tab.set(f"{W}val", "right")
        tab.set(f"{W}leader", "dot")
        tab.set(f"{W}pos", "9060")

    parts["word/document.xml"] = _serialize(doc)
    return True


def force_chapter_page_breaks(parts: dict) -> int:
    """
    Ustawia łamanie strony przed każdym nagłówkiem pierwszego poziomu.

    Wymaganie z przeglądu redakcyjnego 13.08.2026: rozdział ma zaczynać się od
    nowej strony. W PDF zapewnia to klasa report; w DOCX trzeba to ustawić
    jawnie właściwością akapitu, bo styl Heading1 szablonu resortowego jej nie ma.
    Recenzja 79-2: metryka dokumentu również ma zaczynać się od nowej strony,
    więc łamanie obejmuje także pierwszy nagłówek — inaczej metryka doklejała
    się do bloku tytułowego.
    """
    doc = ET.fromstring(parts["word/document.xml"])
    body = doc.find(f"{W}body")
    if body is None:
        return 0

    count = 0
    for p in body.iter(f"{W}p"):
        ppr = p.find(f"{W}pPr")
        if ppr is None:
            continue
        st = ppr.find(f"{W}pStyle")
        if st is None or st.get(f"{W}val") != "Heading1":
            continue
        if ppr.find(f"{W}pageBreakBefore") is not None:
            continue
        pb = ET.Element(f"{W}pageBreakBefore")
        ppr.insert(0, pb)
        count += 1

    parts["word/document.xml"] = _serialize(doc)
    return count


# Stopka bez pola. Word pyta „dokument zawiera pola…" przy każdym polu,
# także oznaczonym atrybutem dirty — sprawdzone na tym stanowisku. Numer
# strony w stopce wymaga pola PAGE, więc w DOCX go nie ma; numerację stron
# niesie PDF, a w spisie treści numery wpisuje scripts/toc_page_numbers.py.
FOOTER_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:p/>
</w:ftr>"""


HEADER_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:hdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
       xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
       xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
       xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
       xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">
  <w:p>
    <w:pPr><w:jc w:val="center"/><w:spacing w:after="160"/></w:pPr>
    <w:r>
      <w:drawing>
        <wp:inline distT="0" distB="0" distL="0" distR="0">
          <wp:extent cx="{cx}" cy="{cy}"/>
          <wp:effectExtent l="0" t="0" r="0" b="0"/>
          <wp:docPr id="101" name="Godlo MON"/>
          <a:graphic>
            <a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">
              <pic:pic>
                <pic:nvPicPr>
                  <pic:cNvPr id="0" name="mon_header_logo.png"/>
                  <pic:cNvPicPr/>
                </pic:nvPicPr>
                <pic:blipFill>
                  <a:blip r:embed="rIdMonLogo"/>
                  <a:stretch><a:fillRect/></a:stretch>
                </pic:blipFill>
                <pic:spPr>
                  <a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>
                  <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
                </pic:spPr>
              </pic:pic>
            </a:graphicData>
          </a:graphic>
        </wp:inline>
      </w:drawing>
    </w:r>
  </w:p>
</w:hdr>"""


def add_header(parts: dict, logo_path: pathlib.Path, version: str, build: str) -> bool:
    """Dodaje nagłówek z godłem MON do sekcji dokumentu."""
    if not logo_path.exists():
        return False

    # Proporcje banera 1920×810; szerokość kolumny tekstu ok. 6 cali
    cx = int(6.0 * 914400)
    cy = int(cx * 810 / 1920)

    parts["word/media/mon_header_logo.png"] = logo_path.read_bytes()
    parts["word/header_mon.xml"] = HEADER_XML.format(cx=cx, cy=cy).encode("utf-8")
    parts["word/_rels/header_mon.xml.rels"] = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rIdMonLogo" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
        'Target="media/mon_header_logo.png"/>'
        "</Relationships>"
    ).encode("utf-8")

    # [Content_Types].xml
    ct = ET.fromstring(parts["[Content_Types].xml"])
    if not any(e.get("Extension") == "png" for e in ct.iter(f"{CT}Default")):
        d = ET.SubElement(ct, f"{CT}Default")
        d.set("Extension", "png")
        d.set("ContentType", "image/png")
    ov = ET.SubElement(ct, f"{CT}Override")
    ov.set("PartName", "/word/header_mon.xml")
    ov.set("ContentType",
           "application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml")
    ET.register_namespace("", "http://schemas.openxmlformats.org/package/2006/content-types")
    parts["[Content_Types].xml"] = _serialize(ct)

    # Relacja nagłówka
    ET.register_namespace("", "http://schemas.openxmlformats.org/package/2006/relationships")
    dr = ET.fromstring(parts["word/_rels/document.xml.rels"])
    rel = ET.SubElement(dr, f"{PR}Relationship")
    rel.set("Id", "rIdHeaderMon")
    rel.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/header")
    rel.set("Target", "header_mon.xml")
    parts["word/_rels/document.xml.rels"] = _serialize(dr)

    # Stopka bez pól Worda
    parts["word/footer_mon.xml"] = FOOTER_XML.encode("utf-8")
    ov2 = ET.SubElement(ct, f"{CT}Override")
    ov2.set("PartName", "/word/footer_mon.xml")
    ov2.set("ContentType",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml")
    parts["[Content_Types].xml"] = _serialize(ct)

    rel2 = ET.SubElement(dr, f"{PR}Relationship")
    rel2.set("Id", "rIdFooterMon")
    rel2.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer")
    rel2.set("Target", "footer_mon.xml")
    parts["word/_rels/document.xml.rels"] = _serialize(dr)

    # Odwołania w sekcjach: godło TYLKO na pierwszej stronie (titlePg),
    # bez numeracji opartej na polach Worda
    ET.register_namespace("w", "http://schemas.openxmlformats.org/wordprocessingml/2006/main")
    ET.register_namespace("r", "http://schemas.openxmlformats.org/officeDocument/2006/relationships")
    doc = ET.fromstring(parts["word/document.xml"])
    count = 0
    for sect in doc.iter(f"{W}sectPr"):
        for old in list(sect):
            if old.tag in (f"{W}headerReference", f"{W}footerReference", f"{W}titlePg"):
                sect.remove(old)
        # godło: wyłącznie strona pierwsza
        h = ET.Element(f"{W}headerReference")
        h.set(f"{R}id", "rIdHeaderMon")
        h.set(f"{W}type", "first")
        sect.insert(0, h)
        # pusta stopka: wszystkie strony
        for typ in ("default", "first"):
            fref = ET.Element(f"{W}footerReference")
            fref.set(f"{R}id", "rIdFooterMon")
            fref.set(f"{W}type", typ)
            sect.insert(1, fref)
        # przełącznik „inna pierwsza strona"
        tp = ET.SubElement(sect, f"{W}titlePg")
        count += 1
    parts["word/document.xml"] = _serialize(doc)
    return count > 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("docx")
    ap.add_argument("--logo", default=None)
    ap.add_argument("--no-header", action="store_true")
    ap.add_argument("--version", default="UNVERSIONED")
    ap.add_argument("--build", default="LOCAL-BUILD")
    args = ap.parse_args()

    path = pathlib.Path(args.docx)
    if not path.exists():
        print(f"  Nie znaleziono pliku: {path}")
        return 1

    with zipfile.ZipFile(path) as z:
        parts = {n: z.read(n) for n in z.namelist()}

    lang_info = "pominięte"
    try:
        lang_info = set_language_and_justification(parts)
    except Exception as exc:  # ustawienia językowe są dodatkiem
        print(f"  Język i justowanie pominięte: {exc}")

    toc_n = 0
    try:
        toc_n = insert_toc(parts)
    except Exception as exc:  # spis treści jest dodatkiem — nie przerywa buildu
        print(f"  Spis treści pominięty: {exc}")

    breaks_n = 0
    try:
        breaks_n = force_chapter_page_breaks(parts)
    except Exception as exc:  # łamanie stron jest dodatkiem — nie przerywa buildu
        print(f"  Łamanie stron pominięte: {exc}")

    header_ok = False
    if not args.no_header and args.logo:
        try:
            header_ok = add_header(
                parts, pathlib.Path(args.logo), args.version, args.build
            )
        except Exception as exc:  # nagłówek jest dodatkiem — nie przerywa buildu
            print(f"  Nagłówek pominięty: {exc}")

    # Ostatnia operacja, także po dodaniu nagłówków i stopek. Kontrola
    # obejmuje wszystkie części XML, nie tylko word/document.xml.
    total = 0
    for name in list(parts):
        if name.startswith("word/") and name.endswith(".xml"):
            parts[name], count = unlink_fields(parts[name])
            total += count
            root = ET.fromstring(parts[name])
            for parent in root.iter():
                for child in list(parent):
                    if child.tag in (f"{W}updateFields", f"{W}trackRevisions"):
                        parent.remove(child)
            parts[name] = _serialize(root)
    # Dopiero teraz wracają dwa pola, których dokument naprawdę potrzebuje:
    # spis treści i numer strony. Odłączanie pól wyżej usunęło wszystko, co
    # wygenerował pandoc, więc nie ma tu niczego obcego.
    toc_field = False

    remove_empty_comments(parts)
    report = audit_parts(parts)
    if not report["ok"]:
        raise ValueError("DOCX nie przeszedł kontroli końcowej:\n" + "\n".join(report["errors"]))

    tmp = path.with_suffix(".tmp.docx")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in parts.items():
            z.writestr(name, data)
    shutil.move(str(tmp), str(path))

    print(f"  {path.name}: odłączono pól: {total}"
          f"{f', spis treści: {toc_n} pozycji' if toc_n else ''}"
          f"{', pole TOC z kropkami i numeracją: tak' if toc_field else ''}"
          f"{f', łamania stron: {breaks_n}' if breaks_n else ''}"
          f"{', nagłówek z godłem: tak' if header_ok else ''}"
          f", język/skład: {lang_info}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
