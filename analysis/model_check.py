#!/usr/bin/env python3
"""Przeliczenie liczb z biznesplanu Recoveris (Invento, 11.2026) i decku (06.2026).

Wszystkie dane wejściowe przepisane ręcznie ze źródeł w sources/spolka/.
Każda wartość ma komentarz z miejscem w źródle. Wynik: tabele markdown na stdout.
Uruchomienie: python3 analysis/model_check.py > analysis/model_check_wynik.md
"""

# --- Dane wejściowe: biznesplan (BP), rozdz. 1.4 i 1.5 -------------------------
lata = [2026, 2027, 2028, 2029, 2030]
przychody = [1206, 3508, 9959, 32467, 80177]            # CHF tys., P&L
marza_brutto = [0.486, 0.714, 0.802, 0.868, 0.902]
ebitda = [-1153, -243, 4143, 22436, 64564]               # CHF tys.
fte = [18, 23, 34, 51, 72]                               # tabela zatrudnienia
sledczy = [4, 5, 8, 20, 37]
dochodzenia = [55, 171, 349, 1163, 2285]                 # KPI
raporty_sof = [8, 14, 95, 797, 2488]
partnerzy_sof = [2, 3, 17, 88, 222]
kancelarie = [20, 40, 60, 80, 120]
produktywnosc_deklarowana_2030 = 2.2                      # BP 1.5

# Ceny i linie przychodowe 2030 (BP 1.3, 1.4, 3.4)
cena_dochodzenia_2026, cena_dochodzenia_2030 = 10.0, 4.0  # CHF tys./sprawa
cena_sof_2026 = 18.5                                      # CHF tys./raport
sof_2030 = 54630.0                                        # CHF tys. (BP 1.4 pkt 3)
sof_kontrakty_2030 = 15 * 325.0                           # 15 klientów x 325 tys.
aftercare_2030 = 12960.0                                  # CHF tys. (BP 1.4 pkt 6)
aftercare_kontrakty_2030 = 28 * 360.0
saas_2030 = 3450.0
klienci_ir_2030 = 4
klienci_enterprise_2030 = 15

# Płynność (BP 1.4)
gotowka_pocz_2026 = 852.0
finansowanie_2026 = 1085.0

# Deck (06.2026), s. 8
deck_przychod_11m_usd = 1250.0                           # USD tys., czerwiec 2025 - kwiecień 2026
deck_seed_usd, deck_seed_chf = 1300.0, 1025.0            # kurs implikowany przez sam deck
przychod_2025_chf = 540.5                                # BP 1.0, 7 miesięcy 2025
deck_coinbase_usd = 480.0                                # USD tys. rocznie
aftercare_2026 = 508.0                                   # BP 1.4 pkt 6

# Cap table (BP, tabela pro forma)
cap_przed = {"Zarakowski": 34.36, "Bieda": 28.97, "Prinz": 26.50, "VerifyVASP": 8.00,
             "Hummingbird": 1.50, "Anioł CH": 0.50, "Anioł SG": 0.17}
cap_po = {"Zarakowski": 32.04, "Bieda": 27.02, "Prinz": 24.71, "VerifyVASP": 7.46,
          "Hummingbird": 1.40, "Anioł CH": 0.47, "Anioł SG": 0.16, "Bezner": 0.31,
          "BTCS": 0.62, "Clearledger": 0.62, "Müller": 0.62, "Invento F2": 3.73,
          "Aperture": 0.84}
runda_nowa = {"Bezner": 50, "BTCS": 100, "Clearledger": 100, "Müller": 100,
              "Invento F2": 600, "Aperture": 135}        # CHF tys.
cap_pre_money = 15000.0
udzialy_rejestrowe = {"Zarakowski": 38.25, "Bieda": 32.25, "Prinz": 29.50}  # BP 5.1


def tab(naglowek, wiersze):
    out = ["| " + " | ".join(naglowek) + " |", "|" + "|".join("---" for _ in naglowek) + "|"]
    out += ["| " + " | ".join(str(c) for c in w) + " |" for w in wiersze]
    return "\n".join(out)


def f(x, n=1):
    return f"{x:,.{n}f}".replace(",", " ").replace(".", ",")


print("## A. Uzgodnienie przychodów\n")
p2026 = dochodzenia[0] * cena_dochodzenia_2026 + raporty_sof[0] * cena_sof_2026 + aftercare_2026
inv2030 = dochodzenia[4] * cena_dochodzenia_2030
sof_trans_2030 = sof_2030 - sof_kontrakty_2030
cena_sof_2030 = sof_trans_2030 / raporty_sof[4]
ir_2030 = (aftercare_2030 - aftercare_kontrakty_2030) / klienci_ir_2030
suma2030 = inv2030 + sof_2030 + aftercare_2030 + saas_2030
print(tab(["Pozycja", "Wartość"], [
    ["2026: 55 spraw x 10 + 8 raportów SoF x 18,5 + Aftercare 508 (CHF tys.)", f(p2026)],
    ["2026 wg P&L (CHF tys.)", f(przychody[0])],
    ["2030: dochodzenia 2 285 x 4,0 (CHF tys.)", f(inv2030)],
    ["2030: SoF transakcyjne po odjęciu kontraktów (CHF tys.)", f(sof_trans_2030)],
    ["2030: implikowana cena raportu SoF (CHF tys.)", f(cena_sof_2030, 2)],
    ["2030: implikowany przychód na klienta IR/Aftercare (CHF tys.)", f(ir_2030)],
    ["2030: SaaS na klienta Enterprise (CHF tys.)", f(saas_2030 / klienci_enterprise_2030)],
    ["2030: suma linii (CHF tys.)", f(suma2030)],
    ["2030 wg P&L (CHF tys.)", f(przychody[4])],
]))

print("\n## B. Wydajność i struktura kosztów\n")
wiersze = []
for i, r in enumerate(lata):
    wynik_na_sledczego = (dochodzenia[i] + raporty_sof[i]) / sledczy[i]
    wiersze.append([r, f(przychody[i] / fte[i]), f(wynik_na_sledczego),
                    f((przychody[i] * (1 - marza_brutto[i])) / sledczy[i]),
                    f((przychody[i] * marza_brutto[i] - ebitda[i]))])
print(tab(["Rok", "Przychód/FTE (CHF tys.)", "Sprawy+raporty na śledczego",
           "Koszt wytworzenia na śledczego (CHF tys.)", "Koszty operacyjne poza COGS (CHF tys.)"], wiersze))
mnoznik = ((dochodzenia[4] + raporty_sof[4]) / sledczy[4]) / ((dochodzenia[0] + raporty_sof[0]) / sledczy[0])
print(f"\nImplikowany wzrost wolumenu na śledczego 2026->2030: {f(mnoznik, 1)}x; "
      f"deklarowany wzrost produktywności: {f(produktywnosc_deklarowana_2030, 1)}x.")
sledczy_potrzebni = (dochodzenia[4] + raporty_sof[4]) / (((dochodzenia[0] + raporty_sof[0]) / sledczy[0]) * produktywnosc_deklarowana_2030)
print(f"Liczba śledczych potrzebna w 2030 przy deklarowanej produktywności 2,2x: {f(sledczy_potrzebni, 0)} (plan: {sledczy[4]}).")
cagr = (przychody[4] / przychody[0]) ** (1 / 4) - 1
print(f"CAGR przychodów 2026-2030: {f(cagr * 100, 0)}% rocznie.")

print("\n## C. Deck a biznesplan: przychody 2026\n")
kurs = deck_seed_chf / deck_seed_usd
p11m_chf = deck_przychod_11m_usd * kurs
sty_kwi_2026 = p11m_chf - przychod_2025_chf
reszta_2026 = przychody[0] - sty_kwi_2026
print(tab(["Pozycja", "Wartość"], [
    ["Kurs CHF/USD implikowany przez deck (1 025 / 1 300)", f(kurs, 4)],
    ["Przychód 11 mies. wg decku w CHF tys.", f(p11m_chf)],
    ["Z tego styczeń-kwiecień 2026 (po odjęciu 540,5 za 2025)", f(sty_kwi_2026)],
    ["Średnio miesięcznie I-IV 2026 (CHF tys.)", f(sty_kwi_2026 / 4)],
    ["Pozostałe do planu 2026 na V-XII (CHF tys.)", f(reszta_2026)],
    ["Średnio miesięcznie V-XII 2026 (CHF tys.)", f(reszta_2026 / 8)],
    ["Coinbase wg decku w CHF tys. rocznie", f(deck_coinbase_usd * kurs)],
    ["Udział Coinbase w planie 2026 (deck)", f(deck_coinbase_usd * kurs / przychody[0] * 100) + "%"],
    ["Udział linii Aftercare w planie 2026 (BP)", f(aftercare_2026 / przychody[0] * 100) + "%"],
]))

print("\n## D. Płynność\n")
bez_finansowania = gotowka_pocz_2026 + ebitda[0]
burn = -ebitda[0] / 12
print(tab(["Pozycja", "Wartość"], [
    ["Gotówka 1.01.2026 (CHF tys.)", f(gotowka_pocz_2026)],
    ["Średni miesięczny ubytek przy EBITDA 2026 (CHF tys.)", f(burn)],
    ["Wystarczalność gotówki bez nowej rundy (miesiące od 1.01.2026)", f(gotowka_pocz_2026 / burn)],
    ["Gotówka 31.12.2026 bez finansowania (CHF tys.)", f(bez_finansowania)],
]))

print("\n## E. Cap table\n")
print(f"Suma przed rundą: {f(sum(cap_przed.values()), 2)}%; po konwersji: {f(sum(cap_po.values()), 2)}%.")
post = cap_pre_money + sum(runda_nowa.values())
wiersze = [[k, f(v), f(v / post * 100, 2), f(cap_po[k], 2)] for k, v in runda_nowa.items()]
print(tab(["Inwestor", "Kwota (CHF tys.)", "Udział z wyceny 15 mln pre (%)", "Udział w BP (%)"], wiersze))
pre_seed_udzial = cap_przed["VerifyVASP"] + cap_przed["Hummingbird"] + cap_przed["Anioł CH"] + cap_przed["Anioł SG"]
print(f"\nPre-seed SAFE 1 025 tys. -> {f(pre_seed_udzial, 2)}% przed rundą; implikowana wycena post-money konwersji: "
      f"{f(1025 / (pre_seed_udzial / 100) / 1000, 2)} mln CHF (jeżeli całość udziału to wkład gotówkowy).")
zal = {k: cap_przed[k] / (cap_przed['Zarakowski'] + cap_przed['Bieda'] + cap_przed['Prinz']) * 100
       for k in ("Zarakowski", "Bieda", "Prinz")}
print(tab(["Założyciel", "Udział rejestrowy wg BP 5.1 (%)", "Udział wśród założycieli z cap table (%)"],
          [[k, f(udzialy_rejestrowe[k], 2), f(zal[k], 2)] for k in zal]))

print("\n## F. Wyjście: wymagany przychód przy różnych marżach EBITDA\n")
wymagane = {"bazowy (10x)": 23500, "ambitny (15x)": 35300}
wiersze = []
for nazwa, e in wymagane.items():
    for m in (0.15, 0.25, 0.40, 0.805):
        wiersze.append([nazwa, f(e / 1000), f(m * 100, 1) + "%", f(e / m / 1000, 1)])
print(tab(["Scenariusz", "EBITDA 2030 (mln CHF)", "Marża EBITDA", "Wymagany przychód (mln CHF)"], wiersze))

print("\n## G. Zatrudnienie\n")
print(tab(["Źródło", "Liczba osób"], [
    ["Deck 06.2026", 24], ["BP 1.5 (po reorganizacji X.2026)", 18],
    ["BP 5.2: inżynieria/produkt + śledczy + zarząd/operacje", "6 + 6 + 6 = 18"],
    ["BP 1.5 tabela 2026: śledczy/inżynieria/sprzedaż/zarząd", "4 + 7 + 2 + 5 = 18"],
    ["finews 09.2025: śledczy", "ok. 11"], ["Seedtable 09.2025: pracownicy", 6],
]))
print(f"\nUdział Polski: 5/18 = {f(5/18*100)}%; po +3: 8/21 = {f(8/21*100)}%.")
