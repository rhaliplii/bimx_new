"""Abonarea la newsletterul BIMx: formularul trimite adresa direct în lista BIMx din Mailchimp („Embedded form”).

Din codul Mailchimp se folosesc doar adresa de trimitere și câmpul ascuns împotriva roboților; scripturile și stilurile
lor nu se încarcă. Adresa e publică (nu e o cheie secretă). După trimitere se deschide pagina Mailchimp, într-o filă nouă.
"""
ACTION = "https://bimx.us3.list-manage.com/subscribe/post?u=a580d8b049f95ede47c54b7eb&amp;id=2dbe0f0eb1&amp;f_id=0069b1e3f0"
TRAP = "b_a580d8b049f95ede47c54b7eb_2dbe0f0eb1"       # rămâne gol; roboții îl completează și sunt respinși de Mailchimp

T = {
    "ro": {"h": "Newsletter BIMx", "p": "Noutățile BIMx, direct pe email.", "email": "Adresa de email", "btn": "Abonează-mă",
           "ok": "Sunt de acord să primesc newsletterul BIMx pe email.", "privacy": "Politica de confidențialitate", "tab": "se deschide într-o filă nouă"},
    "en": {"h": "BIMx newsletter", "p": "BIMx news, straight to your inbox.", "email": "Email address", "btn": "Subscribe",
           "ok": "I agree to receive the BIMx newsletter by email.", "privacy": "Privacy policy", "tab": "opens in a new tab"},
    "ru": {"h": "Рассылка BIMx", "p": "Новости BIMx прямо на вашу почту.", "email": "Адрес эл. почты", "btn": "Подписаться",
           "ok": "Я согласен(-на) получать рассылку BIMx по электронной почте.", "privacy": "Политика конфиденциальности", "tab": "откроется в новой вкладке"},
    "uk": {"h": "Розсилка BIMx", "p": "Новини BIMx просто на вашу пошту.", "email": "Адреса ел. пошти", "btn": "Підписатися",
           "ok": "Я погоджуюся отримувати розсилку BIMx електронною поштою.", "privacy": "Політика конфіденційності", "tab": "відкриється в новій вкладці"},
}


def block(pg, place):
    """place: „footer” (banda din subsol) sau „news” (cartela din Noutăți)."""
    t = T[pg.lang]
    k = f"bx-nl-{place}"
    return (f'<section class="bx-nl bx-nl-{place}" aria-labelledby="{k}-h"><div class="bx-nl-t"><h2 id="{k}-h">{t["h"]}</h2><p>{t["p"]}</p></div>'
            f'<form class="bx-nl-form" action="{ACTION}" method="post" target="_blank" rel="noopener">'
            f'<div class="bx-nl-row"><label class="screen-reader-text" for="{k}-e">{t["email"]}</label>'
            f'<input type="email" name="EMAIL" id="{k}-e" placeholder="{t["email"]}" autocomplete="email" required>'
            f'<button type="submit" name="subscribe">{t["btn"]}<span class="screen-reader-text"> ({t["tab"]})</span></button></div>'
            f'<div class="bx-nl-trap" aria-hidden="true"><input type="text" name="{TRAP}" tabindex="-1" autocomplete="off" value=""></div>'
            f'<div class="bx-nl-ok"><input type="checkbox" id="{k}-ok" required><p><label for="{k}-ok">{t["ok"]}</label> '
            f'<a href="{pg.link("politica-de-confidentialitate/index.html")}">{t["privacy"]}</a></p></div></form></section>')
