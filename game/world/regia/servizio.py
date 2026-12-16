"""
Il servizio web della regia: una risorsa Twisted Web dentro il processo
Server di Evennia, in ascolto SOLO su 127.0.0.1, porta
settings.REGIA_PORTA (predefinita 4010).

Ogni richiesta porta l'intestazione X-Regia-Token con il contenuto di
game/server/regia.token (64 caratteri esadecimali, permessi 600, creato
al primo avvio se manca, mai in git). Senza il token giusto: 403. Il
confronto e' a tempo costante (hmac.compare_digest).

Risposte in JSON UTF-8; errori come {"errore": "testo"} con un codice
4xx/5xx. Tutto gira nel filo del reattore, come i comandi di gioco.

Avvio: avvia(server), da server/conf/server_services_plugins.py.
"""

import hmac
import json
import math
import os
import secrets
import time
import traceback
from urllib.parse import parse_qs, unquote, urlsplit

from django.conf import settings
from twisted.application import internet
from twisted.internet import defer
from twisted.web import resource, server

from world.regia import azioni, dati, eventi, regolazioni

PORTA_PREDEFINITA = 4010
DIMENSIONE_MASSIMA_CORPO = 256 * 1024


def percorso_token():
    return os.path.join(settings.GAME_DIR, "server", "regia.token")


def leggi_o_crea_token():
    """Il token della regia. Se il file manca lo crea, leggibile solo dal
    proprietario (600)."""
    percorso = percorso_token()
    if not os.path.exists(percorso):
        token = secrets.token_hex(32)
        descrittore = os.open(percorso, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descrittore, "w") as f:
            f.write(token + "\n")
    try:
        os.chmod(percorso, 0o600)
    except OSError:
        pass
    with open(percorso) as f:
        token = f.read().strip()
    if len(token) < 32:
        raise RuntimeError("regia.token troppo corto: almeno 32 caratteri")  # non tradurre
    return token


def _finiti(dato):
    if isinstance(dato, float) and not math.isfinite(dato):
        return None
    if isinstance(dato, dict):
        return {k: _finiti(v) for k, v in dato.items()}
    if isinstance(dato, (list, tuple)):
        return [_finiti(v) for v in dato]
    return dato


class _Errore(Exception):
    def __init__(self, testo, codice=400):
        super().__init__(testo)
        self.testo = testo
        self.codice = codice


def _intero(valore, predefinito):
    return dati._intero(valore, predefinito)  # audit del 15 dicembre 2026 (REG-11)


# ------------------------------------------------------------------ rotte


def _rotta_get(parti, query):
    """Le letture. parti: il percorso diviso in pezzi; query: dict."""
    q = {k: v[-1] for k, v in query.items()}
    if parti == ["stato"]:
        return dati.stato()
    if parti == ["sessioni"]:
        return dati.sessioni()
    if parti == ["account"]:
        return dati.elenco_account()
    if len(parti) == 2 and parti[0] == "account":
        return dati.scheda_account(parti[1])
    if parti == ["personaggi"]:
        return dati.elenco_personaggi()
    if len(parti) == 2 and parti[0] == "personaggio":
        return dati.scheda_personaggio(parti[1])
    if parti == ["mondo"]:
        return dati.mondo()
    if parti == ["posizioni"]:
        return dati.posizioni()
    if len(parti) == 2 and parti[0] == "stanza":
        return dati.stanza(parti[1])
    if parti == ["eventi"]:
        return dati.elenco_eventi(q.get("dopo", 0), q.get("limite", 100), q.get("tipo"))
    if parti == ["statistiche"]:
        return dati.statistiche()
    if parti == ["regolazioni"]:
        return regolazioni.elenco()
    if parti == ["canali"]:
        return dati.canali()
    if len(parti) == 3 and parti[0] == "canale" and parti[2] == "storia":
        return dati.storia_canale(parti[1], _intero(q.get("righe"), 50))
    if parti == ["ban"]:
        return dati.ban()
    raise _Errore("percorso sconosciuto", 404)  # non tradurre


def _azione(corpo):
    if not isinstance(corpo, dict):
        raise _Errore("il corpo deve essere un oggetto JSON")  # non tradurre
    tipo = corpo.get("tipo")
    # Audit del 15 dicembre 2026 (REG-11): {"tipo": ["x"]} dava un errore
    # interno (lista non usabile come chiave) invece di un 400.
    if not isinstance(tipo, str):
        raise _Errore("il campo 'tipo' deve essere un testo")  # non tradurre
    funzione = azioni.AZIONI.get(tipo)
    if funzione is None:
        raise _Errore(f"azione sconosciuta: {tipo}", 404)  # non tradurre
    try:
        esito = funzione(corpo)
    except Exception as err:
        azioni.registra_azione(corpo, errore=getattr(err, "testo", None) or str(err))
        raise
    if isinstance(esito, defer.Deferred):
        def fatto(risultato):
            azioni.registra_azione(corpo, esito=risultato)
            return risultato

        def fallito(fallimento):
            err = fallimento.value
            azioni.registra_azione(corpo, errore=getattr(err, "testo", None) or str(err))
            return fallimento

        return esito.addCallbacks(fatto, fallito)
    azioni.registra_azione(corpo, esito=esito)
    return esito


# ---------------------------------------------------------------- risorsa


class RisorsaRegia(resource.Resource):
    isLeaf = True

    def __init__(self, token):
        super().__init__()
        self._token = token.encode("utf-8")

    # -- risposta
    def _scrivi(self, request, codice, contenuto):
        # Un valore non finito (NaN, infinito) diventa null: con NaN il JSON
        # non era valido e la pagina Regolazioni del pannello restava ferma
        # (audit del 15 dicembre 2026, REG-5).
        corpo = json.dumps(_finiti(contenuto), ensure_ascii=False, default=str, allow_nan=False).encode("utf-8")
        request.setResponseCode(codice)
        request.setHeader(b"Content-Type", b"application/json; charset=utf-8")
        request.setHeader(b"Cache-Control", b"no-store")
        request.setHeader(b"Content-Length", str(len(corpo)).encode())
        return corpo

    def _errore(self, request, err):
        if isinstance(err, (_Errore, azioni.Errore)):
            return self._scrivi(request, err.codice, {"errore": err.testo})
        if isinstance(err, dati.NonTrovato):
            return self._scrivi(request, 404, {"errore": str(err)})
        from evennia.utils import logger

        logger.log_err("regia: errore interno\n" + "".join(  # non tradurre
            traceback.format_exception(type(err), err, err.__traceback__)))
        return self._scrivi(request, 500, {"errore": f"errore interno: {type(err).__name__}: {err}"})  # non tradurre

    def _autorizzato(self, request):
        ricevuto = request.getHeader(b"X-Regia-Token") or ""
        if isinstance(ricevuto, str):
            ricevuto = ricevuto.encode("utf-8", "replace")
        return hmac.compare_digest(ricevuto.strip(), self._token)

    def render(self, request):
        try:
            if not self._autorizzato(request):
                return self._scrivi(request, 403, {"errore": "token mancante o sbagliato"})  # non tradurre
            url = urlsplit(request.uri.decode("utf-8", "replace"))
            parti = [unquote(p) for p in url.path.split("/") if p]
            query = parse_qs(url.query)
            metodo = request.method.decode("ascii", "replace").upper()
            if metodo == "GET":
                risultato = _rotta_get(parti, query)
            elif metodo == "POST" and parti == ["azione"]:
                grezzo = request.content.read(DIMENSIONE_MASSIMA_CORPO + 1) if request.content else b""
                if len(grezzo) > DIMENSIONE_MASSIMA_CORPO:
                    raise _Errore("corpo troppo grande", 413)  # non tradurre
                try:
                    corpo = json.loads(grezzo.decode("utf-8") or "{}")
                except (ValueError, RecursionError):
                    # RecursionError: JSON annidato migliaia di volte (REG-11)
                    raise _Errore("JSON non valido")  # non tradurre
                risultato = _azione(corpo)
            elif metodo == "POST":
                raise _Errore("percorso sconosciuto", 404)  # non tradurre
            else:
                raise _Errore("metodo non permesso", 405)  # non tradurre
        except Exception as err:
            return self._errore(request, err)

        if isinstance(risultato, defer.Deferred):
            finito = {"chiuso": False}
            request.notifyFinish().addErrback(lambda _f: finito.update(chiuso=True))

            def ok(valore):
                if not finito["chiuso"]:
                    request.write(self._scrivi(request, 200, valore))
                    request.finish()

            def ko(fallimento):
                if not finito["chiuso"]:
                    request.write(self._errore(request, fallimento.value))
                    request.finish()

            risultato.addCallbacks(ok, ko)
            return server.NOT_DONE_YET
        return self._scrivi(request, 200, risultato)


class SitoSilenzioso(server.Site):
    """Senza il registro degli accessi: il pannello interroga /posizioni
    ogni pochi secondi e riempirebbe il log del server."""

    noisy = False

    def log(self, request):
        pass


# ------------------------------------------------------------------ avvio


class ServizioRegia(internet.TCPServer):
    """Il servizio TCP della regia. Se la porta e' occupata non deve
    impedire l'avvio del gioco: l'errore va nel log e la regia resta
    spenta fino al prossimo riavvio."""

    def privilegedStartService(self):
        try:
            super().privilegedStartService()
        except Exception:
            from evennia.utils import logger

            logger.log_trace("regia: porta non disponibile, API spenta")  # non tradurre

    def startService(self):
        from evennia.utils import logger

        try:
            super().startService()
        except Exception:
            self.running = 1
            logger.log_trace("regia: porta non disponibile, API spenta")  # non tradurre
            return
        logger.log_info(f"regia: API in ascolto su 127.0.0.1:{self.args[0]}")  # non tradurre

    def stopService(self):
        eventi.registra("server", "Server in arresto (o in riavvio)")  # non tradurre
        return super().stopService()


def avvia(server_evennia):
    """Avvia la regia nel processo Server: regolazioni, eventi, servizio
    web. Ogni passo e' protetto: se qualcosa fallisce il gioco parte lo
    stesso, e l'errore finisce nel log."""
    from evennia.utils import logger

    dati.AVVIATO[0] = time.time()
    try:
        applicate = regolazioni.applica_tutte()
        if applicate:
            logger.log_info(f"regia: applicate {applicate} regolazioni salvate")  # non tradurre
    except Exception:
        logger.log_trace("regia: regolazioni non applicate")  # non tradurre
    try:
        eventi.pota()
        eventi.collega_segnali()
        eventi.osserva_errori()
    except Exception:
        logger.log_trace("regia: registro degli eventi non collegato")  # non tradurre

    porta = int(getattr(settings, "REGIA_PORTA", PORTA_PREDEFINITA))
    token = leggi_o_crea_token()
    sito = SitoSilenzioso(RisorsaRegia(token))
    servizio = ServizioRegia(porta, sito, interface="127.0.0.1")
    servizio.setName("regia")
    servizio.setServiceParent(server_evennia)
    eventi.registra("server", "Server avviato", porta_regia=porta)  # non tradurre
    return servizio
