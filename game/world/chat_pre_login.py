"""
CHAT (Fase K, nona tornata): confermato dalla fonte (helps/ooc.txt,
elencato assieme agli altri canali OOC) come canale "used for answering
questions of curious people who are checking out the game" - quindi
raggiungibile PRIMA del login, un concetto distinto dai canali Evennia
nativi (Channel/Account, entrambi richiedono un account gia' autenticato
- vedi world/canali.py). Dichiarato esplicitamente fuori scope in quella
tornata proprio per questo motivo; risolto qui con un broadcast diretto
a livello di Session invece che di Canale Evennia.

Raggiunge letteralmente OGNI sessione connessa (incluse quelle ancora
alla schermata di connessione, tramite
evennia.SESSION_HANDLER.get_sessions(include_unloggedin=True)) - non
richiede alcuna iscrizione ne' un account per essere letto o scritto.
"""

import time

import evennia

from world.lingua import T

# Analisi del 13 dicembre 2026: il canale era aperto a chiunque si
# colleghi, senza account, e non aveva alcun limite. Una sessione anonima
# poteva inondare di messaggi tutti i giocatori, aggirare un ban per IP
# (controllato solo al login) e usare i codici colore per imitare i
# messaggi di sistema. Valori scelti per l'uso previsto dalla fonte:
# qualche domanda di chi sta valutando il gioco.
LUNGHEZZA_MASSIMA = 300
INTERVALLO_MINIMO_SECONDI = 3
MESSAGGI_PER_MINUTO = 6
# Audit del 15 dicembre 2026 (ACC-6): i contatori stavano nella sessione,
# e bastava riconnettersi per azzerarli (14 messaggi in 15 secondi). Ora
# valgono per indirizzo, con un tetto per tutti gli anonimi insieme.
MESSAGGI_PER_MINUTO_TUTTI = 20
_INVII_PER_INDIRIZZO = {}
_INVII_TUTTI = []


def _nome_mittente(session):
    puppet = session.get_puppet() if hasattr(session, "get_puppet") else None
    if puppet:
        return puppet.key
    account = session.get_account() if hasattr(session, "get_account") else None
    if account:
        return account.key
    return T("un ospite (sessione #{n})", "a guest (session #{n})").format(n=session.sessid)


def _controlla_limiti(session, testo):
    """Ritorna un messaggio d'errore, o None se l'invio e' consentito."""
    from typeclasses.accounts import Account
    from world.ban import normalizza_indirizzo
    if Account.is_banned(ip=session.address):
        return T("Il tuo indirizzo e' bandito: non puoi usare la chat.",
                 "Your address is banned: you cannot use the chat.")
    if len(testo) > LUNGHEZZA_MASSIMA:
        return T("Messaggio troppo lungo: al massimo {n} caratteri.",
                 "Message too long: {n} characters at most.").format(n=LUNGHEZZA_MASSIMA)
    adesso = time.time()
    indirizzo = normalizza_indirizzo(session.address)
    for chiave in [k for k, v in _INVII_PER_INDIRIZZO.items() if not v or adesso - v[-1] > 60]:
        del _INVII_PER_INDIRIZZO[chiave]
    recenti = [t for t in _INVII_PER_INDIRIZZO.get(indirizzo, []) if adesso - t < 60]
    _INVII_TUTTI[:] = [t for t in _INVII_TUTTI if adesso - t < 60]
    if recenti and adesso - recenti[-1] < INTERVALLO_MINIMO_SECONDI:
        return T("Piano: aspetta qualche secondo prima di scrivere di nuovo.",
                 "Easy: wait a few seconds before writing again.")
    if len(recenti) >= MESSAGGI_PER_MINUTO:
        return T("Hai scritto troppi messaggi nell'ultimo minuto: aspetta un poco.",
                 "You have sent too many messages in the last minute: wait a little.")
    if len(_INVII_TUTTI) >= MESSAGGI_PER_MINUTO_TUTTI and not session.logged_in:
        return T("La chat e' molto affollata: riprova fra un minuto.",
                 "The chat is very busy: try again in a minute.")
    recenti.append(adesso)
    _INVII_PER_INDIRIZZO[indirizzo] = recenti
    _INVII_TUTTI.append(adesso)
    return None


def invia_chat(session_mittente, testo):
    """Manda <testo> a TUTTE le sessioni connesse, loggate o meno.
    Ritorna un messaggio d'errore per il mittente, o None se l'ha inviato."""
    errore = _controlla_limiti(session_mittente, testo)
    if errore:
        return errore
    mittente = _nome_mittente(session_mittente)
    # "||" e' la barra verticale letterale nel markup di Evennia: cosi' i
    # codici colore scritti dal mittente si vedono come testo e non
    # possono imitare un messaggio di sistema.
    testo = testo.replace("|", "||")
    # il nome di un ospite e' un T(): "+" lo tiene bilingue, e ogni
    # sessione lo legge nella sua lingua (ServerSession.data_out)
    messaggio = "|y[CHAT] " + mittente + ":|n " + testo
    for sessione in evennia.SESSION_HANDLER.get_sessions(include_unloggedin=True):
        sessione.msg(messaggio)
