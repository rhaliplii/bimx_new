"""Pagina „Rapoarte proprii BIMx” (/rapoarte/), în toate limbile: rapoarte zilnice, anuale și financiare,
CNPF, buletin lunar. Bara secțiunilor e cea de pe Atestarea agenților (bxd-subnav), cu același script.

Rapoartele zilnice: python3 tools/raport_zilnic.py <exportul Excel al ședinței> scrie fișierul Raport_zilnic_ZZ.LL.AAAA.pdf în
src/bimx-mirror/shared/wp-content/uploads/rapoarte-zilnice/; lista se face singură la build, cele mai noi primele. Se văd ultimele
SHOWN rapoarte, restul cu „Arată toate” sau cu filtrul pe lună.
"""
import re
from urllib.parse import quote

from .config import DIST, SRC
from .issuer_docs import PDF_ICON
from .launch import IDX, drop_div, sub1
from .news import date_parts

DAILY = "wp-content/uploads/rapoarte-zilnice"
SHOWN = 10
H1 = ("Rapoarte", "Reports", "Отчёты", "Звіти")
NAV = ("Secțiunile paginii", "Page sections", "Разделы страницы", "Розділи сторінки")
# id, butonul de sus, titlul, descrierea
SECTIONS = {
    "rapoarte-zilnice": (
        ("Zilnice", "Daily", "Ежедневные", "Щоденні"),
        ("Rapoarte zilnice", "Daily reports", "Ежедневные отчёты", "Щоденні звіти"),
        ("Raportul zilnic de tranzacționare care se publică după închiderea fiecărei ședințe.",
         "The daily trading report, published after the close of each session.",
         "Ежедневный отчёт о торгах, который публикуется после закрытия каждой сессии.",
         "Щоденний звіт про торги, який публікується після закриття кожної сесії.")),
    "rapoarte-anuale": (
        ("Anuale și financiare", "Annual and financial", "Годовые и финансовые", "Річні та фінансові"),
        ("Rapoarte anuale și financiare", "Annual and financial reports", "Годовые и финансовые отчёты", "Річні та фінансові звіти"),
        ("Situațiile financiare, raportul de audit și raportul anual BIMx, care se publică în conformitate cu obligațiile de raportare aplicabile operatorilor de piață.",
         "The financial statements, the audit report and the BIMx annual report, published in line with the reporting obligations applicable to market operators.",
         "Финансовая отчётность, аудиторский отчёт и годовой отчёт BIMx, которые публикуются в соответствии с обязательствами по отчётности, применимыми к операторам рынка.",
         "Фінансова звітність, аудиторський звіт і річний звіт BIMx, які публікуються відповідно до зобов’язань щодо звітності, застосовних до операторів ринку.")),
    "rapoarte-externe": (
        ("Externe (CNPF)", "External (CNPF)", "Внешние (НКФР)", "Зовнішні (НКФР)"),
        ("Rapoarte externe (CNPF)", "External reports (CNPF)", "Внешние отчёты (НКФР)", "Зовнішні звіти (НКФР)"),
        ("Rapoartele Comisiei Naționale a Pieței Financiare cu relevanță pentru piața de capital, care se publică pe site-ul CNPF.",
         "Reports of the National Commission for Financial Markets relevant to the capital market, published on the CNPF website in Romanian.",
         "Отчёты Национальной комиссии по финансовому рынку, имеющие отношение к рынку капитала, которые публикуются на сайте НКФР на румынском языке.",
         "Звіти Національної комісії з фінансового ринку, що стосуються ринку капіталу, які публікуються на сайті НКФР румунською мовою.")),
    "buletin-lunar": (
        ("Lunare", "Monthly", "Ежемесячные", "Щомісячні"),
        ("Buletin lunar de piață", "Monthly market bulletin", "Ежемесячный рыночный бюллетень", "Щомісячний ринковий бюлетень"),
        ("Situația consolidată a lunii precedente, cu comentariu de piață, evoluții pe segmente și evenimente corporative relevante, care se publică până în data de 10 a lunii următoare.",
         "The consolidated overview of the previous month, with market commentary, developments by segment and relevant corporate events, published by the 10th of the following month.",
         "Сводные данные за предыдущий месяц с комментарием о рынке, динамикой по сегментам и значимыми корпоративными событиями, которые публикуются до 10-го числа следующего месяца.",
         "Зведені дані за попередній місяць із коментарем про ринок, динамікою за сегментами та важливими корпоративними подіями, які публікуються до 10-го числа наступного місяця.")),
}
DAILY_ITEM = ("Raport zilnic de tranzacționare", "Daily trading report", "Ежедневный отчёт о торгах", "Щоденний звіт про торги")
# rapoartele unei zile, în ordinea de pe rând: începutul numelui fișierului → denumirea
DAILY_KINDS = (
    ("Raport_zilnic", DAILY_ITEM),
    ("Ordine_active", ("Ordine active", "Outstanding orders", "Активные заявки", "Активні заявки")),
)
MONTH = ("Luna", "Month", "Месяц", "Місяць")
ALL = ("Toate", "All", "Все", "Усі")
MORE = ("Arată toate", "Show all", "Показать все", "Показати всі")
MONTH_NAMES = (   # la nominativ, pentru filtru
    ("ianuarie", "februarie", "martie", "aprilie", "mai", "iunie", "iulie", "august", "septembrie", "octombrie", "noiembrie", "decembrie"),
    ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"),
    ("январь", "февраль", "март", "апрель", "май", "июнь", "июль", "август", "сентябрь", "октябрь", "ноябрь", "декабрь"),
    ("січень", "лютий", "березень", "квітень", "травень", "червень", "липень", "серпень", "вересень", "жовтень", "листопад", "грудень"))
# primul buletin: cel pentru decembrie 2026; se înlocuiește cu lista buletinelor când apare
BULLETIN = ("Primul buletin: până la 10 ianuarie 2027", "First bulletin: by 10 January 2027",
            "Первый бюллетень: до 10 января 2027 года", "Перший бюлетень: до 10 січня 2027 року")
ANNUAL = [   # anul, denumirea, fișierul
    ("2025", ("Situații financiare", "Financial statements", "Финансовая отчётность", "Фінансова звітність"), "wp-content/uploads/2026/06/Situatii-financiare-BIMx-anul-2025.pdf"),
    ("2025", ("Raport de audit financiar", "Financial audit report", "Аудиторский отчёт", "Аудиторський звіт"), "wp-content/uploads/2026/06/Raportul-audit-financiar-BIMx-anul-2025.pdf"),
]
CONTACT = (
    ("Contact pentru clarificări", "Contact for enquiries", "Контакты для разъяснений", "Контакти для уточнень"),
    ("Aveți întrebări despre rapoarte?", "Questions about the reports?", "Есть вопросы об отчётах?", "Маєте запитання про звіти?"),
    ("Scrieți-ne cu mențiunea „Rapoarte” în subiectul mesajului.", "Write to us with “Reports” in the subject line.",
     "Напишите нам, указав в теме письма «Отчёты».", "Напишіть нам, зазначивши в темі листа «Звіти»."),
    ("Rapoarte", "Reports", "Отчёты", "Звіти"),
)
MAIL_ICON = ('<svg class="at-ic-mail" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
             'stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/></svg>')
CNPF = ("CNPF", "CNPF", "НКФР", "НКФР")
EXTERNAL = [   # paginile CNPF unde apar mereu cele mai noi
    (("Raport anual", "Annual report", "Годовой отчёт", "Річний звіт"), "https://www.cnpf.md/ro/rapoarte-de-activitate-6315.html"),
    (("Buletin privind evoluția pieței de capital", "Bulletin on capital market developments", "Бюллетень о развитии рынка капитала", "Бюлетень про розвиток ринку капіталу"),
     "https://www.cnpf.md/ro/buletin-privind-evolutia-pietei-de-capital-6441.html"),
]
EXT_ICON = ('<svg class="bx-iss-pdf" width="20" height="20" viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="M8 4H5.5A1.5 1.5 0 0 0 4 5.5v9A1.5 1.5 0 0 0 5.5 16h9a1.5 1.5 0 0 0 1.5-1.5V12M11.5 4H16v4.5M16 4l-7 7" '
            'stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>')
JS = ('<script>(function(s){var b=document.getElementById("rapoarte-zilnice"),l=[].slice.call(b.querySelectorAll("li")),m=b.querySelector(".bx-rep-more"),all=false;'
      'function f(){l.forEach(function(e,i){e.hidden=s.value?e.getAttribute("data-m")!==s.value:!all&&i>=%d});m.hidden=all||!!s.value||l.length<=%d}'
      's.closest(".bx-daily-f").hidden=false;s.addEventListener("change",f);'
      'm.addEventListener("click",function(){all=true;f();l[%d].querySelector("a").focus()});f()})(document.getElementById("bx-daily-m"))</script>') % (SHOWN, SHOWN, SHOWN)


def subnav_js():
    """Scriptul barei lipite, luat din pagina Atestarea agenților, fără partea cu bara de jos de pe mobil."""
    page = (SRC / "bimx-mirror/ro/atestarea-brokerilor/index.html").read_text(encoding="utf-8")
    m = re.search(r"<script>\n\(function \(\) \{\n  var root = document\.querySelector\('\.bxd'\);[\s\S]*?(?=\n  // bara fixă de jos)", page)
    if not m:
        raise ValueError("reports.py: scriptul barei de secțiuni nu mai e în atestarea-brokerilor")
    return m.group(0) + "\n})();\n</script>"


def row(first, icon, name, note, href, new_tab, attrs=""):
    return (f'<li{attrs}><a href="{href}" target="_blank" rel="noopener">{first}{icon}<span class="bx-iss-dn">{name}</span> '
            f'<span class="bx-iss-ds">{note}</span><span class="screen-reader-text"> {new_tab}</span></a></li>')


def contact_banner(texts, i):
    """Bannerul de contact din josul paginii (Rapoarte, Cotații): (supratitlu, întrebare, text, subiectul mesajului)."""
    kicker, title, desc, subject = (c[i] for c in texts)
    return (f'<div class="at-cta"><div><p class="at-kicker at-kicker-l">{kicker}</p><h2>{title}</h2><p>{desc}</p></div>'
            f'<a class="at-btn" href="mailto:office@bimx.md?subject={quote(subject)}">{MAIL_ICON}office@bimx.md</a></div>')


def reports_page(text, pg, size):
    i, tab = IDX[pg.lang], pg.t["new_tab"]
    days = {}   # data → {tipul: fișierul}
    kinds = [k for k, _ in DAILY_KINDS]
    for f in (DIST / DAILY).glob("*.pdf"):
        m = re.fullmatch(r"(\w+?)_(\d{2})\.(\d{2})\.(\d{4})\.pdf", f.name)
        if not m or m.group(1) not in kinds:
            raise ValueError(f"raport zilnic cu nume necunoscut (Tip_ZZ.LL.AAAA.pdf, tip din {kinds}): {f.name}")
        days.setdefault(f"{m.group(4)}-{m.group(3)}-{m.group(2)}", {})[m.group(1)] = f"{DAILY}/{f.name}"
    if not days:
        raise ValueError(f"niciun raport zilnic în {DAILY}")
    files = sorted(days, reverse=True)

    def link(kind, name):
        path = days[iso].get(kind)
        if not path:
            return '<span class="bx-day-f" aria-hidden="true"></span>'
        return (f'<a class="bx-day-f" href="{pg.asset(path)}" target="_blank" rel="noopener">{PDF_ICON}<span class="bx-iss-dn">{name[i]}</span> '
                f'<span class="bx-iss-ds">PDF, {size(path, pg.lang)}</span><span class="screen-reader-text"> {tab}</span></a>')
    daily = ""
    for iso in files:
        daily += (f'<li class="bx-day" data-m="{iso[:7]}"><time class="bx-daily-d" datetime="{iso}">{date_parts(iso, pg.lang)[1]}</time>'
                  + "".join(link(k, n) for k, n in DAILY_KINDS) + "</li>")
    months = sorted({iso[:7] for iso in files}, reverse=True)
    opts = "".join(f'<option value="{m}">{MONTH_NAMES[i][int(m[5:]) - 1].capitalize()} {m[:4]}</option>' for m in months)
    pick = f'<label class="bx-daily-f" hidden>{MONTH[i]} <select id="bx-daily-m"><option value="">{ALL[i]}</option>{opts}</select></label>'
    annual = "".join(row(f'<span class="bx-daily-d">{year}</span>', PDF_ICON, name[i], f"PDF, {size(path, pg.lang)}", pg.asset(path), tab)
                     for year, name, path in ANNUAL)
    external = "".join(row(f'<span class="bx-daily-d">{CNPF[i]}</span>', EXT_ICON, name[i], "cnpf.md", url, tab) for name, url in EXTERNAL)
    bodies = {
        "rapoarte-zilnice": f'<ul>{daily}</ul><button type="button" class="bx-rep-more" hidden>{MORE[i]} ({len(files)})</button>{JS}',
        "buletin-lunar": f'<p class="bx-rep-soon">{BULLETIN[i]}</p>',
        "rapoarte-anuale": f"<ul>{annual}</ul>",
        "rapoarte-externe": f"<ul>{external}</ul>",
    }
    nav = "".join(f'<a href="#{key}">{label[i]}</a>' for key, (label, _, _) in SECTIONS.items())
    blocks = "".join(
        f'<section class="bx-daily" id="{key}" aria-labelledby="{key}-h"><div class="bx-daily-t"><div><h2 id="{key}-h">{title[i]}</h2><p>{desc[i]}</p></div>'
        f'{pick if key == "rapoarte-zilnice" else ""}</div>{bodies[key]}</section>' for key, (_, title, desc) in SECTIONS.items())
    contact = contact_banner(CONTACT, i)
    page = (f'<div class="bxd bx-rep"><nav class="bxd-subnav" aria-label="{NAV[i]}"><div class="container bxd-subnav-in"><div class="bxd-subnav-links">{nav}</div></div></nav><div class="container bx-rep-in">{blocks}{contact}</div></div>\n{subnav_js()}\n')
    text = sub1(r'(<h1 class="page_title">)[^<]*(</h1>)', lambda m: m.group(1) + H1[i] + m.group(2), text)
    # tot ce era între antetul paginii și contact: cardurile, blocul „Stare” și tabelul CNPF
    start, ext = text.index('<div class="main_indicators_wrap">'), '<div class="publicatii_bimx">'
    rest = drop_div(text[text.index(ext):], ext)
    for block in ('<div class="date_section bx-status-block">', '<div class="new_call_to_action">'):      # contactul e acum în pagină, ca pe Lista emitenților
        rest = re.sub(r"<hr>\s*<div class=\"container\">\s*(?=%s)" % re.escape(block), "<!--x-->", rest)
        rest = sub1(r"<!--x-->\s*</div>", "", drop_div(rest, block))
    return text[:start] + page + rest
