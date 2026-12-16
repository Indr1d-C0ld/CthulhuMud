"""
Seguaci: TAME/RECRUIT/ORDER (Fase K, nona tornata). Confermati dalla
fonte (helps/tame.txt, helps/recruit.txt, helps/order.txt) - segnalati
come gap esplicito fin dalla Fase K settima tornata ("un vero sistema di
seguaci/ORDER per le skill Tame/Recruit"), perche' Ammaliare (Charm
Person, world/magic.py) si appoggiava a una versione semplificata senza
un vero elenco di seguaci ne' un modo per comandarli.

TAME (skill, 200 movimento): confermato dalla fonte che NON funziona su
"sentient NPCs, undead NPCs, and NPCs with even a small amount of
natural intelligence" - qui interpretato cosi': il nostro bestiario
(world/mostri.py) e' fatto interamente di orrori del Mythos senzienti o
non-morti (Ghoul, cultisti, Profondi, mummie, Cani di Tindalos,
Byakhee, Shoggoth, Gug, Bestie Lunari, marinai annegati) - NESSUNO di
questi e' quindi addomesticabile per definizione, coerente con la
fonte. TAME funziona solo su NPC di ambientazione "animaleschi" (senza
db.ostile/db.attacca_a_vista/db.sottorazza), come i pochi gia' presenti
nel mondo (es. "un topo enorme").

RECRUIT (skill passiva, "no special command... works automatically"):
agganciata a typeclasses/rooms.py:Room.at_object_receive() - la stessa
sede gia' usata per l'aggro dei mostri - controllata ogni volta che un
personaggio entra in una stanza, con probabilita' legata al rating.

ORDER (comando): confermato dalla fonte - "you are responsible for the
actions of your followers", qui si limita a inoltrare il comando al
seguace con execute_cmd(), nessuna restrizione aggiuntiva (la fonte
stessa affida la responsabilita' al giocatore, non al sistema).
"""

import random

from evennia.utils import create

from world.lingua import T, N, imposta_bilingue, imposta_inglese

COSTO_TAME = 200  # movimento, confermato dalla fonte ("REQUIRES: 200 movement points")
# Seguaci ottenuti con RECRUIT che si possono avere insieme. La fonte
# non da' un numero: scelta di design (analisi del 13 dicembre 2026).
MAX_SEGUACI_RECLUTATI = 3
PROBABILITA_RECRUIT_BASE = 2   # percentuale per tick di ingresso in stanza, per punto di rating oltre non serve altro

NOMI_SEGUACI_RECRUIT = (
    T("un cane randagio affezionato", "a devoted stray dog"),
    T("un mendicante silenzioso", "a silent beggar"),
    T("un gatto mezzo selvatico", "a half-feral cat"),
    T("un marinaio in congedo senza meta", "an aimless sailor on shore leave"),
)
# Alias inglesi dei seguaci reclutati, nello stesso ordine dei nomi
# (la parola che si scrive: ORDER dog ...)
ALIAS_SEGUACI_RECRUIT = (("dog", "stray"), ("beggar",), ("cat",), ("sailor",))


def _desc_seguace(nome):
    """La descrizione bilingue di un seguace reclutato."""
    return T("{nome}, che ti segue ovunque ora.", "{nome}, who now follows you everywhere.").format(
        nome=nome.capitalize())


def _dai_inglese_seguace(seguace, nome):
    """Nome, descrizione e alias inglesi di un seguace reclutato."""
    alias = ()
    for i, n in enumerate(NOMI_SEGUACI_RECRUIT):
        if n.per("it") == nome.per("it"):
            alias = ALIAS_SEGUACI_RECRUIT[i]
    imposta_inglese(seguace, nome=nome.per("en"), alias=alias)
    imposta_bilingue(seguace, "desc", _desc_seguace(nome))


def allinea_inglese():
    """Da' nome, descrizione e alias inglesi ai seguaci reclutati gia'
    esistenti (nati prima delle due lingue). Idempotente; la chiama
    COSTRUISCIMONDO. Ritorna quanti ne ha toccati."""
    from evennia.objects.models import ObjectDB

    per_chiave = {n.per("it"): n for n in NOMI_SEGUACI_RECRUIT}
    toccati = 0
    for seguace in ObjectDB.objects.get_by_attribute(key="reclutato"):
        nome = per_chiave.get(seguace.key)
        if nome is None:
            continue
        _dai_inglese_seguace(seguace, nome)
        toccati += 1
    return toccati


def e_addomesticabile(npc):
    """Vero se npc puo' essere bersaglio di TAME - vedi nota di modulo:
    nessun mostro senziente/non-morto del bestiario lo e' mai."""
    if not npc or not npc.is_typeclass("typeclasses.npcs.NPC", exact=False):
        return False
    if npc.db.ostile or npc.db.attacca_a_vista or npc.db.sottorazza:
        return False
    if npc.db.negozio or npc.db.incudine:
        return False
    # istruttori, terapeuti, albergatori compresi (NPC.intoccabile): il controllo sul negozio qui
    # sopra c'era gia', ma il Dr. Armitage si poteva addomesticare
    if getattr(npc, "intoccabile", False):
        return False
    return True


def tenta_tame(personaggio, npc):
    """TAME <bersaglio>. Ritorna (ok, messaggio)."""
    rating = personaggio.skill_rating("tame")
    if rating <= 0:
        return False, T("Non conosci la skill Domare.", "You don't know the Tame skill.")
    if not e_addomesticabile(npc):
        return False, T("{nome} non puo' essere addomesticato/a.", "{nome} cannot be tamed.").format(nome=N(npc))
    if npc.db.padrone:
        return False, T("{nome} ha gia' un padrone.", "{nome} already has a master.").format(nome=N(npc))
    if (personaggio.db.move or 0) < COSTO_TAME:
        return False, T("Sei troppo stanco per tentare di addomesticare una creatura.",
                        "You are too tired to try taming a creature.")
    personaggio.db.move -= COSTO_TAME

    probabilita = min(90, 15 + rating // 2)
    if random.uniform(0, 100) > probabilita:
        return False, T("Il tentativo di addomesticare {nome} fallisce.",
                        "Your attempt to tame {nome} fails.").format(nome=N(npc))

    npc.db.padrone = personaggio
    npc.db.ostile = False
    seguaci = personaggio.db.seguaci or []
    seguaci.append(npc)
    personaggio.db.seguaci = seguaci
    return True, T("{nome} e' ora completamente leale a te.", "{nome} is now completely loyal to you.").format(
        nome=N(npc))


def tenta_recruit(personaggio):
    """Chiamata da Room.at_object_receive() a ogni ingresso in stanza:
    possibilita' automatica di attrarre un seguace, legata al rating in
    Reclutare. Nessun comando dedicato (confermato dalla fonte: "no
    special command to use... It works automatically")."""
    rating = personaggio.skill_rating("recruit")
    if rating <= 0:
        return None
    # Analisi del 13 dicembre 2026: nessun tetto. Fino al 15% degli
    # ingressi in una stanza creava un PNG nuovo: il database cresceva
    # senza limite, e a ogni passo si muoveva tutta la fila dei seguaci.
    reclutati = [
        s for s in (personaggio.db.seguaci or [])
        if s is not None and getattr(s, "pk", None) and s.db.reclutato
    ]
    if len(reclutati) >= MAX_SEGUACI_RECLUTATI:
        return None
    probabilita = min(15, rating // 10)
    if random.uniform(0, 100) > probabilita:
        return None

    nome = random.choice(NOMI_SEGUACI_RECRUIT)
    seguace = create.create_object("typeclasses.npcs.NPC", key=nome.per("it"), location=personaggio.location)
    _dai_inglese_seguace(seguace, nome)
    seguace.db.padrone = personaggio
    seguace.db.ostile = False
    seguace.db.reclutato = True
    seguaci = personaggio.db.seguaci or []
    seguaci.append(seguace)
    personaggio.db.seguaci = seguaci
    personaggio.msg(T("|c{nome} inizia a seguirti spontaneamente.|n",
                      "|c{nome} starts following you of their own accord.|n").format(nome=nome.capitalize()))
    return seguace


def sposta_seguaci(personaggio):
    """Da chiamare quando personaggio cambia stanza: i seguaci lo
    seguono automaticamente (confermato implicitamente dalla fonte:
    ORDER li tratta come sempre presenti al fianco del padrone)."""
    seguaci = personaggio.db.seguaci or []
    validi = []
    for seguace in seguaci:
        # "is None" e non solo ".pk": un seguace cancellato (un animale
        # addomesticato che muore, per esempio) diventa None nella lista,
        # e il solo `.pk` sollevava AttributeError. Essendo questa
        # funzione chiamata da at_post_move, bastava un seguace morto per
        # rompere ogni spostamento successivo del padrone.
        if seguace is None or not seguace.pk:
            continue
        validi.append(seguace)
        if seguace.location != personaggio.location and getattr(seguace, "vivo", True):
            seguace.move_to(personaggio.location, quiet=True, move_type="follow")
    if validi != seguaci:
        personaggio.db.seguaci = validi


def ordina(personaggio, testo):
    """ORDER <seguace> <comando> / ORDER ALL <comando>. Ritorna (ok, messaggio)."""
    # vedi la nota in sposta_seguaci: un seguace cancellato diventa
    # None nella lista, e il solo .pk solleverebbe AttributeError.
    seguaci = [s for s in (personaggio.db.seguaci or []) if s is not None and s.pk]
    personaggio.db.seguaci = seguaci
    if not seguaci:
        return False, T("Non hai nessun seguace.", "You have no followers.")
    parti = testo.split(None, 1)
    if len(parti) != 2:
        return False, T("Uso: order <seguace>/all <comando>", "Usage: order <follower>/all <command>")
    bersaglio_testo, comando = parti

    if bersaglio_testo.lower() == "all":
        for seguace in seguaci:
            seguace.execute_cmd(comando)
        return True, T("Ordini a tutti i tuoi seguaci di: {comando}",
                       "You order all your followers to: {comando}").format(comando=comando)

    # anche il nome inglese (db.nome_en) e gli alias: "order dog sit"
    cerca = bersaglio_testo.lower()
    bersaglio = next(
        (s for s in seguaci
         if cerca in s.key.lower()
         or cerca in (s.db.nome_en or "").lower()
         or cerca in [a.lower() for a in s.aliases.all()]),
        None)
    if not bersaglio:
        return False, T("Non hai un seguace chiamato '{nome}'.",
                        "You have no follower called '{nome}'.").format(nome=bersaglio_testo)
    bersaglio.execute_cmd(comando)
    return True, T("Ordini a {nome} di: {comando}", "You order {nome} to: {comando}").format(
        nome=N(bersaglio), comando=comando)
