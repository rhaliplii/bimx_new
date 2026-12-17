"""Prima pagină bimx.md (RO și EN), restructurată din conținutul original al paginii.

Conținutul rămâne cel de pe bimx.md: hero-ul „Eveniment viitor”, știrile și „Pentru cine este BIMx?”. Se schimbă
compoziția: hero-ul prezintă BIMx (titlul și descrierea din pagina „Identitate”), evenimentul original devine un modul
mic cu dată, vizualul e semnul „x” din logo ca nod al fluxurilor pieței, iar la bază stă calendarul scurt (aceleași date
ca pe pagina calendarului, din comunicările oficiale BIMx).
"""
import re

from .config import pick

IDX = {"ro": 0, "en": 1, "ru": 2, "uk": 3}

ICON_MAIL = ('<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
             'stroke-linejoin="round" aria-hidden="true"><rect x="2.5" y="4.5" width="19" height="15" rx="2"/><path d="m3 6.5 9 6.5 9-6.5"/></svg>')
ICON_CLOCK = ('<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
              'stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>')
# programul de lucru (lângă telefon), ca nimeni să nu sune în afara orelor
HOURS = {"ro": ("Program:", "Lun – Vin: 09:00 – 18:00", "Weekend și sărbători: închis"),
         "en": ("Hours:", "Mon – Fri: 09:00 – 18:00", "Weekend and public holidays: closed"),
         "ru": ("Часы работы:", "Пн – Пт: 09:00 – 18:00", "Сб, Вс и праздники: выходной"),
         "uk": ("Години роботи:", "Пн – Пт: 09:00 – 18:00", "Сб, Нд і свята: вихідний")}
ICON_PHONE = ('<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
              'stroke-linejoin="round" aria-hidden="true"><path d="M21.5 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 1.6 4.2 2 2 0 0 1 3.6 2h3a2 2 0 0 1 2 1.7c.1.9.3 1.8.6 2.7a2 2 0 0 1-.5 2.1L7.5 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.5 2.7.6a2 2 0 0 1 1.7 2z"/></svg>')
HERO_W, HERO_H = 1056, 1100      # dimensiunile imaginii hero-x.webp (BIMx-hero-X-sharp-3816x3936.png)
ARROW = ('<svg width="16" height="16" viewBox="0 0 17 17" fill="none" aria-hidden="true"><path d="M3.5 8.4h9.8M8.4 3.5l4.9 4.9-4.9 4.9" '
         'stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>')


# ---------------------------------------------------------------- vizualul: semnul „x” BIMx ca nod al pieței

INTRO = {  # eticheta din subsolul original; titlul și descrierea formulate de BIMx (25.09.2026)
    "ro": ("Bursa Internațională a Moldovei (BIMx)", "BIMx este deschisă pentru tranzacții",
           "O piață reglementată care oferă capital pentru companii și oportunități pentru investitori.",
           ("Prezentare generală", "prezentare-generala/index.html")),
    "uk": ("Міжнародна фондова біржа Молдови (BIMx)", "BIMx відкрита для торгів",
           "Регульований ринок, що відкриває компаніям доступ до капіталу, а інвесторам — нові можливості.",
           ("Загальний огляд", "prezentare-generala/index.html")),
    "ru": ("Международная фондовая биржа Молдовы (BIMx)", "BIMx открыта для торгов",
           "Регулируемый рынок, который открывает компаниям доступ к капиталу, а инвесторам — новые возможности.",
           ("Общий обзор", "prezentare-generala/index.html")),
    "en": ("Moldova International Stock Exchange (BIMx)", "BIMx is open for trading",
           "A regulated market that provides capital for companies and opportunities for investors.",
           ("Overview", "prezentare-generala/index.html")),
}
# „Cum doriți să participați?” – înlocuiește blocul „Pentru cine este BIMx?” (text stabilit de BIMx, 25.09.2026)
PATHS = {
    "ro": ("Cum puteți să participați?", [
        ("Emitenți", "Listați compania", "Criterii de admitere, costuri și calendarul primei listări.",
         "Verificați etapele", "admiterea-emitentilor/index.html", None),
        ("Intermediari și agenții acestora", "Deveniți intermediar BIMx", "Documente necesare, conectare tehnică la ARENA și termene.",
         "Aplicați pentru admitere", "admiterea-participantilor/index.html", None),
        ("Investitori", "Investiți la BIMx", "Cum puteți cumpăra acțiuni și obligațiuni prin {intermediarii admiși la BIMx}.",
         "Ghidul investitorului", "academy/publicatii/ghidul-investitorului-incepator.html", None)]),
    "uk": ("Як ви можете взяти участь?", [
        ("Емітенти", "Розмістіть акції компанії", "Критерії допуску, тарифи та календар першого лістингу.",
         "Ознайомитися з етапами", "admiterea-emitentilor/index.html", None),
        ("Посередники та їхні агенти", "Станьте посередником BIMx", "Необхідні документи, технічне підключення до ARENA та строки.",
         "Подати заявку на допуск", "admiterea-participantilor/index.html", None),
        ("Інвестори", "Інвестуйте на BIMx", "Як купити акції та облігації через {посередників, допущених на BIMx}.",
         "Посібник інвестора", "academy/publicatii/ghidul-investitorului-incepator.html", None)]),
    "ru": ("Как вы можете принять участие?", [
        ("Эмитенты", "Разместите акции компании", "Критерии допуска, тарифы и календарь первого листинга.",
         "Ознакомиться с этапами", "admiterea-emitentilor/index.html", None),
        ("Посредники и их агенты", "Станьте посредником BIMx", "Необходимые документы, техническое подключение к ARENA и сроки.",
         "Подать заявку на допуск", "admiterea-participantilor/index.html", None),
        ("Инвесторы", "Инвестируйте на BIMx", "Как купить акции и облигации через {посредников, допущенных на BIMx}.",
         "Руководство инвестора", "academy/publicatii/ghidul-investitorului-incepator.html", None)]),
    "en": ("How can you take part?", [
        ("Issuers", "List your company", "Admission criteria, costs and the timeline for the first listing.",
         "Review the steps", "admiterea-emitentilor/index.html", None),
        ("Intermediaries and their agents", "Become a BIMx intermediary", "Required documents, technical connection to ARENA and deadlines.",
         "Apply for admission", "admiterea-participantilor/index.html", None),
        ("Investors", "Invest on BIMx", "How you can buy shares and bonds through {intermediaries admitted to BIMx}.",
         "Investor guide", "academy/publicatii/ghidul-investitorului-incepator.html", None)]),
}


OPEN_LABEL = {"ro": "Deschis", "en": "Open", "ru": "Открыт", "uk": "Відкрито"}


def part_desc(desc, pg):
    """{text} din descrierea unui card devine link spre Lista intermediarilor admiși."""
    return re.sub(r"\{([^}]*)\}", lambda m: f'<a href="{pg.link("lista-societatilor/index.html")}">{m.group(1)}</a>', desc)


def paths_section(pg):
    title, cards = PATHS[pg.lang]
    out = []
    for i, (who, h, desc, cta, href, badge) in enumerate(cards):
        badge_html = (f'<span class="bx-part-badge" data-date="2026-09-28" data-after="{OPEN_LABEL[pg.lang]}">{badge}</span>'
                      if badge else "")
        out.append(f'<article class="bx-part{" is-featured" if i == 1 else ""}"><p class="bx-part-who">{who}{badge_html}</p>'
                   f'<h3>{h}</h3><p class="bx-part-desc">{part_desc(desc, pg)}</p>'
                   f'<a class="bx-part-cta" href="{pg.link(href)}">{cta}{ARROW}</a></article>')
    return (f'<section class="bx-participate" aria-labelledby="bx-part-h"><div class="container">'
            f'<h2 id="bx-part-h">{title}</h2><div class="bx-part-grid">{"".join(out)}</div></div></section>')


# Știrile de pe prima pagină: titlu și categorie reale pentru fiecare articol (după adresă), în RO și EN
NEWS_EDIT = {
    "a-lansat-tranzactionarea": (("Evenimente", "BIMx a lansat tranzacționarea și a înregistrat primele tranzacții"),
                                ("Events", "BIMx launches trading and records its first transactions"),
                                ("События", "BIMx запустила торги и зарегистрировала первые сделки"),
                                ("Події", "BIMx запустила торги та зареєструвала перші угоди")),
    "deschide-prima-sedinta": (("Evenimente", "Bursa Internațională a Moldovei deschide prima ședință de tranzacționare"),
                              ("Events", "Moldova International Stock Exchange opens its first trading session"),
                              ("События", "Международная фондовая биржа Молдовы открывает первую торговую сессию"),
                              ("Події", "Міжнародна фондова біржа Молдови відкриває першу торгову сесію")),
    "statul-investeste-inca": (("Acționari", "Statul investește încă 5,9 milioane de lei în Bursa Internațională a Moldovei"),
                               ("Shareholders", "State invests a further MDL 5.9 million in the Moldova International Stock Exchange"),
                               ("Акционеры", "Государство инвестирует ещё 5,9 млн леев в Международную фондовую биржу Молдовы"),
                               ("Акціонери", "Держава інвестує ще 5,9 млн леїв у Міжнародну фондову біржу Молдови")),
    "bimx-a-admis-90-de-instrumente": (("Listare", "BIMx a admis 90 de instrumente financiare pe Piața Reglementată"),
                                       ("Listing", "BIMx admits 90 financial instruments to the Regulated Market"),
                                       ("Листинг", "BIMx допустила 90 финансовых инструментов на Регулируемый рынок"),
                                       ("Лістинг", "BIMx допустила 90 фінансових інструментів на Регульований ринок")),
    "bimx-a-reunit-16-intermediari": (("Evenimente", "BIMx a reunit 16 intermediari pentru pregătirea lansării tranzacționării"),
                                      ("Events", "BIMx brings together 16 intermediaries to prepare for the launch of trading"),
                                      ("События", "BIMx собрала 16 посредников для подготовки к запуску торгов"),
                                      ("Події", "BIMx зібрала 16 посередників для підготовки до запуску торгів")),
    "bimx-anunta-listarea-unei-noi": (("Listare", "BIMx anunță listarea unei noi emisiuni de obligațiuni de stat"),
                                      ("Listing", "BIMx announces the listing of a new government bond issue"),
                                      ("Листинг", "BIMx объявляет о листинге нового выпуска государственных облигаций"),
                                      ("Лістинг", "BIMx оголошує про лістинг нового випуску державних облігацій")),
    "aviz-privind-rezultatul-votului": (("Acționari", "Acționarii aprobă modificarea Statutului și majorarea capitalului social"),
                                             ("Shareholders", "Shareholders approve amendments to the Articles of Association and a share capital increase"),
                                             ("Акционеры", "Акционеры одобряют изменения в Уставе и увеличение уставного капитала"),
                                             ("Акціонери", "Акціонери схвалюють зміни до Статуту та збільшення статутного капіталу")),
    "bimx-anunta-listarea": (("Listare", "BIMx anunță listarea a două emisiuni de obligațiuni de stat"),
                         ("Listing", "BIMx announces the listing of two government bond issues"),
                         ("Листинг", "BIMx объявляет о листинге двух выпусков государственных облигаций"),
                         ("Лістинг", "BIMx оголошує про лістинг двох випусків державних облігацій")),
    "bimx-si-frankfurt-school": (("Parteneriat", "BIMx și Frankfurt School semnează un Memorandum de Înțelegere"),
                                 ("Partnership", "BIMx and Frankfurt School sign a Memorandum of Understanding"),
                                 ("Партнёрство", "BIMx и Frankfurt School подписали меморандум о взаимопонимании"),
                                 ("Партнерство", "BIMx і Frankfurt School підписали меморандум про взаєморозуміння")),
    "capital-market-forum-2026": (("Evenimente", "Capital Market Forum 2026: BIMx vrea să accelereze creșterea capitalizării bursiere"),
                                  ("Events", "Capital Market Forum 2026: BIMx aims to accelerate the growth of market capitalisation"),
                                  ("События", "Capital Market Forum 2026: BIMx стремится ускорить рост рыночной капитализации"),
                                  ("Події", "Capital Market Forum 2026: BIMx прагне прискорити зростання ринкової капіталізації")),
    "bimx-a-initiat-procesul-de-admitere": (("Admitere", "BIMx a inițiat procesul de admitere a participanților la piața de capital"),
                                            ("Admission", "BIMx launches the admission process for capital market participants"),
                                            ("Допуск", "BIMx начала процедуру допуска участников рынка капитала"),
                                            ("Допуск", "BIMx розпочала процедуру допуску учасників ринку капіталу")),
    "comunicat-de-presa": (("Licență", "BIMx a obținut licența de operator de piață de la CNPF"),
                           ("Licence", "BIMx obtains its market operator licence from the CNPF"),
                          ("Лицензия", "BIMx получила лицензию оператора рынка от НКФР"),
                          ("Ліцензія", "BIMx отримала ліцензію оператора ринку від НКФР")),
    "in-atentia-actionarilor": (("Acționari", "Hotărârile adunării generale extraordinare a acționarilor din 21 august 2026"),
                                ("Shareholders", "Resolutions of the extraordinary general meeting of shareholders of 21 August 2026"),
                               ("Акционеры", "Решения внеочередного общего собрания акционеров от 21 августа 2026 г."),
                               ("Акціонери", "Рішення позачергових загальних зборів акціонерів від 21 серпня 2026 р.")),
    "bimx-depune-dosarul": (("Licență", "BIMx depune dosarul pentru obținerea licenței de operator de piață"),
                            ("Licence", "BIMx submits its application for a market operator licence"),
                           ("Лицензия", "BIMx подаёт документы на получение лицензии оператора рынка"),
                           ("Ліцензія", "BIMx подає документи на отримання ліцензії оператора ринку")),
    "comunicat-informativ-11-iunie": (("Acționari", "Acționarii aprobă depunerea dosarului de licențiere la CNPF"),
                                      ("Shareholders", "Shareholders approve filing the licence application with the CNPF"),
                                     ("Акционеры", "Акционеры одобряют подачу документов на лицензирование в НКФР"),
                                     ("Акціонери", "Акціонери схвалюють подання документів на ліцензування до НКФР")),
    "comunicat-informativ-28-mai": (("Acționari", "Acționarii confirmă auditorul pentru exercițiul 2025–2026"),
                                    ("Shareholders", "Shareholders confirm the auditor for the 2025–2026 financial year"),
                                   ("Акционеры", "Акционеры утверждают аудитора на 2025–2026 финансовый год"),
                                   ("Акціонери", "Акціонери затверджують аудитора на 2025–2026 фінансовий рік")),
    "comunicat-informativ-02-aprilie": (("Acționari", "Acționarii aprobă contractul SaaS pentru platforma ARENA"),
                                        ("Shareholders", "Shareholders approve the SaaS contract for the ARENA platform"),
                                       ("Акционеры", "Акционеры одобряют SaaS-договор на платформу ARENA"),
                                       ("Акціонери", "Акціонери схвалюють SaaS-договір на платформу ARENA")),
}

# rezumatul complet al articolului principal (fără trunchiere „…”)
NEWS_EXCERPT = {
    "a-lansat-tranzactionarea": (
        "Bursa Internațională a Moldovei (BIMx) a deschis astăzi, la ora 10:00, prima ședință de tranzacționare pe Piața Reglementată, în cadrul căreia au fost realizate și primele tranzacții. Lansarea tranzacționării și listarea celor doi emitenți, maib și Victoriabank, au fost marcate printr-o ceremonie simbolică de sunare a clopotului bursier.",
        "The Moldova International Stock Exchange (BIMx) today opened, at 10:00, its first trading session on the Regulated Market, during which the first transactions were also carried out. The launch of trading and the listing of the two issuers, maib and Victoriabank, were marked by a symbolic ringing of the exchange bell.",
        "Международная фондовая биржа Молдовы (BIMx) сегодня в 10:00 открыла первую торговую сессию на Регулируемом рынке, в ходе которой были заключены и первые сделки. Запуск торгов и листинг двух эмитентов, maib и Victoriabank, были отмечены символической церемонией удара в биржевой колокол.",
        "Міжнародна фондова біржа Молдови (BIMx) сьогодні о 10:00 відкрила першу торгову сесію на Регульованому ринку, під час якої було укладено й перші угоди. Запуск торгів і лістинг двох емітентів, maib і Victoriabank, було відзначено символічною церемонією удару в біржовий дзвін."),
    "deschide-prima-sedinta": (
        "Bursa Internațională a Moldovei (BIMx) deschide astăzi, 17 decembrie, la ora 10:00, prima ședință de tranzacționare. Prin intermediarii autorizați admiși la bursă, investitorii pot plasa ordine de cumpărare și vânzare pentru acțiunile maib și Victoriabank, precum și pentru 25 de emisiuni de obligațiuni maib, cu scadențe în 2027, 2028 și 2029. Ceremonia oficială de lansare a tranzacționării va avea loc în aceeași zi, la ora 12:30.",
        "The Moldova International Stock Exchange (BIMx) opens its first trading session today, 17 December, at 10:00. Through the authorised intermediaries admitted to the exchange, investors can place buy and sell orders for maib and Victoriabank shares, as well as for 25 issues of maib bonds maturing in 2027, 2028 and 2029. The official ceremony marking the launch of trading will take place on the same day, at 12:30.",
        "Международная фондовая биржа Молдовы (BIMx) открывает сегодня, 17 декабря, в 10:00 первую торговую сессию. Через уполномоченных посредников, допущенных к бирже, инвесторы могут подавать заявки на покупку и продажу акций maib и Victoriabank, а также облигаций maib 25 выпусков со сроками погашения в 2027, 2028 и 2029 годах. Официальная церемония запуска торгов состоится в тот же день в 12:30.",
        "Міжнародна фондова біржа Молдови (BIMx) відкриває сьогодні, 17 грудня, о 10:00 першу торгову сесію. Через уповноважених посередників, допущених до біржі, інвестори можуть подавати заявки на купівлю та продаж акцій maib і Victoriabank, а також облігацій maib 25 випусків зі строками погашення у 2027, 2028 і 2029 роках. Офіційна церемонія запуску торгів відбудеться того самого дня о 12:30."),
    "statul-investeste-inca": (
        "Guvernul a aprobat, la inițiativa Agenției Proprietății Publice, alocarea a 5 milioane 895 de mii de lei pentru majorarea capitalului social al Bursei Internaționale a Moldovei (BIMx). Lansarea tranzacțiilor bursiere este planificată pentru 17 decembrie.",
        "At the initiative of the Public Property Agency, the Government has approved the allocation of MDL 5,895,000 to increase the share capital of the Moldova International Stock Exchange (BIMx). The launch of exchange trading is planned for 17 December.",
        "Правительство по инициативе Агентства публичной собственности одобрило выделение 5 миллионов 895 тысяч леев на увеличение уставного капитала Международной фондовой биржи Молдовы (BIMx). Запуск биржевых торгов запланирован на 17 декабря.",
        "Уряд за ініціативою Агентства публічної власності схвалив виділення 5 мільйонів 895 тисяч леїв на збільшення статутного капіталу Міжнародної фондової біржі Молдови (BIMx). Запуск біржових торгів заплановано на 17 грудня."),
    "bimx-a-admis-90-de-instrumente": (
        "Bursa Internațională a Moldovei (BIMx) a admis pe Piața Reglementată 90 de instrumente financiare emise de două bănci "
        "comerciale, șase autorități publice locale și Ministerul Finanțelor.",
        "The Moldova International Stock Exchange (BIMx) has admitted to the Regulated Market 90 financial instruments issued by two "
        "commercial banks, six local public authorities and the Ministry of Finance.",
        "Международная фондовая биржа Молдовы (BIMx) допустила на Регулируемый рынок 90 финансовых инструментов, выпущенных двумя "
        "коммерческими банками, шестью органами местного публичного управления и Министерством финансов.",
        "Міжнародна фондова біржа Молдови (BIMx) допустила на Регульований ринок 90 фінансових інструментів, випущених двома "
        "комерційними банками, шістьма органами місцевого публічного управління та Міністерством фінансів."),
    "bimx-a-reunit-16-intermediari": (
        "Bursa Internațională a Moldovei (BIMx), cu sprijinul CNPF, a organizat workshopul „Mai mult decât un ordin: rolul brokerului "
        "pe o piață de capital”, care a reunit 16 intermediari.",
        "The Moldova International Stock Exchange (BIMx), with the support of the CNPF, organised the workshop “More than an order: "
        "the role of the broker in a capital market”, which brought together 16 intermediaries.",
        "Международная фондовая биржа Молдовы (BIMx) при поддержке НКФР провела семинар «Больше, чем ордер: роль брокера на рынке "
        "капитала», который собрал 16 посредников.",
        "Міжнародна фондова біржа Молдови (BIMx) за підтримки НКФР провела семінар «Більше, ніж ордер: роль брокера на ринку "
        "капіталу», який зібрав 16 посередників."),
    "bimx-anunta-listarea-unei-noi": (
        "Bursa Internațională a Moldovei (BIMx) anunță admiterea la tranzacționare, pe piața reglementată, a unei emisiuni de valori "
        "mobiliare de stat (VMS), cu un volum total de 210.000 de lei.",
        "The Moldova International Stock Exchange (BIMx) announces the admission to trading on the regulated market of an issue of "
        "government securities (GS) with a total volume of MDL 210,000.",
        "Международная фондовая биржа Молдовы (BIMx) объявляет о допуске к торгам на регулируемом рынке выпуска государственных "
        "ценных бумаг (ГЦБ) общим объёмом 210 000 леев.",
        "Міжнародна фондова біржа Молдови (BIMx) оголошує про допуск до торгів на регульованому ринку випуску державних "
        "цінних паперів (ДЦП) загальним обсягом 210 000 леїв."),
    "aviz-privind-rezultatul-votului": (
        "Acționarii Bursei Internaționale a Moldovei (BIMx) au aprobat, la adunarea generală extraordinară din 30 octombrie 2026, "
        "modificarea Statutului și majorarea capitalului social până la 58 950 000 lei prin emisiune suplimentară închisă de acțiuni.",
        "At the extraordinary general meeting of 30 October 2026, the shareholders of the Moldova International Stock Exchange (BIMx) "
        "approved amendments to the Articles of Association and a share capital increase to MDL 58,950,000 through a closed additional share issue.",
        "На внеочередном общем собрании 30 октября 2026 г. акционеры Международной фондовой биржи Молдовы (BIMx) одобрили "
        "изменения в Уставе и увеличение уставного капитала до 58 950 000 леев путём закрытой дополнительной эмиссии акций.",
        "На позачергових загальних зборах 30 жовтня 2026 р. акціонери Міжнародної фондової біржі Молдови (BIMx) схвалили "
        "зміни до Статуту та збільшення статутного капіталу до 58 950 000 леїв шляхом закритої додаткової емісії акцій."),
    "bimx-anunta-listarea": (
        "Bursa Internațională a Moldovei (BIMx) anunță admiterea la tranzacționare, pe piața reglementată, a două emisiuni de valori "
        "mobiliare de stat (VMS), cu un volum total de peste 14,2 milioane de lei.",
        "The Moldova International Stock Exchange (BIMx) announces the admission to trading on the regulated market of two issues of "
        "government securities (GS) with a total volume of over MDL 14.2 million.",
        "Международная фондовая биржа Молдовы (BIMx) объявляет о допуске к торгам на регулируемом рынке двух выпусков государственных "
        "ценных бумаг (ГЦБ) общим объёмом более 14,2 млн леев.",
        "Міжнародна фондова біржа Молдови (BIMx) оголошує про допуск до торгів на регульованому ринку двох випусків державних "
        "цінних паперів (ДЦП) загальним обсягом понад 14,2 млн леїв."),
    "bimx-si-frankfurt-school": (
        "Bursa Internațională a Moldovei (BIMx) și Școala de Finanțe și Management din Frankfurt au semnat un Memorandum de Înțelegere "
        "care stabilește cadrul unei cooperări strategice pentru dezvoltarea pieței de capital și pregătirea profesională a specialiștilor.",
        "International Stock Exchange of Moldova (BIMx) and Frankfurt School of Finance & Management have signed a Memorandum of "
        "Understanding to establish a strategic framework for cooperation in market development, professional education and capacity building.",
        "Международная фондовая биржа Молдовы (BIMx) и Франкфуртская школа финансов и менеджмента подписали меморандум о "
        "взаимопонимании, который закладывает основу стратегического сотрудничества в развитии рынка капитала и подготовке специалистов.",
        "Міжнародна фондова біржа Молдови (BIMx) і Франкфуртська школа фінансів та менеджменту підписали меморандум про "
        "взаєморозуміння, що закладає основу стратегічної співпраці в розвитку ринку капіталу та підготовці фахівців."),
    "capital-market-forum-2026": (
        "Bursa Internațională a Moldovei (BIMx) își propune să contribuie la dezvoltarea pieței de capital din Republica Moldova "
        "prin creșterea capitalizării bursiere, stimularea lichidității și dezvoltarea pieței secundare.",
        "The Moldova International Stock Exchange (BIMx) aims to contribute to the development of the capital market in the Republic "
        "of Moldova by increasing market capitalisation, stimulating liquidity and developing the secondary market.",
        "Международная фондовая биржа Молдовы (BIMx) намерена содействовать развитию рынка капитала Республики Молдова за счёт "
        "роста рыночной капитализации, повышения ликвидности и развития вторичного рынка.",
        "Міжнародна фондова біржа Молдови (BIMx) має на меті сприяти розвитку ринку капіталу Республіки Молдова шляхом "
        "зростання ринкової капіталізації, підвищення ліквідності та розвитку вторинного ринку."),
    "bimx-a-initiat-procesul-de-admitere": (
        "Bursa Internațională a Moldovei (BIMx) a început procesul de admitere a agenților de bursă și emitenților, ceea ce "
        "reprezintă etapa finală înainte de lansarea tranzacționării. Prima listare este planificată până la sfârșitul anului 2026.",
        "The Moldova International Stock Exchange (BIMx) has begun the admission process for brokers and issuers, the final stage "
        "before the launch of trading. The first listing is planned by the end of 2026.",
        "Международная фондовая биржа Молдовы (BIMx) начала процедуру допуска брокеров и эмитентов, что является заключительным "
        "этапом перед запуском торгов. Первый листинг запланирован до конца 2026 года.",
        "Міжнародна фондова біржа Молдови (BIMx) розпочала процедуру допуску брокерів та емітентів, що є завершальним етапом "
        "перед запуском торгів. Перший лістинг заплановано до кінця 2026 року."),
    "comunicat-de-presa": ("Bursa Internațională a Moldovei (BIMx) anunță obținerea licenței de operator de piață și a autorizațiilor "
                           "pentru administrarea și exploatarea unei piețe reglementate și a unui sistem multilateral de tranzacționare.",
                           "The Moldova International Stock Exchange (BIMx) announces that it has obtained its market operator licence "
                           "and the authorisations to manage and operate a regulated market and a multilateral trading facility.",
                           "Международная фондовая биржа Молдовы (BIMx) сообщает о получении лицензии оператора рынка и разрешений "
                           "на управление и эксплуатацию регулируемого рынка и многосторонней торговой системы.",
                           "Міжнародна фондова біржа Молдови (BIMx) повідомляє про отримання ліцензії оператора ринку та дозволів "
                           "на управління й експлуатацію регульованого ринку та багатосторонньої торговельної системи."),
}


# comunicatele mai noi decât copia bimx.md (care are ca articol principal pe cel din 25.08.2026), în ordine cronologică:
# ultimul devine articolul principal, celelalte trec, de la cel mai nou, în fruntea listei din dreapta
LATEST = [("2026/09/28/bimx-a-initiat-procesul-de-admitere-a-participantilor/index.html",
           ("28 septembrie 2026", "28 September 2026", "28 сентября 2026", "28 вересня 2026")),
          ("2026/09/28/capital-market-forum-2026/index.html",
           ("28 septembrie 2026", "28 September 2026", "28 сентября 2026", "28 вересня 2026")),
          ("2026/10/05/bimx-si-frankfurt-school-semneaza-un-memorandum-de-intelegere/index.html",
           ("5 octombrie 2026", "5 October 2026", "5 октября 2026", "5 жовтня 2026")),
          ("2026/10/23/bimx-anunta-listarea-a-doua-emisiuni-de-obligatiuni-de-stat/index.html",
           ("23 octombrie 2026", "23 October 2026", "23 октября 2026", "23 жовтня 2026")),
          ("2026/10/30/aviz-privind-rezultatul-votului-la-adunarea-generala-extraordinara-a-actionarilor/index.html",
           ("30 octombrie 2026", "30 October 2026", "30 октября 2026", "30 жовтня 2026")),
          ("2026/11/18/bimx-anunta-listarea-unei-noi-emisiuni-de-obligatiuni-de-stat/index.html",
           ("18 noiembrie 2026", "18 November 2026", "18 ноября 2026", "18 листопада 2026")),
          ("2026/12/14/bimx-a-reunit-16-intermediari-pentru-pregatirea-lansarii-tranzactionarii/index.html",
           ("14 decembrie 2026", "14 December 2026", "14 декабря 2026", "14 грудня 2026")),
          ("2026/12/15/bimx-a-admis-90-de-instrumente-financiare-pe-piata-reglementata/index.html",
           ("15 decembrie 2026", "15 December 2026", "15 декабря 2026", "15 грудня 2026")),
          ("2026/12/16/statul-investeste-inca-5-9-milioane-de-lei-in-bursa-internationala-a-moldovei/index.html",
           ("16 decembrie 2026", "16 December 2026", "16 декабря 2026", "16 грудня 2026")),
          ("2026/12/17/bursa-internationala-a-moldovei-deschide-prima-sedinta-de-tranzactionare/index.html",
           ("17 decembrie 2026", "17 December 2026", "17 декабря 2026", "17 грудня 2026")),
          ("2026/12/17/bimx-a-lansat-tranzactionarea-si-a-inregistrat-primele-tranzactii/index.html",
           ("17 decembrie 2026", "17 December 2026", "17 декабря 2026", "17 грудня 2026"))]


def feature_latest(block, lang, latest):
    """Comunicatul `latest` devine articolul principal; fostul articol principal trece primul în lista din dreapta,
    iar lista coboară cu o poziție (numărul de articole rămâne același)."""
    path, dates = latest
    main = re.search(r'<div class="main_post">[\s\S]*?<div class="secondary_posts_list">', block)
    items = list(re.finditer(r'<a href="([^"]*)" class="list-item[^"]*">[\s\S]*?</a>', block))
    if not main or not items or path in block:
        return block
    old = re.search(r'<a href="([^"]*)" class="read-more">', main.group(0)).group(1)
    date = re.search(r'<div class="post-date">([^<]*)</div>', main.group(0)).group(1).strip()
    # elementul nou din listă: aceeași structură ca primul element, cu adresa și data fostului articol principal
    first = items[0].group(0).replace(items[0].group(1), old)
    first = re.sub(r'(<div class="post-date">)[^<]*(</div>)', lambda m: f"{m.group(1)}• {date}{m.group(2)}", first, count=1)
    prefix = old[:old.index("2026/")]                  # calea relativă spre rădăcina limbii (ex. „” sau „../”)
    new_main = main.group(0).replace(old, prefix + path)
    new_main = re.sub(r'(<div class="post-date">)[^<]*(</div>)', lambda m: m.group(1) + dates[IDX[lang]] + m.group(2), new_main, count=1)
    block = block[:items[-1].start()] + block[items[-1].end():]              # ultimul articol din listă iese
    block = block.replace(items[0].group(0), first + "\n" + items[0].group(0), 1)
    return block.replace(main.group(0), new_main, 1)


def news_edit(href, lang):
    for k, v in NEWS_EDIT.items():
        if k in href:
            return v[IDX[lang]]
    return None


# rândul de încredere de sub hero (text stabilit de BIMx, 25.09.2026): (nume, rol, pagina, rolul e un link)
TRUST_TITLE = {"ro": "Reglementat și susținut de", "en": "Regulated and backed by", "ru": "Регулирование и поддержка",
               "uk": "Регулювання та підтримка"}
EXT = ' target="_blank" rel="noopener"'
CNPF_REGISTER = "https://www.cnpf.md/ro/registrele-actelor-permisive-6412.html"   # registrele actelor permisive CNPF
TRUST = {
    "ro": [("CNPF", "Autoritate de supraveghere", None, False),
           ("Bursa de Valori București", "Acționar strategic", None, False),
           ("Agenția Proprietății Publice", "Acționar, 20%", None, False),
           ("Bănci și sectorul privat", "Structura acționariatului", "fondatori/index.html", True)],
    "uk": [("НКФР", "Наглядовий орган", None, False),
           ("Бухарестська фондова біржа", "Стратегічний акціонер", None, False),
           ("Агентство публічної власності", "Акціонер, 20 %", None, False),
           ("Банки та приватний сектор", "Структура акціонерів", "fondatori/index.html", True)],
    "ru": [("НКФР", "Надзорный орган", None, False),
           ("Бухарестская фондовая биржа", "Стратегический акционер", None, False),
           ("Агентство публичной собственности", "Акционер, 20 %", None, False),
           ("Банки и частный сектор", "Структура акционеров", "fondatori/index.html", True)],
    "en": [("CNPF", "Supervisory authority", None, False),
           ("Bucharest Stock Exchange", "Strategic shareholder", None, False),
           ("Public Property Agency", "Shareholder, 20%", None, False),
           ("Banks and the private sector", "Shareholder structure", "fondatori/index.html", True)],
}


def _inset(poly, b):
    """Poligon convex micșorat cu b (muchiile deplasate spre interior) – fața teșită a brațelor X-ului."""
    n = len(poly)
    area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    sgn = 1 if area > 0 else -1
    lines = []
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1
        L = (dx * dx + dy * dy) ** .5
        nx, ny = -dy / L * sgn, dx / L * sgn            # normala spre interior
        lines.append(((x1 + nx * b, y1 + ny * b), (dx, dy)))
    out = []
    for i in range(n):
        (p1, d1), (p2, d2) = lines[i - 1], lines[i]
        den = d1[0] * d2[1] - d1[1] * d2[0]
        t = ((p2[0] - p1[0]) * d2[1] - (p2[1] - p1[1]) * d2[0]) / den
        out.append((p1[0] + d1[0] * t, p1[1] + d1[1] * t))
    return out


def _facets(poly, b):
    """Teșitura unui poligon: câte o fațetă pentru fiecare muchie, umbrită după direcția ei față de lumina din stânga sus."""
    inner = _inset(poly, b)
    n = len(poly)
    area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    sgn = 1 if area > 0 else -1
    out = []
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1
        L = (dx * dx + dy * dy) ** .5
        nx, ny = dy / L * sgn, -dx / L * sgn                 # normala spre exterior
        light = max(0.0, min(1.0, .5 + .5 * (-nx * .6 - ny * .8)))   # lumină din stânga sus
        r, g, bb = (int(118 + (255 - 118) * light), int(150 + (255 - 150) * light), int(222 + (255 - 222) * light))
        quad = [poly[i], poly[(i + 1) % n], inner[(i + 1) % n], inner[i]]
        out.append(f'<path d="{_d(quad)}" fill="rgb({r},{g},{bb})"/>')
    return "".join(out), _d(inner)


def _d(poly):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in poly) + "Z"


def x_mark():
    """SVG: semnul „x” din logo (X navy + săgeata albastră), mărit, în centrul unei rețele de fluxuri.

    Fluxurile intră din stânga, se strâng în X și ies spre dreapta: piața ca punct de întâlnire. Geometria X-ului
    urmează logo-ul (două brațe diagonale, săgeata ">" în centru)."""
    W, H, cx, cy = 640, 440, 320, 220
    left = [(40, 60), (22, 140), (48, 220), (22, 300), (40, 380)]
    right = [(600, 60), (618, 140), (592, 220), (618, 300), (600, 380)]
    parts = []
    # X-ul în 3D: două brațe de „sticlă” albă cu grosime (fața laterală mai închisă), săgeata albastră luminoasă
    # în centru, halou și reflexie pe „podea”. Geometria urmează logo-ul BIMx.
    s, w, d = 118, 54, 12                       # jumătatea X-ului, lățimea brațului, adâncimea extrudării
    arm1 = f"M{-s} {-s}h{w}L{s} {s}h{-w}Z"
    arm2 = f"M{s} {-s}h{-w}L{-s} {s}h{w}Z"
    chev = "M-58 -58H-8L50 0L-8 58H-58L0 0Z"
    p1 = [(-s, -s), (-s + w, -s), (s, s), (s - w, s)]
    p2 = [(s, -s), (s - w, -s), (-s, s), (-s + w, s)]
    fac1, f1 = _facets(p1, 8)
    fac2, f2 = _facets(p2, 8)
    x3d = (f'<g class="xmark" transform="translate({cx} {cy})">'
           # lumina de pe podea (difuză)
           f'<ellipse cx="0" cy="{s + 10}" rx="{s + 60}" ry="16" fill="url(#bx-x-floor)" filter="url(#bx-x-soft)"/>'
           # reflexia: oglindită, estompată și ștearsă treptat
           f'<g transform="translate(0 {2 * s + 16}) scale(1 -1)" opacity=".28" mask="url(#bx-x-refl)" filter="url(#bx-x-reflblur)">'
           f'<path d="{arm1}" fill="#DCE8FF"/><path d="{arm2}" fill="#DCE8FF"/><path d="{chev}" fill="#3FB8FF"/></g>'
           # extrudarea (grosimea) brațelor, estompată ușor
           f'<g transform="translate({d * .55:.1f} {d})" opacity=".85"><path d="{arm1}" fill="url(#bx-x-side)"/><path d="{arm2}" fill="url(#bx-x-side)"/></g>'
           # brațele: fațetele teșiturii și fața de sus
           f'{fac1}{fac2}'
           f'<path d="{f1}" fill="url(#bx-x-face)"/><path d="{f2}" fill="url(#bx-x-face2)"/>'
           # săgeata: strălucire, extrudare, față, reflex, muchie
           f'<g filter="url(#bx-x-bloom)"><path d="{chev}" fill="#1DB0F0" opacity=".9"/></g>'
           f'<g transform="translate({d * .55:.1f} {d})"><path d="{chev}" fill="#1463E6"/></g>'
           f'<path d="{chev}" fill="url(#bx-x-chev)"/>'
           f'<path d="M-58 -58H-8L50 0H-6Z" fill="#fff" opacity=".22"/>'
           f'<path d="{chev}" fill="none" stroke="#B6EEFF" stroke-opacity=".95" stroke-width="1.2"/>'
           f'</g>')
    parts.append(x3d)
    defs3d = ('<linearGradient id="bx-x-face" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFFFFF"/>'
              '<stop offset=".55" stop-color="#EEF5FF"/><stop offset="1" stop-color="#C9DCFA"/></linearGradient>'
              '<linearGradient id="bx-x-face2" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/>'
              '<stop offset=".5" stop-color="#E6F0FF"/><stop offset="1" stop-color="#BFD5F7"/></linearGradient>'
              '<linearGradient id="bx-x-bevel" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFFFFF"/>'
              '<stop offset=".5" stop-color="#B9CFF5"/><stop offset="1" stop-color="#7FA1E4"/></linearGradient>'
              '<linearGradient id="bx-x-bevel2" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/>'
              '<stop offset=".5" stop-color="#B1C9F3"/><stop offset="1" stop-color="#7497DF"/></linearGradient>'
              '<filter id="bx-x-soft" x="-50%" y="-200%" width="200%" height="500%"><feGaussianBlur stdDeviation="6"/></filter>'
              '<filter id="bx-x-reflblur" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="2.5"/></filter>'
              '<linearGradient id="bx-x-side" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8FB3EE"/>'
              '<stop offset="1" stop-color="#5D82CF"/></linearGradient>'
              '<linearGradient id="bx-x-chev" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5FE0FF"/>'
              '<stop offset=".5" stop-color="#1DB0F0"/><stop offset="1" stop-color="#1463E6"/></linearGradient>'
              '<radialGradient id="bx-x-floor" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#7DD3FC" stop-opacity=".45"/>'
              '<stop offset="1" stop-color="#7DD3FC" stop-opacity="0"/></radialGradient>'
              '<filter id="bx-x-bloom" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="14"/></filter>'
              '<linearGradient id="bx-x-refl-g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
              '<stop offset="1" stop-color="#fff" stop-opacity=".9"/></linearGradient>'
              f'<mask id="bx-x-refl"><rect x="-200" y="40" width="400" height="{s - 40}" fill="url(#bx-x-refl-g)"/></mask>')
    grid = ""
    return (f'<svg class="bx-xmark" viewBox="{cx - 175} {cy - 150} 350 360" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" focusable="false">'
            f'<defs><radialGradient id="bx-x-glow" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#3E8BFF" stop-opacity=".32"/>'
            f'<stop offset="1" stop-color="#1DB0F0" stop-opacity="0"/></radialGradient>{defs3d}</defs>{grid}'
            f'<rect x="{cx - 175}" y="{cy - 150}" width="350" height="360" fill="url(#bx-x-glow)"/>' + "".join(parts) + "</svg>")


# ---------------------------------------------------------------- restructurarea primei pagini

def nowrap_last(label):
    """Ultimul cuvânt și săgeata rămân împreună (săgeata nu trece singură pe rândul următor)."""
    head, _, last = label.rpartition(" ")
    return f'{head} <span class="bx-nowrap">{last}{ARROW}</span>' if head else f'<span class="bx-nowrap">{label}{ARROW}</span>'


def restructure_home(text, pg):
    m = re.search(r'<div class="container_fluid">\s*<div class="main_section"[^>]*>([\s\S]*?)</div>\s*</div>\s*</div>\s*</div>', text)
    if not m:
        return text
    hero = m.group(1)
    meta = re.search(r'<div class="section_meta">([\s\S]*?)</div>', hero)
    h1 = re.search(r"<h1>([\s\S]*?)</h1>", hero)
    p = re.search(r"<p>([\s\S]*?)</p>", hero)
    buttons = re.search(r'<div class="buttons">([\s\S]*)$', hero)   # închiderea lui .buttons e în potrivirea exterioară
    if not (h1 and p and buttons):
        return text
    lines = [x.strip() for x in re.split(r"<br\s*/?>", p.group(1)) if x.strip()]
    lead, detail = lines[0], (lines[1] if len(lines) > 1 else "")

    eyebrow, title, desc, (cta, cta_href) = INTRO[pg.lang]
    trust = "".join(
        f'<li><strong>{name}</strong>'
        + (f'<a class="bx-trust-link" href="{h if h.startswith("http") else pg.link(h)}"'
           f'{EXT if h.startswith("http") else ""}>{nowrap_last(role)}</a>' if more else f'<span>{role}</span>')
        + '</li>' for name, role, h, more in TRUST[pg.lang])

    new_hero = f'''<div class="container_fluid">
<section class="bx-home-hero" aria-labelledby="bx-home-title">
  <div class="container bx-home-hero-grid">
    <div class="bx-home-hero-copy">
      <p class="bx-home-eyebrow">{eyebrow}</p>
      <h1 id="bx-home-title">{title}</h1>
      <p class="bx-home-lead">{desc}</p>
      <div class="bx-home-actions"><a class="bx-home-cta" href="{pg.link(cta_href)}">{cta}{ARROW}</a></div>
    </div>
    <div class="bx-home-art bx-home-art-img">
      <span class="bx-tilt"><span class="bx-sheen" aria-hidden="true"></span><img src="{pg.asset("assets/img/hero-x.webp")}" alt="" width="{HERO_W}" height="{HERO_H}" fetchpriority="high" decoding="async"></span>
    </div>
  </div>
</section>
<section class="bx-trust" aria-label="{pick(pg.lang, "Cadrul BIMx", "The BIMx framework", "Регулирование BIMx", "Регулювання BIMx")}">
  <div class="container bx-trust-inner"><p class="bx-trust-title">{TRUST_TITLE[pg.lang]}</p><ul class="bx-trust-row">{trust}</ul></div>
</section>
'''   # containerul „container_fluid” original rămâne deschis și se închide după stilul tickerului, ca în bimx.md
    text = text[:m.start()] + new_hero + text[m.end():]
    # „Pentru cine este BIMx?” → „Cum doriți să participați?”
    who = re.search(r'<div class="container_fluid">\s*<div class="for_who_is">[\s\S]*?(?=<!--<div class="container_fluid">-->|</main>)', text)
    if who:   # cardurile (căile de conversie): secțiune separată sub rândul de încredere
        text = text[:who.start()] + text[who.end():]
        # secțiune proprie, imediat după rândul de încredere
        i = text.find('<section class="bx-trust"')
        j = text.find("</section>", i) + len("</section>")
        text = text[:j] + "\n" + paths_section(pg) + text[j:]
    # știrile și anunțurile: ultima secțiune, înainte de subsol (compactă, fără imaginea mare – vezi site.css)
    news = re.search(r'<div class="container">\s*<div class="home_posts">[\s\S]*?(?=<!--<div class="container_fluid">-->|</main>)', text)
    if news:
        block = news.group(0)
        text = text[:news.start()] + text[news.end():]
        block = re.sub(r'\s*<a class="more-link"[\s\S]*?</a>', "", block)          # „Citește mai mult” din mijlocul rezumatului
        for latest in LATEST:
            block = feature_latest(block, pg.lang, latest)
        # articolul principal: titlul real, categoria reală, rezumatul fără titlu și fără „24.08.2026, Chișinău –”
        mp = re.search(r'<div class="main_post">[\s\S]*?<a href="([^"]*)" class="read-more">', block)
        if mp and news_edit(mp.group(1), pg.lang):
            cat, head = news_edit(mp.group(1), pg.lang)
            block = re.sub(r'(<div class="post-category[^"]*">)[^<]*(</div>\s*<h2>)[^<]*(</h2>)', rf'\g<1>{cat}\g<2>{head}\3', block, count=1)
            block = re.sub(r'(<div class="post-excerpt">\s*<p>)[\s\S]*?\d{2}\.\d{2}\.\d{4},\s*Chișinău\s*[–-]\s*', r"\1", block, count=1)
            ex = next((v for k, v in NEWS_EXCERPT.items() if k in mp.group(1)), None)
            if ex:
                full = ex[IDX[pg.lang]]
                block = re.sub(r'(<div class="post-excerpt">\s*<p>)[\s\S]*?(</p>)', lambda x: x.group(1) + full + x.group(2), block, count=1)
        # data articolului principal urcă lângă categorie („Licență · 25 august 2026”); „Citiți mai mult” rămâne jos
        dm = re.search(r'\s*<div class="post-date">([^<]*)</div>', block)
        if dm:
            block = block[:dm.start()] + block[dm.end():]
            block = re.sub(r'(<div class="post-category[^"]*">[^<]*</div>)',
                           lambda x: f'<div class="bx-post-meta">{x.group(1)}<time>{dm.group(1).strip()}</time></div>', block, count=1)
        # lista: titluri și categorii reale
        def item(m):
            ed = news_edit(m.group(1), pg.lang)
            if not ed:
                return m.group(0)
            it = m.group(0)
            it = re.sub(r'(<div class="post-category">)\s*[^<]*(</div>)', rf"\g<1>{ed[0]}\2", it, count=1)
            return re.sub(r'(<h3[^>]*>)[\s\S]*?(</h3>)', rf"\g<1>{ed[1]}\2", it, count=1)
        block = re.sub(r'<a href="([^"]*)" class="list-item[^"]*">[\s\S]*?</a>', item, block)
        block = re.sub(r"(<h[23][^>]*>)\s*(COMUNICAT INFORMATIV|INFORMATION NOTICE)", lambda x: x.group(1) + x.group(2).capitalize(), block)
        block = re.sub(r"(<h2>)\s*(COMUNICAT DE PRESĂ|PRESS RELEASE)\s*(</h2>)", lambda x: x.group(1) + x.group(2).capitalize() + x.group(3), block)
        end = text.find("</main>")
        text = text[:end] + '<section class="bx-home-news">' + block + "</section>\n" + text[end:]
    # contactul pentru admitere, deasupra subsolului (adresa generală BIMx)
    q, mail_l = pick(pg.lang, ("Întrebări despre admitere?", "Scrieți-ne"), ("Questions about admission?", "Write to us"),
                     ("Вопросы о допуске?", "Напишите нам"), ("Питання щодо допуску?", "Напишіть нам"))
    hours = HOURS[pg.lang]
    contact = (f'<section class="bx-home-contact" aria-label="{q}"><div class="container bx-home-contact-inner">'
               f'<p><strong>{q}</strong></p><p class="bx-home-contact-links">'
               f'<a href="mailto:office@bimx.md">{ICON_MAIL}office@bimx.md</a>'
               f'<span aria-hidden="true">·</span><a href="tel:+37322897700">{ICON_PHONE}+373 22 89 77 00</a>'
               f'<span class="bx-home-hours">{ICON_CLOCK}<span><strong>{hours[0]}</strong> <span class="bx-hours-line">{hours[1]}</span>'
               f'<span class="bx-home-hours-sep" aria-hidden="true"> · </span><span class="bx-hours-line">{hours[2]}</span></span></span></p></div></section>\n')
    end = text.find("</main>")
    text = text[:end] + contact + text[end:]
    return text
