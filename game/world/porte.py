"""
Porte chiuse a chiave (Fase K, nona tornata): confermate dalla fonte
(helps/open.txt, unica pagina condivisa da OPEN/CLOSE/LOCK/UNLOCK) -
"For doors, players must specify the direction of the door, not its
name" (quindi OPEN NORTH, non OPEN DOOR) e "LOCK and UNLOCK... the
player must have the appropriate key to do this". PICK LOCK (skill gia'
esistente in world/skills.py, mai agganciata a nulla) permette di
scassinare senza chiave.

Semplificazione dichiarata: la fonte cita anche "trunks, chest,
lockers" come oggetti apribili/chiudibili - nessun oggetto del genere
esiste ancora nel nostro mondo (nessuna pagina specifica quali/dove), e
costruire un intero sistema di contenitori chiudibili senza un solo
caso d'uso reale sarebbe stato inventare piu' del necessario: questa
tornata si limita alle PORTE (uscite), che sono anche l'unico
collegamento gia' presente con l'incantesimo Pass Door
(world/magic.py:_effetto_pass_door, world/spells.py) - il vero motivo
per cui questo gap era rimasto aperto.

Audit del 15 dicembre 2026 (CMB-31): prima qualunque uscita del mondo
diventava una porta la prima volta che qualcuno la chiudeva con CLOSE, e
solo da quel lato: chiunque poteva sbarrare qualunque passaggio (contro
mostri, fughe e follia) e la porta restava aperta dall'altra parte. Ora
sono porte solo le uscite con `db.porta` vero (su uno dei due lati: lo
staff le marca con `rendi_porta()` o `@set <uscita>/porta = True`), e
OPEN/CLOSE/LOCK/UNLOCK/PICK agiscono sui due lati insieme. Un'uscita
rimasta chiusa con il vecchio comportamento si puo' sempre riaprire.
Le chiavi sono oggetti con `db.e_chiave` vero, create dallo staff: il
mondo costruito non ne ha, quindi LOCK/UNLOCK/PICK sono pronti ma per ora
non in uso.

Decisione dell'utente del 17 dicembre 2026 (CMB-31): solo porte, senza
chiavi, negli edifici dove la fonte le descrive. Le mette la fase di
COSTRUISCIMONDO metti_porte_degli_edifici() (PORTE_DEGLI_EDIFICI qui
sotto); nascono aperte e, chiuse, si riaprono da sole dopo
SECONDI_PORTA_CHIUSA secondi.
Il lock dinamico "traverse:porta_aperta()" (server/conf/lockfuncs.py)
viene aggiunto alla porta, su entrambi i lati, quando la si chiude.
"""

import random
import time

from world.lingua import N, T, Testo, porta as _porta_lingua

COSTO_SCASSO = 50  # movimento per tentativo di PICK LOCK, scelta di design (non specificato dalla fonte)

# Audit del 15 dicembre 2026 (CMB-31), decisione dell'utente del 17 dicembre:
# porte senza chiavi negli edifici. Una porta chiusa si riapre da sola dopo
# questi secondi, come le porte di un'area al reset nei MUD della famiglia
# della fonte: nessuno (giocatore o mostro errante) resta chiuso fuori o
# dentro per sempre perche' qualcuno se n'e' andato lasciandola chiusa.
# Lo stesso intervallo del ripopolamento di una zona vuota (world/repop.py).
SECONDI_PORTA_CHIUSA = 300


def porta(uscita, maiuscola=False):
    """Come world.lingua.porta, ma in italiano «la porta verso nord» invece
    del solo nome dell'uscita («Apri nord.»): ora che il mondo ha porte vere,
    i messaggi si leggono (audit del 15 dicembre 2026, CMB-31)."""
    nome = (uscita.key or "").strip()
    if nome.lower() == "fuori":  # non tradurre: chiave dell'uscita
        # la porta di un edificio vista da dentro («the out door» non si legge)
        testo = T("la porta d'uscita", "the front door")
    else:
        # in inglese la frase di world.lingua.porta: «the north door», «the door to hall»
        testo = T("la porta verso {uscita}", "{uscita}").format(
            uscita=Testo(nome, _porta_lingua(uscita).per("en")))
    if maiuscola:
        return Testo(testo.per("it")[:1].upper() + testo.per("it")[1:],
                     testo.per("en")[:1].upper() + testo.per("en")[1:])
    return testo


def trova_uscita(personaggio, direzione):
    """Trova un'uscita della stanza attuale che corrisponda a
    <direzione> (chiave o alias, es. 'nord'/'n'; anche in inglese,
    'north'/'n', perche' i nomi inglesi delle uscite sono alias)."""
    stanza = personaggio.location
    if not stanza:
        return None
    direzione = direzione.strip().lower()
    for uscita in stanza.exits:
        nomi = [uscita.key.lower()] + [a.lower() for a in uscita.aliases.all()]
        if direzione in nomi:
            return uscita
    return None


def lato_opposto(uscita):
    """L'uscita che riporta indietro (dalla destinazione alla stanza di
    partenza), o None."""
    origine, destinazione = uscita.location, uscita.destination
    if not origine or not destinazione:
        return None
    for altra in destinazione.exits:
        if altra.destination == origine:
            return altra
    return None


def _lati(uscita):
    opposta = lato_opposto(uscita)
    return [uscita, opposta] if opposta else [uscita]


def e_porta(uscita):
    """Vero se l'uscita e' una porta (db.porta su uno dei due lati)."""
    return any(lato.db.porta for lato in _lati(uscita))


def rendi_porta(uscita, chiusa=False):
    """Per lo staff e i costruttori del mondo: fa di un'uscita una porta,
    su entrambi i lati."""
    for lato in _lati(uscita):
        lato.db.porta = True
        _assicura_lock_porta(lato)
        lato.db.chiusa = bool(chiusa)
        lato.db.chiusa_alle = None


NESSUNA_PORTA = T("Non c'e' nessuna porta in quella direzione.", "There is no door in that direction.")


def _assicura_lock_porta(uscita):
    # Sostituisce il lock "traverse" invece di aggiungerlo in OR: quasi
    # tutte le uscite del mondo hanno il lock di default "traverse:all()"
    # (accesso sempre concesso), e un OR con qualcosa di sempre vero
    # renderebbe porta_aperta() ininfluente (bug scoperto testando: la
    # porta chiusa restava attraversabile da chiunque). porta_aperta()
    # gia' da sola si comporta come "all()" quando la porta e' aperta,
    # quindi non serve preservare il lock precedente - semplificazione
    # dichiarata: se in futuro un'uscita avesse un lock "traverse" piu'
    # articolato (es. legato a un livello minimo), andrebbe combinato qui
    # invece di essere sostituito.
    if "porta_aperta" in uscita.locks.get("traverse"):
        return
    uscita.locks.add("traverse:porta_aperta()")


def apri(personaggio, uscita):
    """OPEN <direzione>. Ritorna (ok, messaggio)."""
    if not uscita.db.chiusa:
        if not e_porta(uscita):
            return False, NESSUNA_PORTA
        return False, T("{Porta} e' gia' aperta.", "{Porta} is already open.").format(Porta=porta(uscita, True))
    if uscita.db.bloccata:
        return False, T("{Porta} e' chiusa a chiave.", "{Porta} is locked.").format(Porta=porta(uscita, True))
    for lato in _lati(uscita):
        lato.db.chiusa = False
        lato.db.chiusa_alle = None
    return True, T("Apri {porta}.", "You open {porta}.").format(porta=porta(uscita))


def chiudi(personaggio, uscita):
    """CLOSE <direzione>. Ritorna (ok, messaggio)."""
    if not e_porta(uscita):
        return False, NESSUNA_PORTA
    if uscita.db.chiusa:
        return False, T("{Porta} e' gia' chiusa.", "{Porta} is already closed.").format(Porta=porta(uscita, True))
    segno = time.time()
    for lato in _lati(uscita):
        _assicura_lock_porta(lato)
        lato.db.chiusa = True
        lato.db.chiusa_alle = segno
    # Audit del 15 dicembre 2026 (CMB-31): si riapre da sola, se nessuno l'ha
    # riaperta (o richiusa) nel frattempo
    from world.magic import _programma
    _programma(SECONDI_PORTA_CHIUSA, riapri_porta_dimenticata, uscita, segno)
    return True, T("Chiudi {porta}.", "You close {porta}.").format(porta=porta(uscita))


def riapri_porta_dimenticata(uscita, segno):
    """Callback di chiudi(): riapre la porta chiusa SECONDI_PORTA_CHIUSA fa,
    se e' ancora quella chiusura (db.chiusa_alle uguale al segno) e non e'
    chiusa a chiave. Lo annuncia nelle due stanze."""
    if uscita is None or not getattr(uscita, "pk", None) or not uscita.db.chiusa:
        return
    if uscita.db.chiusa_alle != segno or uscita.db.bloccata:
        return
    for lato in _lati(uscita):
        lato.db.chiusa = False
        lato.db.chiusa_alle = None
        if lato.location:
            lato.location.msg_contents(T("{Porta} si riapre cigolando.", "{Porta} creaks open again.").format(
                Porta=porta(lato, True)))


def blocca(personaggio, uscita, chiave):
    """LOCK <direzione>, tenendo in mano <chiave>. Ritorna (ok, messaggio)."""
    if not e_porta(uscita):
        return False, NESSUNA_PORTA
    if not uscita.db.chiusa:
        return False, T("{Porta} deve prima essere chiusa.", "{Porta} must be closed first.").format(Porta=porta(uscita, True))
    if uscita.db.bloccata:
        return False, T("{Porta} e' gia' chiusa a chiave.", "{Porta} is already locked.").format(Porta=porta(uscita, True))
    if not chiave or not chiave.db.e_chiave:
        return False, T("Non tieni in mano una chiave.", "You are not holding a key.")
    # revisione della tornata 3: la stessa chiave vale per i due lati della porta
    if chiave.db.apre and chiave.db.apre not in _lati(uscita):
        return False, T("{chiave} apre gia' un'altra serratura.", "{chiave} already opens another lock.").format(chiave=N(chiave))
    chiave.db.apre = uscita
    for lato in _lati(uscita):
        lato.db.bloccata = True
        lato.db.chiave_id = chiave.dbref
    return True, T("Chiudi a chiave {porta} con {chiave}.", "You lock {porta} with {chiave}.").format(porta=porta(uscita), chiave=N(chiave))


def sblocca(personaggio, uscita, chiave):
    """UNLOCK <direzione>, tenendo in mano <chiave>. Ritorna (ok, messaggio)."""
    if not uscita.db.bloccata:
        return False, T("{Porta} non e' chiusa a chiave.", "{Porta} is not locked.").format(Porta=porta(uscita, True))
    if not chiave or chiave.db.apre not in _lati(uscita):
        return False, T("{chiave} non apre questa serratura.", "{chiave} does not open this lock.").format(
            chiave=N(chiave) if chiave else T("quello che tieni in mano", "What you are holding"))
    for lato in _lati(uscita):
        lato.db.bloccata = False
    return True, T("Apri la serratura di {porta} con {chiave}.", "You unlock {porta} with {chiave}.").format(porta=porta(uscita), chiave=N(chiave))


def tenta_scasso(personaggio, uscita):
    """PICK <direzione>: scassina senza chiave, con probabilita' legata
    al rating in Scasso (skill "pick_lock", finora mai agganciata a
    nulla). Formula non specificata dalla fonte: scelta di design
    esplicita, facile da ritarare. Ritorna (ok, messaggio)."""
    if not uscita.db.bloccata:
        return False, T("{Porta} non e' chiusa a chiave.", "{Porta} is not locked.").format(Porta=porta(uscita, True))
    rating = personaggio.skill_rating("pick_lock")
    if rating <= 0:
        return False, T("Non conosci la skill Scasso.", "You don't know the Pick Lock skill.")
    if (personaggio.db.move or 0) < COSTO_SCASSO:
        return False, T("Sei troppo stanco per tentare uno scasso.", "You are too tired to try picking a lock.")
    personaggio.db.move -= COSTO_SCASSO
    probabilita = min(90, 20 + rating // 2)
    if random.uniform(0, 100) <= probabilita:
        for lato in _lati(uscita):
            lato.db.bloccata = False
        return True, T("Scassini la serratura di {porta}!", "You pick the lock of {porta}!").format(porta=porta(uscita))
    return False, T("Il tentativo di scassinare {porta} fallisce.", "Your attempt to pick the lock of {porta} fails.").format(porta=porta(uscita))


# Audit del 15 dicembre 2026 (CMB-31), decisione dell'utente del 17 dicembre:
# le porte degli edifici dove la fonte le descrive. Ogni voce e' il tag
# dell'edificio di Arkham (categoria arkham_building, world/rooms_arkham_edifici.py):
# la porta e' l'uscita fra l'edificio e la sua via, sui due lati.
# - miskatonic_university: "when you leave Miskatonic U. from the northern
#   door" (research/site_corpus/guides_avoidstarving.txt); la stanza descrive
#   il cancello dell'ingresso principale;
# - miskatonic_synagogue: «il portale d'ingresso in legno scolpito»;
# - barlows_butcher: le carcasse ondeggiano «a ogni apertura di porta»;
# - wingham_shipwright: l'odore «si respira fin dall'ingresso» («right at the door»).
# Le altre porte nominate dal mondo non sono uscite (il caveau della banca,
# la porta senza targa dell'ospedale) o non sono edifici (le porte della
# citta' del Cairo, il cancello di Zoog Village): restano passaggi aperti.
PORTE_DEGLI_EDIFICI = (
    "miskatonic_university",
    "miskatonic_synagogue",
    "barlows_butcher",
    "wingham_shipwright",
)


def metti_porte_degli_edifici():
    """Fase di COSTRUISCIMONDO: fa porte (aperte) le uscite fra gli edifici
    di PORTE_DEGLI_EDIFICI e la loro via. Idempotente: una porta gia'
    presente non si tocca (resta aperta o chiusa com'e'). Non crea oggetti.
    Ritorna {edificio: "nuova" | "c'era" | "manca"}."""
    from evennia.utils import search
    esito = {}
    for chiave in PORTE_DEGLI_EDIFICI:
        stanze = search.search_tag(f"building_{chiave}", category="arkham_building")
        uscita = None
        if stanze:
            uscita = next((u for u in stanze[0].exits if u.key == "fuori" and u.destination), None)  # non tradurre
        if not uscita or not lato_opposto(uscita):
            esito[chiave] = "manca"  # non tradurre
            continue
        if all(lato.db.porta for lato in _lati(uscita)):
            for lato in _lati(uscita):
                _assicura_lock_porta(lato)
            esito[chiave] = "c'era"  # non tradurre
            continue
        rendi_porta(uscita, chiusa=False)
        esito[chiave] = "nuova"  # non tradurre
    return esito
