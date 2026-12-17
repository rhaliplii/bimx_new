"""Actualizarea site-ului pentru începerea tranzacționării (17.12.2026), în toate limbile.

Sursa: docs/lansare/Instructiuni_programator_Actualizare_site_lansare.docx (sarcinile cu termenul 17.12.2026, ora 10:00).
Textele românești sunt cele din document; [[pagină|text]] devine link spre pagină.

Rapoartele zilnice (pagina „Rapoarte proprii BIMx”): python3 tools/raport_zilnic.py <exportul Excel al ședinței> scrie fișierul
Raport_zilnic_ZZ.LL.AAAA.pdf în src/bimx-mirror/shared/wp-content/uploads/rapoarte-zilnice/; lista se face singură la build, cele mai
noi primele. Filtrul pe lună apare de la primul raport.
"""
import re

from .config import DIST, SITE_LANGS

IDX = {lang: i for i, lang in enumerate(("ro", "en", "ru", "uk"))}
assert set(IDX) == set(SITE_LANGS)
DAILY = "wp-content/uploads/rapoarte-zilnice"


def links(text, pg):
    return re.sub(r"\[\[([^|\]]+)\|([^\]]+)\]\]", lambda m: f'<a href="{pg.link(m.group(1) + "/index.html")}">{m.group(2)}</a>', text)


def drop_div(text, marker):
    """Scoate blocul <div> care începe cu marker, cu tot conținutul lui."""
    a = text.find(marker)
    if a < 0:
        return text
    depth = 0
    for m in re.compile(r"<(/?)div\b[^>]*>").finditer(text, a):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return text[:a] + text[m.end():]
    raise ValueError(f"bloc neînchis: {marker}")


def drop_demo(text):
    """Sarcinile 1 și 2: fără banda cu prețuri demonstrative și fără fereastra cu notificarea despre datele demonstrative."""
    text = re.sub(r'<div class="bimx-ticker-wrap">\s*<div class="bimx-ticker" id="bimx-ticker-content">\s*</div>\s*</div>', "", text)
    text = drop_div(text, '<div class="ds-popup" id="ds-popup-1"')
    return re.sub(r'<script id="popup-box-js(?:-extra)?"[^>]*>[\s\S]*?</script>\s*', "", text)


# ---------------------------------------------------------------- Program de tranzacționare (sarcina 13)
SCHEDULE_LEAD = (
    "Ședința de tranzacționare pe Piața Reglementată se desfășoară în zilele lucrătoare, între orele 10:00 și 14:00, ora Republicii Moldova.",
    "The trading session on the Regulated Market takes place on business days, between 10:00 and 14:00, Republic of Moldova time.",
    "Торговая сессия на регулируемом рынке проводится по рабочим дням с 10:00 до 14:00 по времени Республики Молдова.",
    "Торгова сесія на регульованому ринку проводиться в робочі дні з 10:00 до 14:00 за часом Республіки Молдова.")
STATES = [   # (starea RO, EN, RU, UK), orarul
    (("Pre-deschidere", "Pre-open", "Предоткрытие", "Попереднє відкриття"), "10:00 – 11:00"),
    (("Deschidere (fixing de deschidere)", "Opening (opening fixing)", "Открытие (фиксинг открытия)", "Відкриття (фіксинг відкриття)"), "11:00"),
    (("Deschisă", "Open", "Открыт", "Відкрита"), "11:00 – 13:00"),
    (("Pre-închisă", "Pre-close", "Предзакрытие", "Попереднє закриття"), "13:00 – 13:30"),
    (("Închidere (fixing de închidere)", "Closing (closing fixing)", "Закрытие (фиксинг закрытия)", "Закриття (фіксинг закриття)"), "13:30"),
    (("Tranzacționare la închidere", "Trading at close", "Торги по цене закрытия", "Торги за ціною закриття"), "13:30 – 14:00"),
    (("Închisă", "Closed", "Закрыт", "Закрита"), ("de la 14:00", "from 14:00", "с 14:00", "з 14:00")),
]
SCHEDULE_P2 = (
    ("Piața Deal este deschisă între orele 10:00 și 14:00. Valoarea minimă a ordinului deal este de 15.000 EUR, adică 300.000 lei până la 1 ianuarie 2027. Echivalentul în lei se recalculează anual, la 1 ianuarie.",
     "The Deal market is open between 10:00 and 14:00. The minimum value of a deal order is EUR 15,000, i.e. MDL 300,000 until 1 January 2027. The equivalent in lei is recalculated annually, on 1 January.",
     "Рынок Deal открыт с 10:00 до 14:00. Минимальная стоимость заявки deal составляет 15 000 евро, то есть 300 000 леев до 1 января 2027 года. Эквивалент в леях пересчитывается ежегодно, 1 января.",
     "Ринок Deal відкритий з 10:00 до 14:00. Мінімальна вартість заявки deal становить 15 000 євро, тобто 300 000 леїв до 1 січня 2027 року. Еквівалент у леях перераховується щороку, 1 січня."),
    ("Pentru toate instrumentele, prețul ordinelor poate varia cu cel mult ±25% față de prețul de referință.",
     "For all instruments, the order price may vary by no more than ±25% from the reference price.",
     "Для всех инструментов цена заявок может отклоняться не более чем на ±25% от референсной цены.",
     "Для всіх інструментів ціна заявок може відхилятися не більш ніж на ±25% від референтної ціни."))
SCHEDULE_P3 = (
    "Detaliile privind stările pieței și tipurile de ordine sunt cuprinse în Regulile Bursei privind Piața Reglementată (Titlul IV) și în Decizia Organului executiv nr. 001-DCEO din 16.12.2026.",
    "Details on market states and order types are set out in the Exchange Rules on the Regulated Market (Title IV) and in Executive Body Decision No. 001-DCEO of 16.12.2026.",
    "Подробная информация о состояниях рынка и типах заявок содержится в Правилах биржи в отношении регулируемого рынка (раздел IV) и в Решении исполнительного органа № 001-DCEO от 16.12.2026.",
    "Докладна інформація про стани ринку та типи заявок міститься в Правилах біржі щодо регульованого ринку (розділ IV) та в Рішенні виконавчого органу № 001-DCEO від 16.12.2026.")


def sub1(pattern, repl, text):
    """Înlocuire obligatorie: dacă textul-sursă s-a schimbat, build-ul se oprește în loc să publice pagina veche."""
    text, n = re.subn(pattern, repl if callable(repl) else (lambda m: repl), text, count=1)
    if n != 1:
        raise ValueError(f"launch.py: nu s-a găsit {pattern[:80]}")
    return text


def schedule(text, pg):
    i = IDX[pg.lang]
    text = sub1(r'(<div class="page_description">\s*<p[^>]*>)[\s\S]*?(</p>)', lambda m: m.group(1) + SCHEDULE_LEAD[i] + m.group(2), text)
    for n, (names, time) in enumerate(STATES, 1):
        time = time if isinstance(time, str) else time[i]
        text = sub1(rf'(<div class="number">{n}</div>\s*<div class="content">\s*<h5>)[^<]*(</h5>)',
                    lambda m: f'{m.group(1)}{names[i]} <span class="bx-stage-time">{time}</span>{m.group(2)}', text)
    p2 = "".join(f"<p>{p[i]}</p>" for p in SCHEDULE_P2)
    text = sub1(r'(<div class="note">)[\s\S]*?</div>', lambda m: f'<div class="bx-sched-notes">{p2}</div>\n{m.group(1)}{SCHEDULE_P3[i]}</div>', text)
    return drop_div(text, '<div class="calendar">')


# ---------------------------------------------------------------- Prezentare generală (sarcina 16)
OVERVIEW_LEAD = (
    "Bursa Internațională a Moldovei (BIMx) este operatorul de piață licențiat de CNPF care administrează Piața Reglementată și Sistemul Multilateral de Tranzacționare (MTF) din Republica Moldova. BIMx oferă companiilor, autorităților publice locale și statului acces la finanțare prin acțiuni și obligațiuni, iar investitorilor, un loc de tranzacționare transparent și reglementat.",
    "The Moldova International Stock Exchange (BIMx) is the CNPF-licensed market operator that runs the Regulated Market and the Multilateral Trading Facility (MTF) of the Republic of Moldova. BIMx gives companies, local public authorities and the state access to financing through shares and bonds, and gives investors a transparent, regulated trading venue.",
    "Международная фондовая биржа Молдовы (BIMx) — лицензированный НКФР оператор рынка, который управляет регулируемым рынком и многосторонней торговой системой (MTF) в Республике Молдова. BIMx предоставляет компаниям, органам местного публичного управления и государству доступ к финансированию через акции и облигации, а инвесторам — прозрачную и регулируемую торговую площадку.",
    "Міжнародна фондова біржа Молдови (BIMx) — ліцензований НКФР оператор ринку, який управляє регульованим ринком і багатосторонньою торговельною системою (MTF) у Республіці Молдова. BIMx надає компаніям, органам місцевого публічного управління та державі доступ до фінансування через акції й облігації, а інвесторам — прозорий і регульований торговельний майданчик.")
OVERVIEW = [
    (("Ce se tranzacționează", "What is traded", "Что торгуется на бирже", "Що торгується на біржі"),
     ("Pe piețele BIMx se tranzacționează acțiuni, obligațiuni corporative, obligațiuni municipale și valori mobiliare de stat. Lista actualizată este publicată în [[lista-emitentilor|Lista emitenților admiși]].",
      "Shares, corporate bonds, municipal bonds and government securities are traded on the BIMx markets. The up-to-date list is published in the [[lista-emitentilor|List of admitted issuers]].",
      "На рынках BIMx торгуются акции, корпоративные облигации, муниципальные облигации и государственные ценные бумаги. Актуальный перечень опубликован на странице [[lista-emitentilor|Список допущенных эмитентов]].",
      "На ринках BIMx торгуються акції, корпоративні облігації, муніципальні облігації та державні цінні папери. Актуальний перелік опубліковано на сторінці [[lista-emitentilor|Перелік допущених емітентів]].")),
    (("Cum se investește", "How to invest", "Как инвестировать", "Як інвестувати"),
     ("Investitorii cumpără și vând instrumente financiare prin intermediarii admiși la BIMx, publicați în [[lista-societatilor|Lista intermediarilor]].",
      "Investors buy and sell financial instruments through the intermediaries admitted to BIMx, published in the [[lista-societatilor|List of Intermediaries]].",
      "Инвесторы покупают и продают финансовые инструменты через допущенных к BIMx посредников, указанных на странице [[lista-societatilor|Список посредников]].",
      "Інвестори купують і продають фінансові інструменти через допущених до BIMx посередників, зазначених на сторінці [[lista-societatilor|Перелік посередників]].")),
    (("Admiterea la BIMx", "Admission to BIMx", "Допуск к BIMx", "Допуск до BIMx"),
     ("Emitenții pot solicita admiterea instrumentelor la tranzacționare ([[admiterea-emitentilor|Admiterea emitenților]]), iar societățile de investiții și băncile licențiate de CNPF pot deveni intermediari BIMx ([[admiterea-participantilor|Admiterea intermediarilor]]).",
      "Issuers can apply for their instruments to be admitted to trading ([[admiterea-emitentilor|Issuer Admission]]), while CNPF-licensed investment firms and banks can become BIMx intermediaries ([[admiterea-participantilor|Intermediary Admission]]).",
      "Эмитенты могут подать заявку на допуск инструментов к торгам ([[admiterea-emitentilor|Допуск эмитентов]]), а инвестиционные компании и банки, лицензированные НКФР, могут стать посредниками BIMx ([[admiterea-participantilor|Допуск посредников]]).",
      "Емітенти можуть подати заявку на допуск інструментів до торгів ([[admiterea-emitentilor|Допуск емітентів]]), а інвестиційні компанії та банки, ліцензовані НКФР, можуть стати посередниками BIMx ([[admiterea-participantilor|Допуск посередників]]).")),
]


def overview(text, pg):
    i = IDX[pg.lang]
    text = sub1(r'(<div class="page_description">\s*<p[^>]*>)[\s\S]*?(</p>)', lambda m: m.group(1) + OVERVIEW_LEAD[i] + m.group(2), text)
    a = text.index('<div class="mission">')
    blocks = [m for m in re.finditer(r'<div class="block">\s*<div class="icon">[\s\S]*?</div>\s*<h4>[^<]*</h4>\s*<p>[\s\S]*?</p>\s*</div>', text) if m.start() > a]
    if len(blocks) != 4:
        raise ValueError("launch.py: Prezentare generală nu mai are 4 blocuri")
    last = blocks[-1].group(0)
    new = [re.sub(r"<h4>[\s\S]*?</p>", lambda m: f"<h4>{h[i]}</h4>\n<p>{links(p[i], pg)}</p>", last, count=1) for h, p in OVERVIEW]
    return text[:blocks[-1].start()] + "\n".join(new) + text[blocks[-1].end():]


# ---------------------------------------------------------------- Rapoarte proprii BIMx (sarcina 11)
DAILY_H = ("Rapoarte zilnice", "Daily reports", "Ежедневные отчёты", "Щоденні звіти")
DAILY_P = ("Raportul zilnic de tranzacționare se publică după închiderea fiecărei ședințe.",
           "The daily trading report is published after the close of each session.",
           "Ежедневный отчёт о торгах публикуется после закрытия каждой сессии.",
           "Щоденний звіт про торги публікується після закриття кожної сесії.")
DAILY_ITEM = ("Raport zilnic de tranzacționare", "Daily trading report", "Ежедневный отчёт о торгах", "Щоденний звіт про торги")
DAILY_MONTH = ("Luna", "Month", "Месяц", "Місяць")
DAILY_ALL = ("Toate", "All", "Все", "Усі")
MONTH_NAMES = (   # la nominativ, pentru filtru
    ("ianuarie", "februarie", "martie", "aprilie", "mai", "iunie", "iulie", "august", "septembrie", "octombrie", "noiembrie", "decembrie"),
    ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"),
    ("январь", "февраль", "март", "апрель", "май", "июнь", "июль", "август", "сентябрь", "октябрь", "ноябрь", "декабрь"),
    ("січень", "лютий", "березень", "квітень", "травень", "червень", "липень", "серпень", "вересень", "жовтень", "листопад", "грудень"))
DAILY_JS = ('<script>(function(s){var b=document.getElementById("rapoarte-zilnice");s.closest(".bx-daily-f").hidden=false;'
            's.addEventListener("change",function(){b.querySelectorAll("li").forEach(function(l){l.hidden=!!s.value&&l.getAttribute("data-m")!==s.value})})})'
            '(document.getElementById("bx-daily-m"))</script>')


def daily_reports(text, pg, size):
    from .issuer_docs import PDF_ICON
    from .news import date_parts
    i = IDX[pg.lang]
    files = []
    for f in (DIST / DAILY).glob("*.pdf"):
        m = re.search(r"(\d{2})\.(\d{2})\.(\d{4})\.pdf$", f.name)
        if not m:
            raise ValueError(f"raport zilnic fără dată în nume (ZZ.LL.AAAA): {f.name}")
        files.append((f"{m.group(3)}-{m.group(2)}-{m.group(1)}", f.name))
    files.sort(reverse=True)
    items = "".join(
        f'<li data-m="{iso[:7]}"><a href="{pg.asset(f"{DAILY}/{name}")}" target="_blank" rel="noopener">'
        f'<time class="bx-daily-d" datetime="{iso}">{date_parts(iso, pg.lang)[1]}</time>{PDF_ICON}<span class="bx-iss-dn">{DAILY_ITEM[i]}</span> '
        f'<span class="bx-iss-ds">PDF, {size(f"{DAILY}/{name}", pg.lang)}</span><span class="screen-reader-text"> {pg.t["new_tab"]}</span></a></li>'
        for iso, name in files)
    months = sorted({iso[:7] for iso, _ in files}, reverse=True)
    pick = js = ""
    if months:
        opts = "".join(f'<option value="{m}">{MONTH_NAMES[i][int(m[5:]) - 1].capitalize()} {m[:4]}</option>' for m in months)
        pick = f'<label class="bx-daily-f" hidden>{DAILY_MONTH[i]} <select id="bx-daily-m"><option value="">{DAILY_ALL[i]}</option>{opts}</select></label>'
        js = DAILY_JS
    block = (f'<div class="container"><section class="bx-daily" id="rapoarte-zilnice" aria-labelledby="bx-daily-h">'
             f'<div class="bx-daily-t"><div><h2 id="bx-daily-h">{DAILY_H[i]}</h2><p>{DAILY_P[i]}</p></div>{pick}</div>'
             f'{f"<ul>{items}</ul>" if items else ""}</section>{js}</div>\n')
    text = sub1(r'(?=<hr>\s*<div class="publicatii_bimx">)', block, text)
    if files:                                       # rapoartele se publică: blocul „Stare: În pregătire” dispare, cu linia lui
        text = sub1(r'<hr>\s*<div class="container">\s*(?=<div class="date_section bx-status-block">)', "<!--stare-->", text)
        text = sub1(r"<!--stare-->\s*</div>", "", drop_div(text, '<div class="date_section bx-status-block">'))
    return text


def apply_launch(text, pg, size):
    if pg.academy:
        return text
    if pg.key == "program-de-tranzactionare":
        return schedule(text, pg)
    if pg.key == "prezentare-generala":
        return overview(text, pg)
    if pg.key == "rapoarte":
        return daily_reports(text, pg, size)
    if pg.key == "cotatii-in-timp-real":          # sarcina 10: fără „Politica de acces la datele de piață”
        return drop_div(text, '<div class="main_indicators_wrap">')
    return text
