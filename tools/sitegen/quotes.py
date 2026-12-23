"""Pagina „Cotații” (/cotatii/), în toate limbile: instrumentele care au avut cel puțin o tranzacție, cu ultimul preț de închidere.

Datele: src/bimx-mirror/shared/date/cotatii.json, refăcut de tools/raport_zilnic.py (instrument_data.refresh) din exporturile ședințelor.
Un instrument nou (de ex. o obligațiune) apare singur după prima lui tranzacție. Rândul duce la pagina instrumentului, dacă are
fișă în tools/emitenti/; altfel la Lista emitenților. Lista emitenților = ce e admis; Cotații = ce s-a tranzacționat și la ce preț.
"""
import html
import json
import re

from .config import ROOT, SRC
from .launch import IDX, drop_div, sub1
from .reports import CONTACT, contact_banner

DATA = SRC / "bimx-mirror/shared/date/cotatii.json"
# denumirea veche a paginii → cea nouă, oriunde apare (titlu, fir de navigare, trimiteri din alte pagini)
OLD = ("Cotații în timp real", "Real-Time Quotes", "Котировки в режиме реального времени", "Котирування в реальному часі")
NEW = ("Cotații", "Quotes", "Котировки", "Котирування")
DESC = ("Prețurile de închidere ale instrumentelor tranzacționate la BIMx, actualizate după fiecare ședință.",
        "Closing prices of the instruments traded on BIMx, updated after each session.",
        "Цены закрытия инструментов, по которым проводились сделки на BIMx; обновляются после каждой сессии.",
        "Ціни закриття інструментів, за якими укладалися угоди на BIMx; оновлюються після кожної сесії.")
UPDATED = ("Actualizat după ședința din {}", "Updated after the session of {}", "Обновлено после сессии {}", "Оновлено після сесії {}")
HEAD = (("Instrument", "Ultimul preț", "Variație", "Volum", "Ultima tranzacție"),
        ("Instrument", "Last price", "Change", "Volume", "Last trade"),
        ("Инструмент", "Последняя цена", "Изменение", "Объём", "Последняя сделка"),
        ("Інструмент", "Остання ціна", "Зміна", "Обсяг", "Остання угода"))
DETAILS = ("Detalii", "Details", "Подробнее", "Детальніше")
ASK = (CONTACT[0],
       ("Aveți întrebări despre cotații?", "Questions about the quotes?", "Есть вопросы о котировках?", "Маєте запитання про котирування?"),
       ("Scrieți-ne cu mențiunea „Cotații” în subiectul mesajului.", "Write to us with “Quotes” in the subject line.",
        "Напишите нам, указав в теме письма «Котировки».", "Напишіть нам, зазначивши в темі листа «Котирування»."),
       NEW)
LINKS = (("lista-emitentilor", ("Lista emitenților admiși", "List of admitted issuers", "Список допущенных эмитентов", "Перелік допущених емітентів")),
         ("rapoarte", ("Rapoartele zilnice", "Daily reports", "Ежедневные отчёты", "Щоденні звіти")))


def rename(text, pg):
    i = IDX[pg.lang]
    return text.replace(OLD[i], NEW[i])


def number(v, lang, dec=None):
    """148 → „148,00” (dec=2); 3126 → „3.126” (RO), „3,126” (EN), „3 126” (RU, UK)."""
    s = f"{float(v):,.{dec}f}" if dec is not None else f"{int(v):,}"
    if lang == "en":
        return s
    return s.replace(",", "\0").replace(".", ",").replace("\0", "." if lang == "ro" else "\u202f")


def date(iso):
    return f"{iso[8:10]}.{iso[5:7]}.{iso[:4]}"


def row(x, pg, tr):
    i, sym = IDX[pg.lang], x["symbol"]
    _, _, change, volume, last = HEAD[i]
    card = ROOT / f"tools/emitenti/{sym}.json"
    if card.exists():
        info = json.loads(card.read_text(encoding="utf-8"))["instrument"]
        name = info["name"] if pg.lang == "ro" else tr[pg.lang][info["name"]]
        logo = f'<img src="{pg.asset(info["logo"])}" alt="">'
        href, unit = pg.link(f"cotatii/{sym.lower()}/index.html"), " <small>MDL</small>"
    else:   # fără fișă: nu știm unitatea prețului (la obligațiuni poate fi procent), deci nu o scriem
        name, logo, href, unit = "", "", pg.link("lista-emitentilor/index.html"), ""
    pct = float(x["change_pct"] or 0)
    cls = "up" if pct > 0 else "dn" if pct < 0 else "eq"
    label = lambda s: f'<span class="bx-q-l">{s} </span>'                          # noqa: E731
    return (f'<li><a href="{href}"><span class="bx-q-logo">{logo}</span>'
            f'<span class="bx-q-n"><b>{html.escape(sym)}</b> <span>{html.escape(name)}</span></span>'
            f'<span class="bx-q-p">{number(x["price"], pg.lang, 2)}{unit}</span> '
            f'<span class="bx-q-c {cls}"><span class="screen-reader-text">{change} </span>{"+" if pct > 0 else ""}{number(pct, pg.lang, 2)}%</span> '
            f'<span class="bx-q-v">{label(volume)}{number(x["volume"], pg.lang)}</span> '
            f'<span class="bx-q-d"><span class="screen-reader-text">{last} </span><time datetime="{x["date"]}">{date(x["date"])}</time></span> '
            f'<span class="bx-q-b">{DETAILS[i]} <span aria-hidden="true">→</span></span></a></li>')


def quotes_page(text, pg):
    i = IDX[pg.lang]
    data = json.loads(DATA.read_text(encoding="utf-8"))
    tr = json.loads((ROOT / "tools/instrument_traduceri.json").read_text(encoding="utf-8"))
    if not data["rows"]:
        raise ValueError("cotatii.json: niciun instrument tranzacționat")
    head = "".join(f"<span>{h}</span>" for h in (*HEAD[i], ""))
    rows = "".join(row(x, pg, tr) for x in data["rows"])
    more = "".join(f'<a href="{pg.link(key + "/index.html")}">{name[i]} →</a>' for key, name in LINKS)
    block = (f'<div class="container"><section class="bx-q" aria-label="{NEW[i]}"><p class="bx-q-u">{UPDATED[i].format(date(data["session"]))}</p>'
             f'<div class="bx-q-h" aria-hidden="true">{head}</div><ul>{rows}</ul><p class="bx-q-m">{more}</p></section></div>\n')
    text = sub1(r'(<div class="page_description">)[\s\S]*?(</div>)',
                lambda m: f'{m.group(1)}<p class="wp-block-paragraph">{DESC[i]}</p>{m.group(2)}', text)
    # fără „Politica de acces la datele de piață” (sarcina 10), „Ce va fi disponibil”, „Stare: În pregătire”; contactul: bannerul de pe Rapoarte
    for marker in ('<div class="main_indicators_wrap">', '<div class="context_global">', '<div class="date_section bx-status-block">', '<div class="new_call_to_action">'):
        if marker not in text:
            raise ValueError(f"quotes.py: nu s-a găsit {marker}")
        text = drop_div(text, marker)
    text = re.sub(r'<div class="container">\s*</div>\s*(?:<hr>)?', "", text)
    contact = f'<div class="bxd bx-rep"><div class="container">{contact_banner(ASK, i)}</div></div>'
    return sub1(r'<div class="container"><p class="bx-msi-note">[\s\S]*?</p></div>', lambda m: f"{block}{m.group(0)}\n{contact}", text)
