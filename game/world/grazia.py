"""
Tempo di grazia alla caduta della linea in combattimento.

Audit del 15 dicembre 2026 (CMB-9), decisione dell'utente del 17
dicembre 2026: se a un giocatore che combatte cade la connessione, il
personaggio non esce subito dal mondo (sarebbe una fuga gratuita, senza
i costi di FLEE). Resta nella stanza per TEMPO_DI_GRAZIA_SECONDI e
continua a battersi da solo, con l'attacco automatico dei round
(world/combat.py:risolvi_round): subisce, colpisce, puo' morire.

- Chi si ricollega in tempo con lo stesso account entra fuori dal
  personaggio (AUTO_PUPPET_ON_LOGIN = False) e con IC lo riprende dov'e'
  (Character.at_post_puppet chiama termina_grazia).
- Alla scadenza il personaggio esce dal mondo come a ogni uscita:
  `prelogout_location`, location None, combattimento chiuso.
- Se il combattimento finisce prima (avversario morto o fuggito, WIMPY)
  esce subito: il tempo di grazia serve solo a non sfuggire allo scontro,
  e un corpo inerte lasciato nella stanza fino alla scadenza sarebbe solo
  un bersaglio. Se muore, vale la morte da scollegato (CMB-11).
- Fuori dal combattimento non cambia niente.

Il punto d'aggancio e' Character.at_post_unpuppet: Evennia lo chiama da
Account.unpuppet_object, che e' la strada di OGNI disconnessione (caduta
della linea, BOOT, ban, IDLE_TIMEOUT, logout dell'altra sessione con
MULTISESSION_MODE 0, spegnimento del server: quest'ultimo pero' non da'
grazia, vedi IN_SPEGNIMENTO). Le uscite volontarie
(QUIT, OOC, IC su un altro personaggio, CHARDELETE) passano dallo stesso
punto, ma in combattimento sono gia' rifiutate (CMB-9, ACC-18): quindi
un personaggio che combatte e perde l'ultima sessione e' sempre una
disconnessione non voluta da lui.

La scadenza e' un `delay` PERSISTENTE (TaskHandler di Evennia): resta nel
database, sopravvive al reload e al riavvio, e se il server resta spento
oltre la scadenza scatta subito alla ripartenza. Per sicurezza
`ripulisci_all_avvio` (chiamata da at_server_start) fa uscire chi e'
rimasto in grazia oltre la scadenza, nel caso un compito sia andato perso.

Lo stato sta nell'attributo `grazia` del personaggio: {"scadenza": epoch,
"segno": stringa, "compito": id del TaskHandler}. Il segno distingue una
grazia dall'altra: un compito vecchio (il giocatore si e' ricollegato e
poi e' caduto di nuovo) trova un segno diverso e non fa nulla.
"""

import time
import uuid

from evennia.utils import logger

from world.lingua import T

# Regolabile dalla regia (world/regia/regolazioni.py). 0 = nessuna grazia:
# la caduta della linea fa uscire subito, come prima del 17 dicembre 2026.
TEMPO_DI_GRAZIA_SECONDI = 30

ATTRIBUTO = "grazia"

# Decisione dell'utente del 22 dicembre 2026: allo spegnimento del server
# nessuna grazia. Chi era collegato e combatteva non ha colpa: esce subito,
# con il combattimento chiuso, invece di ritrovarsi nello scontro alla
# ripartenza. Lo mette vero Character.at_server_shutdown, che Evennia chiama
# per tutti gli oggetti PRIMA di scollegare gli account; vive in memoria,
# quindi il server che riparte riparte da falso. Il reload non passa di qui.
# BOOT, ban e caduta della linea restano una grazia normale.
IN_SPEGNIMENTO = False

# Margine oltre la scadenza prima che la pulizia all'avvio intervenga da
# sola (il compito persistente scatta comunque per primo).
_MARGINE_PULIZIA_SECONDI = 5


def segnala_spegnimento():
    global IN_SPEGNIMENTO
    IN_SPEGNIMENTO = True


def _esiste(obj):
    return obj is not None and bool(getattr(obj, "pk", None))


def _collegato(personaggio):
    try:
        return bool(personaggio.sessions.count())
    except Exception:
        return False


def _dati(personaggio):
    if not _esiste(personaggio):
        return None
    dati = personaggio.attributes.get(ATTRIBUTO, default=None)
    return dati if dati else None


def combatte(personaggio):
    """Vero se il personaggio sta combattendo: ha un bersaglio, oppure
    qualcuno nella stanza ha lui per bersaglio (chi viene attaccato e
    mancato non contrattacca ancora, ma e' gia' in mezzo allo scontro)."""
    if not _esiste(personaggio) or personaggio.location is None:
        return False
    if personaggio.db.combat_target is not None:
        return True
    for presente in personaggio.location.contents:
        if presente is personaggio:
            continue
        db = getattr(presente, "db", None)
        if db is not None and db.combat_target is personaggio:
            return True
    return False


def in_grazia(personaggio):
    """Vero per un personaggio scollegato che resta nel mondo per il
    tempo di grazia."""
    return bool(_dati(personaggio)) and personaggio.location is not None and not _collegato(personaggio)


def scadenza(personaggio):
    """Secondi che mancano alla fine della grazia (None se non c'e')."""
    dati = _dati(personaggio)
    if not dati:
        return None
    return max(0.0, float(dati.get("scadenza", 0)) - time.time())


def ingaggiati(personaggio, altro):
    """Vero se `altro` (o chi lo controlla, per un seguace o un evocato)
    sta gia' combattendo con `personaggio`: lo ha per bersaglio, o ne e'
    il bersaglio."""
    if altro is None:
        return False
    from world.pk import responsabile

    for chi in {altro, responsabile(altro)}:
        db = getattr(chi, "db", None)
        if db is None:
            continue
        if db.combat_target is personaggio or personaggio.db.combat_target is chi:
            return True
    return False


def avvia_grazia(personaggio):
    """Chiamata quando un personaggio nel mondo resta senza sessioni.
    Se combatte (e la grazia non e' disattivata dalla regia), lo lascia
    nella stanza e programma l'uscita. Ritorna True se la grazia e'
    cominciata: allora chi chiama NON deve togliere il personaggio dal
    mondo."""
    secondi = TEMPO_DI_GRAZIA_SECONDI or 0
    if secondi <= 0 or not _esiste(personaggio) or personaggio.location is None:
        return False
    if _collegato(personaggio) or not getattr(personaggio, "vivo", True):
        return False
    if not combatte(personaggio):
        return False
    if IN_SPEGNIMENTO:
        _chiudi_combattimento(personaggio)
        return False
    _annulla_compito(personaggio)
    segno = uuid.uuid4().hex
    dati = {"scadenza": time.time() + secondi, "segno": segno, "compito": None}
    personaggio.attributes.add(ATTRIBUTO, dati)
    try:
        from evennia.utils import delay

        compito = delay(secondi, scadenza_grazia, personaggio, segno, persistent=True)
        dati["compito"] = getattr(compito, "task_id", None)
        personaggio.attributes.add(ATTRIBUTO, dati)
    except Exception:
        # senza il compito resta la pulizia all'avvio, ma qui e ora il
        # personaggio deve uscire: niente grazia
        logger.log_trace("grazia: compito di scadenza non programmato")  # non tradurre
        personaggio.attributes.remove(ATTRIBUTO)
        return False
    personaggio.location.msg_contents(
        T("{chi} sembra assente, ma continua a battersi d'istinto.",
          "{chi} seems absent, but keeps fighting on instinct."),
        mapping={"chi": personaggio}, exclude=[personaggio],
    )
    logger.log_info(f"grazia: {personaggio.key} (#{personaggio.id}) scollegato in combattimento, "  # non tradurre
                    f"resta per {secondi} s")
    return True


def _annulla_compito(personaggio):
    """Toglie dal TaskHandler il compito di scadenza della grazia in corso,
    solo se e' davvero il suo (stessi argomenti): gli id si riusano."""
    dati = _dati(personaggio)
    if not dati or dati.get("compito") is None:
        return
    try:
        from evennia.scripts.taskhandler import TASK_HANDLER

        voce = TASK_HANDLER.tasks.get(dati["compito"])
        if voce and list(voce[2])[-1:] == [dati.get("segno")]:
            TASK_HANDLER.remove(dati["compito"])
    except Exception:
        logger.log_trace("grazia: compito di scadenza non annullato")  # non tradurre


def termina_grazia(personaggio):
    """Chiude la grazia senza far uscire nessuno (chi si ricollega, chi
    muore, chi esce). Ritorna True se c'era una grazia in corso."""
    if not _dati(personaggio):
        return False
    _annulla_compito(personaggio)
    personaggio.attributes.remove(ATTRIBUTO)
    return True


def _chiudi_combattimento(personaggio):
    """Chiude lo scontro per il personaggio e per chi nella stanza lo aveva
    per bersaglio."""
    for presente in list(personaggio.location.contents):
        db = getattr(presente, "db", None)
        if presente is not personaggio and db is not None and db.combat_target is personaggio:
            presente.ferma_combattimento()
    personaggio.ferma_combattimento()


def _esci(personaggio, motivo):
    """Fine della grazia: il personaggio esce dal mondo come a ogni uscita
    (Character.esci_dal_mondo: messaggio alla stanza, prelogout_location,
    location None) e il combattimento si chiude per lui e per chi lo
    aveva per bersaglio."""
    termina_grazia(personaggio)
    if personaggio.location is None or _collegato(personaggio):
        return
    stanza = personaggio.location
    _chiudi_combattimento(personaggio)
    # ferma_combattimento ha appena chiesto un controllo di fine
    # combattimento: senza grazia non trovera' nulla da fare
    if hasattr(personaggio, "esci_dal_mondo"):
        personaggio.esci_dal_mondo()
    else:
        personaggio.db.prelogout_location = stanza
        personaggio.location = None
    logger.log_info(f"grazia: {personaggio.key} (#{personaggio.id}) esce dal mondo ({motivo})")  # non tradurre


def scadenza_grazia(personaggio, segno):
    """Il compito persistente: scaduto il tempo, chi e' ancora scollegato
    esce. Mai un'eccezione: il TaskHandler la lascerebbe nel database e la
    ripeterebbe a ogni riavvio."""
    try:
        dati = _dati(personaggio)
        if not dati or dati.get("segno") != segno:
            return
        if _collegato(personaggio):
            termina_grazia(personaggio)
            return
        _esci(personaggio, "scadenza")  # non tradurre
    except Exception:
        logger.log_trace("grazia: scadenza non riuscita")  # non tradurre


def fine_combattimento(personaggio):
    """Chiamata da Character.ferma_combattimento: se il personaggio e' in
    grazia, al prossimo giro del reattore controlla se lo scontro e'
    davvero finito (nessun bersaglio, nessuno che lo attacca) e lo fa
    uscire. Rinviato perche' ferma_combattimento si chiama anche a meta'
    della morte di un avversario (gestisci_morte), che ha ancora bisogno
    di chi l'ha ucciso nella stanza."""
    dati = _dati(personaggio)
    if not dati:
        return
    from evennia.utils import delay

    delay(0.5, _controlla_fine_combattimento, personaggio, dati.get("segno"))


def _controlla_fine_combattimento(personaggio, segno):
    try:
        dati = _dati(personaggio)
        if not dati or dati.get("segno") != segno:
            return
        if _collegato(personaggio):
            termina_grazia(personaggio)
            return
        if personaggio.location is None:
            # morto da scollegato (CMB-11) o gia' uscito
            termina_grazia(personaggio)
            return
        if not combatte(personaggio):
            _esci(personaggio, "fine del combattimento")  # non tradurre
    except Exception:
        logger.log_trace("grazia: controllo di fine combattimento non riuscito")  # non tradurre


def ripulisci_all_avvio():
    """Rete di sicurezza all'avvio del server: chi ha ancora una grazia
    scaduta da piu' di qualche secondo esce (un compito perso non deve
    lasciare nessuno nel mondo per sempre); chi ha una grazia ma e' gia'
    fuori dal mondo o collegato perde solo l'attributo. Ritorna quanti
    personaggi ha fatto uscire."""
    from evennia.objects.models import ObjectDB

    usciti = 0
    adesso = time.time()
    for obj in ObjectDB.objects.get_by_attribute(key=ATTRIBUTO):
        try:
            dati = _dati(obj)
            if not dati:
                obj.attributes.remove(ATTRIBUTO)
                continue
            if obj.location is None or _collegato(obj):
                termina_grazia(obj)
                continue
            if float(dati.get("scadenza", 0)) + _MARGINE_PULIZIA_SECONDI <= adesso:
                _esci(obj, "pulizia all'avvio")  # non tradurre
                usciti += 1
        except Exception:
            logger.log_trace(f"grazia: pulizia all'avvio non riuscita per #{obj.id}")  # non tradurre
    return usciti


def avviso_al_rientro(account, session=None):
    """All'accesso: se un personaggio dell'account e' ancora in grazia,
    lo dice e suggerisce IC (l'ingresso e' fuori dal personaggio)."""
    try:
        personaggi = account.characters.all()
    except Exception:
        return
    for personaggio in personaggi:
        if in_grazia(personaggio):
            secondi = int(round(scadenza(personaggio) or 0))
            account.msg(
                T("|r{nome} sta ancora combattendo senza di te|n (ancora {secondi} s): "
                  "scrivi |wic|n per riprenderne il controllo.",
                  "|r{nome} is still fighting without you|n ({secondi} s left): "
                  "type |wic|n to take control again.").format(nome=personaggio.key, secondi=secondi),
                session=session,
            )
