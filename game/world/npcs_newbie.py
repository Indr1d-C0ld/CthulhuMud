"""
NPC di esempio per testare LEARN/PRACTICE (M2).

Non e' ancora il sistema di building NPC completo (vedi Architettura
Balthasar §02, §06): un solo insegnante di prova nella sala comune di
Arkham, sufficiente a rendere provabili i comandi learn/practice/debate.
"""

from evennia.utils import create, search

from world.lingua import T, imposta_bilingue, imposta_inglese

TAG_CATEGORY = "start_npc"

DESC_ARMITAGE = T(
    "Il bibliotecario capo della Miskatonic University, con un aspetto "
    "curato ma lo sguardo di chi ha letto troppi libri proibiti.",
    "The head librarian of Miskatonic University, neatly groomed but with "
    "the gaze of a man who has read too many forbidden books.")

# Le battute dei trigger, per fase. Nel database vanno in due chiavi
# della voce: "dice" (italiano) e "dice_en" (inglese), che legge
# world/events.py.
DICE_ARMITAGE = {
    "reaction": T("Attento a pronunciare certi nomi ad alta voce, {attore}... "
                  "i muri di questa universita' hanno orecchie, e alcuni libri hanno occhi.",
                  "Careful about speaking certain names aloud, {attore}... "
                  "the walls of this university have ears, and some books have eyes."),
    "challenge": T("Niente violenza nella sala di lettura, {attore}! Ne va della mia incolumita' "
                   "e della vostra reputazione accademica.",
                   "No violence in the reading room, {attore}! My own safety "
                   "is at stake, and so is your academic reputation."),
}

NOME_TOPO = T("un topo enorme", "a giant rat")
DESC_TOPO = T(
    "Un topo dalle dimensioni innaturali, intrufolatosi tra le pile di "
    "libri della sala comune. I suoi occhietti rossi non promettono nulla di buono.",
    "A rat of unnatural size that has crept in among the stacks of books "
    "in the common room. Its little red eyes promise nothing good.")


def _allinea_armitage(npc):
    """Descrizione e battute inglesi di Armitage (idempotente)."""
    imposta_bilingue(npc, "desc", DESC_ARMITAGE)
    trigger = list(npc.db.triggers or [])
    for voce in trigger:
        dice = DICE_ARMITAGE.get(voce.get("fase"))
        if dice and voce.get("dice"):
            voce["dice_en"] = dice.per("en")
    npc.db.triggers = trigger


def _allinea_topo(mob):
    imposta_inglese(mob, nome=NOME_TOPO.per("en"), alias=("rat",))
    imposta_bilingue(mob, "desc", DESC_TOPO)


def crea_npc_newbie():
    """Crea (se non esiste gia') Dr. Henry Armitage nella sala comune di
    Arkham: insegna le skill di base dell'hub e funge anche da bersaglio
    per PRACTICE/DEBATE. Idempotente."""
    from world.rooms_newbie import stanza_per_ruolo

    tag = "armitage"
    esistente = search.search_tag(tag, category=TAG_CATEGORY)
    if esistente:
        _allinea_armitage(esistente[0])
        return esistente[0]

    stanza = stanza_per_ruolo("arkham_miskatonic", "recall")
    npc = create.create_object(
        "typeclasses.npcs.NPC",
        key="Dr. Henry Armitage",
        location=stanza,
    )
    npc.db.skills_insegnabili = [
        "arkham", "education", "streetwise", "world_affairs", "occult", "debating",
        "spell_casting", "cure_light", "shocking_grasp", "bless",
        "detect_magic", "mask_self", "clairvoyance",
    ]
    npc.db.is_practice_trainer = True
    npc.db.triggers = [
        {
            "fase": "reaction",
            "tipo": "icc",
            "sottotipo": "say",
            "template": "occult|cthulhu|necronomicon",  # non tradurre: parole che fanno scattare il trigger
            "dice": DICE_ARMITAGE["reaction"].per("it"),
            "dice_en": DICE_ARMITAGE["reaction"].per("en"),
        },
        {
            "fase": "challenge",
            "tipo": "attack",
            "sottotipo": "kill",
            "solo_se_vittima": True,
            "blocca": True,
            "dice": DICE_ARMITAGE["challenge"].per("it"),
            "dice_en": DICE_ARMITAGE["challenge"].per("en"),
        },
    ]
    npc.tags.add(tag, category=TAG_CATEGORY)
    _allinea_armitage(npc)
    return npc


def crea_mob_test():
    """Crea (se non esiste gia') un piccolo NPC ostile nella sala comune di
    Arkham, solo per provare il combattimento (M3). Placeholder: il
    sistema di building/mobprogs vero arrivera' con Architettura
    Balthasar §06."""
    from world.rooms_newbie import stanza_per_ruolo

    tag = "topo_test"
    esistente = search.search_tag(tag, category=TAG_CATEGORY)
    if esistente:
        _allinea_topo(esistente[0])
        return esistente[0]

    stanza = stanza_per_ruolo("arkham_miskatonic", "recall")
    mob = create.create_object(
        "typeclasses.npcs.NPC",
        key=NOME_TOPO.per("it"),
        location=stanza,
    )
    _allinea_topo(mob)
    mob.db.hp = 8
    mob.db.hp_max = 8
    mob.db.livello = 1
    mob.db.skills = {"hand_to_hand": 20, "dodge": 10}
    mob.db.ostile = False  # per ora si difende solo se attaccato, non aggredisce
    mob.tags.add(tag, category=TAG_CATEGORY)
    return mob
