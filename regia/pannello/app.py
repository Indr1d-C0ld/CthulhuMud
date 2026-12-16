"""Applicazione web del pannello: accesso, stato del gioco, passaggio verso l'API di regia,
avvio e arresto, log e telemetria, flusso dal vivo (Server-Sent Events)."""
from __future__ import annotations

import asyncio
import hashlib
import hmac
import importlib.util
import json
import logging
import math
import os
import re
import secrets
import time
import warnings
from urllib.parse import quote

from aiohttp import web

from . import VERSIONE
from .api import ClienteApi, ErroreApi
from .archivio import PERIODI, Archivio
from .config import MODIFICABILI, Config, Limitatore, hash_password, scrivi_json, verifica_password
from .gioco import AZIONI_EVENNIA, Coda, Gioco, risorse_host

warnings.filterwarnings("ignore", category=web.NotAppKeyWarning)

try:                                         # la mappa è la parte C: se manca, il resto funziona lo stesso
    from . import mappa
except ImportError:
    mappa = None
    if importlib.util.find_spec(__package__ + ".mappa") is not None:
        logging.getLogger("pannello").exception("il modulo della mappa c'è ma non si importa")

log = logging.getLogger("pannello")


class _SenzaErroriDelClient(logging.Filter):
    """Audit del 15 dicembre 2026 (AGG-4, in esercizio): un corpo deflate
    malformato viene rifiutato da aiohttp con un 400 prima ancora di arrivare
    al pannello, ma aiohttp ne scriveva il traceback nel journal. Gli errori
    di protocollo causati dal client (HttpProcessingError: intestazioni,
    codifica, corpo) non sono guasti del pannello: si tengono fuori dal log."""

    def filter(self, record):
        if record.exc_info and record.exc_info[1] is not None:
            try:
                from aiohttp.http_exceptions import HttpProcessingError
            except ImportError:
                return True
            return not isinstance(record.exc_info[1], HttpProcessingError)
        return True


logging.getLogger("aiohttp.server").addFilter(_SenzaErroriDelClient())
STATIC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static")
COOKIE = "cthulhumud_regia"
PUBBLICHE = {"/api/sonda", "/api/accesso"}
CSP = ("default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
       "connect-src 'self'; font-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
routes = web.RouteTableDef()


# ------------------------------------------------------------------------------------------- aiuti
def _dumps(o) -> str:
    return json.dumps(o, ensure_ascii=False)


def J(dati, status: int = 200) -> web.Response:
    return web.json_response(dati, status=status, dumps=_dumps)


def errore(testo: str, status: int = 400) -> web.Response:
    return J({"ok": False, "errore": testo}, status=status)


def ip_reale(request) -> str:
    """Dietro Apache l'indirizzo vero è l'ultimo di X-Forwarded-For (gli altri li può scrivere chiunque)."""
    peer = request.remote or "-"
    xff = request.headers.get("X-Forwarded-For")
    if xff and peer in ("127.0.0.1", "::1"):
        return xff.split(",")[-1].strip() or peer
    return peer


def in_https(request) -> bool:
    return request.secure or request.headers.get("X-Forwarded-Proto", "").lower() == "https"


async def corpo(request) -> dict:
    try:
        d = await request.json()
    except web.HTTPException:
        raise
    except Exception:
        # Audit del 15 dicembre 2026 (AGG-4): con l'aiohttp di Debian un corpo
        # compresso oltre il limite sollevava un errore non previsto, e il
        # pannello rispondeva 500 con un traceback nel journal.
        raise web.HTTPBadRequest(text=_dumps({"ok": False, "errore": "JSON non valido"}), content_type="application/json")
    if not isinstance(d, dict):
        raise web.HTTPBadRequest(text=_dumps({"ok": False, "errore": "serve un oggetto JSON"}), content_type="application/json")
    return d


def _h(t: str) -> str:
    return hashlib.sha256(t.encode()).hexdigest()


def registra(request, azione: str, dettagli=None, ok: bool = True, esito: str = ""):
    request.app["archivio"].registra(request.get("utente"), ip_reale(request), azione, dettagli, ok, esito)
    diffondi(request.app, "registro", {"ts": int(time.time()), "azione": azione, "ok": ok, "esito": esito})


# ------------------------------------------------------------------------------------------- sessioni
def _sessioni_path(app) -> str:
    return os.path.join(app["cfg"].dati_dir, "sessioni.json")


def _carica_sessioni(app):
    try:
        with open(_sessioni_path(app), encoding="utf-8") as f:
            app["sessioni"] = {k: v for k, v in json.load(f).items() if v.get("scade", 0) > time.time()}
    except (OSError, ValueError, AttributeError):
        app["sessioni"] = {}


def _salva_sessioni(app):
    ora = time.time()
    app["sessioni"] = {k: v for k, v in app["sessioni"].items() if v["scade"] > ora}
    scrivi_json(_sessioni_path(app), app["sessioni"], modo=0o600)


def sessione(request) -> dict | None:
    tok = request.cookies.get(COOKIE, "")
    s = request.app["sessioni"].get(_h(tok)) if tok else None
    return s if s and s["scade"] > time.time() else None


@web.middleware
async def protezione(request, handler):
    # Audit del 15 dicembre 2026 (REG-15): le intestazioni di sicurezza
    # mancavano sulle pagine d'errore (404, 500), che non passano dal ritorno
    # del gestore ma da un'eccezione.
    try:
        resp = await _protezione(request, handler)
    except web.HTTPException as e:
        # Audit del 15 dicembre 2026 (AGG-3, tornata 6): restituire l'eccezione
        # come risposta e' deprecato in aiohttp (#2415, DeprecationWarning a
        # ogni 404); le intestazioni vanno sull'eccezione, che si rilancia.
        _intestazioni(e, request.path)
        raise
    _intestazioni(resp, request.path)
    return resp


def _intestazioni(resp, p: str):
    if not getattr(resp, "prepared", False):
        h = resp.headers
        h.setdefault("X-Content-Type-Options", "nosniff")
        h.setdefault("Referrer-Policy", "same-origin")
        h.setdefault("X-Frame-Options", "DENY")
        h.setdefault("Content-Security-Policy", CSP)
        h.setdefault("Cache-Control", "no-store" if p.startswith("/api/") else "no-cache")


async def _protezione(request, handler):
    p = request.path
    if request.headers.get("Content-Encoding"):
        # il pannello non ha motivo di accettare corpi compressi (AGG-4)
        return errore("corpo compresso non accettato", 415)
    if p.startswith("/api/") and p not in PUBBLICHE:
        s = sessione(request)
        if not s:
            return errore("accesso richiesto", 401)
        if request.method not in ("GET", "HEAD") and request.content_type != "application/json":
            return errore("richiesta non valida", 400)          # niente form da altri siti (CSRF)
        request["utente"] = s["utente"]
    return await handler(request)


# ------------------------------------------------------------------------------------------- flusso dal vivo
def diffondi(app, tipo: str, dati):
    """Manda un evento a tutti i browser collegati al flusso."""
    if not app["ascoltatori"]:
        return
    msg = f"event: {tipo}\ndata: {_dumps(dati)}\n\n".encode()
    for q in list(app["ascoltatori"]):
        try:
            q.put_nowait(msg)
        except asyncio.QueueFull:
            pass                                 # browser troppo lento: perde qualche messaggio


@routes.get("/api/flusso")
async def flusso(request):
    app = request.app
    resp = web.StreamResponse(headers={"Content-Type": "text/event-stream; charset=utf-8",
                                       "Cache-Control": "no-cache, no-transform", "X-Accel-Buffering": "no",
                                       "X-Content-Type-Options": "nosniff"})
    await resp.prepare(request)
    q: asyncio.Queue = asyncio.Queue(maxsize=1000)
    app["ascoltatori"].add(q)
    try:
        await resp.write(b"retry: 3000\n\n")
        if app["stato"]:
            await resp.write(f"event: stato\ndata: {_dumps(stato_pubblico(app))}\n\n".encode())
        while True:
            try:
                msg = await asyncio.wait_for(q.get(), 15)
            except asyncio.TimeoutError:
                await resp.write(b": battito\n\n")
                continue
            if msg is None:
                break
            if sessione(request) is None:        # sessione scaduta o chiusa: il flusso si ferma
                break
            await resp.write(msg)
    except (ConnectionResetError, ConnectionError):
        pass
    finally:
        app["ascoltatori"].discard(q)
    return resp


# ------------------------------------------------------------------------------------------- stato
def stato_pubblico(app) -> dict:
    s = dict(app["stato"] or {})
    c = app["in_corso"]
    s["in_corso"] = None if not c else {k: v for k, v in c.items() if k != "task"}
    s["ultima_azione"] = app["ultima_azione"]
    s["motore_spento"] = app["gioco"].motore_spento()
    s["fermato_dal_pannello"] = os.path.exists(_file_fermato(app))
    return s


def _file_fermato(app) -> str:
    return os.path.join(app["cfg"].dati_dir, "fermato-dal-pannello")


async def aggiorna_stato(app) -> dict:
    gioco: Gioco = app["gioco"]
    loop = asyncio.get_running_loop()
    proc = await loop.run_in_executor(None, gioco.processi)
    host = await loop.run_in_executor(None, risorse_host)
    api, api_err = None, None
    try:
        api = await app["chiama_api"]("GET", "/stato", timeout=6)
        if not isinstance(api, dict):
            api, api_err = None, "risposta di /stato non valida"
    except ErroreApi as e:
        api_err = e.testo
    srv = proc.get("server")
    avviato = (api or {}).get("avviato") or (srv or {}).get("avviato")
    app["stato"] = {
        "ora": int(time.time()),
        "acceso": bool(srv) or api is not None,
        "server": srv, "portal": proc.get("portal"),
        "avviato": avviato,
        "api_ok": api is not None, "api_errore": api_err, "api": api,
        "host": host,
        "pannello": {"versione": VERSIONE, "avviato": app["avviato"]},
    }
    app["stato_ts"] = time.monotonic()
    # Audit del 15 dicembre 2026 (REG-8): il file che ferma il watchdog
    # restava anche quando il gioco veniva riacceso senza il pannello
    # (riavvio di Balthasar, systemctl, evennia start), e il watchdog non lo
    # rialzava piu' in caso di caduta. Se il gioco risponde e il pannello
    # non sta facendo nulla, il file non ha piu' ragione di esistere.
    if api is not None and not app["in_corso"]:
        try:
            os.remove(_file_fermato(app))
            log.info("gioco acceso: tolto il file fermato-dal-pannello")
        except FileNotFoundError:
            pass
        except OSError:
            log.exception("file fermato-dal-pannello")
    diffondi(app, "stato", stato_pubblico(app))
    return app["stato"]


@routes.get("/api/stato")
async def api_stato(request):
    if not request.app["stato"] or time.monotonic() - request.app.get("stato_ts", 0) > 10:
        await aggiorna_stato(request.app)
    return J(stato_pubblico(request.app))


@routes.get("/api/sonda")
async def sonda(request):
    """Per la card della landing: 200 se il gioco risponde, 503 altrimenti. Pubblica, quindi parca."""
    app = request.app
    if not app["stato"] or time.monotonic() - app.get("stato_ts", 0) > 15:
        try:
            api = await app["chiama_api"]("GET", "/stato", timeout=4)
            ok, n = True, (api or {}).get("sessioni")
        except ErroreApi:
            ok, n = False, None
    else:
        ok, n = app["stato"]["api_ok"], (app["stato"]["api"] or {}).get("sessioni")
    if ok:
        return J({"ok": True, "connessi": n})
    return J({"ok": False}, status=503)


# ------------------------------------------------------------------------------------------- accesso
@routes.post("/api/accesso")
async def accesso(request):
    app, cfg = request.app, request.app["cfg"]
    ip = ip_reale(request)
    lim: Limitatore = app["limitatore"]
    if request.content_type != "application/json":
        return errore("richiesta non valida", 400)
    if lim.bloccato(ip):
        return errore(f"Troppi tentativi sbagliati: riprova fra {lim.attesa(ip) // 60 + 1} minuti.", 429)
    # Audit del 15 dicembre 2026 (REG-4): il tentativo si conta PRIMA della
    # verifica, che e' un await (scrypt in un thread). Prima 40 richieste in
    # parallelo passavano tutte il controllo qui sopra e venivano valutate,
    # contro un limite di 8. Se l'accesso riesce, il contatore si azzera.
    lim.errore(ip)
    d = await corpo(request)
    if not cfg["admin_hash"]:
        return errore("La password del pannello non è impostata: python3 -m pannello --imposta-password", 503)
    utente, pw = str(d.get("utente", "")), str(d.get("password", ""))
    u_ok = hmac.compare_digest(utente.encode(), str(cfg["admin_utente"]).encode())
    p_ok = await asyncio.get_running_loop().run_in_executor(None, verifica_password, pw, cfg["admin_hash"])
    if not (u_ok and p_ok):
        app["archivio"].registra(utente[:40] or "-", ip, "accesso", {}, False, "credenziali sbagliate")
        return errore("Utente o password sbagliati.", 401)
    lim.azzera(ip)
    tok = secrets.token_urlsafe(32)
    durata = int(float(cfg["durata_sessione_h"]) * 3600)
    app["sessioni"][_h(tok)] = {"utente": utente, "ip": ip, "creata": int(time.time()), "scade": time.time() + durata}
    _salva_sessioni(app)
    app["archivio"].registra(utente, ip, "accesso", {}, True, "entrato")
    resp = J({"ok": True, "utente": utente})
    resp.set_cookie(COOKIE, tok, max_age=durata, httponly=True, samesite="Strict", secure=in_https(request), path="/")
    return resp


@routes.post("/api/uscita")
async def uscita(request):
    tok = request.cookies.get(COOKIE, "")
    request.app["sessioni"].pop(_h(tok), None)
    _salva_sessioni(request.app)
    resp = J({"ok": True})
    resp.del_cookie(COOKIE, path="/")
    return resp


@routes.get("/api/io")
async def io(request):
    s = sessione(request)
    return J({"ok": True, "utente": s["utente"], "scade": int(s["scade"]), "versione": VERSIONE})


# ------------------------------------------------------------------------------------------- passaggio verso l'API
def _passa(costruisci, cache_s: float = 0):
    async def gestore(request):
        try:
            percorso = costruisci(request)
        except (ValueError, KeyError, OverflowError):
            return errore("parametri non validi", 400)
        cache = request.app["cache"]
        if cache_s and percorso in cache and time.monotonic() - cache[percorso][0] < cache_s:
            return J(cache[percorso][1])
        try:
            dati = await request.app["chiama_api"]("GET", percorso)
        except ErroreApi as e:
            return errore(e.testo, e.stato if 400 <= e.stato < 600 else 502)
        if cache_s:
            cache[percorso] = (time.monotonic(), dati)
        return J(dati)
    return gestore


def _q_int(request, nome: str, predefinito=None, minimo=0, massimo=10 ** 12):
    """Un intero dalla query; ValueError se non è un numero finito.

    Audit del 15 dicembre 2026 (REG-11): `inf` e `1e999` davano un
    OverflowError, cioè un 500, in /api/eventi, /api/log, /api/registro e
    nella storia dei canali."""
    v = request.query.get(nome)
    if v in (None, ""):
        return predefinito
    f = float(v)
    if not math.isfinite(f):
        raise ValueError(f"{nome} non valido")
    return max(minimo, min(massimo, int(f)))


# I tipi di evento del registro del gioco (game/world/regia/eventi.py:TIPI)
_TIPO_EVENTO = re.compile(r"[a-z_]{2,40}")


def _eventi(request) -> str:
    par = []
    dopo = request.query.get("dopo")
    if dopo not in (None, ""):
        # Audit del 15 dicembre 2026 (APP-3): a tre decimali il limite si arrotondava, e per
        # difetto l'ultimo evento tornava indietro a ogni lettura (la Sentinella dell'app lo
        # rinotificava ogni 15 minuti). repr() rende il float esatto, senza perdere cifre.
        d = float(dopo)
        if math.isfinite(d):
            par.append(f"dopo={d!r}")
    limite = _q_int(request, "limite", None, 1, 5000)
    if limite:
        par.append(f"limite={limite}")
    # Audit del 15 dicembre 2026 (REG-13): il filtro per tipo dell'API non
    # veniva inoltrato, e la pagina Eventi filtrava solo gli ultimi 3000.
    tipo = request.query.get("tipo")
    if tipo:
        if not _TIPO_EVENTO.fullmatch(tipo):
            raise ValueError("tipo non valido")
        par.append(f"tipo={tipo}")
    return "/eventi" + ("?" + "&".join(par) if par else "")


PASSAGGI = [
    ("/api/sessioni", lambda r: "/sessioni", 0),
    ("/api/account", lambda r: "/account", 0),
    ("/api/account/{id:\\d+}", lambda r: f"/account/{int(r.match_info['id'])}", 0),
    ("/api/personaggi", lambda r: "/personaggi", 0),
    ("/api/personaggio/{id:\\d+}", lambda r: f"/personaggio/{int(r.match_info['id'])}", 0),
    ("/api/stanza/{id:\\d+}", lambda r: f"/stanza/{int(r.match_info['id'])}", 0),
    ("/api/eventi", _eventi, 0),
    ("/api/statistiche", lambda r: "/statistiche", 0),
    ("/api/regolazioni", lambda r: "/regolazioni", 0),
    ("/api/canali", lambda r: "/canali", 0),
    ("/api/canale/{nome}/storia",
     lambda r: f"/canale/{quote(r.match_info['nome'], safe='')}/storia?righe={_q_int(r, 'righe', 100, 1, 2000)}", 0),
    ("/api/ban", lambda r: "/ban", 0),
    ("/api/mondo", lambda r: "/mondo", 60),
]


@routes.post("/api/azione")
async def azione(request):
    d = await corpo(request)
    tipo = d.get("tipo")
    if not isinstance(tipo, str) or not re.fullmatch(r"[a-z_]{2,40}", tipo):
        return errore("azione non valida", 400)
    lunga = tipo in ("costruisci_mondo", "comando")
    dettagli = {k: v for k, v in d.items() if k != "tipo"}
    if tipo == "comando" and "testo" in dettagli:
        dettagli["testo"] = oscura_comando(dettagli["testo"])
    # Audit del 15 dicembre 2026 (REG-7): COSTRUISCIMONDO ferma il gioco per
    # decine di secondi; un doppio clic (o due finestre) ne metteva in coda
    # un secondo, e il gioco restava fermo il doppio.
    costruzione = tipo == "costruisci_mondo"
    if costruzione and request.app.get("costruzione_in_corso"):
        return errore("C'è già una costruzione del mondo in corso.", 409)
    if costruzione:
        request.app["costruzione_in_corso"] = True
    try:
        r = await request.app["chiama_api"]("POST", "/azione", d, timeout=600 if lunga else None)
    except ErroreApi as e:
        registra(request, f"azione {tipo}", dettagli, False, e.testo)
        return errore(e.testo, e.stato if 400 <= e.stato < 600 else 502)
    finally:
        if costruzione:
            request.app["costruzione_in_corso"] = False
    testo = r.get("testo", "") if isinstance(r, dict) else ""
    registra(request, f"azione {tipo}", dettagli, True, testo or "ok")
    if tipo in ("wizlock", "riarma_script", "costruisci_mondo"):
        asyncio.get_running_loop().create_task(aggiorna_stato(request.app))
    return J(r)


# Audit del 15 dicembre 2026 (REG-2): un comando della Console con una
# password (userpassword, password) restava in chiaro nel registro del
# pannello. L'API ora li rifiuta, e qui comunque si scrive solo il nome.
COMANDI_CON_PASSWORD = {"userpassword", "password", "newpassword"}


def oscura_comando(testo) -> str:
    testo = str(testo or "")
    parole = testo.split()
    primo = parole[0].lower() if parole else ""
    if primo.split("/")[0].lstrip("@") in COMANDI_CON_PASSWORD:
        return primo + " ***"
    return testo


# ------------------------------------------------------------------------------------------- avvio e arresto
VERBI = {
    "ferma": ("si spegnerà", "will shut down"),
    "reload": ("si ricaricherà (resterete connessi)", "will reload (you will stay connected)"),
    "riavvia": ("si riavvierà: tutti saranno disconnessi per qualche istante",
                "will restart: everyone will be disconnected for a moment"),
}
NOMI_AZIONE = {"avvia": "avvio", "ferma": "arresto", "reload": "reload", "riavvia": "riavvio"}


def durata_it(s: int) -> str:
    if s <= 0:
        return "pochi istanti"
    if s % 60 == 0:
        return "1 minuto" if s == 60 else f"{s // 60} minuti"
    return f"{s} secondi"


def durata_en(s: int) -> str:
    if s <= 0:
        return "a few moments"
    if s % 60 == 0:
        return "1 minute" if s == 60 else f"{s // 60} minutes"
    return f"{s} seconds"


async def _annuncia(app, it: str, en: str):
    try:
        await app["chiama_api"]("POST", "/azione", {"tipo": "annuncio", "it": it, "en": en}, timeout=8)
    except ErroreApi as e:
        log.warning("annuncio non riuscito: %s", e.testo)


async def _esegui_gioco(app, azione: str, attesa: int, annuncio: bool, extra_it: str, extra_en: str, utente, ip):
    c = app["in_corso"]
    ok, testo = False, ""
    try:
        # Audit del 15 dicembre 2026 (REG-6): l'attesa stava tutta dentro il
        # ramo dell'annuncio. Senza annuncio l'operazione partiva subito e
        # non si poteva annullare, mentre il pannello diceva "fra 1 minuto".
        if azione != "avvia":
            v_it, v_en = VERBI[azione]
            if annuncio:
                it = f"[Regia] Il mondo {v_it} fra {durata_it(attesa)}." + (f" {extra_it}" if extra_it else "")
                en = f"[Regia] The world {v_en} in {durata_en(attesa)}." + (f" {extra_en}" if extra_en else "")
                await _annuncia(app, it, en)
            if annuncio and attesa >= 30:
                await asyncio.sleep(attesa - 10)
                await _annuncia(app, f"[Regia] Il mondo {v_it} fra 10 secondi.", f"[Regia] The world {v_en} in 10 seconds.")
                await asyncio.sleep(10)
            else:
                await asyncio.sleep(attesa)
        c["fase"] = "esecuzione"
        diffondi(app, "stato", stato_pubblico(app))
        if azione == "avvia" and app["gioco"].motore_spento():
            raise RuntimeError("l'interruttore motore di Balthasar è spento")
        rc, out = await app["gioco"].evennia(azione)
        ok, testo = rc == 0, out[-3000:]
        flag = os.path.join(app["cfg"].dati_dir, "fermato-dal-pannello")
        if ok and azione == "ferma":
            with open(flag, "w") as f:
                f.write(f"{int(time.time())} {utente}\n")
        elif ok and azione in ("avvia", "riavvia"):
            try:
                os.remove(flag)
            except OSError:
                pass
    except asyncio.CancelledError:
        testo = "annullato"
        if azione != "avvia" and annuncio and c.get("fase") == "attesa":
            await _annuncia(app, f"[Regia] Contrordine: il {NOMI_AZIONE[azione]} è annullato.",
                            f"[Regia] Never mind: the {'shutdown' if azione == 'ferma' else azione} is cancelled.")
    except Exception as e:                      # non deve mai restare appeso
        log.exception("azione %s", azione)
        testo = str(e)
    finally:
        app["archivio"].registra(utente, ip, f"gioco {azione}", {"attesa_s": attesa, "annuncio": annuncio}, ok, testo or "ok")
        app["ultima_azione"] = {"azione": azione, "ok": ok, "testo": testo, "ts": int(time.time())}
        app["in_corso"] = None
        diffondi(app, "azione", app["ultima_azione"])
        try:
            await aggiorna_stato(app)
        except Exception:
            log.exception("stato dopo l'azione")


@routes.post("/api/gioco")
async def gioco_azione(request):
    app, cfg = request.app, request.app["cfg"]
    d = await corpo(request)
    azione = d.get("azione")
    # Audit del 15 dicembre 2026 (REG-11): una lista come azione dava un 500
    if not isinstance(azione, str) or azione not in AZIONI_EVENNIA:
        return errore("azione sconosciuta (avvia, ferma, reload, riavvia)", 400)
    if app["in_corso"]:
        return errore(f"C'è già un'operazione in corso: {app['in_corso']['azione']}.", 409)
    gioco: Gioco = app["gioco"]
    # acceso se si vede un processo di Evennia o se l'API ha risposto da poco (i pidfile possono mancare)
    api_viva = bool((app["stato"] or {}).get("api_ok")) and time.monotonic() - app.get("stato_ts", 0) < 30
    acceso = gioco.processo("server") is not None or gioco.processo("portal") is not None or api_viva
    if azione == "avvia":
        if gioco.motore_spento():
            registra(request, "gioco avvia", {}, False, "interruttore motore spento")
            return errore("L'interruttore motore di Balthasar per CthulhuMUD è spento: "
                          "riaccendilo con «servizio accendi cthulhumud» prima di avviare.", 409)
        if acceso:
            return errore("Il gioco è già acceso.", 409)
    elif not acceso:
        return errore("Il gioco è spento.", 409)
    try:
        attesa = 0 if azione == "avvia" else max(0, min(900, int(d.get("attesa_s", cfg["attesa_spegnimento_s"]))))
    except (TypeError, ValueError, OverflowError):
        return errore("attesa non valida", 400)
    annuncio = d.get("annuncio", True)
    if not isinstance(annuncio, bool):          # "false" valeva vero (REG-11)
        return errore("annuncio: true o false", 400)
    ora = int(time.time())
    app["in_corso"] = {"azione": azione, "inizio": ora, "scade": ora + attesa,
                       "fase": "attesa" if attesa else "esecuzione", "utente": request.get("utente")}
    app["in_corso"]["task"] = asyncio.get_running_loop().create_task(_esegui_gioco(
        app, azione, attesa, annuncio, str(d.get("testo_it", ""))[:300].strip(), str(d.get("testo_en", ""))[:300].strip(),
        request.get("utente"), ip_reale(request)))
    diffondi(app, "stato", stato_pubblico(app))
    msg = f"{NOMI_AZIONE[azione].capitalize()} " + (f"fra {durata_it(attesa)}." if attesa else "in corso.")
    return J({"ok": True, "testo": msg}, status=202)


@routes.post("/api/gioco/annulla")
async def gioco_annulla(request):
    c = request.app["in_corso"]
    if not c:
        return errore("Non c'è nessuna operazione in corso.", 409)
    if c["fase"] != "attesa":
        return errore("Troppo tardi: l'operazione è già partita.", 409)
    c["task"].cancel()
    return J({"ok": True, "testo": "Annullato."})


# ------------------------------------------------------------------------------------------- log, telemetria, registro
@routes.get("/api/log")
async def api_log(request):
    nome = request.query.get("file", "server")
    coda = request.app["code"].get(nome)
    if coda is None:
        return errore("file sconosciuto (server, portal)", 400)
    try:
        n = _q_int(request, "righe", 500, 1, 5000)
    except ValueError:
        return errore("righe non valide", 400)
    filtro = request.query.get("filtro", "").lower()
    righe = [r for r in coda.righe if filtro in r.lower()] if filtro else list(coda.righe)
    return J({"file": nome, "percorso": coda.path, "esiste": os.path.exists(coda.path), "righe": righe[-n:]})


@routes.get("/api/telemetria")
async def api_telemetria(request):
    periodo = request.query.get("periodo", "2h")
    if periodo not in PERIODI:
        return errore("periodo sconosciuto (2h, 24h, 7g, 30g)", 400)
    s = await asyncio.get_running_loop().run_in_executor(None, request.app["archivio"].serie, periodo)
    s["campionamento_s"] = int(request.app["cfg"]["campionamento_s"])
    return J(s)


@routes.get("/api/registro")
async def api_registro(request):
    try:
        n = _q_int(request, "n", 200, 1, 5000)
    except ValueError:
        return errore("n non valido", 400)
    return J(request.app["archivio"].registro(n, request.query.get("cerca", "")))


# ------------------------------------------------------------------------------------------- impostazioni
@routes.get("/api/impostazioni")
async def impostazioni(request):
    cfg = request.app["cfg"]
    return J({**{k: cfg[k] for k in MODIFICABILI}, "limiti": MODIFICABILI,
              "utente": cfg["admin_utente"], "versione": VERSIONE,
              "api": f"{cfg['api_host']}:{cfg['api_porta']}", "gioco_dir": cfg.percorso("gioco_dir"),
              "interruttore_motore": cfg["interruttore_motore"], "sessioni_attive": len(request.app["sessioni"])})


@routes.post("/api/impostazioni")
async def imposta(request):
    cfg = request.app["cfg"]
    d = await corpo(request)
    cambi = {}
    for k, (lo, hi) in MODIFICABILI.items():
        if k in d:
            try:
                v = int(d[k])
            except (TypeError, ValueError):
                return errore(f"{k}: valore non valido", 400)
            if not lo <= v <= hi:
                return errore(f"{k}: fra {lo} e {hi}", 400)
            cambi[k] = v
    if not cambi:
        return errore("niente da cambiare", 400)
    cfg.update(cambi)
    cfg.salva()
    registra(request, "impostazioni", cambi, True, "salvate")
    return J({"ok": True, "testo": "Impostazioni salvate.", **cambi})


@routes.post("/api/impostazioni/password")
async def cambia_password(request):
    app, cfg = request.app, request.app["cfg"]
    d = await corpo(request)
    attuale, nuova = str(d.get("attuale", "")), str(d.get("nuova", ""))
    loop = asyncio.get_running_loop()
    if not await loop.run_in_executor(None, verifica_password, attuale, cfg["admin_hash"]):
        registra(request, "password del pannello", {}, False, "password attuale sbagliata")
        return errore("La password attuale è sbagliata.", 403)
    if len(nuova) < 10:
        return errore("La nuova password deve avere almeno 10 caratteri.", 400)
    cfg["admin_hash"] = await loop.run_in_executor(None, hash_password, nuova)
    cfg.salva()
    mia = _h(request.cookies.get(COOKIE, ""))           # chiude le altre sessioni
    app["sessioni"] = {k: v for k, v in app["sessioni"].items() if k == mia}
    _salva_sessioni(app)
    registra(request, "password del pannello", {}, True, "cambiata; altre sessioni chiuse")
    return J({"ok": True, "testo": "Password cambiata. Le altre sessioni sono state chiuse."})


# ------------------------------------------------------------------------------------------- pagine
@routes.get("/")
async def pagina(request):
    return web.FileResponse(os.path.join(STATIC, "index.html"))


# ------------------------------------------------------------------------------------------- compiti di fondo
def _n(d, *chiavi):
    for k in chiavi:
        if not isinstance(d, dict):
            return None
        d = d.get(k)
    return d if isinstance(d, (int, float)) and not isinstance(d, bool) else None


def campiona(app):
    s = app["stato"]
    if not s:
        return None
    api, host = s.get("api") or {}, s.get("host") or {}
    srv, por = s.get("server") or {}, s.get("portal") or {}
    v = {"acceso": 1 if s["acceso"] else 0,
         "connessi": _n(api, "sessioni") if api else (0 if not s["acceso"] else None),
         "conn_it": _n(api, "connessi_lingue", "it"), "conn_en": _n(api, "connessi_lingue", "en"),
         "mostri": _n(api, "mostri_vivi"), "oggetti": _n(api, "oggetti"),
         "cpu_server": srv.get("cpu"), "rss_server": srv.get("rss"),
         "cpu_portal": por.get("cpu"), "rss_portal": por.get("rss"),
         "cpu_host": host.get("cpu"), "mem_host": host.get("mem"),
         "carico": (host.get("carico") or [None])[0]}
    app["archivio"].campione(**v)
    v["ts"] = int(time.time())
    diffondi(app, "campione", v)
    return v


async def leggi_eventi(app):
    """Nuovi eventi del registro del gioco, girati al flusso."""
    if not (app["stato"] or {}).get("api_ok"):
        return []
    try:
        nuovi = await app["chiama_api"]("GET", f"/eventi?dopo={app['eventi_dopo']:.3f}&limite=200", timeout=6)
    except ErroreApi:
        return []
    out = []
    for e in nuovi or []:
        if not isinstance(e, dict) or not isinstance(e.get("ts"), (int, float)):
            continue
        chiave = (e["ts"], e.get("tipo"), e.get("testo"))
        if chiave in app["eventi_visti"]:
            continue
        app["eventi_visti"].add(chiave)
        app["eventi_dopo"] = max(app["eventi_dopo"], e["ts"])
        out.append(e)
        diffondi(app, "evento", e)
    if len(app["eventi_visti"]) > 2000:
        app["eventi_visti"] = {k for k in app["eventi_visti"] if k[0] >= app["eventi_dopo"] - 5}
    return out


async def _ciclo(nome, intervallo, f):
    while True:
        try:
            r = f()
            if asyncio.iscoroutine(r):
                await r
        except asyncio.CancelledError:
            raise
        except Exception:
            log.exception(nome)
        await asyncio.sleep(intervallo() if callable(intervallo) else intervallo)


def _leggi_log(app):
    for nome, coda in app["code"].items():
        nuove = coda.leggi()
        if nuove:
            diffondi(app, "log", {"file": nome, "righe": nuove[-500:]})


async def _campionamento(app):
    ultima_compattazione = 0.0
    await asyncio.sleep(5)
    while True:
        try:
            campiona(app)
            if time.monotonic() - ultima_compattazione > 600:
                await asyncio.get_running_loop().run_in_executor(None, app["archivio"].compatta)
                ultima_compattazione = time.monotonic()
        except asyncio.CancelledError:
            raise
        except Exception:
            log.exception("campionamento")
        await asyncio.sleep(max(10, int(app["cfg"]["campionamento_s"])))


async def _avvio(app):
    if not app["compiti"]:
        return
    t = app["compiti_attivi"]
    # Audit del 15 dicembre 2026 (REG-15): con nessun browser collegato al
    # flusso, stato ed eventi si chiedono al gioco ogni 30 secondi invece
    # che ogni 5 (la sonda e le pagine rinfrescano da sole se serve).
    attivo = lambda: 5 if app["ascoltatori"] else 30
    t.append(asyncio.create_task(_ciclo("stato", attivo, lambda: aggiorna_stato(app))))
    t.append(asyncio.create_task(_ciclo("eventi", attivo, lambda: leggi_eventi(app))))
    t.append(asyncio.create_task(_ciclo("log", 1, lambda: _leggi_log(app))))
    t.append(asyncio.create_task(_campionamento(app)))


async def _arresto(app):
    for q in list(app["ascoltatori"]):
        try:
            q.put_nowait(None)
        except asyncio.QueueFull:
            pass
    for t in app["compiti_attivi"]:
        t.cancel()
    c = app["in_corso"]
    if c and c.get("task"):
        c["task"].cancel()


async def _pulizia(app):
    await app["cliente"].chiudi()
    for coda in app["code"].values():
        coda.chiudi()
    app["archivio"].chiudi()


def crea_app(config_path: str, compiti: bool = True) -> web.Application:
    cfg = Config(config_path)
    app = web.Application(middlewares=[protezione], client_max_size=4 * 1024 * 1024)
    app["cfg"] = cfg
    app["archivio"] = Archivio(cfg.dati_dir)
    app["limitatore"] = Limitatore(int(cfg["tentativi_max"]), int(cfg["tentativi_finestra_s"]))
    app["cliente"] = ClienteApi(cfg)
    app["chiama_api"] = app["cliente"].chiama
    app["gioco"] = gioco = Gioco(cfg)
    app["code"] = {n: Coda(gioco.file_log(n), n, int(cfg["log_righe"])) for n in ("server", "portal")}
    app["ascoltatori"] = set()
    app["cache"] = {}
    app["stato"] = None
    app["in_corso"] = None
    app["ultima_azione"] = None
    app["avviato"] = int(time.time())
    app["eventi_dopo"] = time.time()
    app["eventi_visti"] = set()
    app["compiti"] = compiti
    app["compiti_attivi"] = []
    _carica_sessioni(app)

    app.add_routes(routes)
    for percorso, costruisci, cache_s in PASSAGGI:
        app.router.add_get(percorso, _passa(costruisci, cache_s))
    if mappa is not None:
        mappa.registra_rotte(app, app["chiama_api"])
    else:                                       # senza la parte C, almeno le posizioni passano
        app.router.add_get("/api/posizioni", _passa(lambda r: "/posizioni"))
    for sotto in ("css", "js", "img"):
        d = os.path.join(STATIC, sotto)
        if os.path.isdir(d):
            app.router.add_static(f"/{sotto}/", d, follow_symlinks=False)
    app.on_startup.append(_avvio)
    app.on_shutdown.append(_arresto)
    app.on_cleanup.append(_pulizia)
    return app
