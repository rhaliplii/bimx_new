"""Intermediarii admiși la BIMx: o singură sursă, pagina Lista societăților (în fiecare limbă, deja construită în dist/).

- enhance(): pe Lista societăților, telefonul (buton de apel) și site-ul apar direct în rândul închis al fiecărui
  intermediar; detaliile complete rămân în acordeon.
- read(pre): numele, telefonul și site-ul fiecărui intermediar, pentru paginile instrumentelor (/cotatii/<simbol>/).
"""
import html
import re
from pathlib import Path

DIST = Path(__file__).resolve().parent.parent.parent / "dist"
LANGS = {"ro": "", "en": "en/", "ru": "ru/", "uk": "uk/"}
PHONE_ICON = ('<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
              'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 '
              '19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 '
              '1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 '
              '1.7 2z"/></svg>')
DETAILS = re.compile(r'<details class="bx-int">(.*?)</details>', re.S)
NEW_TAB = {"ro": " (se deschide într-o filă nouă)", "en": " (opens in a new tab)",
           "ru": " (откроется в новой вкладке)", "uk": " (відкриється в новій вкладці)"}


def _page(pre):
    return DIST / pre / "lista-societatilor" / "index.html"


def _parse(block):
    name = re.search(r'<span class="bx-int-name">(.*?)</span>', block, re.S).group(1)
    tel = re.search(r'<a href="(tel:[^"]+)">([^<]+)</a>', block)
    web = re.search(r'<a href="(https?://[^"]+)" target="_blank"', block)
    return {"name": name,
            "tel": tel.group(1) if tel else None, "phone": tel.group(2) if tel else None,
            "web": web.group(1) if web else None,
            "host": re.sub(r"^https?://(www\.)?", "", web.group(1)).rstrip("/") if web else None}


def read(pre=""):
    """Lista intermediarilor din pagina Lista societăților deja construită: titlul secțiunii și fiecare intermediar."""
    s = _page(pre).read_text(encoding="utf-8")
    box = s[s.index('class="item bx-int-list"'):]
    title = re.search(r"<h4>(.*?)</h4>", box, re.S).group(1).strip()
    return title, [_parse(m.group(1)) for m in DETAILS.finditer(box)]


def quick(it, lang, cls="bx-int"):
    """Site-ul (sub nume) și butonul de apel ale unui intermediar."""
    web = (f'<a class="{cls}-web" href="{it["web"]}" target="_blank" rel="noopener">{html.escape(it["host"])} ↗'
           f'<span class="screen-reader-text">{NEW_TAB[lang]}</span></a>') if it["web"] else ""
    tel = f'<a class="{cls}-tel" href="{it["tel"]}">{PHONE_ICON}<span>{it["phone"]}</span></a>' if it["tel"] else ""
    return web, tel


def enhance():
    """Pe Lista societăților: site-ul sub nume și butonul de apel în rândul închis al fiecărui intermediar."""
    done = 0
    for lang, pre in LANGS.items():
        p = _page(pre)
        if not p.exists():
            continue
        s = p.read_text(encoding="utf-8")
        if "bx-int-tel" in s:
            continue

        def one(m):
            it = _parse(m.group(1))
            web, tel = quick(it, lang)
            body = m.group(1)
            body = body.replace(f'<span class="bx-int-name">{it["name"]}</span>',
                                f'<span class="bx-int-id"><span class="bx-int-name">{it["name"]}</span>{web}</span>', 1)
            body = body.replace('<span class="bx-int-chev"', tel + '<span class="bx-int-chev"', 1)
            return '<details class="bx-int">' + body + "</details>"

        s2 = DETAILS.sub(one, s)
        if s2 != s:
            p.write_text(s2, encoding="utf-8")
            done += 1
    return done
