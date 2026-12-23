"""
Il registro degli eventi della regia.

Un sqlite a parte, game/server/regia_eventi.sqlite (fuori da git), con
una sola tabella:

    eventi(ts REAL, tipo TEXT, testo TEXT, dati_json TEXT)

    registra(tipo, testo, **dati)

Tipi: accesso, uscita, nuovo_account, nuovo_personaggio, morte,
uccisione, pk, livello, remort, admin, errore, server, caso (una tappa
dell'indagine guidata: quanti la cominciano, quanti arrivano in fondo).

Accessi, uscite e nuovi account arrivano dai segnali di Evennia
(collega_segnali). Il resto arriva da chiamate di una riga nei moduli di
gioco, che usano le funzioni qui sotto (morte, uccisione, livello,
remort, nuovo_personaggio): ognuna e' protetta, e anche la chiamata nel
modulo di gioco sta dentro un try/except. Il registro non deve mai
rompere il gioco.

Le scritture possono arrivare anche dai fili di Django (un account
creato dal sito): la connessione e' condivisa e protetta da un lucchetto.
"""

import json
import os
import sqlite3
import threading
import time

from django.conf import settings

# I testi di questo modulo sono per il pannello dell'amministratore:
# solo in italiano (vedi regia/PROGETTO.md).

TIPI = (
    "accesso", "uscita", "nuovo_account", "nuovo_personaggio", "morte",
    "uccisione", "pk", "livello", "remort", "admin", "errore", "server",
    "caso",              # world/caso_harlow.py
    "invasione",         # world/invasione.py: comincia, respinta, passata, fermata
    "accesso_fallito",   # in piu' rispetto al contratto: password sbagliate
)

GIORNI_CONSERVATI = 180   # gli eventi piu' vecchi si potano all'avvio e poi ogni giorno

# Audit del 15 dicembre 2026 (REG-13): la potatura avveniva solo all'avvio,
# e un server acceso per mesi teneva gli indirizzi IP oltre i 180 giorni
# promessi. Ora si pota anche alla prima scrittura di ogni giorno.
_ultima_potatura = [0.0]

_lucchetto = threading.RLock()
_connessione = [None]


def percorso_db():
    # Durante i test un registro in memoria: fino al 23 dicembre 2026 morti e
    # indagini delle prove finivano in quello vero, e dal registro ora li
    # leggerebbe il giornale (world/giornale.py).
    if getattr(settings, "TEST_ENVIRONMENT", False):
        return ":memory:"
    return os.path.join(settings.GAME_DIR, "server", "regia_eventi.sqlite")


def _db():
    if _connessione[0] is None:
        con = sqlite3.connect(percorso_db(), check_same_thread=False, timeout=5)
        con.execute("PRAGMA journal_mode=WAL")  # non tradurre
        con.execute("PRAGMA synchronous=NORMAL")  # non tradurre
        con.execute(
            "CREATE TABLE IF NOT EXISTS eventi ("  # non tradurre
            "ts REAL NOT NULL, tipo TEXT NOT NULL, testo TEXT NOT NULL, dati_json TEXT)"
        )
        con.execute("CREATE INDEX IF NOT EXISTS eventi_ts ON eventi(ts)")  # non tradurre
        con.execute("CREATE INDEX IF NOT EXISTS eventi_tipo_ts ON eventi(tipo, ts)")  # non tradurre
        con.commit()
        _connessione[0] = con
    return _connessione[0]


def _pulito(valore):
    """Rende serializzabile in JSON un valore qualunque (Testo compresi:
    in italiano)."""
    if valore is None or isinstance(valore, (bool, int, float)):
        return valore
    if isinstance(valore, str):
        per = getattr(valore, "per", None)
        return per("it") if callable(per) else str(valore)
    if isinstance(valore, dict):
        return {str(k): _pulito(v) for k, v in valore.items()}
    if isinstance(valore, (list, tuple, set)):
        return [_pulito(v) for v in valore]
    return str(valore)


def registra(tipo, testo, /, **dati):
    """Scrive un evento. Non solleva mai eccezioni (i primi due argomenti
    sono solo posizionali: i dati possono contenere "tipo" e "testo")."""
    try:
        riga = (time.time(), str(tipo), str(_pulito(testo)),
                json.dumps(_pulito(dati), ensure_ascii=False))
        with _lucchetto:
            con = _db()
            con.execute("INSERT INTO eventi(ts, tipo, testo, dati_json) VALUES (?,?,?,?)", riga)  # non tradurre
            con.commit()
        if riga[0] - _ultima_potatura[0] > 86400:
            pota()
    except Exception:
        pass


def leggi(dopo=0, limite=100, tipo=None):
    """Gli eventi con ts > dopo, al massimo `limite`, i piu' recenti per
    ultimi (si prendono gli ultimi `limite` e si rimettono in ordine)."""
    sql = "SELECT ts, tipo, testo, dati_json FROM eventi WHERE ts > ?"  # non tradurre
    parametri = [float(dopo or 0)]
    if tipo:
        sql += " AND tipo = ?"  # non tradurre
        parametri.append(tipo)
    sql += " ORDER BY ts DESC, rowid DESC LIMIT ?"  # non tradurre
    parametri.append(int(limite))
    with _lucchetto:
        righe = _db().execute(sql, parametri).fetchall()
    eventi = []
    for ts, tipo_, testo, dati_json in reversed(righe):
        try:
            dati = json.loads(dati_json) if dati_json else {}
        except ValueError:
            dati = {}
        eventi.append({"ts": ts, "tipo": tipo_, "testo": testo, "dati": dati})
    return eventi


def conta(tipo, da_ts):
    with _lucchetto:
        return _db().execute(
            "SELECT COUNT(*) FROM eventi WHERE tipo = ? AND ts >= ?", (tipo, da_ts)  # non tradurre
        ).fetchone()[0]


def conta_per_campo(tipo, campo):
    """{valore del campo nei dati: quante volte} per un tipo di evento
    (per esempio le morti per personaggio_id)."""
    conteggio = {}
    with _lucchetto:
        righe = _db().execute("SELECT dati_json FROM eventi WHERE tipo = ?", (tipo,)).fetchall()  # non tradurre
    for (dati_json,) in righe:
        try:
            valore = json.loads(dati_json or "{}").get(campo)
        except ValueError:
            continue
        if valore is not None:
            conteggio[valore] = conteggio.get(valore, 0) + 1
    return conteggio


def indirizzi_recenti(account_id, quanti=10):
    """Gli ultimi indirizzi distinti da cui l'account si e' collegato."""
    with _lucchetto:
        righe = _db().execute(
            "SELECT ts, dati_json FROM eventi WHERE tipo = 'accesso' ORDER BY ts DESC LIMIT 5000"  # non tradurre
        ).fetchall()
    visti = []
    for ts, dati_json in righe:
        try:
            dati = json.loads(dati_json or "{}")
        except ValueError:
            continue
        if dati.get("account_id") == account_id and dati.get("indirizzo"):
            if dati["indirizzo"] not in [v["indirizzo"] for v in visti]:
                visti.append({"indirizzo": dati["indirizzo"], "ts": ts})
                if len(visti) >= quanti:
                    break
    return visti


def pota():
    """Toglie gli eventi piu' vecchi di GIORNI_CONSERVATI."""
    _ultima_potatura[0] = time.time()
    try:
        with _lucchetto:
            con = _db()
            con.execute("DELETE FROM eventi WHERE ts < ?", (time.time() - GIORNI_CONSERVATI * 86400,))  # non tradurre
            con.commit()
    except Exception:
        pass


# ------------------------------------------------------------ descrizioni


def _nome(obj):
    if obj is None:
        return None
    try:
        return obj.key
    except Exception:
        return str(obj)


def _id(obj):
    return getattr(obj, "id", None)


def _e_personaggio(obj):
    try:
        return obj.is_typeclass("typeclasses.characters.Character", exact=False)
    except Exception:
        return False


def _livello(obj):
    try:
        if hasattr(obj, "livello_personaggio"):
            return obj.livello_personaggio()
        return obj.db.livello
    except Exception:
        return None


# ----------------------------------------------- chiamate dai moduli di gioco


def morte(vittima, uccisore=None):
    """Un personaggio giocante muore (world/combat.py). Se a ucciderlo e'
    un altro personaggio giocante, registra anche un evento pk."""
    try:
        stanza = vittima.location
        dati = {
            "personaggio": _nome(vittima), "personaggio_id": _id(vittima),
            "livello": _livello(vittima),
            "uccisore": _nome(uccisore), "uccisore_id": _id(uccisore),
            "uccisore_giocatore": bool(uccisore is not None and _e_personaggio(uccisore)),
            "stanza": _nome(stanza), "stanza_id": _id(stanza),
        }
        if uccisore is not None:
            testo = f"{_nome(vittima)} muore per mano di {_nome(uccisore)}"  # non tradurre
        else:
            testo = f"{_nome(vittima)} muore"  # non tradurre
        if stanza is not None:
            testo += f" ({_nome(stanza)})"
        registra("morte", testo, **dati)
        if uccisore is not None and uccisore is not vittima and _e_personaggio(uccisore):
            registra("pk", f"{_nome(uccisore)} uccide {_nome(vittima)}",  # non tradurre
                     uccisore=_nome(uccisore), uccisore_id=_id(uccisore),
                     vittima=_nome(vittima), vittima_id=_id(vittima),
                     stanza=_nome(stanza), stanza_id=_id(stanza))
    except Exception:
        pass


def uccisione(uccisore, vittima):
    """Un personaggio giocante uccide un NPC (typeclasses/npcs.py)."""
    try:
        specie = vittima.db.bestiario_chiave
        stanza = vittima.location
        registra(
            "uccisione",
            f"{_nome(uccisore)} uccide {_nome(vittima)}",  # non tradurre
            personaggio=_nome(uccisore), personaggio_id=_id(uccisore),
            vittima=_nome(vittima), vittima_id=_id(vittima),
            specie=specie, mostro=bool(specie), livello=vittima.db.livello,
            stanza=_nome(stanza), stanza_id=_id(stanza),
        )
    except Exception:
        pass


def livello(personaggio, nuovo_livello=None):
    """Un personaggio sale di livello (world/esperienza.py)."""
    try:
        prof = personaggio.db.active_profession
        if nuovo_livello is None:
            nuovo_livello = (personaggio.db.professions or {}).get(prof)
        registra(
            "livello",
            f"{_nome(personaggio)} sale al livello {nuovo_livello} ({prof})",  # non tradurre
            personaggio=_nome(personaggio), personaggio_id=_id(personaggio),
            livello=nuovo_livello, professione=prof,
            livello_personaggio=_livello(personaggio),
        )
    except Exception:
        pass


def remort(personaggio):
    """Un personaggio remorta (world/remort.py)."""
    try:
        volte = personaggio.db.remort_count or 0
        registra("remort", f"{_nome(personaggio)} remorta (remort n. {volte})",  # non tradurre
                 personaggio=_nome(personaggio), personaggio_id=_id(personaggio), volte=volte)
    except Exception:
        pass


def nuovo_personaggio(personaggio, account=None):
    """Fine della creazione del personaggio (world/chargen_menu.py)."""
    try:
        registra(
            "nuovo_personaggio",
            f"Nuovo personaggio: {_nome(personaggio)} (account {_nome(account)})",  # non tradurre
            personaggio=_nome(personaggio), personaggio_id=_id(personaggio),
            account=_nome(account), account_id=_id(account),
            razza=personaggio.db.race, professione=personaggio.db.active_profession,
        )
    except Exception:
        pass


# ------------------------------------------------------- segnali di Evennia


def _dati_sessione(account, session):
    dati = {"account": _nome(account), "account_id": _id(account)}
    if session is not None:
        dati["indirizzo"] = _indirizzo(session)
        dati["protocollo"] = getattr(session, "protocol_key", None)
        dati["sessid"] = getattr(session, "sessid", None)
        try:
            from world.lingua import lingua_di
            dati["lingua"] = lingua_di(session)
        except Exception:
            pass
    return dati


def _indirizzo(session):
    indirizzo = getattr(session, "address", None)
    if isinstance(indirizzo, (tuple, list)):
        indirizzo = indirizzo[0] if indirizzo else None
    return str(indirizzo) if indirizzo else None


def _su_accesso(sender, session=None, **kwargs):
    try:
        dati = _dati_sessione(sender, session)
        registra("accesso", f"{_nome(sender)} entra ({dati.get('indirizzo') or '?'})", **dati)  # non tradurre
    except Exception:
        pass


def _su_uscita(sender, session=None, **kwargs):
    if sender is None:   # una connessione chiusa prima del login
        return
    try:
        dati = _dati_sessione(sender, session)
        registra("uscita", f"{_nome(sender)} esce", **dati)  # non tradurre
    except Exception:
        pass


def _su_nuovo_account(sender, ip=None, **kwargs):
    try:
        registra("nuovo_account", f"Nuovo account: {_nome(sender)}",  # non tradurre
                 account=_nome(sender), account_id=_id(sender), indirizzo=ip)
    except Exception:
        pass


def _su_accesso_fallito(sender, session=None, **kwargs):
    # Non e' fra i tipi del contratto: un tipo a parte, cosi' non si
    # confonde con gli accessi riusciti (statistiche comprese) ma resta
    # visibile chi prova le password.
    try:
        dati = _dati_sessione(sender, session)
        registra("accesso_fallito", f"Accesso fallito per {_nome(sender)}", **dati)  # non tradurre
    except Exception:
        pass


def collega_segnali():
    from evennia.server import signals

    # weak=False: le funzioni sono di modulo, ma Django tiene di norma
    # riferimenti deboli; dispatch_uid evita doppioni dopo un reload.
    signals.SIGNAL_ACCOUNT_POST_LOGIN.connect(_su_accesso, weak=False, dispatch_uid="regia_accesso")
    signals.SIGNAL_ACCOUNT_POST_LOGOUT.connect(_su_uscita, weak=False, dispatch_uid="regia_uscita")
    signals.SIGNAL_ACCOUNT_POST_CREATE.connect(_su_nuovo_account, weak=False,
                                               dispatch_uid="regia_nuovo_account")
    signals.SIGNAL_ACCOUNT_POST_LOGIN_FAIL.connect(_su_accesso_fallito, weak=False,
                                                   dispatch_uid="regia_accesso_fallito")


# ----------------------------------------------- errori dal log del server


class _OsservatoreErrori:
    """Raccoglie le righe di errore del log di Twisted (le tracce di
    logger.log_trace arrivano una riga alla volta) e le scrive come un
    solo evento "errore" un secondo dopo l'ultima riga. Raccoglie anche
    gli avvisi del controllo del battito degli script globali
    (server/conf/at_server_startstop.py). Al massimo MASSIMO_PER_ORA
    eventi l'ora, per non riempire il registro se qualcosa va in loop."""

    MASSIMO_PER_ORA = 120

    def __init__(self):
        self.righe = []
        self.programmato = False
        self.scritti = []
        self.lucchetto = threading.Lock()

    def __call__(self, evento):
        try:
            from twisted.logger import LogLevel, formatEvent

            livello = evento.get("log_level")
            if livello is None:
                return
            testo = formatEvent(evento)
            if livello == LogLevel.error or livello == LogLevel.critical:
                pass
            elif livello == LogLevel.warn and "battito" in testo:
                pass
            else:
                return
            with self.lucchetto:
                self.righe.append(testo)
                if self.programmato:
                    return
                self.programmato = True
            from twisted.internet import reactor

            reactor.callFromThread(reactor.callLater, 1.0, self.scrivi)
        except Exception:
            pass

    def scrivi(self):
        try:
            with self.lucchetto:
                righe, self.righe, self.programmato = self.righe, [], False
            if not righe:
                return
            adesso = time.time()
            self.scritti = [t for t in self.scritti if t > adesso - 3600]
            if len(self.scritti) >= self.MASSIMO_PER_ORA:
                return
            self.scritti.append(adesso)
            testo = "\n".join(righe)
            prima = next((r for r in reversed(righe) if r.strip()), righe[0]).strip()
            registra("errore", prima[:300], traccia=testo[-8000:])
        except Exception:
            pass


_osservatore = _OsservatoreErrori()


def osserva_errori():
    from twisted.logger import globalLogPublisher

    globalLogPublisher.addObserver(_osservatore)
