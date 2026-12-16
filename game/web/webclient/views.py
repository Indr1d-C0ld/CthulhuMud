"""
Il client web nella lingua del sito (vedi web/lingua_web.py).

- Chi ha gia' fatto l'accesso al sito entra in gioco da solo (login
  condiviso di Evennia) e gioca nella lingua del suo account. Se
  l'account non ha mai scelto una lingua e il giocatore ha scelto
  l'inglese sul sito, l'account adotta l'inglese qui, prima del login.
- Chi non ha fatto l'accesso vede la schermata d'ingresso: se il sito e'
  in inglese, il client manda da solo LANGUAGE ENGLISH (plugin
  web/static/webclient/js/plugins/cthulhu_lingua.js).
"""

from evennia.web.webclient.views import webclient as webclient_evennia

from web.lingua_web import adotta_lingua_se_manca


def webclient(request):
    utente = getattr(request, "user", None)
    if utente is not None and utente.is_authenticated:
        adotta_lingua_se_manca(utente, request)
    return webclient_evennia(request)
