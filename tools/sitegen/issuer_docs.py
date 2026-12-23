"""Documentele instrumentelor de pe „Lista emitenților admiși” și deciziile Organului executiv (Centrul de descărcare).

Sursa: docs/lansare/Instructiuni_programator_Documente_instrumente_si_decizii_OE.docx (Anexele 1 și 2, 16.12.2026).
Se adaugă la build, doar în versiunea română. Fișierele se pun o singură dată în
src/bimx-mirror/shared/wp-content/uploads/2026/12/, cu numele din anexă. Un document al cărui fișier lipsește nu se
afișează (build-ul îl anunță) și apare singur după ce fișierul e adăugat. Fișierele semnate electronic se publică fără
certificate: acestea conțin IDNP-ul și telefonul semnatarilor.
"""
import re

from .config import DIST

FOLDER = "wp-content/uploads/2026/12"
ADM, PER, CUR = "Admitere", "Rapoarte periodice", "Rapoarte curente"
MAIB_REPORTS = (PER, [("Raport anual 2025", "MAIB_Raport_anual_2025.pdf"),
                      ("Situații financiare 2025, auditate", "MAIB_Situatii_financiare_2025.pdf"),
                      ("Raport semestrial 2026", "MAIB_Raport_semestrial_2026.pdf")])


def _maib(programme):
    return [(ADM, [(f"Prospectul de ofertă publică, Programul {programme}, cu rezumat", f"MAIB_Prospect_Program_{programme}.pdf")]), MAIB_REPORTS]


def _prospect(file, label="Prospectul de ofertă publică (document de admitere)"):
    return [(ADM, [(label, file)])]


# Anexa 1: (coduri ISIN, [(categorie, [(denumirea afișată, fișierul)])]); ordinea documentelor este obligatorie
ANNEX = [
    ("MD14AGIB1008", [
        (ADM, [("Memorandum de admitere la tranzacționare", "MAIB_Memorandum_admitere.pdf")]), MAIB_REPORTS,
        (CUR, [("Hotărârile Adunării generale ordinare a acționarilor din 25.06.2026", "MAIB_Hotarari_AGOA_25.06.2026.pdf"),
               ("Comunicat pentru investitori din 23.12.2026", "MAIB_Comunicat_investitori_23.12.2026_RO.pdf"),
               ("Comunicat pentru investitori din 23.12.2026, în engleză", "MAIB_Comunicat_investitori_23.12.2026_EN.pdf")])]),
    ("MD1004000052 MD1004000060 MD1004000078 MD1004000086 MD1004000094 MD1004000102 MD1004000110 MD1004000128 MD1004000136", _maib("II")),
    ("MD1004000144 MD1004000151 MD1004000169 MD1004000177 MD1004000185 MD1004000193 MD1004000201 MD1004000219 MD1004000227", _maib("III")),
    ("MD1004000235 MD1004000243 MD1004000250 MD1004000268 MD1004000276 MD1004000284 MD1004000292", _maib("IV")),
    ("MD14VCTB1004", [
        (ADM, [("Memorandum de admitere la tranzacționare", "VICB_Memorandum_admitere.pdf")]),
        (PER, [("Raport anual 2025, cu situațiile financiare auditate și hotărârea AGA", "VICB_Raport_anual_2025.pdf"),
               ("Raport semestrial 2026", "VICB_Raport_semestrial_2026.pdf")])]),
    ("MD2004000043", _prospect("Chisinau_Prospect_2022.pdf")),
    ("MD2004000050", _prospect("Ceadir-Lunga_Prospect_2024.pdf", "Prospectul de ofertă publică din 2024 (document de admitere)")),
    ("MD2004000126 MD2004000118", _prospect("Ceadir-Lunga_Prospect_2026.pdf", "Prospectul de ofertă publică din 2026 (document de admitere)")),
    ("MD2004000084 MD2004000092 MD2004000100", _prospect("Costesti_Prospect_2025.pdf")),
    ("MD2004000134 MD2004000142 MD2004000159", _prospect("Leova_Prospect_2026.pdf")),
    ("MD2004000068 MD2004000076", _prospect("Sireti_Prospect_2025.pdf")),
    ("MD2004000167 MD2004000175 MD2004000183", _prospect("Ungheni_Prospect_2026.pdf")),
]
DOCS = {isin: cats for isins, cats in ANNEX for isin in isins.split()}

# Anexa 2: (numărul, data, titlul); cele mai recente primele, ca la „Deciziile Consiliului BIMx”
DECISIONS = [
    ("005-DCEO", "16.12.2026", "cu privire la stabilirea datei începerii tranzacționării instrumentelor financiare emise de B.C. „Moldova-Agroindbank” S.A. și B.C. „Victoriabank” S.A."),
    ("004-DCEO", "16.12.2026", "cu privire la autorizarea agenților de bursă ai B.C. „Moldova-Agroindbank” S.A., SVM „IUVENTUS-DS” S.A. și B.C. „Victoriabank” S.A."),
    ("003-DCEO", "16.12.2026", "cu privire la stabilirea datei începerii tranzacționării pentru B.C. „Moldova-Agroindbank” S.A., SVM „IUVENTUS-DS” S.A. și B.C. „Victoriabank” S.A."),
    ("002-DCEO", "16.12.2026", "cu privire la stabilirea simbolurilor și a piețelor instrumentelor financiare admise"),
    ("001-DCEO", "16.12.2026", "cu privire la parametrii de tranzacționare pe Piața Reglementată"),
]

PDF_ICON = ('<svg class="bx-iss-pdf" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 2.5H6.5A1.5 1.5 0 0 0 5 4v16a1.5 1.5 0 0 0 1.5 1.5h11A1.5 1.5 0 0 0 19 20V7.5z"/>'
            '<path d="M14 2.5v5h5"/><text x="12" y="17" text-anchor="middle" font-size="5.6" font-weight="700" fill="currentColor" stroke="none">PDF</text></svg>')


def _available(isin):
    cats = [(c, [(n, f) for n, f in docs if (DIST / FOLDER / f).exists()]) for c, docs in DOCS.get(isin, [])]
    return [(c, docs) for c, docs in cats if docs]


def _list(cats, pg, size):
    out = []
    for cat, docs in cats:
        items = "".join(
            f'<li><a href="{pg.asset(f"{FOLDER}/{f}")}" target="_blank" rel="noopener">{PDF_ICON}<span class="bx-iss-dn">{n} '
            f'<span class="bx-iss-ds">PDF, {size(f"{FOLDER}/{f}", pg.lang)}</span>'
            f'<span class="screen-reader-text"> {pg.t["new_tab"]}</span></span></a></li>' for n, f in docs)
        out.append(f'<div class="bx-iss-dc"><p class="bx-iss-dh">{cat}</p><ul>{items}</ul></div>')
    return "".join(out)


def _button(isin, target):
    return (f'<button type="button" class="bx-iss-tg" aria-expanded="false" aria-controls="{target}" '
            f'aria-label="Documentele instrumentului {isin}"></button>')


def add_instrument_docs(text, pg, size):
    """Sub fiecare instrument cu documente: rândul (pe mobil, partea de jos a cardului) cu lista lor, închis la încărcare."""
    missing = sorted({f for cats in DOCS.values() for _, docs in cats for _, f in docs if not (DIST / FOLDER / f).exists()})
    if missing:
        print(f"Lista emitenților: {len(missing)} documente din Anexa 1 nu au încă fișier: {', '.join(missing)}")

    def table(m):
        body = m.group(0)
        isins = re.findall(r'<td class="bx-iss-isin">(\w+)</td>', body)
        if not any(_available(i) for i in isins):
            return body
        cols = body.count('<th scope="col">') + 1

        def row(r):
            isin = re.search(r'<td class="bx-iss-isin">(\w+)</td>', r.group(0)).group(1)
            cats = _available(isin)
            if not cats:
                return r.group(0).replace("</tr>", "<td></td></tr>")
            did = f"doc-{isin}"
            return (r.group(0).replace("<tr", '<tr class="bx-iss-has"', 1).replace("</tr>", f'<td class="bx-iss-tc">{_button(isin, did)}</td></tr>')
                    + f'\n<tr class="bx-iss-dr" id="{did}"{r.group(1)}><td colspan="{cols}"><div class="bx-iss-dl">{_list(cats, pg, size)}</div></td></tr>')
        body = re.sub(r'<tr((?: data-due="[^"]*")?)><td class="bx-iss-isin">[\s\S]*?</tr>', row, body)
        return body.replace("</tr></thead>", '<th scope="col"><span class="screen-reader-text">Documente</span></th></tr></thead>', 1)

    def mobile(m):
        isin = m.group(2)
        cats = _available(isin)
        if not cats:
            return m.group(0)
        did = f"docm-{isin}"
        s = m.group(0).replace('class="bx-iss-em"', 'class="bx-iss-em bx-iss-has"', 1)
        s = s.replace("</p>", f"{_button(isin, did)}</p>", 1)
        return s[:s.rindex("</div>")] + f'<div class="bx-iss-dl bx-iss-dm" id="{did}">{_list(cats, pg, size)}</div>\n</div>'

    text = re.sub(r'<table class="bx-iss-t">[\s\S]*?</table>', table, text)
    return re.sub(r'<div class="bx-iss-em"((?: data-due="[^"]*")?)>\s*<p class="bx-iss-em-h"><b>(\w+)</b>[\s\S]*?</dl>(?:\s*<a [^>]*>[^<]*(?:<span[^>]*>[^<]*</span>)?</a>)?\s*</div>', mobile, text)


def add_decisions(text, pg, size):
    """Secțiunea „Deciziile Organului executiv BIMx”, imediat sub „Deciziile Consiliului BIMx”, în același format."""
    a = text.index('id="decizii-consiliu"')
    icon = re.search(r"<li>\s*(<svg[\s\S]*?</svg>)", text[a:]).group(1)
    items = ""
    for nr, date, title in DECISIONS:
        f = f"{FOLDER}/Decizia_OE_{nr}_{date}.pdf"
        items += (f'<li>\n{icon}\n<a href="{pg.asset(f)}" target="_blank" rel="noopener">Decizia nr. {nr} din {date} {title} '
                  f'<span class="bx-file">{pg.t["pdf"]} · {size(f, pg.lang)} · RO<span class="screen-reader-text"> {pg.t["new_tab"]}</span></span></a>\n</li>\n')
    end = text.index("</ul>", a)
    end = text.index("</div>", end) + len("</div>")
    return (text[:end] + '\n<div class="categorie_documente" id="decizii-organ-executiv">\n<h3>Deciziile Organului executiv BIMx</h3>\n<ul>\n'
            + items + "</ul>\n</div>" + text[end:])
