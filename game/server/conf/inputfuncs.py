"""
Input functions

Input functions are always called from the client (they handle server
input, hence the name).

This module is loaded by being included in the
`settings.INPUT_FUNC_MODULES` tuple.

All *global functions* included in this module are considered
input-handler functions and can be called by the client to handle
input.

An input function must have the following call signature:

    cmdname(session, *args, **kwargs)

Where session will be the active session and *args, **kwargs are extra
incoming arguments and keyword properties.

A special command is the "default" command, which is will be called
when no other cmdname matches. It also receives the non-found cmdname
as argument.

    default(session, cmdname, *args, **kwargs)

"""

# def oob_echo(session, *args, **kwargs):
#     """
#     Example echo function. Echoes args, kwargs sent to it.
#
#     Args:
#         session (Session): The Session to receive the echo.
#         args (list of str): Echo text.
#         kwargs (dict of str, optional): Keyed echo text
#
#     """
#     session.msg(oob=("echo", args, kwargs))
#
#
# def default(session, cmdname, *args, **kwargs):
#     """
#     Handles commands without a matching inputhandler func.
#
#     Args:
#         session (Session): The active Session.
#         cmdname (str): The (unmatched) command name
#         args, kwargs (any): Arguments to function.
#
#     """
#     pass


# ---------------------------------------------------------------------
# Correzioni per i client MUD (audit totale)
# ---------------------------------------------------------------------
#
# Questo modulo viene caricato DOPO evennia.server.inputfuncs
# (settings.INPUT_FUNC_MODULES) e le funzioni con lo stesso nome
# sostituiscono quelle di Evennia: e' il posto previsto per correggerle
# senza toccare la libreria, dove una modifica sparirebbe al primo
# aggiornamento.


_CONTROLLO = None


def ripulisci_testo(txt):
    """Il testo di un giocatore, senza cio' che puo' falsificare o
    sporcare lo schermo altrui.

    Audit del 15 dicembre 2026 (ACC-4): Evennia toglie i link MXP in
    ingresso con una sola passata, e il trucco del doppio |l
    (|l|lca|ltc|le...) lasciava arrivare a tutti un link cliccabile che
    faceva eseguire "drop all" o "chardelete"; |/ andava a capo e
    permetteva di imitare righe di sistema, di PNG o dello staff; le
    sequenze ESC grezze cancellavano lo schermo degli altri. Un punto solo
    copre telnet, client web, chat prima del login e tutti i comandi."""
    import re

    from evennia.utils.ansi import strip_mxp, strip_unsafe_tokens

    global _CONTROLLO
    if _CONTROLLO is None:
        _CONTROLLO = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")
    if not isinstance(txt, str):
        return txt
    # a capo e tab grezzi (dal client web arrivano dentro una sola riga)
    # diventano spazi: anche loro permettevano di falsificare una riga
    txt = _CONTROLLO.sub("", txt.replace("\r\n", " ").replace("\n", " ").replace("\r", " ").replace("\t", " "))
    for _ in range(10):
        pulito = strip_mxp(txt)
        if pulito == txt:
            break
        txt = pulito
    return strip_unsafe_tokens(txt)


def _e_staff(session):
    """Lo staff (Builder e oltre) scrive descrizioni e messaggi a piu'
    righe: per lui il testo resta com'e'."""
    account = getattr(session, "account", None) if getattr(session, "logged_in", False) else None
    try:
        return bool(account and account.check_permstring("Builder"))
    except Exception:
        return False


def _congelato(session, puppet):
    """Vero se chi scrive e' congelato (FREEZE).

    Audit del 15 dicembre 2026 (CMB-28): il blocco guardava solo il
    personaggio controllato. Fuori dal personaggio (all'ingresso la
    sessione non ne controlla nessuno) un giocatore congelato usava PAGE
    e i canali, e poteva entrare con un altro personaggio; e il corpo di
    uno Yithiano congelato mentre possiede un PNG non bloccava nulla. Ora
    vale anche il congelamento di uno qualunque dei personaggi dell'account
    e del corpo originale dello Yithiano."""
    try:
        if puppet is not None:
            if puppet.db.frozen:
                return True
            originale = puppet.db.yithian_originale
            return bool(originale is not None and originale.db.frozen)
        if not getattr(session, "logged_in", False):
            return False
        account = getattr(session, "account", None)
        if account is None or _e_staff(session):
            return False
        return any(getattr(p.db, "frozen", False) for p in account.characters.all())
    except Exception:
        return False


def _e_quit(txt, puppet=None):
    """QUIT resta permesso anche a chi e' congelato (CMB-28): prima doveva
    chiudere la connessione dal client. Fuori dal personaggio resta anche
    IC: un account ha un solo personaggio (MAX_NR_CHARACTERS = 1), e da
    congelato deve poter tornarci per vedere che cosa succede, come
    promette l'aiuto di FREEZE."""
    parola = txt.strip().split(None, 1)[0].lower() if txt.strip() else ""
    parola = parola.lstrip("@")
    return parola in ("quit", "quit/all") or (puppet is None and parola in ("ic", "puppet"))


def _bloccato_dal_sonno(puppet, txt):
    """Audit del 15 dicembre 2026 (CMB-15): chi dorme (SLEEP) puo' usare
    solo WAKE, STAND e i comandi d'informazione; restano liberi i comandi
    fuori dal personaggio (OOC, QUIT, PAGE, canali). Vedi
    world/posizione.py:comando_permesso_nel_sonno. Decisione dell'utente
    del 17 dicembre: lo stesso vale per chi e' addormentato da un
    incantesimo. Ritorna il messaggio da dare, o None se il comando passa."""
    try:
        from world.posizione import comando_permesso_nel_sonno, sonno_che_limita
        messaggio = sonno_che_limita(puppet)
        if messaggio and not comando_permesso_nel_sonno(puppet, txt):
            return messaggio
    except Exception:
        pass
    return None


def text(session, *args, **kwargs):
    """Ingresso di testo dal client, con il blocco di FREEZE.

    Difetto trovato provandolo dal vivo (13 dicembre 2026): FREEZE
    bloccava i comandi in Character.execute_cmd(), ma l'input di un
    giocatore non passa mai da li'. Evennia lo manda dalla sessione
    direttamente al cmdhandler (evennia/server/inputfuncs.py:text), e
    execute_cmd() viene usato solo per i comandi forzati. Un personaggio
    "congelato" continuava quindi a giocare normalmente.

    Il controllo sta ora qui, l'unico punto da cui passa tutto il testo
    dei giocatori, da telnet come dal client web. Il blocco in
    execute_cmd() resta, per i comandi forzati (FORCE, ORDER).

    Il comando di inattivita' del client (IDLE_COMMAND, mandato in
    automatico per tenere viva la connessione) passa comunque: non e' un
    comando di gioco, e scartarlo farebbe solo cadere la connessione.
    Come da helps/freeze.txt il personaggio continua a vedere quello che
    succede intorno a lui/lei: msg() non e' toccato."""
    from django.conf import settings
    from evennia.server.inputfuncs import text as text_evennia

    from world.lingua import LINGUA_PREDEFINITA, T, imposta_lingua_attiva, lingua_di

    txt = args[0] if args else None
    puppet = getattr(session, "puppet", None)
    if (
        txt is not None
        and txt.strip() not in (settings.IDLE_COMMAND, "")
        and _congelato(session, puppet)
        and not _e_quit(txt, puppet)
    ):
        session.msg(T("|rSei congelato/a: non puoi inserire comandi.|n",
                      "|rYou are frozen: you cannot enter commands.|n"))
        session.update_session_counters()
        return
    sonno = (_bloccato_dal_sonno(puppet, txt)
             if txt is not None and puppet is not None and not _e_staff(session) else None)
    if sonno:
        session.msg(sonno)
        session.update_session_counters()
        return
    if txt is not None and not _e_staff(session):
        args = (ripulisci_testo(txt),) + tuple(args[1:])
    # Le due lingue (world/lingua.py): mentre il comando gira, la lingua
    # attiva e' quella di chi l'ha scritto; finito, si torna
    # all'italiano, la lingua di tick e script.
    imposta_lingua_attiva(lingua_di(session))
    try:
        return text_evennia(session, *args, **kwargs)
    finally:
        imposta_lingua_attiva(LINGUA_PREDEFINITA)
        # le barre dei client grafici: mana speso, ferite curate, riposo
        from world.gmcp import aggiorna_vitali
        aggiorna_vitali(getattr(session, "puppet", None))


def msdp_report(session, *args, **kwargs):
    """MSDP REPORT, corretto.

    In Evennia 6.1 (evennia/server/inputfuncs.py) la funzione originale
    contiene un refuso - kwargs["outputfunc_name":"report"], con i due
    punti al posto di "] =" - che solleva KeyError a ogni chiamata. Mudlet
    la invoca a ogni connessione: il log del server ne conteneva 14 in una
    settimana, tutte cadute durante le sessioni di gioco.

    A monte la corregge la PR evennia/evennia#4010 (aperta il 28 ottobre
    2026): quando sara' in una Evennia rilasciata, questa sostituzione si
    puo' togliere (audit del 15 dicembre 2026, AGG-8)."""
    from evennia.server.inputfuncs import monitor
    kwargs["outputfunc_name"] = "report"
    monitor(session, *args, **kwargs)


def client_grafico(session, *args, **kwargs):
    """Il nostro client web (web/static/webclient/js/plugins/
    cthulhu_pannello.js) dice, appena si collega, che sa disegnare mappa e
    barre: da qui in poi riceve anche lui Room.Info e Char.Vitals (vedi
    world/gmcp.py, _invia). Se il personaggio e' gia' in gioco (accesso
    dal sito, riconnessione) i dati partono subito."""
    if session.protocol_flags.get("CLIENT_GRAFICO"):
        return
    session.update_flags(CLIENT_GRAFICO=True)
    puppet = getattr(session, "puppet", None)
    if puppet is not None:
        from world.gmcp import invia_tutto
        invia_tutto(puppet)


def client_name(session, *args, **kwargs):
    """Core.Hello di Mudlet (nome del client). Lo si registra nei flag del
    protocollo, dove Evennia tiene gia' il nome ricavato dal TTYPE, invece
    di lasciare a ogni connessione un "Input command not recognized"."""
    if args:
        session.update_flags(CLIENTNAME=str(args[0]))


def client_version(session, *args, **kwargs):
    """Core.Hello di Mudlet (versione del client). Vedi client_name."""
    if args:
        session.update_flags(CLIENTVERSION=str(args[0]))


def supports_add(session, *args, **kwargs):
    """Core.Supports.Add: il client annuncia i moduli GMCP che gestisce.
    Il server manda comunque Room.Info e Char.Vitals a chi ha negoziato
    il GMCP, quindi non c'e' nulla da fare: si accetta in silenzio."""
    return


def external_discord_get(session, *args, **kwargs):
    """Richiesta dell'integrazione Discord di Mudlet: il gioco non ha una
    presenza Discord da comunicare. Accettata in silenzio."""
    return
