#!/usr/bin/env python3
"""Kontrola całego pakietu DOCX przed udostępnieniem pliku roboczego."""
import argparse
import json
from pathlib import Path
import zipfile
import xml.etree.ElementTree as ET
from urllib.parse import urlsplit

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
FORBIDDEN = {
    "fldChar", "fldSimple", "instrText", "delInstrText", "updateFields",
    "trackRevisions", "ins", "del", "delText", "moveFrom", "moveTo",
    "moveFromRangeStart", "moveFromRangeEnd", "moveToRangeStart", "moveToRangeEnd",
    "comment", "commentReference", "commentRangeStart", "commentRangeEnd",
    "cellIns", "cellDel", "cellMerge", "numberingChange", "altChunk",
    "mailMerge", "dataBinding",
}


def audit_parts(parts):
    errors = []
    hyperlinks = 0
    # Dwa pola są dopuszczone świadomie: TOC i PAGE. Bez nich Word nie ma skąd
    # wziąć numerów stron ani wiodących kropek w spisie treści. Oba noszą
    # atrybut dirty, więc Word odświeża je po cichu przy otwarciu — pytanie
    # „dokument zawiera pola…” wywołuje dopiero updateFields w settings.xml,
    # a ten pozostaje zakazany.
    ALLOWED_FIELDS = ("TOC", "PAGE", "NUMPAGES", "HYPERLINK")

    for name, data in parts.items():
        if name.startswith("word/") and (
            Path(name).name.lower().startswith("comments")
            or name.startswith(("word/embeddings/", "word/activeX/"))
        ):
            errors.append(f"{name}: część komentarzy lub osadzony obiekt")
        if not name.endswith((".xml", ".rels")):
            continue
        try:
            root = ET.fromstring(data)
        except ET.ParseError as exc:
            errors.append(f"{name}: niepoprawny XML: {exc}")
            continue
        codes = [(el.text or "").strip() for el in root.iter(f"{W}instrText")]
        obce = [c for c in codes if not c.upper().startswith(ALLOWED_FIELDS)]
        if obce:
            errors.append(f"{name}: pole spoza listy dopuszczonych: {obce[0][:40]}")
        pola_dopuszczone = not obce

        for element in root.iter():
            tag = element.tag
            local = tag.rsplit("}", 1)[-1]
            if local in ("fldChar", "instrText") and pola_dopuszczone:
                continue
            if tag.startswith(W) and (
                local in FORBIDDEN or local.endswith("PrChange")
                or local.startswith("customXml") and ("Range" in local or local.endswith("Change"))
            ):
                errors.append(f"{name}: {local}")
            if local == "Relationship":
                kind = element.get("Type", "").rsplit("/", 1)[-1]
                if "comment" in kind.lower():
                    errors.append(f"{name}: relacja komentarza {kind}")
                if element.get("TargetMode") == "External":
                    target = element.get("Target", "")
                    if kind == "hyperlink" and urlsplit(target).scheme.lower() in {"https", "http", "mailto"}:
                        hyperlinks += 1
                    else:
                        errors.append(f"{name}: zewnętrzna relacja {kind}: {target}")
        if "Field Code Changed" in "".join(root.itertext()):
            errors.append(f"{name}: tekst Field Code Changed")
    return {"ok": not errors, "errors": sorted(set(errors)), "web_hyperlinks": hyperlinks}


def audit_file(path):
    with zipfile.ZipFile(path) as archive:
        bad = archive.testzip()
        if bad:
            raise ValueError(f"Uszkodzony element ZIP: {bad}")
        return audit_parts({name: archive.read(name) for name in archive.namelist()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("docx", nargs="+")
    parser.add_argument("--json", type=Path)
    args = parser.parse_args()
    reports = {str(path): audit_file(path) for path in args.docx}
    if args.json:
        args.json.write_text(json.dumps(reports, indent=2, ensure_ascii=False) + "\n")
    for path, report in reports.items():
        print(f"{'OK' if report['ok'] else 'BŁĄD'} {path}: {report['web_hyperlinks']} zwykłych hiperłączy WWW/mail")
        for error in report["errors"]:
            print(f"  {error}")
    return 0 if all(report["ok"] for report in reports.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
