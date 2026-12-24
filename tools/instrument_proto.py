# -*- coding: utf-8 -*-
"""Pagina unui instrument (/cotatii/<simbol>/), în cele 4 limbi ale site-ului; făcută de tools/build.py.

    python3 tools/instrument_data.py MAIB VCTB=VICB && python3 tools/instrument_proto.py MAIB VCTB

Antetul și subsolul se iau din pagina Rapoarte deja construită (dist/rapoarte/index.html); un <base> le păstrează
linkurile valabile la adâncimea /cotatii/maib/. Datele de piață se citesc în browser din date/instrumente/MAIB.json,
ca la varianta cu fișier JSON actualizat periodic. Partea fixă (ISIN, număr de acțiuni, documente) vine din Lista emitenților.
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
INFO, ISSUER = {}, {}   # se încarcă din tools/emitenti/<SIMBOL>.json („instrument” = partea fixă, din Lista emitenților)

# limbile: prefixul adresei și formatul numerelor în browser
LANGS = {"ro": "", "en": "en/", "ru": "ru/", "uk": "uk/"}
LOCALE = {"ro": "ro-RO", "en": "en-GB", "ru": "ru-RU", "uk": "uk-UA"}
LANG = "ro"
# traducerile: textul românesc → EN / RU / UK, pentru interfața paginii și pentru fișele emitenților (tools/emitenti/)
TR = json.loads((Path(__file__).resolve().parent / "instrument_traduceri.json").read_text(encoding="utf-8"))
MISSING = set()
DONE = {}   # textele deja în limba paginii: nu se mai caută în traduceri
PERIODS = {"1Z", "1L", "3L", "6L", "1A", "Tot"}
KEEP = {"Facebook", "WhatsApp", "Telegram", "X", "LinkedIn", "E-mail", "MDL", "BIMx", "ISIN", "IDNO", "ROE", "CAR", "NPL", "LCR", "PDF"}
LETTERS = re.compile(r"[A-Za-zĂÂÎȘȚăâîșț]")
RO_NUM = re.compile(r"(?<![\d.,])(\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+,\d+)(?![\d])")


def fmt_num(s):
    """„26.470,9” → „26,470.9” (EN) sau „26 470,9” (RU, UK); în română rămâne la fel."""
    if LANG == "ro":
        return s
    def one(m):
        whole, _, frac = m.group(1).partition(",")
        whole = whole.replace(".", "," if LANG == "en" else "\u202f")
        return whole + (("." if LANG == "en" else ",") + frac if frac else "")
    return RO_NUM.sub(one, s)


def t(s):
    """Textul în limba paginii: din traduceri.json; numerele fără cuvinte doar își schimbă formatul."""
    if LANG == "ro" or s is None:
        return s
    key = str(s).strip()
    if not key:
        return s
    got = TR.get(LANG, {}).get(key)
    if got is not None:
        return str(s).replace(key, got)
    if key in DONE.get(LANG, ()):   # deja tradus (numele emitentului, titlurile comunicatelor, documentele)
        return s
    if re.fullmatch(r"PDF, [\d.,\u202f]+ (?:KB|MB)(?: · (?:RO|EN))?", key):   # mărimea fișierului
        return s
    if not LETTERS.search(key) or key in KEEP or key in (INFO.get("symbol"), INFO.get("logo_alt"), INFO.get("symbol", "").lower(), INFO.get("isin")):
        return fmt_num(str(s))
    MISSING.add(key)
    return s


META_DESC = {
    "ro": "Acțiunile {sym} la BIMx: ultimul preț, istoricul ședințelor, date despre {name}, indicatori financiari și documente.",
    "en": "{sym} shares on BIMx: last price, session history, information about {name}, financial indicators and documents.",
    "ru": "Акции {sym} на BIMx: последняя цена, история сессий, сведения об эмитенте {name}, финансовые показатели и документы.",
    "uk": "Акції {sym} на BIMx: остання ціна, історія сесій, відомості про емітента {name}, фінансові показники та документи.",
}
TEXT = re.compile(r">([^<>]+)<")
ATTR = re.compile(r'\b(title|aria-label|alt|placeholder)="([^"]*)"')
JSLIT = re.compile(r"'((?:[^'\\\n]|\\.)*)'")


def localize_html(h):
    """Textele (noduri și atribute title / aria-label / alt) traduse doar la potrivire exactă."""
    if LANG == "ro":
        return h
    h = TEXT.sub(lambda m: ">" + (t(m.group(1)) if LETTERS.search(m.group(1)) else m.group(1)) + "<", h)
    return ATTR.sub(lambda m: f'{m.group(1)}="{t(m.group(2)) if LETTERS.search(m.group(2)) else m.group(2)}"', h)




def localize_js(js):
    """În script: textele cunoscute (traduceri.json), doar între ghilimele sau între tag-uri, și formatul numerelor."""
    if LANG == "ro":
        return js
    js = js.replace("'ro-RO'", "'" + LOCALE[LANG] + "'")
    for k in sorted(TR.get(LANG, {}), key=len, reverse=True):
        if k in PERIODS:   # codurile perioadelor graficului (data-k) rămân; se traduc doar etichetele butoanelor, în HTML
            continue
        js = re.sub(r"(?<=['>\"])(\s*)" + re.escape(k) + r"(\s*)(?=['<\"])", lambda m: m.group(1) + TR[LANG][k] + m.group(2), js)
    return js


def load(symbol):
    global INFO, ISSUER
    ISSUER = json.loads((Path(__file__).resolve().parent / "emitenti" / f"{symbol}.json").read_text(encoding="utf-8"))
    INFO = ISSUER["instrument"]


def title_html(name):
    """Numele lung (MAIB): pe telefon, literă puțin mai mică și partea dintre ghilimele + „S.A.” pe un singur rând → 2 rânduri, nu 3."""
    m = re.fullmatch(r'(.+?) ([„“«].{15,})', name)
    return f'<span class="bx-ins-long">{m.group(1)} <span>{m.group(2)}</span></span>' if m and "-" in m.group(2) else name


def new_tab():
    return '<span class="screen-reader-text"> (' + t("se deschide într-o filă nouă") + ')</span>'


def issuer_block():
    e, esc = ISSUER, html.escape
    gen = "".join(f"<div><dt>{esc(t(k))}</dt><dd>{esc(t(v))}</dd></div>" for k, v in e["general"])
    links = " · ".join(f'<a href="{u}" target="_blank" rel="noopener">{esc(t(n))} ↗{new_tab()}</a>' for n, u in e["links"])
    h = e["holders"]
    bar = "".join(f'<span class="s{i}" style="width:{w}%"></span>' for i, (_, w, _l) in enumerate(h["rows"]))
    leg = "".join(f'<li><i class="s{i}"></i><span>{esc(t(n))}</span><b>{t(l)}</b></li>' for i, (n, _w, l) in enumerate(h["rows"]))
    f = e["financials"]
    th = "".join(f'<th scope="col">{y}</th>' for y in f["years"])
    rows = "".join("<tr><th scope=\"row\">" + esc(t(r[0])) + "</th>" + "".join(f"<td>{t(v)}</td>" for v in r[1:]) + "</tr>" for r in f["rows"])
    dv = e["dividends"]
    drows = "".join(f"<tr><th scope=\"row\">{y}</th><td>{t(a)}</td><td>{t(v)}</td></tr>" for y, a, v in dv["rows"])
    return f"""<div class="bx-ins-grid bx-ins-grid2">
<section class="bx-ins-card"><h3>{t('Date generale')}</h3><dl class="bx-ins-info bx-ins-info1">{gen}<div><dt>{t('Pagina web')}</dt><dd>{links}</dd></div></dl></section>
<section class="bx-ins-card"><h3>{t('Acționariat')}</h3><p class="bx-ins-hc">{f"<b>{t(h['count'])}</b> {t('de acționari, la')} {t(h['date'])}" if h['count'] else f"{t('Situația la')} {t(h['date'])}"}</p>
<div class="bx-ins-hbar" aria-hidden="true">{bar}</div><ul class="bx-ins-hleg">{leg}</ul>
<p class="bx-ins-note">{esc(t(h['note']))}</p><p class="bx-ins-src1">{t('Sursa:')} {esc(t(h['source']))}</p></section>
</div>"""


def fin_block():
    e, esc = ISSUER, html.escape
    f = e["financials"]
    th = "".join(f'<th scope="col">{y}</th>' for y in f["years"])
    rows = "".join("<tr><th scope=\"row\">" + esc(t(r[0])) + "</th>" + "".join(f"<td>{t(v)}</td>" for v in r[1:]) + "</tr>" for r in f["rows"])
    dv = e["dividends"]
    drows = "".join(f"<tr><th scope=\"row\">{y}</th><td>{t(a)}</td><td>{t(v)}</td></tr>" for y, a, v in dv["rows"])
    return f"""<div class="bx-ins-grid bx-ins-grid3">
<section class="bx-ins-card"><h3>{t('Indicatori financiari')}</h3><p class="bx-ins-note">{esc(t(f['title']))}</p>
<div class="bx-ins-fw"><table class="bx-ins-fin"><thead><tr><th scope="col"><span class="screen-reader-text">{t('Indicator')}</span></th>{th}</tr></thead><tbody>{rows}</tbody></table></div>
<p class="bx-ins-src1">{t('Sursa:')} {esc(t(f['source']))}</p></section>
<section class="bx-ins-card"><h3>{t('Dividende')}</h3>
<table class="bx-ins-fin bx-ins-div"><thead><tr><th scope="col">{t('Exercițiul')}</th><th scope="col">{t('MDL / acțiune')}</th><th scope="col">{t('Total, MDL')}</th></tr></thead><tbody>{drows}</tbody></table>
<p class="bx-ins-note">{esc(t(dv['note']))}</p><p class="bx-ins-src1">{t('Sursa:')} {esc(t(dv['source']))}</p></section>
</div>"""


def news_block():
    out = []
    for d, title, u in ISSUER["news"]:
        page_ = DIST / LANGS[LANG] / u / "index.html"   # titlul comunicatului în limba paginii, din pagina lui
        m = page_.exists() and re.search(r"<h1[^>]*>([^<]+)</h1>", page_.read_text(encoding="utf-8"))
        title = html.unescape(m.group(1).strip()) if m else t(title)
        out.append(f'<li><time datetime="{d}">{d[8:10]}.{d[5:7]}.{d[:4]}</time><a href="../{u}">{html.escape(title)}</a></li>')
    return "".join(out)


def docs_block():
    """Documentele instrumentului, exact ca în Lista emitenților (doar în română: documentele sunt în română). În celelalte
    limbi: aceleași fișiere, grupele și titlurile traduse, mărimea în formatul limbii și limba documentului: „· RO” sau, la fișierele *_EN.pdf, „· EN”."""
    s = (DIST / "lista-emitentilor/index.html").read_text(encoding="utf-8")
    m = re.search(r'<tr class="bx-iss-dr" id="doc-%s"><td colspan="\d+">(.*?)</td></tr>' % INFO["isin"], s, flags=re.S)
    h = m.group(1) if m else ""
    if LANG == "ro" or not h:
        return h
    h = re.sub(r'\b(href|src)="\.\./', lambda m_: f'{m_.group(1)}="../' + "../" * LANGS[LANG].count("/"), h)
    h = re.sub(r'(<span class="bx-iss-ds">)PDF, ([^<]+)(</span>)', lambda m_: m_.group(1) + "PDF, " + fmt_num(m_.group(2)) + " · RO" + m_.group(3), h)
    h = re.sub(r'(_EN\.pdf"(?:(?!</li>).)*?) · RO</span>', r"\1 · EN</span>", h, flags=re.S)
    return localize_html(h)


CSS = """
main.site-main .second_main_section { padding:14px 0 !important; }
main.site-main .second_main_section .page_title, main.site-main .second_main_section .page_description { display:none; }
main.site-main .second_main_section .breadcrumbs { margin:0; }
.bx-ins-testtag { display:inline-block; vertical-align:middle; margin-left:8px; padding:2px 8px; border-radius:999px; background:#FFF1C7; color:#6B4E00; font-size:12px; line-height:18px; font-weight:600; letter-spacing:0; }
.bx-ins-pxl { display:flex; align-items:baseline; gap:12px; justify-content:flex-end; flex-wrap:wrap; }
.bx-ins-chartbox { min-width:0; }
.bx-ins-chartbox.is-empty .bx-ins-ch-bot { display:none; }
.bx-ins .bx-ins-chartbox.is-empty { display:flex; flex-direction:column; align-self:stretch; }
.bx-ins-chartbox.is-empty .bx-ins-chart { flex:1; height:auto; min-height:220px; display:flex; align-items:center; justify-content:center; border:1px dashed #D5D9E8; border-radius:14px; background:#FAFBFE; }
.bx-ins .bx-ins-empty { display:block; max-width:380px; padding:24px; text-align:center; color:var(--t); font-size:15px; line-height:22px; }
.bx-ins .bx-ins-empty p { margin:0 0 6px; } .bx-ins-empty b { color:var(--n2); font-size:16px; } .bx-ins .bx-ins-empty svg { width:40px; height:40px; color:#1DB0F0; margin:0 auto 10px; display:block; }
.bx-ins-empty a { color:#1DB0F0; font-weight:600; }
.bx-ins-tr tr.nt td { color:#7A7FA3; } .bx-ins-tr tr.nt td + td { text-align:right; font-style:italic; }
@media (max-width:767px) { .bx-ins-tr .xs-h { display:none; } }
.bx-ins .bx-ins-bk b.none { color:#7A7FA3; }
.bx-ins-tr td.up { color:var(--up); } .bx-ins-tr td.dn { color:var(--dn); }
.bx-ins .bx-ins-head { align-items:flex-start; flex-wrap:nowrap; }
.bx-ins-main { min-width:0; }
.bx-ins-kick { margin:0; font-size:15px; line-height:22px; font-weight:500; color:var(--t); }
.bx-ins-title { margin:2px 0 0; font-size:28px; line-height:34px; font-weight:700; letter-spacing:-.01em; color:var(--n2); }
.bx-ins-head .bx-ins-pxl { justify-content:flex-start; margin-top:18px; }
.bx-ins-head .bx-ins-when { margin-top:2px; }
.bx-ins-head .bx-ins-acts { flex:none; margin:0; }
.bx-ins-acts { display:flex; gap:8px; justify-content:flex-end; margin-bottom:10px; }
.bx-ins-act { display:inline-flex; align-items:center; gap:6px; min-height:40px; padding:0 14px; border:1px solid var(--l); border-radius:10px; background:#fff; font:inherit; font-size:14px; font-weight:600; color:var(--n2); cursor:pointer; }
.bx-ins-act:hover { border-color:#B9C0D6; background:#F7F8FC; }
.bx-ins-act[aria-pressed="true"] { border-color:#F2B632; background:#FFF7E0; }
.bx-ins-act[aria-pressed="true"] svg path { fill:#F2B632; stroke:#C98F00; }
.bx-ins-act .ic-on, .bx-ins-micons .ic-on { display:none; }
.bx-ins-act.is-alert, .bx-ins-micons .is-alert { border-color:#1DB0F0; background:#E8F7FE; color:var(--n2); }
.bx-ins-act.is-alert .ic-on, .bx-ins-micons .is-alert .ic-on { display:inline; color:#1DB0F0; }
.bx-ins-act.is-alert .ic-off, .bx-ins-micons .is-alert .ic-off { display:none; }
.bx-ins-act.ring, .bx-ins-micons .ring { animation:bx-pop .5s ease; }
.bx-ins-act.ring svg, .bx-ins-micons .ring svg { transform-origin:50% 10%; animation:bx-ring .9s ease; }
@keyframes bx-ring { 0% { transform:rotate(0); } 15% { transform:rotate(22deg); } 30% { transform:rotate(-18deg); } 45% { transform:rotate(12deg); } 60% { transform:rotate(-8deg); } 75% { transform:rotate(4deg); } 100% { transform:rotate(0); } }
@keyframes bx-pop { 0% { box-shadow:0 0 0 0 rgba(29,176,240,.45); } 100% { box-shadow:0 0 0 12px rgba(29,176,240,0); } }
@media (prefers-reduced-motion: reduce) { .bx-ins-act.ring, .bx-ins-act.ring svg, .bx-ins-micons .ring, .bx-ins-micons .ring svg { animation:none; } }
.bx-ins-astat { display:flex; align-items:center; justify-content:space-between; gap:10px; margin:0 0 12px; padding:10px 12px; border-radius:10px; background:#E8F7FE; border:1px solid #BDE8FB; font-size:14px; line-height:20px; color:var(--n2); font-weight:600; }
.bx-ins-astat[hidden] { display:none; }
.bx-ins-astat button { flex:none; border:0; background:none; padding:4px 0; font:inherit; font-size:14px; font-weight:600; color:#C64124; cursor:pointer; text-decoration:underline; }
.bx-ins-pop { position:relative; }
.bx-ins .bx-ins-popbox.is-float { position:fixed; left:auto; z-index:30; overflow:auto; }
.bx-ins-popbox { position:absolute; z-index:25; top:calc(100% + 8px); right:0; width:300px; padding:16px; border:1px solid var(--l); border-radius:14px; background:#fff; box-shadow:0 12px 32px rgba(20,26,79,.16); text-align:left; }
.bx-ins-poph { margin:0 0 10px; font-weight:700; color:var(--n2); }
.bx-ins-lbl { display:block; font-size:14px; color:var(--t); }
.bx-ins-alast { margin:-4px 0 12px; font-size:14px; color:var(--t); } .bx-ins-alast b { color:var(--n2); }
.bx-ins-lbl { margin-bottom:6px; }
.bx-ins-sel { position:relative; display:inline-flex; align-items:center; }
.bx-ins-sel select { -webkit-appearance:none; appearance:none; font:inherit; font-size:15px; color:var(--n2); border:1px solid var(--l); border-radius:8px; padding:8px 36px 8px 12px; background:#fff; cursor:pointer; }
.bx-ins-sel svg { position:absolute; right:12px; pointer-events:none; color:var(--n2); }
.bx-ins-sel select:hover, .bx-ins-num:hover { border-color:#B9C0D6; }
.bx-ins-num { flex:1; display:flex; align-items:stretch; border:1px solid var(--l); border-radius:8px; background:#fff; overflow:hidden; }
.bx-ins-num:focus-within { border-color:#1DB0F0; box-shadow:0 0 0 3px rgba(29,176,240,.18); }
.bx-ins-num input { flex:1; min-width:0; border:0; outline:0; font:inherit; font-size:15px; font-weight:600; color:var(--n2); padding:8px 12px; background:none; -moz-appearance:textfield; }
.bx-ins-num input::-webkit-outer-spin-button, .bx-ins-num input::-webkit-inner-spin-button { -webkit-appearance:none; margin:0; }
.bx-ins-step { display:flex; flex-direction:column; border-left:1px solid var(--l); }
.bx-ins-step button { flex:1; width:32px; display:flex; align-items:center; justify-content:center; border:0; background:#fff; color:var(--n2); cursor:pointer; padding:0; }
.bx-ins-step button + button { border-top:1px solid var(--l); }
.bx-ins-step button:hover { background:#F1F4FA; }
.bx-ins-arow { display:flex; align-items:center; gap:8px; margin:10px 0 12px; font-weight:600; color:var(--t); }
.bx-ins-asave { width:100%; min-height:40px; border:0; border-radius:10px; background:var(--n2); color:#fff; font:inherit; font-weight:600; cursor:pointer; }
.bx-ins-toast { position:fixed; left:50%; bottom:24px; transform:translateX(-50%); z-index:50; padding:10px 16px; border-radius:10px; background:var(--n); color:#fff; font-size:14px; }
.bx-ins-top { display:grid; grid-template-columns:minmax(0,1fr) 340px; gap:32px; margin-top:20px; align-items:start; }
.bx-ins-side h2 { font-size:18px; line-height:24px; margin:0 0 8px; }
.bx-ins-side .bx-ins-stats { display:block; background:none; border:0; border-radius:0; }
.bx-ins-side .bx-ins-stats div { display:flex; justify-content:space-between; align-items:baseline; gap:12px; padding:9px 0; border-bottom:1px solid #EEF0F5; }
.bx-ins-side .bx-ins-stats dt { text-transform:none; letter-spacing:0; font-size:14px; }
.bx-ins-side .bx-ins-stats dd { margin:0; font-size:15px; text-align:right; }
.bx-ins-grid.bx-ins-grid2 { grid-template-columns:minmax(0,1fr) minmax(0,1fr); }
.bx-ins-grid2 .bx-ins-info { grid-template-columns:repeat(2, minmax(0,1fr)); }
.bx-ins-ch-bot { display:flex; align-items:center; justify-content:space-between; gap:12px; flex-wrap:wrap; margin-top:8px; }
.bx-ins-ch-bot .bx-ins-note { margin:0; }
.bx-ins { --n:#141A4F; --n2:#1A2266; --t:#4A5080; --l:#E1E3EC; --s:#1DB0F0; --up:#51B076; --dn:#C64124; color:var(--n); padding:20px 0 64px; }
.bx-ins * { box-sizing:border-box; }
.bx-ins .bx-ins-test { margin:40px 0 0; padding:12px 16px; border:1px solid #F2B632; border-left-width:4px; border-radius:10px; background:#FFF7E0; font-size:14px; line-height:22px; color:#5C4300; }
.bx-ins-card { background:#fff; border:1px solid var(--l); border-radius:16px; padding:24px; }
.bx-ins-head { display:flex; flex-wrap:wrap; justify-content:space-between; gap:12px 24px; align-items:center; }
.bx-ins-id { display:flex; gap:14px; align-items:center; min-width:0; }
.bx-ins-logo { flex:none; width:128px; height:64px; border:1px solid var(--l); border-radius:12px; display:flex; align-items:center; justify-content:center; padding:10px 14px; overflow:hidden; }
.bx-ins-logo img { max-width:100%; max-height:100%; }
.bx-ins-sym { margin:0; font-size:28px; line-height:34px; font-weight:700; letter-spacing:-.01em; color:var(--n2); }
.bx-ins-name { margin:2px 0 0; font-size:14px; line-height:20px; color:var(--t); }
.bx-ins-chips { display:flex; flex-wrap:wrap; gap:6px; margin:0; padding:0; list-style:none; }
.bx-ins-chips li { padding:3px 10px; border-radius:999px; background:#F1F4FA; font-size:13px; line-height:20px; color:var(--n2); }
.bx-ins-px { text-align:right; }
.bx-ins-last { font-size:40px; line-height:44px; font-weight:700; font-variant-numeric:tabular-nums; color:var(--n2); }
.bx-ins-last small { font-size:18px; font-weight:500; color:var(--t); margin-left:6px; }
.bx-ins-chg { font-size:18px; font-weight:600; font-variant-numeric:tabular-nums; }
.bx-ins-chg.up { color:var(--up); } .bx-ins-chg.dn { color:var(--dn); } .bx-ins-chg.eq { color:var(--t); }
.bx-ins-when { margin-top:4px; font-size:13px; color:var(--t); }
.bx-ins-stats { display:grid; grid-template-columns:repeat(2, minmax(0,1fr)); gap:1px; margin:0; background:var(--l); border:1px solid var(--l); border-radius:12px; overflow:hidden; }
.bx-ins-stats div { background:#fff; padding:14px 16px; }
.bx-ins-stats dt { font-size:12px; line-height:16px; text-transform:uppercase; letter-spacing:.04em; color:var(--t); }
.bx-ins-stats dd { margin:4px 0 0; font-size:17px; line-height:24px; font-weight:600; font-variant-numeric:tabular-nums; color:var(--n2); }
.bx-ins-grid { display:grid; grid-template-columns:minmax(0,3fr) minmax(0,2fr); gap:24px; margin-top:24px; }
.bx-ins h2 { margin:0 0 16px; font-size:22px; line-height:28px; font-weight:700; color:var(--n2); }
.bx-ins-ch-top { display:flex; justify-content:space-between; align-items:center; gap:12px; flex-wrap:wrap; margin-bottom:12px; }
.bx-ins-ch-top h2 { margin:0; }
.bx-ins-tabs { display:flex; gap:4px; padding:4px; border-radius:10px; background:#F1F4FA; }
.bx-ins-tabs button { min-width:44px; min-height:36px; padding:0 12px; border:0; border-radius:8px; background:none; font:inherit; font-size:14px; font-weight:600; color:var(--t); cursor:pointer; }
.bx-ins-tabs button[aria-pressed="true"] { background:#fff; color:var(--n2); box-shadow:0 1px 2px rgba(20,26,79,.12); }
.bx-ins-tabs button:disabled { opacity:.4; cursor:default; }
.bx-ins-chart { position:relative; height:360px; }
.bx-ins-chart svg { display:block; width:100%; height:100%; overflow:visible; }
.bx-ins-tip { position:absolute; pointer-events:none; padding:8px 10px; border-radius:8px; background:var(--n); color:#fff; font-size:12px; line-height:18px; white-space:nowrap; font-variant-numeric:tabular-nums; transform:translate(-50%,-100%); }
.bx-ins-empty { display:flex; align-items:center; justify-content:center; height:100%; color:var(--t); font-size:15px; }
.bx-ins-book { width:100%; border-collapse:collapse; font-variant-numeric:tabular-nums; }
.bx-ins-book th { font-size:12px; text-transform:uppercase; letter-spacing:.04em; color:var(--t); font-weight:600; text-align:right; padding:0 0 8px; }
.bx-ins-book th:first-child, .bx-ins-book td:first-child { text-align:left; }
.bx-ins-book td { padding:10px 0; border-top:1px solid #EEF0F5; text-align:right; font-size:16px; font-weight:600; }
.bx-ins-book .bid { color:var(--up); } .bx-ins-book .ask { color:var(--dn); }
.bx-ins-note { margin:12px 0 0; font-size:13px; line-height:20px; color:var(--t); }
.bx-ins-tr { width:100%; border-collapse:collapse; font-size:14px; font-variant-numeric:tabular-nums; }
.bx-ins-tr th { position:sticky; top:0; background:#fff; font-size:12px; text-transform:uppercase; letter-spacing:.04em; color:var(--t); font-weight:600; text-align:right; padding:0 0 8px; }
.bx-ins-tr th:first-child, .bx-ins-tr td:first-child { text-align:left; }
.bx-ins-tr th + th, .bx-ins-tr td + td { padding-left:12px; }
.bx-ins-tr td { padding:8px 0; border-top:1px solid #EEF0F5; text-align:right; color:var(--n2); }
.bx-ins-trw { max-height:420px; overflow:auto; }
.bx-ins .bx-ins-tr thead th { padding:9px 12px; background:#F4F6FB; border:0; font-size:13px; line-height:18px; font-weight:600; text-transform:none; letter-spacing:0; color:var(--t); vertical-align:middle; white-space:nowrap; }
.bx-ins .bx-ins-tr thead th:first-child { border-radius:8px 0 0 8px; } .bx-ins .bx-ins-tr thead th:last-child { border-radius:0 8px 8px 0; }
.bx-ins .bx-ins-tr td { padding:10px 12px; }
.bx-ins .bx-ins-tr tbody tr:first-child td { border-top:0; }
@media (max-width:767px) { .bx-ins .bx-ins-tr thead th:nth-child(4) { border-radius:0 8px 8px 0; } .bx-ins .bx-ins-tr thead th { padding:8px; font-size:12px; } .bx-ins .bx-ins-tr td { padding:9px 8px; } }
.bx-ins-trw + .bx-ins-note { margin-top:16px; }
.bx-ins-info { display:grid; grid-template-columns:repeat(3, minmax(0,1fr)); gap:0 32px; margin:0; }
.bx-ins-info div { padding:12px 0; border-top:1px solid #EEF0F5; }
.bx-ins-info dt { font-size:13px; color:var(--t); }
.bx-ins-info dd { margin:2px 0 0; font-size:16px; font-weight:600; color:var(--n2); }
.bx-ins-info a { color:#1DB0F0; }
.bx-ins-info dd small { font-size:13px; font-weight:400; color:var(--t); }
.bx-ins .bx-ins-note a { color:#1DB0F0; font-size:15px; line-height:24px; font-weight:600; }
.bx-ins-sec { margin-top:24px; }
.bx-ins .bx-iss-dl { padding:0; background:none; }
.bx-ins .bx-iss-dl .bx-iss-pdf { margin-top:calc((1lh - 24px) / 2); }   /* iconița centrată pe primul rând al titlului, oricât de înalt e rândul */
.bx-ins .bx-ins-src { margin-top:10px; font-size:13px; line-height:20px; color:var(--t); }
@media (max-width:1024px) { .bx-ins-grid, .bx-ins-grid.bx-ins-grid2, .bx-ins-top { grid-template-columns:minmax(0,1fr); } .bx-ins-chart { height:340px; }
  .bx-ins-side { background:#fff; border:1px solid var(--l); border-radius:16px; padding:24px; } .bx-ins-side h2 { font-size:22px; line-height:28px; margin-bottom:16px; }
  .bx-ins-side .bx-ins-stats { display:grid; grid-template-columns:repeat(2, minmax(0,1fr)); gap:1px; background:var(--l); border:1px solid var(--l); border-radius:12px; overflow:hidden; }
  .bx-ins-side .bx-ins-stats div { display:block; padding:14px 16px; background:#fff; border:0; } .bx-ins-side .bx-ins-stats dt { text-transform:uppercase; letter-spacing:.04em; font-size:12px; } .bx-ins-side .bx-ins-stats dd { margin-top:4px; text-align:left; font-size:17px; } .bx-ins-info { grid-template-columns:repeat(2, minmax(0,1fr)); } }
@media (max-width:767px) {
  .bx-ins { padding:12px 0 44px; } .bx-ins-card { padding:16px; border-radius:14px; }
  .bx-ins .bx-ins-head { flex-wrap:wrap; } .bx-ins-kmk { display:none; } .bx-ins-main { width:100%; } .bx-ins-title { font-size:20px; line-height:26px; } .bx-ins-kick { font-size:13px; line-height:18px; } .bx-ins-head .bx-ins-pxl { margin-top:14px; } .bx-ins-head .bx-ins-acts { width:100%; justify-content:stretch; margin:4px 0 0; } .bx-ins-acts > * { flex:1; } .bx-ins-act { width:100%; justify-content:center; padding:0 8px; } .bx-ins-popbox { left:0; right:auto; width:min(300px, calc(100vw - 32px)); } .bx-ins-pxl { justify-content:flex-start; } .bx-ins-last { font-size:32px; line-height:36px; } .bx-ins-chg { font-size:16px; }
  .bx-ins-logo { width:92px; height:48px; padding:8px 10px; }
  .bx-ins-side { padding:16px; border-radius:14px; }
  .bx-ins .bx-ins-info:not(.bx-ins-info1) { display:block; }
  .bx-ins .bx-ins-info:not(.bx-ins-info1) div { display:flex; justify-content:space-between; align-items:baseline; gap:16px; padding:11px 0; }
  .bx-ins .bx-ins-info:not(.bx-ins-info1) dt { flex:none; max-width:58%; font-size:15px; line-height:20px; }
  .bx-ins .bx-ins-info:not(.bx-ins-info1) dd { margin:0; font-size:16px; line-height:22px; text-align:right; }
  .bx-ins-side .bx-ins-stats { display:block; background:none; border:0; border-radius:0; }
  .bx-ins-side .bx-ins-stats div { display:flex; justify-content:space-between; align-items:baseline; gap:12px; padding:11px 0; border-bottom:1px solid #EEF0F5; }
  .bx-ins-side .bx-ins-stats div:last-child { border-bottom:0; padding-bottom:0; }
  .bx-ins-side .bx-ins-stats dt { text-transform:none; letter-spacing:0; font-size:15px; line-height:20px; }
  .bx-ins-side .bx-ins-stats dd { margin:0; font-size:16px; line-height:22px; text-align:right; white-space:nowrap; }
  .bx-ins-chart { height:300px; } .bx-ins-tabs { width:100%; justify-content:space-between; } .bx-ins-ch-bot .bx-ins-note { display:none; } .bx-ins-tr { font-size:13px; } .bx-ins-tr th { font-size:11px; } .bx-ins-info { grid-template-columns:minmax(0,1fr); }
}
.bx-ins .bxd-subnav { margin:20px 0 0; border-top:1px solid var(--l); }
@supports ((backdrop-filter:blur(1px)) or (-webkit-backdrop-filter:blur(1px))) { .bx-ins .bxd-subnav.is-mini { background:rgba(255,255,255,.72); -webkit-backdrop-filter:saturate(180%) blur(16px); backdrop-filter:saturate(180%) blur(16px); } .bx-ins .is-mini .bx-ins-micons button, .bx-ins .is-mini .bx-ins-mlogo { background:rgba(255,255,255,.6); } }
.bx-ins-part { margin-top:48px; scroll-margin-top:120px; }
#sumar { scroll-margin-top:200px; }
.bx-ins-ph { margin:0 0 16px !important; font-size:28px !important; line-height:34px !important; }
.bx-ins h3 { margin:0 0 16px; font-size:20px; line-height:26px; font-weight:700; color:var(--n2); }
.bx-ins-grid2 + .bx-ins-grid { margin-top:24px; }
.bx-ins-bk { padding:0 0 16px; margin-bottom:16px; border-bottom:1px solid var(--l); }
.bx-ins-bkr { display:flex; justify-content:space-between; gap:12px; }
.bx-ins-bkr .ar { text-align:right; }
.bx-ins-bkl { display:block; font-size:12px; line-height:16px; font-weight:600; text-transform:uppercase; letter-spacing:.04em; color:var(--t); }
.bx-ins .bx-ins-bkr b { display:block; margin-top:4px; font-size:26px; line-height:32px; font-weight:700; letter-spacing:-.01em; font-variant-numeric:tabular-nums; }
.bx-ins-bkr b.bid, .bx-ins-bkr b.ask { color:var(--n2); }   /* prețurile neutre: roșu și verde doar pentru variația zilei */
.bx-ins-bkr small { font-size:14px; font-weight:600; color:var(--n2); }
.bx-ins-head .bx-ins-acts { display:grid; grid-template-columns:repeat(3, auto); justify-content:end; gap:8px; }
.bx-ins-brk { display:none; }
.bx-ins-head .bx-ins-how { grid-column:1 / -1; justify-self:stretch; }   /* sus, cât rândul Alertă / Urmărește / Distribuie de dedesubt */   /* sub Alertă / Urmărește / Distribuie, la dreapta */
.bx-ins .bx-ins-how, .bx-ins .bxd-subnav .bxd-btn-sm, .bx-ins .bx-ins-mcta .bxd-btn { margin:0; border-radius:10px; }   /* aceeași rotunjire ca Alertă / Urmărește / Distribuie */
/* butonul din bara de secțiuni apare doar după ce antetul (cu butonul lui) iese din ecran, ca pe pagina Consiliului Diasporei */
.bx-ins .bxd-subnav:not(.is-mini) .bxd-btn-sm { opacity:0; visibility:hidden; pointer-events:none; }
html.bxd-sub-stuck .bx-ins .bxd-subnav.is-mini .bxd-btn-sm { opacity:1; visibility:visible; pointer-events:auto; }   /* rămâne și la derulare în sus, când coboară meniul site-ului */
/* telefon: Alertă / Urmărește / Distribuie pe un rând, dedesubt butonul albastru pe toată lățimea */
@media (max-width:767px) { .bx-ins-head .bx-ins-acts { grid-template-columns:repeat(3, minmax(0,1fr)); width:100%; }
  .bx-ins-head .bx-ins-how { justify-self:stretch; justify-content:center; } }   /* butonul principal al site-ului (.bxd-btn), ca pe pagina Consiliului Diasporei */
.bx-ins .bxd-subnav-in { display:flex; align-items:center; justify-content:space-between; gap:24px; }
.bx-ins-steps { list-style:none; counter-reset:st; display:grid; grid-template-columns:repeat(3, minmax(0, 1fr)); gap:24px; margin:0 0 16px; padding:0; }
.bx-ins-steps li { counter-increment:st; display:flex; flex-direction:column; gap:6px; font-size:15px; line-height:22px; color:var(--t); }
.bx-ins-steps li::before { content:counter(st); display:grid; place-items:center; width:32px; height:32px; margin-bottom:6px; border-radius:50%; background:#E8F7FE; color:var(--n2); font-weight:700; }
.bx-ins .bx-ins-steps b { color:var(--n2); font-size:16px; line-height:22px; font-weight:700; }
/* bleumarin, ca blocul „Contact pentru admitere” de pe Lista emitenților: secțiunea iese în evidență */
.bx-ins .bx-ins-howc { background:radial-gradient(120% 140% at 100% 0, #23308A 0, #141A4F 55%); border-color:transparent; }
.bx-ins .bx-ins-howc .bx-ins-steps li { color:rgba(255,255,255,.75); }
.bx-ins .bx-ins-howc .bx-ins-steps { margin-bottom:24px; }
.bx-ins .bx-ins-howc .bx-ins-steps b { color:#fff; }
.bx-ins .bx-ins-howc .bx-ins-steps li::before { background:rgba(255,255,255,.1); color:#fff; box-shadow:0 0 0 1px rgba(255,255,255,.25); }
.bx-ins .bx-ins-howc .bx-ins-ids code { background:rgba(255,255,255,.12); color:#fff; }
.bx-ins .bx-ins-howc .bx-ins-note { margin:0; padding-top:14px; border-top:1px solid rgba(255,255,255,.15); color:rgba(255,255,255,.7); }
/* Documente și Știri alăturate pe desktop, cardurile de aceeași înălțime; una sub alta sub 1025px */
@media (min-width:1025px) { .bx-ins-pair { display:grid; grid-template-columns:repeat(2, minmax(0,1fr)); gap:24px; align-items:stretch; }
  .bx-ins-pair > .bx-ins-part { display:flex; flex-direction:column; margin-top:48px; }
  .bx-ins-pair > .bx-ins-part > .bx-ins-card { flex:1; } }
.bx-ins-ints { margin:0 0 20px; padding:20px 0 0; border-top:1px solid rgba(255,255,255,.15); }
.bx-ins .bx-ins-intsh { margin:0 0 8px; font-size:18px; line-height:24px; font-weight:700; color:#fff; }
.bx-ins-ints ul { list-style:none; margin:0; padding:0; display:grid; grid-template-columns:repeat(2, minmax(0,1fr)); column-gap:32px; }
.bx-ins-ints li { display:flex; align-items:center; justify-content:space-between; gap:16px; padding:14px 0; border-bottom:1px solid rgba(255,255,255,.1); }
.bx-ins-intid { display:flex; flex-direction:column; gap:2px; min-width:0; }
.bx-ins-intid b { color:#fff; font-size:16px; line-height:22px; font-weight:600; }
.bx-ins-int-web { font-size:14px; line-height:20px; color:#7DD3FC; text-decoration:none; } .bx-ins-int-web:hover { text-decoration:underline; }
.bx-ins-int-tel { flex:none; display:inline-flex; align-items:center; gap:8px; min-height:40px; padding:0 14px; border:1px solid rgba(255,255,255,.35); border-radius:10px; background:transparent; color:#fff; font-size:14px; font-weight:600; text-decoration:none; white-space:nowrap; }   /* cu contur: nu concurează cu butonul principal cyan */
.bx-ins-int-tel:hover { background:rgba(255,255,255,.08); border-color:#fff; }
.bx-ins .bx-ins-intsall { margin-top:20px; border-radius:10px; text-decoration:none; }   /* butonul cyan al site-ului */
.bx-ins-int-call { display:none; }
@media (max-width:1024px) { .bx-ins-ints ul { grid-template-columns:minmax(0,1fr); } }
@media (max-width:767px) { .bx-ins-ints li { gap:12px; } .bx-ins-int-num { display:none; } .bx-ins-int-call { display:inline; } .bx-ins .bx-ins-intsall { width:100%; } }   /* telefon: „Sunați” în dreapta numelui; butonul pe toată lățimea */
.bx-ins-ids { display:flex; flex-wrap:wrap; align-items:center; gap:6px 8px; margin-top:2px; font-size:13px; }
.bx-ins-ids code { padding:2px 8px; border-radius:6px; background:#F1F4FA; color:var(--n2); font:600 13px/20px inherit; font-family:inherit; }
@media (max-width:767px) { .bx-ins-steps { grid-template-columns:1fr; gap:18px; } }
.bx-ins-bkbar { display:flex; height:4px; margin-top:12px; border-radius:2px; overflow:hidden; background:#E6E9F2; }
.bx-ins-bkbar .b { background:#8FD1A8; } .bx-ins-bkbar .a { flex:1; background:#EFAE9F; }
.bx-ins-bkbar.is-one span { display:none; }   /* o singură parte cu ordine: doar pista gri, fără bară plină */
.bx-ins-bk .bx-ins-note { margin-top:8px; }
.bx-ins-info1 { grid-template-columns:minmax(0,1fr) !important; }
.bx-ins-info1 div { display:grid; grid-template-columns:minmax(0,180px) minmax(0,1fr); gap:12px; padding:10px 0; }
.bx-ins-info1 dd { margin:0; font-size:15px; }
.bx-ins .bx-ins-info1 dt { font-size:14px; line-height:20px; }   /* etichetele: 14px (erau 13px) */
.bx-ins-hc { margin:0 0 14px; color:var(--t); } .bx-ins-hc b { color:var(--n2); font-size:inherit; font-weight:600; }   /* aceeași mărime ca restul frazei */
.bx-ins-hbar { display:flex; height:14px; border-radius:7px; overflow:hidden; gap:2px; }
.bx-ins-hbar .s0, .bx-ins-hleg .s0 { background:#1A2266; } .bx-ins-hbar .s1, .bx-ins-hleg .s1 { background:#1DB0F0; } .bx-ins-hbar .s2, .bx-ins-hleg .s2 { background:#9FD9F5; }
.bx-ins-hleg { list-style:none; margin:14px 0 0; padding:0; }
.bx-ins-hleg li { display:flex; align-items:center; gap:10px; padding:9px 0; border-bottom:1px solid #EEF0F5; font-size:15px; color:var(--n2); }
.bx-ins-hleg i { flex:none; width:12px; height:12px; border-radius:3px; }
.bx-ins-hleg span { flex:1; } .bx-ins-hleg b { font-variant-numeric:tabular-nums; }
.bx-ins-src1 { margin:8px 0 0; font-size:12px; line-height:18px; color:#7A7FA3; }
.bx-ins-grid.bx-ins-grid3 { grid-template-columns:minmax(0,3fr) minmax(0,2fr); }
.bx-ins-fw { overflow-x:auto; }
.bx-ins-fin { width:100%; border-collapse:collapse; font-size:14px; font-variant-numeric:tabular-nums; color:var(--n2); }
.bx-ins-fin th, .bx-ins-fin td { padding:9px 0 9px 12px; border-bottom:1px solid #EEF0F5; text-align:right; white-space:nowrap; }
.bx-ins-fin thead th { font-size:12px; text-transform:uppercase; letter-spacing:.04em; color:var(--t); font-weight:600; }
.bx-ins .bx-ins-fin tbody th { padding-left:0; text-align:left; font-size:14px; font-weight:500; white-space:normal; text-transform:none; letter-spacing:0; background:none; color:var(--n2); }
.bx-ins .bx-ins-div tbody th { font-weight:700; }
.bx-ins-fin thead th:first-child { padding-left:0; text-align:left; }
.bx-ins-fin tbody td:last-child { font-weight:700; }
.bx-ins .bx-ins-fin thead th { padding:9px 12px; background:#F4F6FB; border:0; font-size:13px; line-height:18px; font-weight:600; text-transform:none; letter-spacing:0; color:var(--t); vertical-align:middle; }
.bx-ins .bx-ins-fin thead th:first-child { border-radius:8px 0 0 8px; } .bx-ins .bx-ins-fin thead th:last-child { border-radius:0 8px 8px 0; }
.bx-ins .bx-ins-fin tbody th, .bx-ins .bx-ins-fin tbody td { padding:10px 12px; }
@media (max-width:767px) { .bx-ins .bx-ins-fin thead th { padding:8px; font-size:12px; } .bx-ins .bx-ins-fin tbody th, .bx-ins .bx-ins-fin tbody td { padding:9px 8px; } }
.bx-ins-news { list-style:none; margin:-8px 0; padding:0; }
.bx-ins-news li { display:flex; gap:24px; padding:14px 0; border-bottom:1px solid #EEF0F5; }
.bx-ins-news li:last-child { border-bottom:0; }
.bx-ins-news time { flex:none; width:96px; color:var(--t); font-variant-numeric:tabular-nums; }
.bx-ins-news a { font-weight:600; color:var(--n2); } .bx-ins-news a:hover { color:#1DB0F0; }
@media (max-width:1024px) { .bx-ins-grid.bx-ins-grid3 { grid-template-columns:minmax(0,1fr); } }
@media (max-width:767px) { .bx-ins-part { margin-top:36px; } .bx-ins-ph { font-size:22px !important; line-height:28px !important; } .bx-ins-info1 div { grid-template-columns:minmax(0,1fr); gap:2px; } .bx-ins .bx-ins-infoe div { grid-template-columns:auto minmax(0,1fr); gap:16px; align-items:baseline; } .bx-ins .bx-ins-infoe dd { text-align:right; } .bx-ins-news li { flex-direction:column; gap:4px; } }
.bx-ins-mini { display:none; align-items:center; gap:10px; padding-top:10px; padding-bottom:2px; }
.bx-ins .bxd-subnav.is-mini .bx-ins-mini { display:flex; }
.bx-ins-mlogo { flex:none; width:64px; height:32px; border:1px solid var(--l); border-radius:8px; display:flex; align-items:center; justify-content:center; padding:3px; overflow:hidden; }
.bx-ins-mlogo img { max-width:100%; }
.bx-ins-msym { font-size:17px; color:var(--n2); }
.bx-ins-mtx, .bx-ins-mrow { display:flex; align-items:baseline; gap:10px; min-width:0; }
.bx-ins-mpx, .bx-ins-mchg, .bx-ins-msym { white-space:nowrap; }
.bx-ins-mpx small { font-size:13px; font-weight:500; color:var(--t); }
.bx-ins-mpx { font-size:17px; font-weight:700; color:var(--n2); font-variant-numeric:tabular-nums; }
.bx-ins-mchg { font-size:14px; font-weight:600; font-variant-numeric:tabular-nums; }
.bx-ins-mchg.up { color:var(--up); } .bx-ins-mchg.dn { color:var(--dn); } .bx-ins-mchg.eq { color:var(--t); }
.bx-ins-micons { margin-left:auto; display:flex; gap:6px; }
.bx-ins-micons button { width:36px; height:36px; display:flex; align-items:center; justify-content:center; border:1px solid var(--l); border-radius:50%; background:#fff; color:var(--n2); cursor:pointer; padding:0; }
.bx-ins-micons button:hover { background:#F7F8FC; }
.bx-ins-micons .bx-ins-mw[aria-pressed="true"] { border-color:#FFC43A; background:#FFF7E0; }
.bx-ins-micons .bx-ins-mw[aria-pressed="true"] svg path { fill:#FFC43A; stroke:#C98F00; }
@media (max-width:767px) {
  .bx-ins .bxd-subnav-in { padding-top:0; padding-bottom:0; }
  .bx-ins .bxd-subnav-links { gap:22px; padding:0; align-self:stretch; align-items:stretch; }
  .bx-ins .bxd-subnav-links a { position:relative; padding:14px 0 12px; border:0; border-radius:0; background:none; color:var(--t); font-size:15px; }
  .bx-ins .bxd-subnav-links a.is-active { color:var(--n2); background:none; }
  .bx-ins .bxd-subnav-links a::after { content:""; position:absolute; left:0; right:0; bottom:0; height:3px; background:#1DB0F0; opacity:0; }
  .bx-ins .bxd-subnav-links a.is-active::after { opacity:1; }
  .bx-ins-lg { display:none; } .bx-ins-mini { gap:8px; } .bx-ins-mchg .abs { display:none; } .bx-ins-mtx { flex-direction:column; align-items:flex-start; gap:0; } .bx-ins-mrow { gap:8px; } .bx-ins-msym { font-size:14px; line-height:18px; font-weight:600; } .bx-ins-mpx { font-size:17px; line-height:22px; } .bx-ins-mpx small { font-size:12px; } .bx-ins-mchg { font-size:13px; }
  .bx-ins-micons button { width:34px; height:34px; }
}
@media (max-width:339px) { .bx-ins-mchg { display:none; } }
@media (min-width:350px) and (max-width:767px) { .bx-ins-long { font-size:clamp(15px, calc(7.3vw - 10.6px), 20px); } .bx-ins-long:is(:lang(ru), :lang(uk)) { font-size:clamp(14px, calc(6.75vw - 9.8px), 20px); } .bx-ins-long span { white-space:nowrap; } }
.bx-ins .bxd-subnav-links a { color:var(--t); font-weight:500; }
.bx-ins .bxd-subnav-links a:hover { color:var(--n2); }
.bx-ins .bxd-subnav-links a.is-active { color:var(--n2); text-shadow:.35px 0 0 currentColor, -.35px 0 0 currentColor; }
.bx-ins .bxd-subnav-links a::after { height:3px; border-radius:2px 2px 0 0; }
.bx-ins-sharebox { width:340px; }
.bx-ins-slink { display:flex; gap:6px; padding:4px; border:1px solid var(--l); border-radius:10px; background:#F7F8FC; }
.bx-ins-slink input { flex:1; min-width:0; border:0; background:none; font:inherit; font-size:14px; color:var(--n2); padding:6px 8px; }
.bx-ins-slink button { flex:none; min-height:36px; padding:0 12px; border:0; border-radius:8px; background:var(--n2); color:#fff; font:inherit; font-size:14px; font-weight:600; cursor:pointer; }
.bx-ins-soc { list-style:none; margin:14px 0 0; padding:0; display:grid; grid-template-columns:repeat(3, minmax(0,1fr)); gap:6px; }
.bx-ins-soc a { display:flex; flex-direction:column; align-items:center; gap:6px; padding:8px 4px; border-radius:10px; font-size:13px; font-weight:500; color:var(--n2); text-decoration:none; }
.bx-ins-soc a:hover { background:#F1F4FA; }
.bx-ins-sico { width:44px; height:44px; border-radius:50%; display:flex; align-items:center; justify-content:center; }
.bx-ins-snat-unused { width:100%; min-height:40px; margin-top:8px; border:1px solid var(--l); border-radius:10px; background:#fff; font:inherit; font-size:14px; font-weight:600; color:var(--n2); cursor:pointer; }
@media (max-width:767px) { .bx-ins-acts .bx-ins-pop:last-of-type .bx-ins-popbox { left:auto; right:0; } }
"""

JS = r"""
(function () {
  var root = document.getElementById('bx-ins'), INFO = JSON.parse(root.getAttribute('data-info'));
  var nf = function (v, d) { if (v === null || v === undefined || v === '') return '–'; var n = +v;
    return n.toLocaleString('ro-RO', { minimumFractionDigits: d || 0, maximumFractionDigits: d === undefined ? 6 : d }); };
  var px = function (v) { return nf(v, 2); };
  var dt = function (s) { return s ? s.slice(8, 10) + '.' + s.slice(5, 7) + '.' + s.slice(0, 4) + (s.length > 10 ? ' ' + s.slice(11, 16) : '') : '–'; };
  var $ = function (id) { return document.getElementById(id); };
  var pops = [];   // the Alert / Share pop-ups: shared by the buttons and the sticky bar below

  // butoanele: alertă, urmărire, distribuire (prototip: alerta și lista de urmărire se țin în acest browser)
  (function () {
    var sym = INFO.sym, K = 'bimx-watchlist', A = 'bimx-alerts';
    var get = function (k) { try { return JSON.parse(localStorage.getItem(k)) || []; } catch (e) { return []; } };
    var put = function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} };
    function toast(t) { var d = document.createElement('div'); d.className = 'bx-ins-toast'; d.setAttribute('role', 'status'); d.textContent = t;
      document.body.appendChild(d); setTimeout(function () { d.remove(); }, 2400); }
    var w = $('bx-ins-watch');
    function paint() { var on = get(K).indexOf(sym) > -1; w.setAttribute('aria-pressed', on); w.querySelector('span').textContent = on ? 'Urmărit' : 'Urmărește'; }
    paint();
    w.addEventListener('click', function () { var l = get(K), i = l.indexOf(sym);
      if (i > -1) l.splice(i, 1); else l.push(sym); put(K, l); paint(); toast(i > -1 ? sym + ' a fost scos din lista de urmărire' : sym + ' a fost adăugat în lista de urmărire'); });
    // ferestrele „Alertă” și „Distribuie”: se deschide doar una; se închid la clic în afară sau cu Esc (lista pops: mai sus, comună cu bara lipită)
    function pop(btn, box, onOpen) {
      var p = { btn: btn, box: box };
      p.set = function (o) { if (o) pops.forEach(function (q) { if (q !== p) q.set(false); });
        if (!o) { box.classList.remove('is-float'); box.style.top = box.style.right = box.style.maxHeight = ''; }
        box.hidden = !o; btn.setAttribute('aria-expanded', o); if (o && onOpen) onOpen(); };
      btn.addEventListener('click', function () { p.set(box.hidden); });
      pops.push(p); return p;
    }
    document.addEventListener('click', function (e) { pops.forEach(function (p) { if (!p.box.hidden && !p.box.parentNode.contains(e.target)) p.set(false); }); });
    document.addEventListener('keydown', function (e) { if (e.key !== 'Escape') return;
      pops.forEach(function (p) { if (!p.box.hidden) { p.set(false); p.btn.focus(); } }); });
    var url = location.href.split('#')[0], text = document.title.replace(/ – BIMx$/, '') + ' pe BIMx';
    var nets = { fb: 'https://www.facebook.com/sharer/sharer.php?u={u}', wa: 'https://wa.me/?text={t}%20{u}',
      tg: 'https://t.me/share/url?url={u}&text={t}', x: 'https://twitter.com/intent/tweet?url={u}&text={t}',
      in: 'https://www.linkedin.com/sharing/share-offsite/?url={u}', em: 'mailto:?subject={t}&body={u}' };
    [].forEach.call(document.querySelectorAll('.bx-ins-soc a'), function (a) {
      a.href = nets[a.getAttribute('data-net')].replace('{u}', encodeURIComponent(url)).replace('{t}', encodeURIComponent(text));
      if (a.getAttribute('data-net') === 'em') { a.removeAttribute('target'); var sr = a.querySelector('.screen-reader-text'); if (sr) sr.remove(); } });
    $('bx-ins-surl').value = url;
    var sp = pop($('bx-ins-share'), $('bx-ins-sharebox'), function () { $('bx-ins-surl').select(); });
    $('bx-ins-scopy').addEventListener('click', function () {
      var done = function () { toast('Linkul a fost copiat'); $('bx-ins-scopy').textContent = 'Copiat ✓';
        setTimeout(function () { $('bx-ins-scopy').textContent = 'Copiază'; }, 2000); };
      if (navigator.clipboard) navigator.clipboard.writeText(url).then(done, function () { $('bx-ins-surl').select(); document.execCommand('copy'); done(); });
      else { $('bx-ins-surl').select(); document.execCommand('copy'); done(); } });
    var ab = $('bx-ins-alert'), box = $('bx-ins-alertbox');
    var ap = pop(ab, box, function () { var v = $('bx-ins-aval');
      if (!v.value && window.BX_LAST) v.value = window.BX_LAST; v.focus(); v.select(); });
    [].forEach.call(document.querySelectorAll('.bx-ins-step button'), function (b) {
      b.addEventListener('click', function () { var v = $('bx-ins-aval'), n = (parseFloat(v.value) || window.BX_LAST || 0) + +b.getAttribute('data-d');
        v.value = Math.max(0, Math.round(n * 100) / 100); }); });
    function open(o) { ap.set(o); }
    function mine() { return get(A).filter(function (a) { return a.s === sym; })[0]; }
    function mark(anim) { var a = mine(), mb = document.querySelector('.bx-ins-ma');
      [ab, mb].forEach(function (b) { if (!b) return; b.classList.toggle('is-alert', !!a);
        if (anim) { b.classList.remove('ring'); void b.offsetWidth; b.classList.add('ring'); } });
      if (mb) mb.title = a ? 'Alertă activă' : 'Alertă';
      $('bx-ins-alabel').innerHTML = a ? 'Alertă<span class="bx-ins-lg"> activă</span>' : 'Alertă';
      var txt = a ? 'Alertă activă: prețul ' + (a.d === 'up' ? 'urcă peste ' : 'coboară sub ') + px(a.p) + ' MDL' : '';
      ab.title = txt; $('bx-ins-astat').hidden = !a; $('bx-ins-astxt').textContent = txt;
      $('bx-ins-asave').textContent = a ? 'Actualizează alerta' : 'Salvează alerta';
      if (a) { $('bx-ins-adir').value = a.d; $('bx-ins-aval').value = a.p; } }
    mark();
    $('bx-ins-adel').addEventListener('click', function () { put(A, get(A).filter(function (a) { return a.s !== sym; }));
      $('bx-ins-aval').value = window.BX_LAST || ''; mark(); toast('Alerta a fost ștearsă'); });
    $('bx-ins-asave').addEventListener('click', function () { var v = parseFloat($('bx-ins-aval').value);
      if (!(v > 0)) { $('bx-ins-aval').focus(); return; }
      var l = get(A).filter(function (a) { return a.s !== sym; }); l.push({ s: sym, d: $('bx-ins-adir').value, p: v }); put(A, l);
      open(false); mark(true); toast('Alerta a fost salvată: ' + ($('bx-ins-adir').value === 'up' ? 'peste ' : 'sub ') + px(v) + ' MDL'); });
  })();

  // bara lipită: după ce antetul instrumentului iese din ecran, arată logo, simbol, preț și iconițele
  (function () {
    var nav = document.querySelector('.bx-ins .bxd-subnav'), head = document.querySelector('.bx-ins-head'), mini = document.querySelector('.bx-ins-mini');
    if (!nav || !head || !('IntersectionObserver' in window)) return;
    new IntersectionObserver(function (e) { var on = !e[0].isIntersecting && e[0].boundingClientRect.top < 0;
      nav.classList.toggle('is-mini', on); mini.setAttribute('aria-hidden', !on);
      if (!on) pops.forEach(function (p) { if (p.box.classList.contains('is-float')) p.set(false); });
      [].forEach.call(mini.querySelectorAll('button'), function (b) { b.tabIndex = on ? 0 : -1; }); }).observe(head);
    [].forEach.call(mini.querySelectorAll('button'), function (b) {
      b.addEventListener('click', function (ev) { ev.stopPropagation(); var t = document.getElementById(b.getAttribute('data-for'));
        // fereastra se deschide chiar sub bara lipită, fără să urce pagina
        var box = t.getAttribute('aria-controls') && $(t.getAttribute('aria-controls'));
        if (box && box.hidden) { var nb = nav.getBoundingClientRect(), ib = b.parentNode.getBoundingClientRect();
          box.classList.add('is-float'); box.style.top = (nb.bottom + 8) + 'px';
          box.style.right = Math.max(16, innerWidth - ib.right) + 'px'; box.style.maxHeight = (innerHeight - nb.bottom - 24) + 'px'; }
        t.click();
        sync(); }); });
    function sync() { mini.querySelector('.bx-ins-mw').setAttribute('aria-pressed', $('bx-ins-watch').getAttribute('aria-pressed')); }
    sync();
  })();

  // bara fixă de jos (telefon), ca pe pagina Consiliului Diasporei: ascunsă cât se vede antetul (are deja butonul),
  // secțiunea „Cum cumpăr” sau subsolul; apare lin în rest
  (function () {
    var bar = document.querySelector('.bx-ins-mcta'), head = document.querySelector('.bx-ins-head'), how = document.getElementById('cum-cumpar');
    if (!bar || !head || !how || !('IntersectionObserver' in window)) return;
    var seen = new Map([[head, true]]);
    bar.classList.add('is-hidden');
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { seen.set(e.target, e.isIntersecting); });
      var hide = false; seen.forEach(function (v) { if (v) hide = true; });
      bar.classList.toggle('is-hidden', hide);
      if (hide && bar.contains(document.activeElement)) document.activeElement.blur();
    });
    io.observe(head); io.observe(how);
    var watchFoot = function () { var f = document.querySelector('footer.site-footer'); if (f) io.observe(f); };
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', watchFoot); else watchFoot();
  })();
  fetch(root.getAttribute('data-src'), { cache: 'no-cache' }).then(function (r) { return r.json(); }).then(render)
    .catch(function () { $('bx-ins-last').textContent = 'Datele nu au putut fi încărcate'; });

  function render(d) {
    var last = d.last, bars = d.daily, s = bars.length ? bars[bars.length - 1] : null;
    if (last) {
      $('bx-ins-last').innerHTML = px(last.price) + '<small>' + d.currency + '</small>';
      var prev = last.prev_close, c = $('bx-ins-chg');
      if (prev) { var ch = last.price - prev, pc = ch / prev * 100;
        c.className = 'bx-ins-chg ' + (ch > 0 ? 'up' : ch < 0 ? 'dn' : 'eq');
        c.textContent = (ch > 0 ? '+' : '') + px(ch) + ' (' + (ch > 0 ? '+' : '') + nf(pc, 2) + '%)'; }
      $('bx-ins-when').textContent = (last.time.length > 10 ? 'Ultima tranzacție: ' : 'Ultima ședință cu tranzacții: ') + dt(last.time);
      $('bx-ins-mlast').innerHTML = px(last.price) + '<small> MDL</small>';
      window.BX_LAST = +last.price; $('bx-ins-alast').textContent = px(last.price);
      if (prev) { $('bx-ins-mchg').innerHTML = '<span class="abs">' + (ch > 0 ? '+' : '') + px(ch) + ' </span>' + (ch > 0 ? '+' : '') + nf(pc, 2) + '%'; }
      $('bx-ins-mchg').className = 'bx-ins-mchg ' + c.className.replace('bx-ins-chg', '');
    } else { $('bx-ins-last').textContent = 'Fără tranzacții'; }
    var stats = [
      ['Deschidere', s && px(s[1])], ['Închidere anterioară', last && last.prev_close && px(last.prev_close)],
      ['Minim – maxim', s && px(s[3]) + ' – ' + px(s[2])],
      ['Volum (acțiuni)', s && nf(s[5])], ['Valoare (MDL)', s && nf(s[6])],
      ['Capitalizare (MDL)', last && nf(Math.round(last.price * INFO.shares))]];
    $('bx-ins-stats').innerHTML = stats.map(function (x) { return '<div><dt>' + x[0] + '</dt><dd>' + (x[1] || '–') + '</dd></div>'; }).join('');
    $('bx-ins-day').textContent = s ? 'Ședința din ' + dt(s[0]).slice(0, 10) : 'Ședința';
    $('bx-ins-ntr').textContent = s ? s[7] : '–';
    // cea mai bună cerere și ofertă
    var q = d.quote;
    if (q) {
      $('bx-ins-bid').textContent = px(q.bid); $('bx-ins-bid').classList.toggle('none', !q.bid); $('bx-ins-ask').classList.toggle('none', !q.ask); $('bx-ins-bidq').textContent = q.bid ? nf(q.bid_qty) + ' acț.' : 'niciun ordin';
      $('bx-ins-ask').textContent = px(q.ask); $('bx-ins-askq').textContent = q.ask ? nf(q.ask_qty) + ' acț.' : 'niciun ordin';
      var tq = +q.bid_qty + +q.ask_qty; $('bx-ins-bkb').style.width = (tq ? q.bid_qty / tq * 100 : 50) + '%'; $('bx-ins-bkb').parentNode.classList.toggle('is-one', !(q.bid && q.ask));
      $('bx-ins-qt').textContent = (q.bid && q.ask ? 'Diferență ' + px(q.ask - q.bid) + ' (' + nf((q.ask - q.bid) / q.ask * 100, 2) + '%) · ' : '')
        + (q.time ? (q.time.length > 10 ? 'actualizat ' : 'ordinele active la ') + dt(q.time) : '');
      if (q.reference) $('bx-ins-ref').textContent = px(q.reference) + ' MDL';
    }
    if (d.sessions) {   // date reale din rapoartele zilnice: totalurile pe ședință, nu tranzacțiile una câte una
      $('bx-ins-trh').textContent = 'Istoricul ședințelor';
      $('bx-ins-trades').parentNode.querySelector('thead').innerHTML = '<tr><th scope="col">Ședința</th><th scope="col">Închidere</th><th scope="col">Variația</th><th scope="col">Volum</th><th scope="col" class="xs-h">Valoare (MDL)</th><th scope="col" class="xs-h">Tranz.</th></tr>';
      $('bx-ins-trades').innerHTML = d.sessions.map(function (r) {
        if (!r[8]) return '<tr class="nt"><td>' + dt(r[0]) + '</td><td colspan="5">fără tranzacții</td></tr>';
        var v = +r[10], cl = v > 0 ? 'up' : v < 0 ? 'dn' : '';
        return '<tr><td>' + dt(r[0]) + '</td><td>' + px(r[4]) + '</td><td class="' + cl + '">' + (v > 0 ? '+' : '') + nf(v, 2) + '%</td><td>' + nf(r[6]) + '</td><td class="xs-h">' + nf(r[7]) + '</td><td class="xs-h">' + r[8] + '</td></tr>'; }).join('');
    } else
    $('bx-ins-trades').innerHTML = d.trades.map(function (t) {
      return '<tr><td>' + dt(t[0]) + '</td><td>' + px(t[1]) + '</td><td>' + nf(t[2]) + '</td><td>' + nf(t[3]) + '</td></tr>'; }).join('')
      || '<tr><td colspan="4">Nicio tranzacție</td></tr>';
    $('bx-ins-gen').textContent = dt(d.generated_at);
    if (!d.test) {
      var tag = document.querySelector('.bx-ins-testtag'); if (tag) tag.style.display = 'none';
      var tn = document.querySelector('.bx-ins-test');
      if (tn) tn.textContent = 'Datele provin din rapoartele zilnice ale ședințelor. Prețurile sunt cele de închidere ale fiecărei ședințe.';
      $('bx-ins-gen').parentNode.innerHTML = 'Sursa: rapoartele zilnice BIMx. Actualizat: ' + dt(d.generated_at) + '.';
    }
    if (d.demo) { var tn = document.querySelector('.bx-ins-test');
      if (tn) tn.insertAdjacentHTML('beforeend', ' <strong>Graficul are și istoric generat pentru demonstrație:</strong> zilele de dinainte de ' + dt(d.demo.before).slice(0, 10) + ' și zilele fără tranzacții nu sunt date reale.'); }
    chart(d);
  }

  function chart(d) {
    var box = $('bx-ins-chart'), tabs = [].slice.call(document.querySelectorAll('.bx-ins-tabs button'));
    var end = d.daily.length ? new Date(d.daily[d.daily.length - 1][0]) : new Date();
    var since = { '1L': 31, '3L': 92, '6L': 183, '1A': 366, 'Tot': 1e5 };
    function series(k) {
      if (k === '1Z') return d.intraday.bars.map(function (b) { return { x: b[0], c: +b[4], v: +b[5], l: dt(d.intraday.day) + ' ' + b[0] }; });
      return d.daily.filter(function (b) { return (end - new Date(b[0])) / 864e5 <= since[k]; })
        .map(function (b) { return { x: b[0], c: +b[4], v: +b[5], l: dt(b[0]) }; });
    }
    tabs.forEach(function (t) {
      if (!series(t.getAttribute('data-k')).length) t.disabled = true;
      t.addEventListener('click', function () { tabs.forEach(function (o) { o.setAttribute('aria-pressed', o === t); }); draw(series(t.getAttribute('data-k'))); });
    });
    var first = tabs.filter(function (t) { return !t.disabled; }).pop() || tabs[0];
    first.setAttribute('aria-pressed', 'true'); draw(series(first.getAttribute('data-k')));
    window.addEventListener('resize', function () { var a = tabs.filter(function (t) { return t.getAttribute('aria-pressed') === 'true'; })[0]; draw(series(a.getAttribute('data-k'))); });

    function draw(p) {
      if (!p.length) { box.innerHTML = '<div class="bx-ins-empty">Nu sunt tranzacții în această perioadă</div>'; return; }
      var W = box.clientWidth, H = box.clientHeight, L = 8, R = 56, T = 12, VB = 56, B = 24, ph = H - T - B - VB;
      var mn = Math.min.apply(null, p.map(function (a) { return a.c; })), mx = Math.max.apply(null, p.map(function (a) { return a.c; }));
      if (mn === mx) { mn -= 1; mx += 1; } var pad = (mx - mn) * .1; mn -= pad; mx += pad;
      var vm = Math.max.apply(null, p.map(function (a) { return a.v; })) || 1;
      var X = function (i) { return L + (p.length === 1 ? (W - L - R) / 2 : i * (W - L - R) / (p.length - 1)); };
      var Y = function (v) { return T + (mx - v) / (mx - mn) * ph; };
      var line = p.map(function (a, i) { return (i ? 'L' : 'M') + X(i).toFixed(1) + ' ' + Y(a.c).toFixed(1); }).join(' ');
      var col = '#1DB0F0';   // culoarea BIMx, indiferent de direcție
      var g = '', k;
      for (k = 0; k <= 4; k++) { var v = mn + (mx - mn) * k / 4, y = Y(v);
        g += '<line x1="' + L + '" x2="' + (W - R) + '" y1="' + y + '" y2="' + y + '" stroke="#EEF0F5"/><text x="' + (W - R + 8) + '" y="' + (y + 4) + '" font-size="11" fill="#4A5080">' + px(v) + '</text>'; }
      var bw = Math.max(2, Math.min(18, (W - L - R) / p.length * .6)), vb = '';
      p.forEach(function (a, i) { var h = a.v / vm * (VB - 8); vb += '<rect x="' + (X(i) - bw / 2) + '" y="' + (H - B - h) + '" width="' + bw + '" height="' + h + '" rx="1.5" fill="#C9D3EA"/>'; });
      var lab = '', step = Math.max(1, Math.ceil(p.length / 6));
      var long = p[0].x.length > 5 && (new Date(p[p.length - 1].x) - new Date(p[0].x)) / 864e5 > 200;   // peste ~7 luni: luna.anul
      p.forEach(function (a, i) { var keep = i === p.length - 1 || (i % step === 0 && X(p.length - 1) - X(i) > 44); if (keep) lab += '<text x="' + X(i) + '" y="' + (H - 6) + '" font-size="11" fill="#4A5080" text-anchor="middle">' + (a.x.length <= 5 ? a.x : long ? a.x.slice(5, 7) + '.' + a.x.slice(0, 4) : a.x.slice(8, 10) + '.' + a.x.slice(5, 7)) + '</text>'; });
      var area = p.length > 1 ? '<path d="' + line + ' L' + X(p.length - 1) + ' ' + (T + ph) + ' L' + X(0) + ' ' + (T + ph) + 'Z" fill="url(#bx-ins-g)"/>' : '';
      var dots = p.length < 40 ? p.map(function (a, i) { return '<circle cx="' + X(i) + '" cy="' + Y(a.c) + '" r="3" fill="#fff" stroke="' + col + '" stroke-width="2"/>'; }).join('') : '';
      box.innerHTML = '<svg role="img" aria-label="Evoluția prețului ' + INFO.sym + '" viewBox="0 0 ' + W + ' ' + H + '"><defs><linearGradient id="bx-ins-g" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="' + col + '" stop-opacity=".18"/><stop offset="1" stop-color="' + col + '" stop-opacity="0"/></linearGradient></defs>'
        + g + vb + area + '<path d="' + line + '" fill="none" stroke="' + col + '" stroke-width="2" stroke-linejoin="round"/>' + dots + lab
        + '<line id="bx-ins-x" y1="' + T + '" y2="' + (H - B) + '" stroke="#141A4F" stroke-dasharray="3 3" visibility="hidden"/></svg><div class="bx-ins-tip" hidden></div>';
      var svg = box.querySelector('svg'), tip = box.querySelector('.bx-ins-tip'), xl = box.querySelector('#bx-ins-x');
      function at(e) { var r = svg.getBoundingClientRect(), x = (e.touches ? e.touches[0].clientX : e.clientX) - r.left, i = 0, b = 1e9;
        p.forEach(function (a, j) { var dd = Math.abs(X(j) - x); if (dd < b) { b = dd; i = j; } });
        var a = p[i]; xl.setAttribute('x1', X(i)); xl.setAttribute('x2', X(i)); xl.setAttribute('visibility', 'visible');
        tip.hidden = false; tip.style.left = Math.min(Math.max(X(i), 70), W - 70) + 'px'; tip.style.top = (Y(a.c) - 10) + 'px';
        tip.innerHTML = '<b>' + px(a.c) + ' MDL</b><br>' + a.l + ' · vol. ' + nf(a.v); }
      svg.addEventListener('mousemove', at); svg.addEventListener('touchstart', at, { passive: true });
      svg.addEventListener('mouseleave', function () { tip.hidden = true; xl.setAttribute('visibility', 'hidden'); });
    }
  }
})();
"""


def ints_block():
    """Intermediarii admiși, din pagina Lista societăților (aceeași limbă): nume, site și buton de apel."""
    from sitegen.intermediari import read, quick
    title, items = read(LANGS[LANG])
    rows = []
    for it in items:
        web, tel = quick(it, LANG, "bx-ins-int")
        if tel:   # pe telefon butonul scrie „Sunați” (numărul rămâne pentru cititoarele de ecran); pe desktop, numărul
            tel = tel.replace('class="bx-ins-int-tel"', f'class="bx-ins-int-tel" aria-label="{t("Sunați")} {it["phone"]}"', 1)
            tel = tel.replace(f'<span>{it["phone"]}</span>', f'<span class="bx-ins-int-num">{it["phone"]}</span><span class="bx-ins-int-call" aria-hidden="true">{t("Sunați")}</span>', 1)
        rows.append(f'<li><span class="bx-ins-intid"><b>{it["name"]}</b>{web}</span>{tel}</li>')
    return (f'<div class="bx-ins-ints"><h3 class="bx-ins-intsh">{title}</h3><ul>' + "".join(rows) + '</ul>'
            f'<a class="bxd-btn bx-ins-intsall" href="../lista-societatilor/">{t("Detalii despre intermediari →")}</a></div>')


def page():
    pre = LANGS[LANG]
    s = (DIST / pre / "rapoarte/index.html").read_text(encoding="utf-8")
    info = INFO
    up = "../" * pre.count("/")   # de la /en/rapoarte/ până la rădăcină: imaginile și datele sunt o singură dată, la rădăcină
    title = f"{info['symbol']} – {t(info['name'])}"
    s = re.sub(r"<title>[^<]*</title>", f"<title>{html.escape(title)} – BIMx</title>", s, count=1)
    # descrierea și titlul pentru Google și distribuire (altfel rămân cele ale paginii Rapoarte)
    desc = html.escape(META_DESC[LANG].format(sym=info["symbol"], name=t(info["name"])), quote=True)
    share = html.escape(title, quote=True) + " – BIMx"
    for attr, value in (('name="description"', desc), ('property="og:description"', desc), ('name="twitter:description"', desc),
                        ('property="og:title"', share), ('name="twitter:title"', share),
                        ('property="og:url"', f'https://bimx.md/{pre}cotatii/{info["symbol"].lower()}/')):
        s, n = re.subn(rf'(<meta {attr} content=")[^"]*(")', lambda m: m.group(1) + value + m.group(2), s, count=1)
        if n != 1:
            raise ValueError(f"instrument_proto.py: lipsește <meta {attr}> din pagina Rapoarte")
    s = re.sub(r'(<div class="page_description">)[\s\S]*?(</div>)', lambda m: f"{m.group(1)}<p>{desc}</p>{m.group(2)}", s, count=1)
    s = s.replace("</head>", f"<style>{CSS}</style>\n</head>", 1)
    # antetul paginii: firul de navigare și titlul
    # Acasă › Piață › Cotații › SIMBOL; săgeata e aceeași iconiță ca în restul firului
    sep = re.search(r'<li aria-hidden="true">\s*<svg.*?</svg>\s*</li>', s, re.S).group(0)
    s = re.sub(r'<li><span aria-current="page">[^<]*</span></li>',
               lambda m: '<li><a href="../cotatii/">' + t("Cotații") + '</a></li>\n' + sep
               + f'\n<li><span aria-current="page">{info["symbol"]}</span></li>', s, count=1)
    s = re.sub(r'(<h1 class="page_title">)[^<]*(</h1>)', r"\g<1>" + info["symbol"] + r"\g<2>", s, count=1)
    s = re.sub(r'(<div class="page_description">\s*<p[^>]*>)[^<]*(</p>)', r"\g<1>" + t(info["name"]) + r"\g<2>", s, count=1)
    cap = t(f"{info['shares']:,}".replace(",", "."))
    DONE.setdefault(LANG, set()).update({t(info['nominal']), t(info['capital']), t(info['kind'])} if LANG != "ro" else set())
    body = f"""
<div class="bxd bx-ins" id="bx-ins" data-src="../{up}date/instrumente/{info['symbol']}.json" data-info='{{"shares":{info["shares"]},"sym":"{info['symbol']}"}}'>
<div class="container">
<section id="sumar" aria-label="Sumar">
<header class="bx-ins-head">
<div class="bx-ins-main">
<div class="bx-ins-id"><span class="bx-ins-logo"><img src="../{up}{info['logo']}" alt="{info['logo_alt']}"></span><div>
<p class="bx-ins-kick">{info['symbol']}<span class="bx-ins-kmk"> · Piața Reglementată</span> · BIMx</p>
<h1 class="bx-ins-title"><!--NAME--></h1></div></div>
<div class="bx-ins-pxl"><span class="bx-ins-last" id="bx-ins-last">…</span><span class="bx-ins-chg eq" id="bx-ins-chg"></span></div>
<div class="bx-ins-when" id="bx-ins-when"></div>
</div>
<div class="bx-ins-acts">
<a class="bxd-btn bx-ins-how" href="#cum-cumpar"><!--HOWBTN--> →</a>
<div class="bx-ins-pop"><button type="button" class="bx-ins-act" id="bx-ins-alert" aria-expanded="false" aria-controls="bx-ins-alertbox"><svg class="ic-off" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13.5 3.2A6 6 0 0 0 6 9c0 7-3 9-3 9h18s-1.2-.8-2.1-3.5"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/><path d="M18 3v6M15 6h6"/></svg><svg class="ic-on" width="18" height="18" viewBox="0 0 24 24" fill="currentColor" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0" fill="none"/></svg><span id="bx-ins-alabel">Alertă</span></button>
<div class="bx-ins-popbox" id="bx-ins-alertbox" hidden><p class="bx-ins-poph">Alertă de preț pentru {info['symbol']}</p>
<div class="bx-ins-astat" id="bx-ins-astat" hidden><span id="bx-ins-astxt"></span><button type="button" id="bx-ins-adel">Șterge</button></div>
<p class="bx-ins-alast">Ultimul preț: <b id="bx-ins-alast">–</b> MDL</p>
<label class="bx-ins-lbl" for="bx-ins-adir">Anunță-mă când prețul</label>
<span class="bx-ins-sel"><select id="bx-ins-adir"><option value="up">urcă peste</option><option value="dn">coboară sub</option></select><svg width="12" height="12" viewBox="0 0 12 12" fill="none" aria-hidden="true"><path d="M3 4.5 6 7.5l3-3" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg></span>
<div class="bx-ins-arow"><span class="bx-ins-num"><input id="bx-ins-aval" type="number" inputmode="decimal" min="0" step="1" aria-label="Prețul, în MDL"><span class="bx-ins-step"><button type="button" data-d="1" aria-label="Mărește prețul"><svg width="12" height="12" viewBox="0 0 12 12" fill="none" aria-hidden="true"><path d="M3 7.5 6 4.5l3 3" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg></button><button type="button" data-d="-1" aria-label="Micșorează prețul"><svg width="12" height="12" viewBox="0 0 12 12" fill="none" aria-hidden="true"><path d="M3 4.5 6 7.5l3-3" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg></button></span></span><span>MDL</span></div>
<button type="button" class="bx-ins-asave" id="bx-ins-asave">Salvează alerta</button>
<p class="bx-ins-note" id="bx-ins-amsg">Prototip: alerta se păstrează doar în acest browser. Notificările prin e-mail sau Telegram vor funcționa după conectarea la datele ARENA.</p></div></div>
<button type="button" class="bx-ins-act" id="bx-ins-watch" aria-pressed="false"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" aria-hidden="true"><path d="m12 2.8 2.8 5.8 6.3.9-4.6 4.4 1.1 6.3L12 17.2l-5.6 3 1.1-6.3L2.9 9.5l6.3-.9z"/></svg><span>Urmărește</span></button>
<div class="bx-ins-pop"><button type="button" class="bx-ins-act" id="bx-ins-share" aria-expanded="false" aria-controls="bx-ins-sharebox"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="m8.6 13.5 6.8 4M15.4 6.5l-6.8 4"/></svg><span>Distribuie</span></button><div class="bx-ins-popbox bx-ins-sharebox" id="bx-ins-sharebox" hidden><p class="bx-ins-poph">Distribuie pagina</p><div class="bx-ins-slink"><input id="bx-ins-surl" type="text" readonly aria-label="Linkul paginii"><button type="button" id="bx-ins-scopy">Copiază</button></div><ul class="bx-ins-soc"><li><a data-net="fb" target="_blank" rel="noopener"><span class="bx-ins-sico" style="background:#1877F2"><svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true"><path fill="#fff" d="M13.5 21v-7.5h2.5l.4-3h-2.9V8.6c0-.9.3-1.5 1.5-1.5h1.5V4.4c-.3 0-1.2-.1-2.2-.1-2.2 0-3.7 1.3-3.7 3.8v2.4H8v3h2.6V21z"/></svg></span><span>Facebook</span><span class="screen-reader-text"> (se deschide într-o filă nouă)</span></a></li><li><a data-net="wa" target="_blank" rel="noopener"><span class="bx-ins-sico" style="background:#25D366"><svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="#fff" stroke-width="1.7" stroke-linejoin="round" d="M12 3.6a8.4 8.4 0 0 0-7.2 12.7L3.7 20.3l4.1-1.1A8.4 8.4 0 1 0 12 3.6z"/><path fill="#fff" d="M9.1 8.4c.2-.4.5-.4.7-.4h.5c.2 0 .4 0 .5.4l.7 1.6c.1.2 0 .4-.1.6l-.5.6c.4.9 1.3 1.8 2.2 2.2l.6-.5c.2-.2.4-.2.6-.1l1.6.7c.3.1.4.3.4.5v.5c0 .2 0 .5-.4.7-.5.3-1.2.5-2 .3-2.3-.6-4.2-2.5-4.8-4.8-.2-.8 0-1.6.3-2z"/></svg></span><span>WhatsApp</span><span class="screen-reader-text"> (se deschide într-o filă nouă)</span></a></li><li><a data-net="tg" target="_blank" rel="noopener"><span class="bx-ins-sico" style="background:#229ED9"><svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true"><path fill="#fff" d="M20 5 3.8 11.3c-.9.4-.9 1 0 1.2l4.1 1.3 1.6 4.8c.2.5.4.6.8.6.3 0 .5-.1.7-.3l2-2 4.2 3.1c.8.4 1.3.2 1.5-.7L21.4 6.2c.3-1.2-.5-1.7-1.4-1.2zM9.4 13.4l7.8-4.9c.4-.2.7-.1.4.2l-6.4 5.8-.3 2.9z"/></svg></span><span>Telegram</span><span class="screen-reader-text"> (se deschide într-o filă nouă)</span></a></li><li><a data-net="x" target="_blank" rel="noopener"><span class="bx-ins-sico" style="background:#000000"><svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true"><path fill="#fff" d="M17.2 4h2.8l-6.1 7 7.2 9h-5.6l-4.4-5.7L6 20H3.2l6.5-7.4L2.8 4h5.7l4 5.2zm-1 14.4h1.5L7.8 5.5H6.2z"/></svg></span><span>X</span><span class="screen-reader-text"> (se deschide într-o filă nouă)</span></a></li><li><a data-net="in" target="_blank" rel="noopener"><span class="bx-ins-sico" style="background:#0A66C2"><svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true"><path fill="#fff" d="M6.9 9.5H4V20h2.9zM5.5 4.5a1.7 1.7 0 1 0 0 3.4 1.7 1.7 0 0 0 0-3.4zM20 20v-5.8c0-3-1.6-4.9-4.1-4.9-1.3 0-2.3.7-2.8 1.4V9.5h-2.8V20h2.9v-5.4c0-1.4.6-2.4 1.8-2.4s1.8 1 1.8 2.4V20z"/></svg></span><span>LinkedIn</span><span class="screen-reader-text"> (se deschide într-o filă nouă)</span></a></li><li><a data-net="em" target="_blank" rel="noopener"><span class="bx-ins-sico" style="background:#1A1F70"><svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="#fff" stroke-width="1.7" stroke-linejoin="round" d="M4 6.5h16v11H4z"/><path fill="none" stroke="#fff" stroke-width="1.7" stroke-linejoin="round" d="m4 7 8 6 8-6"/></svg></span><span>E-mail</span><span class="screen-reader-text"> (se deschide într-o filă nouă)</span></a></li></ul></div></div>

</div>
</header>
</section>
</div>
<nav class="bxd-subnav" aria-label="Secțiunile paginii"><div class="container bx-ins-mini" aria-hidden="true">
<span class="bx-ins-mlogo"><img src="../{up}{info['logo']}" alt=""></span><span class="bx-ins-mtx"><b class="bx-ins-msym">{info['symbol']}</b><span class="bx-ins-mrow">
<span class="bx-ins-mpx" id="bx-ins-mlast"></span><span class="bx-ins-mchg" id="bx-ins-mchg"></span></span></span>
<span class="bx-ins-micons"><button type="button" tabindex="-1" data-for="bx-ins-alert" title="Alertă" class="bx-ins-ma"><svg class="ic-off" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13.5 3.2A6 6 0 0 0 6 9c0 7-3 9-3 9h18s-1.2-.8-2.1-3.5"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/><path d="M18 3v6M15 6h6"/></svg><svg class="ic-on" width="18" height="18" viewBox="0 0 24 24" fill="currentColor" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0" fill="none"/></svg></button><button type="button" tabindex="-1" data-for="bx-ins-watch" title="Urmărește" class="bx-ins-mw"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" aria-hidden="true"><path d="m12 2.8 2.8 5.8 6.3.9-4.6 4.4 1.1 6.3L12 17.2l-5.6 3 1.1-6.3L2.9 9.5l6.3-.9z"/></svg></button><button type="button" tabindex="-1" data-for="bx-ins-share" title="Distribuie"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="m8.6 13.5 6.8 4M15.4 6.5l-6.8 4"/></svg></button></span>
</div><div class="container bxd-subnav-in"><div class="bxd-subnav-links"><a href="#sumar">Sumar</a><a href="#tranzactionare">Tranzacționare</a><a href="#emitent">Emitent</a><a href="#financiar">Informații financiare</a><a href="#documente">Documente</a><a href="#stiri">Știri</a><a href="#cum-cumpar">Cum cumpăr</a></div><a class="bxd-btn bxd-btn-sm" href="#cum-cumpar"><!--HOWBTN--></a></div></nav>
<div class="container">

<div class="bx-ins-top">
<section class="bx-ins-chartbox" aria-label="Evoluția prețului">
<div class="bx-ins-chart" id="bx-ins-chart"></div>
<div class="bx-ins-ch-bot"><div class="bx-ins-tabs" role="group" aria-label="Perioada"><button type="button" data-k="1Z">1Z</button><button type="button" data-k="1L">1L</button><button type="button" data-k="3L">3L</button><button type="button" data-k="6L">6L</button><button type="button" data-k="1A">1A</button><button type="button" data-k="Tot">Tot</button></div>
<span class="bx-ins-note">Preț de închidere și volum</span></div>
</section>
<aside class="bx-ins-side" aria-label="Date de piață">
<div class="bx-ins-bk">
<div class="bx-ins-bkr"><div><span class="bx-ins-bkl">Cumpărare</span><b class="bid" id="bx-ins-bid">–</b><small id="bx-ins-bidq"></small></div>
<div class="ar"><span class="bx-ins-bkl">Vânzare</span><b class="ask" id="bx-ins-ask">–</b><small id="bx-ins-askq"></small></div></div>
<div class="bx-ins-bkbar" aria-hidden="true"><span class="b" id="bx-ins-bkb"></span><span class="a"></span></div>
<p class="bx-ins-note" id="bx-ins-qt"></p>
</div>
<h2 id="bx-ins-day">Ședința</h2>
<dl class="bx-ins-stats" id="bx-ins-stats"></dl>
</aside>
</div>

<section id="tranzactionare" class="bx-ins-part" aria-labelledby="tranzactionare-h">
<h2 class="bx-ins-ph" id="tranzactionare-h">Tranzacționare</h2>
<div class="bx-ins-grid bx-ins-grid2">
<section class="bx-ins-card"><h3 id="bx-ins-trh">Ultimele tranzacții</h3>
<div class="bx-ins-trw"><table class="bx-ins-tr"><thead><tr><th scope="col">Data și ora</th><th scope="col">Preț</th><th scope="col">Cantitate</th><th scope="col">Valoare (MDL)</th></tr></thead><tbody id="bx-ins-trades"></tbody></table></div>
<p class="bx-ins-note"><a href="./#rapoarte-zilnice">Rapoartele zilnice și ordinele active →</a></p></section>
<section class="bx-ins-card"><h3>Informații emisiune</h3>
<dl class="bx-ins-info bx-ins-info1 bx-ins-infoe">
<div><dt>Număr total acțiuni</dt><dd>{cap}</dd></div>
<div><dt>Valoarea nominală</dt><dd>{t(info['nominal'])}</dd></div>
<div><dt>Capital social</dt><dd>{t(info['capital'])}</dd></div>
<div><dt>Data start tranzacționare</dt><dd>{info['first_trade']}</dd></div>
<div><dt>Admis din</dt><dd>{info['admitted']}</dd></div>
<div><dt>Cod ISIN</dt><dd>{info['isin']}</dd></div>
<div><dt>Instrument</dt><dd>{t(info['kind'])}</dd></div>
<div><dt>Piața · moneda</dt><dd>Piața Reglementată · MDL</dd></div>
<div><dt>Preț de referință</dt><dd id="bx-ins-ref">–</dd></div>
<div><dt>Tranzacții (ultima ședință)</dt><dd id="bx-ins-ntr">–</dd></div>
</dl></section>
</div>
</section>

<section id="emitent" class="bx-ins-part" aria-labelledby="emitent-h">
<h2 class="bx-ins-ph" id="emitent-h">Emitent</h2>
<!--ISS-->
</section>

<section id="financiar" class="bx-ins-part" aria-labelledby="financiar-h">
<h2 class="bx-ins-ph" id="financiar-h">Informații financiare</h2>
<!--FIN-->
</section>

<div class="bx-ins-pair">
<section id="documente" class="bx-ins-part bx-iss" aria-labelledby="documente-h">
<h2 class="bx-ins-ph" id="documente-h">Documente</h2>
<div class="bx-ins-card"><!--DOCS--></div>
</section>

<section id="stiri" class="bx-ins-part" aria-labelledby="stiri-h">
<h2 class="bx-ins-ph" id="stiri-h">Știri și comunicate</h2>
<div class="bx-ins-card"><ul class="bx-ins-news"><!--NEWS--></ul></div>
</section>
</div>

<section id="cum-cumpar" class="bx-ins-part" aria-labelledby="cum-cumpar-h">
<h2 class="bx-ins-ph" id="cum-cumpar-h"><!--HOWH--></h2>
<div class="bx-ins-card bx-ins-howc">
<ol class="bx-ins-steps">
<li><b>Alegeți un intermediar licențiat</b><span>Acțiunile se cumpără și se vând doar prin intermediarii admiși la BIMx.</span></li>
<li><b>Deschideți un cont</b><span>Intermediarul vă deschide un cont de instrumente financiare.</span></li>
<li><b>Transmiteți ordinul</b><span>Indicați simbolul, codul ISIN, cantitatea și prețul.</span><span class="bx-ins-ids"><span>Simbol</span> <code><!--SYM--></code> <span>Cod ISIN</span> <code><!--ISIN--></code></span></li>
</ol>
<!--INTS-->
<p class="bx-ins-note">BIMx nu oferă recomandări de investiții. Tranzacțiile se fac doar prin intermediari licențiați.</p>
</div>
</section>

<p class="bx-ins-test">Datele provin din rapoartele zilnice ale ședințelor. Prețurile sunt cele de închidere ale fiecărei ședințe.</p>
<p class="bx-ins-src">Sursa: rapoartele zilnice BIMx. Actualizat: <span id="bx-ins-gen">…</span>.</p>
<div class="bxd-mcta bx-ins-mcta"><a class="bxd-btn" href="#cum-cumpar"><!--HOWBTN--></a></div>
</div></div>
<!--JS-->
"""
    # textele fixe ale paginii se traduc; blocurile deja în limba paginii (fișa emitentului, documentele, știrile) intră după
    blocks = {"<!--ISS-->": issuer_block(), "<!--FIN-->": fin_block(), "<!--DOCS-->": docs_block(), "<!--NEWS-->": news_block(),
              "<!--NAME-->": title_html(t(info['name'])), "<!--SYM-->": info['symbol'], "<!--ISIN-->": info['isin'],
              "<!--HOWBTN-->": t("Cum cumpăr {sym}").replace("{sym}", info['symbol']),
              "<!--HOWH-->": t("Cum cumpăr acțiuni {sym}").replace("{sym}", info['symbol']), "<!--INTS-->": ints_block()}
    body = localize_html(body)
    for k, v in blocks.items():
        body = body.replace(k, v)
    body = body.replace("<!--JS-->", "<script>" + localize_js(JS) + "</script>")
    # tot ce e între antetul paginii și sfârșitul lui <main> se înlocuiește cu pagina instrumentului
    a = s.index('<div class="bxd bx-rep">')
    b = s.index("</main>")
    seg = s[a:b]
    k = seg.index("<script>\n(function () {\n  var root = document.querySelector('.bxd');")
    subnav_js = seg[k:seg.index("</script>", k) + len("</script>")]
    # sus de tot (deasupra primei secțiuni) „Sumar” rămâne activ, ca să fie clar unde ești
    subnav_js = subnav_js.replace("    if (best === active) return;", "    if (!best) best = links[0];\n    if (best === active) return;", 1)
    assert "if (!best) best = links[0];" in subnav_js
    s = s[:a] + body + subnav_js + "\n</div><!-- container_fluid -->\n" + s[b:]
    # pagina stă cu un nivel mai adânc decât /rapoarte/: linkurile relative urcă un nivel în plus
    # (fără <base>, ca ancorele #emitent etc. să rămână pe pagina asta)
    s = re.sub(r"""\b(href|src|data-src)=(["'])\.\./""", r"\1=\2../../", s)
    s = re.sub(r"""\bsrcset=(["'])(.*?)\1""", lambda m: "srcset=" + m.group(1) + m.group(2).replace("../", "../../") + m.group(1), s)
    s = s.replace('"../wp-content/themes/victor/assets/js/polyfills.js"', '"../../wp-content/themes/victor/assets/js/polyfills.js"')
    # linkurile paginii Rapoarte spre ea însăși (meniul, „Ultimul raport” din bara de sus, legătura din Tranzacționare) duc la Rapoarte;
    # cele cu hreflang (butonul de limbă, limba curentă) rămân pe pagina instrumentului
    s = re.sub(r'<a href="(?:\./|index\.html)(#[^"]*)?"(?![^>]*\bhreflang=)', lambda m: f'<a href="../../rapoarte/index.html{m.group(1) or ""}"', s)
    s = re.sub(r'(<a class="[^"]*" href=")(?:\./|index\.html)(#[^"]*)?"', lambda m: f'{m.group(1)}../../rapoarte/index.html{m.group(2) or ""}"', s)
    # în meniu e activ „Cotații”, nu „Rapoarte proprii BIMx”
    s, n = re.subn(r'<li class="menu-item current-menu-item">(<a href="../../rapoarte/index\.html")(?: aria-current="page")?', r'<li class="menu-item">\1', s)
    s, k = re.subn(r'<li class="menu-item">(<a href="../../cotatii/(?:index\.html)?")', r'<li class="menu-item current-menu-item">\1', s)
    if (n, k) != (1, 1):
        raise ValueError(f"instrument_proto.py: meniul s-a schimbat (Rapoarte activ: {n}, Cotații: {k})")
    s = s.replace(f'href="https://bimx.md/{pre}rapoarte/"', f'href="https://bimx.md/{pre}cotatii/{info["symbol"].lower()}/"')
    # butonul de limbă: aceeași pagină de instrument în cealaltă limbă
    s = re.sub(r'(<a href="[^"]*?)rapoarte/(?:index\.html)?("[^>]*\bhreflang=)', lambda m: m.group(1) + f'cotatii/{info["symbol"].lower()}/' + m.group(2), s)
    s = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*"\s*/?>\n?', "", s)
    return s


def build_pages(symbols=None):
    """Paginile instrumentelor (/cotatii/<simbol>/), din pagina Rapoarte deja construită; rulat de tools/build.py."""
    symbols = symbols or sorted(p.stem for p in (Path(__file__).resolve().parent / "emitenti").glob("*.json"))
    global LANG
    for lang, pre in LANGS.items():
        LANG = lang
        for symbol in symbols:
            load(symbol)
            out = DIST / pre / f"cotatii/{symbol.lower()}/index.html"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(page(), encoding="utf-8")
    LANG = "ro"
    if MISSING:
        raise SystemExit("Fără traducere în tools/instrument_traduceri.json (" + str(len(MISSING)) + "):\n  " + "\n  ".join(sorted(MISSING)))
    return symbols


def main():
    for symbol in build_pages(sys.argv[1:] or None):
        print(f"ok dist/cotatii/{symbol.lower()}/index.html")


if __name__ == "__main__":
    main()
