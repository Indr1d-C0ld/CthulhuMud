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
mondo costruito non ne ha (ne' porte), quindi il sistema e' pronto ma
per ora non in uso.
Il lock dinamico "traverse:porta_aperta()" (server/conf/lockfuncs.py)
viene aggiunto alla porta, su entrambi i lati, quando la si chiude.
"""

import random

from world.lingua import N, T, porta

COSTO_SCASSO = 50  # movimento per tentativo di PICK LOCK, scelta di design (non specificato dalla fonte)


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
        return False, T("{Porta} e' gia' aperta/o.", "{Porta} is already open.").format(Porta=porta(uscita, True))
    if uscita.db.bloccata:
        return False, T("{Porta} e' chiusa/o a chiave.", "{Porta} is locked.").format(Porta=porta(uscita, True))
    for lato in _lati(uscita):
        lato.db.chiusa = False
    return True, T("Apri {porta}.", "You open {porta}.").format(porta=porta(uscita))


def chiudi(personaggio, uscita):
    """CLOSE <direzione>. Ritorna (ok, messaggio)."""
    if not e_porta(uscita):
        return False, NESSUNA_PORTA
    if uscita.db.chiusa:
        return False, T("{Porta} e' gia' chiusa/o.", "{Porta} is already closed.").format(Porta=porta(uscita, True))
    for lato in _lati(uscita):
        _assicura_lock_porta(lato)
        lato.db.chiusa = True
    return True, T("Chiudi {porta}.", "You close {porta}.").format(porta=porta(uscita))


def blocca(personaggio, uscita, chiave):
    """LOCK <direzione>, tenendo in mano <chiave>. Ritorna (ok, messaggio)."""
    if not e_porta(uscita):
        return False, NESSUNA_PORTA
    if not uscita.db.chiusa:
        return False, T("{Porta} deve prima essere chiusa/o.", "{Porta} must be closed first.").format(Porta=porta(uscita, True))
    if uscita.db.bloccata:
        return False, T("{Porta} e' gia' chiusa/o a chiave.", "{Porta} is already locked.").format(Porta=porta(uscita, True))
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
        return False, T("{Porta} non e' chiusa/o a chiave.", "{Porta} is not locked.").format(Porta=porta(uscita, True))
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
        return False, T("{Porta} non e' chiusa/o a chiave.", "{Porta} is not locked.").format(Porta=porta(uscita, True))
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
