# -*- coding: utf-8 -*-
"""Lista emitenților admiși (/lista-emitentilor/): panourile cu emisiuni, generate din datele de mai jos.

Datele: Anexa din docs/corespondenta/Instructiuni_Lista_emitentilor_admisi.docx (14.12.2026).
La o admitere nouă se adaugă rândul aici și se rulează:  python3 tools/lista_emitentilor.py
Contoarele (piață, tip de instrument, emitent) se calculează din rânduri; emisiunile ajunse la scadență
ies din listă în ziua lucrătoare următoare scadenței (aici, la generare, și în scriptul paginii, în browser).
"""

# Tabelul 1. Acțiuni: (emitent, ISIN, instrument, număr de acțiuni, valoarea nominală, admis din)
# Tabelul 2. Obligațiuni corporative MAIB: (ISIN, instrument, scadența, admis din)
# Tabelul 3. Obligațiuni municipale: (emitent, ISIN, instrument, dobânda anuală, scadența, admis din)
# Tabelul 4. Valori mobiliare de stat, rânduri noi: (ISIN, instrument, dobânda anuală, scadența, achitarea dobânzii, admis din)
ACT = [('B.C. „Moldova-Agroindbank” S.A.', 'MD14AGIB1008', 'Acțiuni ordinare nominative, clasa I', '103.763.400', '2 lei', '11.12.2026'),
 ('B.C. „Victoriabank” S.A.', 'MD14VCTB1004', 'Acțiuni ordinare nominative, clasa I', '25.000.091', '10 lei', '11.12.2026')]
OC = [('MD1004000052', 'Obligațiuni corporative, 3 ani, VN 20.000 lei', '11.01.2027', '11.12.2026'),
 ('MD1004000060', 'Obligațiuni corporative, 3 ani, VN 20.000 lei', '21.02.2027', '11.12.2026'),
 ('MD1004000078', 'Obligațiuni corporative, 3 ani, VN 20.000 lei', '03.04.2027', '11.12.2026'),
 ('MD1004000086', 'Obligațiuni corporative, 3 ani, VN 20.000 lei', '23.05.2027', '11.12.2026'),
 ('MD1004000094', 'Obligațiuni corporative, 3 ani, VN 20.000 lei', '05.07.2027', '11.12.2026'),
 ('MD1004000102', 'Obligațiuni corporative, 3 ani, VN 20.000 lei', '13.08.2027', '11.12.2026'),
 ('MD1004000110', 'Obligațiuni corporative, 3 ani, VN 20.000 lei', '13.09.2027', '11.12.2026'),
 ('MD1004000128', 'Obligațiuni corporative, 3 ani, VN 20.000 lei', '25.10.2027', '11.12.2026'),
 ('MD1004000136', 'Obligațiuni corporative, 3 ani, VN 20.000 lei', '29.11.2027', '11.12.2026'),
 ('MD1004000144', 'Obligațiuni corporative, 3 ani, VN 20.000 lei', '11.04.2028', '11.12.2026'),
 ('MD1004000151', 'Obligațiuni corporative, 3 ani, VN 20.000 lei', '22.05.2028', '11.12.2026'),
 ('MD1004000169', 'Obligațiuni corporative, 3 ani, VN 20.000 lei', '09.07.2028', '11.12.2026'),
 ('MD1004000177', 'Obligațiuni corporative, 3 ani, VN 20.000 lei', '11.08.2028', '11.12.2026'),
 ('MD1004000185', 'Obligațiuni corporative, 3 ani, VN 20.000 lei', '17.09.2028', '11.12.2026'),
 ('MD1004000193', 'Obligațiuni corporative, 3 ani, VN 20.000 lei', '22.10.2028', '11.12.2026'),
 ('MD1004000201', 'Obligațiuni corporative, 3 ani, VN 20.000 lei', '26.11.2028', '11.12.2026'),
 ('MD1004000219', 'Obligațiuni corporative, 3 ani, VN 20.000 lei', '30.12.2028', '11.12.2026'),
 ('MD1004000227', 'Obligațiuni corporative, 3 ani, VN 20.000 lei', '16.02.2029', '11.12.2026'),
 ('MD1004000235', 'Obligațiuni corporative, 3 ani, VN 20.000 lei', '25.03.2029', '11.12.2026'),
 ('MD1004000243', 'Obligațiuni corporative, 3 ani, VN 20.000 lei', '30.04.2029', '11.12.2026'),
 ('MD1004000250', 'Obligațiuni corporative, 3 ani, VN 20.000 lei', '17.06.2029', '11.12.2026'),
 ('MD1004000268', 'Obligațiuni corporative, 3 ani, VN 20.000 lei', '23.07.2029', '11.12.2026'),
 ('MD1004000276', 'Obligațiuni corporative, 3 ani, VN 20.000 lei', '28.08.2029', '11.12.2026'),
 ('MD1004000284', 'Obligațiuni corporative, 3 ani, VN 20.000 lei', '09.10.2029', '11.12.2026'),
 ('MD1004000292', 'Obligațiuni corporative, 3 ani, VN 20.000 lei', '19.11.2029', '11.12.2026')]
OM = [('Primăria municipiului Chișinău',
  'MD2004000043',
  'Obligațiuni municipale, clasa I, VN 1.000 lei',
  'flotantă (rata medie la VMS de 364 de zile + 1,1%)',
  '27.04.2029',
  '11.12.2026'),
 ('Primăria municipiului Ceadîr-Lunga',
  'MD2004000050',
  'Obligațiuni municipale, clasa II, VN 1.000 lei',
  'flotantă (rata medie la VMS de 364 de zile + 1,5%)',
  '17.10.2027',
  '11.12.2026'),
 ('Primăria municipiului Ceadîr-Lunga',
  'MD2004000126',
  'Obligațiuni municipale, clasa III, VN 1.000 lei',
  'flotantă (rata medie la depozitele în lei pe 2-5 ani, BNM + 3,25%)',
  '28.08.2028',
  '11.12.2026'),
 ('Primăria municipiului Ceadîr-Lunga',
  'MD2004000118',
  'Obligațiuni municipale, clasa IV, VN 1.000 lei',
  'flotantă (rata medie la depozitele în lei pe 2-5 ani, BNM + 3,50%)',
  '28.08.2029',
  '11.12.2026'),
 ('Primăria satului Costești', 'MD2004000084', 'Obligațiuni municipale, emisiunea I, clasa I, VN 100 lei', '7,50%', '22.10.2027', '11.12.2026'),
 ('Primăria satului Costești', 'MD2004000092', 'Obligațiuni municipale, emisiunea I, clasa II, VN 100 lei', '7,70%', '22.10.2028', '11.12.2026'),
 ('Primăria satului Costești',
  'MD2004000100',
  'Obligațiuni municipale, emisiunea I, clasa III, VN 100 lei',
  'flotantă (rata medie la bonurile de trezorerie de 182 de zile + 0,5%)',
  '22.10.2029',
  '11.12.2026'),
 ('Primăria orașului Leova', 'MD2004000134', 'Obligațiuni municipale, emisiunea I, clasa I, VN 1.000 lei', '9,50%', '11.09.2028', '11.12.2026'),
 ('Primăria orașului Leova', 'MD2004000142', 'Obligațiuni municipale, emisiunea I, clasa II, VN 1.000 lei', '10,00%', '11.09.2029', '11.12.2026'),
 ('Primăria orașului Leova',
  'MD2004000159',
  'Obligațiuni municipale, emisiunea I, clasa III, VN 1.000 lei',
  'flotantă (rata medie la bonurile de trezorerie de 182 de zile + 0,5 p.p.); rata primului cupon: 10,46%',
  '11.09.2030',
  '11.12.2026'),
 ('Primăria satului Sireți', 'MD2004000068', 'Obligațiuni municipale, emisiunea I, clasa I, VN 1.000 lei', '8,75%', '24.09.2027', '11.12.2026'),
 ('Primăria satului Sireți', 'MD2004000076', 'Obligațiuni municipale, emisiunea I, clasa II, VN 1.000 lei', '9,00%', '24.09.2028', '11.12.2026'),
 ('Primăria municipiului Ungheni', 'MD2004000167', 'Obligațiuni municipale, emisiunea I, clasa I, VN 1.000 lei', '9,50%', '11.09.2028', '11.12.2026'),
 ('Primăria municipiului Ungheni',
  'MD2004000175',
  'Obligațiuni municipale, emisiunea I, clasa II, VN 1.000 lei',
  '10,00%',
  '11.09.2029',
  '11.12.2026'),
 ('Primăria municipiului Ungheni',
  'MD2004000183',
  'Obligațiuni municipale, emisiunea I, clasa III, VN 1.000 lei',
  'flotantă (rata medie la bonurile de trezorerie de 182 de zile + 0,5 p.p.); rata primului cupon: 10,46%',
  '11.09.2030',
  '11.12.2026')]
VMS = [('MD4004001526', 'Obligațiuni de stat cu dobândă fixă, 3 ani', '6,25%', '22.12.2026', 'semestrial, la 22.06 și 22.12', '14.12.2026'),
 ('MD4004001831', 'Obligațiuni de stat cu dobândă fixă, 2 ani', '8,15%', '11.04.2027', 'semestrial, la 11.04 și 11.10', '14.12.2026'),
 ('MD4004001609', 'Obligațiuni de stat cu dobândă fixă, 3 ani', '5,00%', '12.04.2027', 'semestrial, la 12.04 și 12.10', '14.12.2026'),
 ('MD4004001633', 'Obligațiuni de stat cu dobândă fixă, 3 ani', '5,10%', '14.06.2027', 'semestrial, la 14.06 și 14.12', '14.12.2026'),
 ('MD4004001930', 'Obligațiuni de stat cu dobândă fixă, 2 ani', '6,80%', '11.07.2027', 'semestrial, la 11.01 și 11.07', '14.12.2026'),
 ('MD4004001666', 'Obligațiuni de stat cu dobândă fixă, 3 ani', '5,10%', '09.08.2027', 'semestrial, la 09.02 și 09.08', '14.12.2026'),
 ('MD4004002052', 'Obligațiuni de stat cu dobândă fixă, 2 ani', '6,80%', '10.10.2027', 'semestrial, la 10.04 și 10.10', '14.12.2026'),
 ('MD4004001708', 'Obligațiuni de stat cu dobândă fixă, 3 ani', '5,40%', '11.10.2027', 'semestrial, la 11.04 și 11.10', '14.12.2026'),
 ('MD4004001765', 'Obligațiuni de stat cu dobândă fixă, 3 ani', '7,10%', '10.01.2028', 'semestrial, la 10.01 și 10.07', '14.12.2026'),
 ('MD4004002144', 'Obligațiuni de stat cu dobândă fixă, 2 ani', '7,05%', '23.01.2028', 'semestrial, la 23.01 și 23.07', '14.12.2026'),
 ('MD4004002219', 'Obligațiuni de stat cu dobândă fixă, 2 ani', '7,05%', '10.04.2028', 'semestrial, la 10.04 și 10.10', '14.12.2026'),
 ('MD4004001849', 'Obligațiuni de stat cu dobândă fixă, 3 ani', '8,30%', '11.04.2028', 'semestrial, la 11.04 și 11.10', '14.12.2026'),
 ('MD4004001336', 'Obligațiuni de stat cu dobândă fixă, 5 ani', '8,50%', '26.05.2028', 'semestrial, la 26.05 și 26.11', '14.12.2026'),
 ('MD4004002482', 'Obligațiuni de stat cu dobândă fixă, 2 ani', '7,55%', '10.07.2028', 'semestrial, la 10.01 și 10.07', '14.12.2026'),
 ('MD4004001948', 'Obligațiuni de stat cu dobândă fixă, 3 ani', '7,10%', '11.07.2028', 'semestrial, la 11.01 și 11.07', '14.12.2026'),
 ('MD4004001393', 'Obligațiuni de stat cu dobândă fixă, 5 ani', '7,50%', '28.07.2028', 'semestrial, la 28.01 și 28.07', '14.12.2026'),
 ('MD4004002060', 'Obligațiuni de stat cu dobândă fixă, 3 ani', '7,00%', '10.10.2028', 'semestrial, la 10.04 și 10.10', '14.12.2026'),
 ('MD4004001492', 'Obligațiuni de stat cu dobândă fixă, 5 ani', '7,25%', '24.11.2028', 'semestrial, la 24.05 și 24.11', '14.12.2026'),
 ('MD4004001534', 'Obligațiuni de stat cu dobândă fixă, 5 ani', '6,50%', '22.12.2028', 'semestrial, la 22.06 și 22.12', '14.12.2026'),
 ('MD4004002151', 'Obligațiuni de stat cu dobândă fixă, 3 ani', '7,15%', '23.01.2029', 'semestrial, la 23.01 și 23.07', '14.12.2026'),
 ('MD4004001575', 'Obligațiuni de stat cu dobândă fixă, 5 ani', '5,80%', '09.02.2029', 'semestrial, la 09.02 și 09.08', '14.12.2026'),
 ('MD4004002227', 'Obligațiuni de stat cu dobândă fixă, 3 ani', '7,15%', '10.04.2029', 'semestrial, la 10.04 și 10.10', '14.12.2026'),
 ('MD4004002490', 'Obligațiuni de stat cu dobândă fixă, 3 ani', '7,65%', '10.07.2029', 'semestrial, la 10.01 și 10.07', '14.12.2026'),
 ('MD4004001674', 'Obligațiuni de stat cu dobândă fixă, 5 ani', '5,70%', '13.09.2029', 'semestrial, la 13.03 și 13.09', '14.12.2026'),
 ('MD4004001716', 'Obligațiuni de stat cu dobândă fixă, 5 ani', '6,10%', '15.11.2029', 'semestrial, la 15.05 și 15.11', '14.12.2026'),
 ('MD4004001773', 'Obligațiuni de stat cu dobândă fixă, 5 ani', '8,50%', '14.02.2030', 'semestrial, la 14.02 și 14.08', '14.12.2026'),
 ('MD4004001344', 'Obligațiuni de stat cu dobândă fixă, 7 ani', '9,00%', '26.05.2030', 'semestrial, la 26.05 și 26.11', '14.12.2026'),
 ('MD4004001401', 'Obligațiuni de stat cu dobândă fixă, 7 ani', '8,00%', '28.07.2030', 'semestrial, la 28.01 și 28.07', '14.12.2026'),
 ('MD4004001971', 'Obligațiuni de stat cu dobândă fixă, 5 ani', '7,25%', '15.08.2030', 'semestrial, la 15.02 și 15.08', '14.12.2026'),
 ('MD4004001500', 'Obligațiuni de stat cu dobândă fixă, 7 ani', '7,50%', '24.11.2030', 'semestrial, la 24.05 și 24.11', '14.12.2026'),
 ('MD4004001542', 'Obligațiuni de stat cu dobândă fixă, 7 ani', '6,80%', '22.12.2030', 'semestrial, la 22.06 și 22.12', '14.12.2026'),
 ('MD4004002185', 'Obligațiuni de stat cu dobândă fixă, 5 ani', '7,40%', '13.02.2031', 'semestrial, la 13.02 și 13.08', '14.12.2026'),
 ('MD4004001583',
  'Obligațiuni de stat cu dobândă flotantă, 7 ani',
  'flotantă; 10,95% în perioada curentă (marja 1,00 p.p.)',
  '15.03.2031',
  'semestrial, la 15.03 și 15.09',
  '14.12.2026'),
 ('MD4004001617', 'Obligațiuni de stat cu dobândă fixă, 7 ani', '5,80%', '10.05.2031', 'semestrial, la 10.05 și 10.11', '14.12.2026'),
 ('MD4004002623', 'Obligațiuni de stat cu dobândă fixă, 5 ani', '7,95%', '14.08.2031', 'semestrial, la 14.02 și 14.08', '14.12.2026'),
 ('MD4004001807', 'Obligațiuni de stat cu dobândă fixă, 7 ani', '9,00%', '14.03.2032', 'semestrial, la 14.03 și 14.09', '14.12.2026'),
 ('MD4004001872', 'Obligațiuni de stat cu dobândă fixă, 7 ani', '7,50%', '16.05.2032', 'semestrial, la 16.05 și 16.11', '14.12.2026'),
 ('MD4004002003', 'Obligațiuni de stat cu dobândă fixă, 7 ani', '7,30%', '12.09.2032', 'semestrial, la 12.03 și 12.09', '14.12.2026'),
 ('MD4004002318', 'Obligațiuni de stat cu dobândă fixă, 7 ani', '7,50%', '15.05.2033', 'semestrial, la 15.05 și 15.11', '14.12.2026'),
 ('MD4004001641', 'Obligațiuni de stat cu dobândă fixă, 10 ani', '7,00%', '12.07.2034', 'semestrial, la 12.01 și 12.07', '14.12.2026'),
 ('MD4004001740', 'Obligațiuni de stat cu dobândă fixă, 10 ani', '8,00%', '13.12.2034', 'semestrial, la 13.06 și 13.12', '14.12.2026'),
 ('MD4004001906', 'Obligațiuni de stat cu dobândă fixă, 10 ani', '8,00%', '13.06.2035', 'semestrial, la 13.06 și 13.12', '14.12.2026'),
 ('MD4004002110', 'Obligațiuni de stat cu dobândă fixă, 10 ani', '7,80%', '12.12.2035', 'semestrial, la 12.06 și 12.12', '14.12.2026'),
 ('MD4004002672', 'Obligațiuni de stat cu dobândă fixă, 10 ani', '8,10%', '11.09.2036', 'semestrial, la 11.03 și 11.09', '14.12.2026'),
 ('MD4004002995', 'Obligațiuni de stat cu dobândă fixă, 10 ani', '9,50%', '11.12.2036', 'semestrial, la 11.06 și 11.12', '14.12.2026')]


# ---------------------------------------------------------------- generarea panourilor

import datetime
import html as _html
import os
import re

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "bimx-mirror", "ro", "lista-emitentilor", "index.html")
OC_RATE = "flotantă: rata medie ponderată a BNM la depozitele noi în lei pe 6–12 luni + marja clasei"
# rata aplicabilă în 2026 pentru fiecare emisiune MAIB (se afișează sub formulă), de ex. {"MD1004000052": "8,95% în 2026"}
OC_RATE_NOW = {}
OC_PAY = "lunar"
# logoul emitentului: (fișier, lățime, înălțime, lat); cele late (sigle orizontale ale băncilor) au un spațiu dreptunghiular
LOGOS = {
    "Ministerul Finanțelor al Republicii Moldova": ("ministerul-finantelor.png", 44, 52, False),
    "B.C. „Moldova-Agroindbank” S.A.": ("maib.svg", 156, 44, True),
    "B.C. „Victoriabank” S.A.": ("victoriabank.png", 172, 40, True),
}
# comunicatul de admitere al instrumentelor din 15.12.2026 (cuprinde toate cele 90); la o admitere nouă se dă com=… pe rând
COM = "../2026/12/15/bimx-a-admis-90-de-instrumente-financiare-pe-piata-reglementata/index.html"
# cele 3 emisiuni de stat admise înainte de 17.12.2026 (rămân neschimbate: graficul complet al plăților și comunicatul)
VMS_OLD = [
    ("MD4004002763", "Obligațiuni de stat cu dobândă fixă, 2 ani", "7,75%", "09.10.2028",
     ["09.04.2027", "09.10.2027", "09.04.2028", "09.10.2028"], "22.10.2026",
     "../2026/10/23/bimx-anunta-listarea-a-doua-emisiuni-de-obligatiuni-de-stat/index.html"),
    ("MD4004002771", "Obligațiuni de stat cu dobândă fixă, 3 ani", "7,85%", "09.10.2029",
     ["09.04.2027", "09.10.2027", "09.04.2028", "09.10.2028", "09.04.2029", "09.10.2029"], "22.10.2026",
     "../2026/10/23/bimx-anunta-listarea-a-doua-emisiuni-de-obligatiuni-de-stat/index.html"),
    ("MD4004002904", "Obligațiuni de stat cu dobândă fixă, 5 ani", "8,25%", "13.11.2031",
     ["13.05.2027", "13.11.2027", "13.05.2028", "13.11.2028", "13.05.2029", "13.11.2029", "13.05.2030", "13.11.2030",
      "13.05.2031", "13.11.2031"], "17.11.2026",
     "../2026/11/18/bimx-anunta-listarea-unei-noi-emisiuni-de-obligatiuni-de-stat/index.html"),
]
OM_ORDER = ["Primăria municipiului Chișinău", "Primăria municipiului Ceadîr-Lunga", "Primăria satului Costești",
            "Primăria orașului Leova", "Primăria satului Sireți", "Primăria municipiului Ungheni"]
HEAD = {"isin": "Cod ISIN", "instr": "Instrument", "shares": "Număr de acțiuni", "nominal": "Valoarea nominală",
        "rate": "Dobânda anuală", "due": "Scadența", "pay": "Achitarea dobânzii", "adm": "Admis din", "com": "Comunicat"}
COLS = {
    "act": ["isin", "instr", "shares", "nominal", "adm", "com"],
    "oc": ["isin", "instr", "rate", "due", "pay", "adm", "com"],
    "om": ["isin", "instr", "rate", "due", "adm", "com"],
    "vms": ["isin", "instr", "rate", "due", "pay", "adm", "com"],
}
# zilele de sărbătoare legală nelucrătoare cu dată fixă (Paștele nu e inclus); aceeași listă în scriptul paginii
HOLIDAYS = {(1, 1), (1, 7), (1, 8), (3, 8), (5, 1), (5, 9), (6, 1), (8, 27), (8, 31), (12, 25)}


def d(s):
    return datetime.date(*map(int, reversed(s.split("."))))


def out_date(due):
    """Ziua în care emisiunea iese din listă: ziua lucrătoare următoare scadenței."""
    x = d(due)
    while True:
        x += datetime.timedelta(days=1)
        if x.weekday() < 5 and (x.month, x.day) not in HOLIDAYS:
            return x


def plural(n, adm=False):
    de = "de " if n >= 20 and (n % 100 == 0 or n % 100 >= 20) else ""
    if n == 1:
        return "1 emisiune admisă" if adm else "1 emisiune"
    return f"{n} {de}emisiuni" + (" admise" if adm else "")


def row(isin, instr, adm, rate=None, due=None, pay=None, com=COM, shares=None, nominal=None, rate_now=None):
    return dict(isin=isin, instr=instr, adm=adm, rate=rate, due=due, pay=pay, com=com, shares=shares, nominal=nominal,
                rate_now=rate_now)


def build_cards(today):
    act = [(e, [row(i, ins, a, shares=s, nominal=v)]) for e, i, ins, s, v, a in ACT]
    oc = [("B.C. „Moldova-Agroindbank” S.A.", [row(i, ins, a, rate=OC_RATE, due=due, pay=OC_PAY, rate_now=OC_RATE_NOW.get(i))
                                              for i, ins, due, a in OC])]
    om = [(p, [row(i, ins, a, rate=r, due=due) for e, i, ins, r, due, a in OM if e == p]) for p in OM_ORDER]
    vms = [row(i, ins, a, rate=r, due=due, pay=pay, com=c) for i, ins, r, due, pay, a, c in VMS_OLD]
    vms += [row(i, ins, a, rate=r, due=due, pay=pay) for i, ins, r, due, pay, a in VMS]
    vms.sort(key=lambda x: d(x["due"]))
    cards = {"act": act, "oc": oc, "om": om, "vms": [("Ministerul Finanțelor al Republicii Moldova", vms)]}
    # emisiunile ajunse la scadență nu mai intră în pagină (scriptul paginii le scoate și între două generări)
    for k, lst in cards.items():
        cards[k] = [(e, [r for r in rows if not r["due"] or out_date(r["due"]) > today]) for e, rows in lst]
        cards[k] = [(e, rows) for e, rows in cards[k] if rows]
    assert sum(len(r) for _, r in om) == len(OM) and len(OM_ORDER) == len({e for e, *_ in OM})
    return cards


def esc(s):
    return _html.escape(s, quote=False)


def short_rate(r):
    return not re.search(r"[^\W\d_]", r)


def cell(k, r):
    v = r[k]
    if k == "isin":
        return f'<td class="bx-iss-isin">{v}</td>'
    if k == "rate":
        now = f'<span class="bx-iss-rate-now">{esc(r["rate_now"])}</span>' if r["rate_now"] else ""
        cls = "bx-iss-rate" if short_rate(v) else "bx-iss-rate bx-iss-rate-f"
        return f'<td class="{cls}">{esc(v)}{now}</td>'
    if k == "pay":
        if isinstance(v, list):
            return '<td><div class="bx-iss-pay">' + "".join(f"<span>{x}</span>" for x in v) + "</div></td>"
        return f'<td class="bx-iss-payt">{esc(v)}</td>'
    if k == "com":
        return f'<td><a href="{v}">Comunicat</a></td>' if v else "<td></td>"
    return f"<td>{esc(v)}</td>"


def due_attr(r):
    return f' data-due="{d(r["due"]).isoformat()}"' if r["due"] else ""


def mobile(r):
    rate = r["rate"]
    h = f'<b>{r["isin"]}</b>' + (f"<span>{esc(rate)}</span>" if rate and short_rate(rate) and not r["rate_now"] else "")
    dl = []
    if r["shares"]:
        dl.append(f'<div><dt>{HEAD["shares"]}</dt><dd>{esc(r["shares"])}</dd></div>')
        dl.append(f'<div><dt>{HEAD["nominal"]}</dt><dd>{esc(r["nominal"])}</dd></div>')
    if r["due"]:
        dl.append(f'<div><dt>{HEAD["due"]}</dt><dd>{r["due"]}</dd></div>')
    dl.append(f'<div><dt>{HEAD["adm"]}</dt><dd>{r["adm"]}</dd></div>')
    if rate and not (short_rate(rate) and not r["rate_now"]):
        now = f'<span class="bx-iss-rate-now">{esc(r["rate_now"])}</span>' if r["rate_now"] else ""
        dl.append(f'<div class="bx-iss-em-wide"><dt>{HEAD["rate"]}</dt><dd>{esc(rate)}{now}</dd></div>')
    if isinstance(r["pay"], list):
        dl.append(f'<div class="bx-iss-em-pay"><dt>{HEAD["pay"]}</dt><dd>' + "".join(f"<span>{x}</span>" for x in r["pay"]) + "</dd></div>")
    elif r["pay"]:
        dl.append(f'<div class="bx-iss-em-wide"><dt>{HEAD["pay"]}</dt><dd>{esc(r["pay"])}</dd></div>')
    link = f'\n<a href="{r["com"]}">Comunicatul de admitere →</a>' if r["com"] else ""
    return (f'<div class="bx-iss-em"{due_attr(r)}>\n<p class="bx-iss-em-h">{h}</p>\n<p class="bx-iss-em-i">{esc(r["instr"])}</p>\n'
            f'<dl>{"".join(dl)}</dl>{link}\n</div>')


def card(kind, name, rows):
    n = len(rows)
    state = kind == "vms"
    lg = LOGOS.get(name)
    logo = (f'<span class="bx-iss-logo{" bx-iss-logo-w" if lg[3] else ""}"><img src="../wp-content/uploads/2026/12/{lg[0]}" alt="" '
            f'width="{lg[1]}" height="{lg[2]}"></span>' if lg else "")
    sub = ("Emitent de stat · " if state else "") + f'Piața Reglementată · <span class="bx-iss-n" data-n="{n}">{plural(n)}</span>'
    cols = COLS[kind]
    out = ['<div class="bx-iss-card">',
           f'<div class="bx-iss-head">{logo}<div><p class="bx-iss-name">{esc(name)}</p><p class="bx-iss-sub">{sub}</p></div></div>',
           '<div class="bx-iss-scroll"><table class="bx-iss-t"><thead><tr>' + "".join(f'<th scope="col">{HEAD[c]}</th>' for c in cols)
           + "</tr></thead><tbody>"]
    out += [f"<tr{due_attr(r)}>" + "".join(cell(c, r) for c in cols) + "</tr>" for r in rows]
    out += ["</tbody></table></div>", '<div class="bx-iss-cards">'] + [mobile(r) for r in rows] + ["</div>", "</div>"]
    return "\n".join(out)


EMPTY = "Nu există încă emitenți admiși la această categorie."
PANELS = [("pr", "act", "Acțiuni"), ("pr", "oc", "Obligațiuni corporative"), ("pr", "om", "Obligațiuni municipale"),
          ("pr", "vms", "Valori mobiliare de stat"), ("pr", "opc", "Titluri de participare la OPC"),
          ("mtf", "act", "Acțiuni"), ("mtf", "oc", "Obligațiuni corporative")]
MARKET = {"pr": "Piața Reglementată", "mtf": "Sistemul Multilateral (MTF)"}


def render(today):
    cards = build_cards(today)
    count = {(m, i): (sum(len(r) for _, r in cards.get(i, [])) if m == "pr" else 0) for m, i, _ in PANELS}
    mk = "".join(f'<button type="button" class="em-mk" data-m="{m}" aria-pressed="{"true" if m == "pr" else "false"}"><b>{MARKET[m]}</b>'
                 f'<span class="bx-iss-n" data-n="{n}" data-adm="1">{plural(n, True)}</span></button>'
                 for m, n in (("pr", sum(v for (m, _), v in count.items() if m == "pr")), ("mtf", 0)))
    chips = ""
    for m in ("pr", "mtf"):
        chips += (f'<div class="em-chips" data-m="{m}">' + "".join(
            f'<button type="button" class="em-chip" data-i="{i}" data-n="{count[(m, i)]}" aria-pressed="false">{t} ({count[(m, i)]})</button>'
            for mm, i, t in PANELS if mm == m) + "</div>\n")
    out = ['<div class="em-pick">', f'<div class="em-mks" role="group" aria-label="Piața">{mk}</div>', chips.rstrip("\n"), "</div>",
           '<div class="bx-iss-panels">']
    for m, i, t in PANELS:
        lst = cards.get(i, []) if m == "pr" else []
        out.append(f'<div class="em-panel bx-iss-panel" data-m="{m}" data-i="{i}">')
        out.append(f'<h3 class="bx-iss-ph">{MARKET[m]} · {t}</h3>')
        out.append(f'<p class="bx-iss-empty"{" hidden" if lst else ""}>{EMPTY}</p>')
        out += [card(i, e, rows) for e, rows in lst]
        out.append("</div>")
    out.append("</div>")
    return "\n".join(out) + "\n"


def main():
    s = open(SRC, encoding="utf-8").read()
    a = s.index('<div class="em-pick">')
    b = s.index('                <p class="bx-iss-note">')
    s = s[:a] + render(datetime.date.today()) + s[b:]
    open(SRC, "w", encoding="utf-8").write(s)
    print("ok", SRC)


if __name__ == "__main__":
    main()
