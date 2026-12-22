# -*- coding: utf-8 -*-
"""Rapoartele zilnice: din exportul Excel al ședinței (ARENA) face PDF-ul cu antet BIMx.

    python3 tools/raport_zilnic.py docs/transactions/tranzactiiBIMX17.12.2026.xlsx     (foaia „summary”: tranzacționarea)
    python3 tools/raport_zilnic.py docs/transactions/ordineactive18122026.xlsx         (ordinele active)
    python3 tools/raport_zilnic.py --fara-tranzactii 21.12.2026                        (ședință fără tranzacții)

Tipul exportului se recunoaște după coloane (foaia își schimbă numele de la o zi la alta).

Scrie în src/bimx-mirror/shared/wp-content/uploads/rapoarte-zilnice/ Raport_zilnic_ZZ.LL.AAAA.pdf, respectiv
Ordine_active_ZZ.LL.AAAA.pdf; lista de pe /rapoarte/ se face singură la build (sitegen/reports.py), câte un rând pe zi. După fiecare raport se refac
și datele paginilor de instrument (/cotatii/maib/ …): tools/instrument_data.py --rapoarte. Valorile sunt exact cele din fișier: fără rotunjiri și fără totaluri adăugate.
Fișierul Excel nu se publică: conține numele autorului și căi de pe calculatorul lui.
"""
import datetime
import html
import re
import sys
import tempfile
import zipfile
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sitegen import communique as C                     # noqa: E402
from sitegen.config import SRC                          # noqa: E402
from sitegen.news import date_parts                     # noqa: E402
from sitegen.pdf import find_chrome, print_pdf          # noqa: E402

OUT = SRC / "bimx-mirror/shared/wp-content/uploads/rapoarte-zilnice"
# coloana din export → denumirea în română; un singur tabel, cu toate coloanele, în ordinea din export
NAMES = {
    "Crt.": "Nr.",
    "Symbol": "Simbol",
    "Market": "Piața",
    "Primary": "Piață principală",
    "Date": "Data",
    "Total Value(traded)": "Valoare totală (tranzacționată)",
    "Total value(for clearing)": "Valoare totală (pentru compensare)",
    "Volume": "Volum",
    "Trade Count": "Număr de tranzacții",
    "Open Interest": "Poziții deschise",
    "Timestamp": "Data și ora înregistrării",
    "Crt.Ref.Price": "Preț de referință curent",
    "Open": "Deschidere",
    "Close": "Închidere",
    "Average": "Mediu",
    "Low": "Minim",
    "High": "Maxim",
    "Close Change": "Variația închiderii",
    "Close Change(%)": "Variația închiderii (%)",
    "Avg. Change": "Variația prețului mediu",
    "Avg. Change(%)": "Variația prețului mediu (%)",
}
# ordinele active (neexecutate sau executate parțial) la momentul exportului
ORDERS = {
    "Crt.": "Nr.",
    "Status": "Stare",
    "Symbol": "Simbol",
    "Sym.Type": "Tipul instrumentului",
    "Market": "Piața",
    "Effective Time": "Data și ora intrării în vigoare",
    "Side": "Sens",
    "Price": "Preț",
    "Volume": "Cantitatea neexecutată",
    "Dirty": "Preț murdar",
    "Trd.Value": "Valoare de tranzacționare",
    "Price Type": "Tipul prețului",
    "Clr.Value": "Valoare pentru compensare",
    "Term": "Valabilitate",
    "OrderQty": "Cantitatea ordinului",
    "LastQty": "Cantitate executată",
    "OrdStatus": "Starea ordinului",
}
# tipul exportului → (coloanele cunoscute, titlul, începutul numelui PDF-ului, coloanele obligatorii)
KINDS = {
    "summary": (NAMES, "Raport zilnic de tranzacționare", "Raport_zilnic", set(NAMES)),
    "outstandingorders": (ORDERS, "Ordine active", "Ordine_active",
                          {"Crt.", "Symbol", "Effective Time", "Side", "Price", "Volume", "OrderQty", "LastQty", "OrdStatus"}),
}


def read(path):
    """Tipul exportului (cheia din KINDS) și rândurile foii: [{coloană: valoare brută}]."""
    z = zipfile.ZipFile(path)
    shared = [html.unescape("".join(re.findall(r"<t(?: [^>]*)?>(.*?)</t>", s, flags=re.S)))
              for s in re.findall(r"<si>(.*?)</si>", z.read("xl/sharedStrings.xml").decode("utf-8"), flags=re.S)]
    rid = re.search(r'<sheet [^>]*r:id="(\w+)"', z.read("xl/workbook.xml").decode("utf-8")).group(1)   # prima foaie
    rel = next(r for r in re.findall(r"<Relationship [^>]*>", z.read("xl/_rels/workbook.xml.rels").decode("utf-8")) if f'Id="{rid}"' in r)
    sheet = z.read("xl/" + re.search(r'Target="([^"]+)"', rel).group(1)).decode("utf-8")
    rows = []
    for row in re.findall(r"<row [^>]*?>(.*?)</row>", sheet, flags=re.S):
        cells = {}
        for attrs, body in re.findall(r"<c ([^>]*?)(?:/>|>(.*?)</c>)", row, flags=re.S):
            v = re.search(r"<v>(.*?)</v>", body or "", flags=re.S)
            if v:
                text = 't="s"' in attrs
                cells[re.search(r'r="([A-Z]+)', attrs).group(1)] = shared[int(v.group(1))] if text else html.unescape(v.group(1))
        if cells:
            rows.append(cells)
    head, data = rows[0], [r for r in rows[1:] if any(v.strip() for v in r.values())]
    cols = set(head.values())
    kind = "summary" if "Trade Count" in cols else "outstandingorders" if "OrdStatus" in cols else None
    if not kind:
        raise SystemExit("Exportul nu pare nici raport de tranzacționare (Trade Count), nici ordine active (OrdStatus)")
    names, required = KINDS[kind][0], KINDS[kind][3]
    for col, name in head.items():
        if name not in names and any(r.get(col, "").strip() for r in data):
            raise SystemExit(f"Coloană necunoscută, cu valori, în export: {name}")
    missing = required - cols
    if missing:
        raise SystemExit(f"Lipsesc coloane din export: {', '.join(sorted(missing))}")
    return kind, [{name: r.get(col, "").strip() for col, name in head.items()} for r in data]


def moment(v):
    return datetime.datetime(1899, 12, 30) + datetime.timedelta(seconds=round(float(v) * 86400))


def show(key, v):
    if key == "Date":
        return moment(v).strftime("%d.%m.%Y")
    if key in ("Timestamp", "Effective Time"):
        return moment(v).strftime("%d.%m.%Y %H:%M:%S")
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", v):     # data ca text (de ex. valabilitatea ordinului), în formatul celorlalte date
        return datetime.datetime.strptime(v, "%Y-%m-%d").strftime("%d.%m.%Y")
    if re.fullmatch(r"-?\d+(\.\d+)?([eE][-+]?\d+)?", v):
        s = format(Decimal(repr(float(v))) if "." in v or "e" in v.lower() else Decimal(v), "f")     # valoarea întreagă, fără rotunjire
        s = s[:-2] if s.endswith(".0") else s
        sign, s = ("-", s[1:]) if s.startswith("-") else ("", s)
        whole, _, dec = s.partition(".")
        return sign + f"{int(whole):,}".replace(",", ".") + ("," + dec if dec else "")
    return html.escape(v)


def page(kind, rows, day):
    date = date_parts(day.date().isoformat(), "ro")[1]
    names, title = KINDS[kind][:2]
    logo = (SRC / "site/img/bimx-logo.svg")
    logo = (logo if logo.exists() else next(SRC.rglob("bimx-logo.svg"))).read_text(encoding="utf-8")
    foot = "\\A".join([C._t("company_sa", "ro"), C._t("address", "ro"), "T: +373 22 89 77 00 · E: office@bimx.md · W: bimx.md", C._t("ids", "ro")])
    css = C.PRINT_CSS % {"foot": foot, "social": C._data_uri(C.SOCIAL_SVG), "page": C._t("page", "ro"), "logo_small": C._small_logo(logo),
                         "running": f"{title} · {day:%d.%m.%Y}"}
    css = css.replace("size: A4; margin: 24mm 19mm 38mm 30mm;", "size: A4 landscape; margin: 22mm 10mm 34mm 10mm;")
    css += """
.meta { margin-top: 16pt; } h1 { margin: 6pt 0 10pt; }
.text { text-align: left; hyphens: none; } .text th span { display: block; margin-top: 1.5pt; font-size: 5.6pt; font-weight: 400; color: #5B6275; }
.text table { width: 100%; font-size: 7.4pt; break-inside: auto; font-variant-numeric: tabular-nums; } .text thead { display: table-header-group; } .text tr { break-inside: avoid; }
.text th { padding: 5pt 2pt; font-size: 6pt; line-height: 1.3; vertical-align: bottom; text-align: center; }
.text td { padding: 6pt 3pt; text-align: right; white-space: nowrap; } .text td.s { text-align: center; } .text td.b { font-weight: 600; color: #1A2266; } .text td.none { padding: 14pt 6pt; font-size: 8.4pt; color: #1A2266; white-space: normal; }
"""
    cols = [k for k in (rows[0] if rows else names) if k in names]
    head = "".join(f"<th>{names[k]}<span>{html.escape(k).replace('(', '<wbr>(')}</span></th>" for k in cols)
    centre = ("Crt.", "Market", "Primary", "Date", "Timestamp", "Status", "Sym.Type", "Effective Time", "Side", "Term", "OrdStatus", "Price Type")
    lines = "".join("<tr>" + "".join(
        f'<td class="{"s b" if k == "Symbol" else "s" if k in centre else ""}">{show(k, r[k]).replace(" ", "<br>") if k in ("Timestamp", "Effective Time") else show(k, r[k])}</td>'
        for k in cols) + "</tr>" for r in rows)
    if not rows:   # ședință fără tranzacții: același tabel, cu un singur rând care o spune
        lines = f'<tr><td class="s none" colspan="{len(cols)}">În ședința din {date} nu au fost încheiate tranzacții.</td></tr>'
    body = f"<table><thead><tr>{head}</tr></thead><tbody>{lines}</tbody></table>"
    licence = C._t("licence", "ro").replace("\\A", "\n")
    return (f'<!doctype html><html lang="ro"><head><meta charset="utf-8"><title>{title}, {date}</title><link href="{C.FONTS_CSS}" rel="stylesheet">'
            f'<style>{css}</style></head><body><header class="head"><img src="{C._data_uri(logo)}" alt="BIMx"><div>{C._t("company", "ro")}\n{licence}</div></header>'
            f'<div class="meta"><div class="kind">Ședința din {date}</div></div><h1>{title}</h1><div class="text">{body}</div></body></html>')


def write(kind, rows, day):
    chrome = find_chrome()
    if not chrome:
        raise SystemExit("Chrome nu a fost găsit; e necesar pentru PDF")
    OUT.mkdir(parents=True, exist_ok=True)
    pdf = OUT / f"{KINDS[kind][2]}_{day:%d.%m.%Y}.pdf"
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "raport.html"
        src.write_text(page(kind, rows, day), encoding="utf-8")
        if not print_pdf(chrome, src, pdf):
            raise SystemExit("PDF-ul nu s-a putut genera")
    print(f"ok {pdf.relative_to(SRC.parent)}: {len(rows)} rânduri")


def main(path):
    kind, rows = read(path)
    m = re.search(r"(\d{2})\.?(\d{2})\.?(\d{4})", Path(path).name)
    if not m:
        raise SystemExit(f"Numele fișierului nu are data ședinței (ZZ.LL.AAAA sau ZZLLAAAA): {Path(path).name}")
    day = datetime.datetime(int(m.group(3)), int(m.group(2)), int(m.group(1)))
    if kind == "summary":
        days = {moment(r["Date"]).date() for r in rows}
        if days != {day.date()}:
            raise SystemExit(f"Fișierul trebuie să conțină doar ședința din {day:%d.%m.%Y}; are: {sorted(map(str, days))}")
    else:   # ordinele active pot fi introduse și în zilele dinainte, dar nu după ședință
        late = [r for r in rows if moment(r["Effective Time"]).date() > day.date()]
        if late:
            raise SystemExit(f"Ordine introduse după {day:%d.%m.%Y}: {len(late)}; verificați data din numele fișierului")
    write(kind, rows, day)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--fara-tranzactii":
        write("summary", [], datetime.datetime.strptime(sys.argv[2], "%d.%m.%Y"))
    elif len(sys.argv) == 2:
        main(sys.argv[1])
    else:
        raise SystemExit(__doc__)
    import instrument_data   # paginile instrumentelor: aceleași exporturi, aceleași zile de ședință
    instrument_data.refresh()
