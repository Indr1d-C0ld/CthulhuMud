"""
Il login del sito (e di /admin/ di Django) con le stesse protezioni del
telnet.

PERCHE' ESISTE (audit del 15 dicembre 2026, voci SIS-1 e SIS-2)
----------------------------------------------------------------
In Evennia 6.1 il modulo di login del sito passa direttamente dal backend
di Django (`CaseInsensitiveModelBackend`) e non da
`Account.authenticate()`: niente limite ai tentativi, niente controllo dei
ban, niente registro di sicurezza. Provato dal vivo: 12 password
sbagliate per `admin` tutte valutate, e al tredicesimo tentativo l'accesso
riusciva; un account bandito entrava dal sito e da li' nel client web.

Questo backend aggiunge, solo alle richieste che arrivano dal sito:
- il limite ai tentativi di Evennia (`LOGIN_THROTTLE`, lo stesso oggetto
  usato da CONNECT, quindi i fallimenti del telnet e del sito si sommano
  per lo stesso indirizzo);
- il controllo dei ban (world/ban.py), per nome e per indirizzo;
- le righe del registro di sicurezza, come per il telnet.

L'indirizzo e' quello del browser, ricavato da X-Forwarded-For solo se la
richiesta arriva da Apache (settings.UPSTREAM_IPS, predefinito 127.0.0.1):
vedi evennia.utils.ip_from_request.

Le chiamate senza richiesta (quelle di `Account.authenticate()` stesso,
che ha gia' i suoi controlli) e il login automatico del client web
passano invariati.
"""

from django.conf import settings
from django.core.exceptions import PermissionDenied
from evennia.web.utils.backends import CaseInsensitiveModelBackend


class BackendCthulhu(CaseInsensitiveModelBackend):
    def authenticate(self, request, username=None, password=None, autologin=None, **kwargs):
        if autologin or request is None:
            return super().authenticate(request, username=username, password=password, autologin=autologin)

        from evennia.accounts.accounts import LOGIN_THROTTLE
        from evennia.utils import ip_from_request, logger
        from evennia.utils.utils import class_from_module

        ip = ip_from_request(request)
        if ip and LOGIN_THROTTLE.check(ip):
            # Come il telnet: con il blocco attivo non si scrive nel
            # registro a ogni colpo. PermissionDenied ferma anche gli
            # eventuali altri backend.
            raise PermissionDenied

        Account = class_from_module(settings.BASE_ACCOUNT_TYPECLASS)
        if Account.is_banned(username=username or "", ip=ip):
            logger.log_sec(f"Authentication Denied (Banned): {username} (IP: {ip}, web).")  # non tradurre
            if ip:
                LOGIN_THROTTLE.update(ip, "Too many sightings of banned artifact.")  # non tradurre
            raise PermissionDenied

        account = super().authenticate(request, username=username, password=password)
        if not account:
            logger.log_sec(f"Authentication Failure: {username} (IP: {ip}, web).")  # non tradurre
            if ip:
                LOGIN_THROTTLE.update(ip, "Too many authentication failures.")  # non tradurre
            return None
        logger.log_sec(f"Authentication Success: {account} (IP: {ip}, web).")  # non tradurre
        return account
