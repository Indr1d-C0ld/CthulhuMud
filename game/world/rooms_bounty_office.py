"""
Ufficio della Gilda dei Cacciatori di Taglie a Dylath-Leen (Fase G,
decima tornata): confermato dalla fonte (helps/bounty.txt) come sede
delle missioni ("players can go on missions for the Dylath-Leen Bounty
Hunters Guild") - collegata all'hub newbie "dylath_reformatory" gia'
costruito (world/rooms_newbie.py), con lo stesso pattern gia' usato per
la Fucina di Maro a Ulthar.
"""

from evennia.utils import create, search

from world.lingua import DIREZIONI, T, imposta_bilingue, imposta_inglese
from world.rooms_newbie import stanza_per_ruolo

TAG_UFFICIO = "dylath_bounty_office"
TAG_CATEGORY = "start_room"

NOME_UFFICIO = T("Ufficio della Gilda dei Cacciatori di Taglie",
                 "Bounty Hunters' Guild Office")
DESC_UFFICIO = T(
    "Bacheche coperte di volantini con volti sospetti riempiono le pareti "
    "di questo ufficio spartano. Un bancone consumato separa i visitatori "
    "da un archivio di taglie, missioni e conti in sospeso.",
    "Boards covered with handbills of suspicious faces fill the walls of "
    "this spartan office. A worn counter separates visitors from an "
    "archive of bounties, missions and unsettled accounts.")
NOME_IMPIEGATO = T("l'impiegato della gilda", "the guild clerk")
DESC_IMPIEGATO = T(
    "Un uomo magro con le maniche rimboccate, che sfoglia un registro di "
    "nomi e taglie senza mai alzare completamente lo sguardo.",
    "A thin man with rolled-up sleeves, leafing through a ledger of names "
    "and bounties without ever fully looking up.")
# l'uscita dall'hub verso l'ufficio: "bounty" no, e' un comando (BOUNTY)
USCITA_EN = ("bounty office", ("office",))  # non tradurre: e' gia' inglese


def _allinea_uscite(hub, ufficio):
    """Nomi e alias inglesi delle due uscite fra hub e ufficio."""
    if hub:
        for e in hub.exits:
            if e.destination and e.destination.id == ufficio.id:
                imposta_inglese(e, nome=USCITA_EN[0], alias=USCITA_EN[1])
    for e in ufficio.exits:
        voce = DIREZIONI.get((e.key or "").strip().lower())
        if voce:
            imposta_inglese(e, nome=voce[0], alias=voce[1])


def _get_or_create_ufficio():
    esistente = search.search_tag(TAG_UFFICIO, category=TAG_CATEGORY)
    if esistente:
        stanza = esistente[0]
    else:
        stanza = create.create_object(
            "typeclasses.rooms.Room",
            key=NOME_UFFICIO.per("it"),
        )
        stanza.tags.add(TAG_UFFICIO, category=TAG_CATEGORY)
    imposta_inglese(stanza, nome=NOME_UFFICIO.per("en"))
    imposta_bilingue(stanza, "desc", DESC_UFFICIO)
    return stanza


def _get_or_create_impiegato(stanza):
    esistente = [o for o in stanza.contents if o.db.impiegato_taglie]
    if esistente:
        npc = esistente[0]
        if npc.key == NOME_IMPIEGATO.per("it"):
            imposta_inglese(npc, nome=NOME_IMPIEGATO.per("en"), alias=("clerk",))
            imposta_bilingue(npc, "desc", DESC_IMPIEGATO)
        return npc
    npc = create.create_object(
        "typeclasses.npcs.NPC",
        key=NOME_IMPIEGATO.per("it"),
        location=stanza,
    )
    imposta_inglese(npc, nome=NOME_IMPIEGATO.per("en"), alias=("clerk",))
    imposta_bilingue(npc, "desc", DESC_IMPIEGATO)
    npc.db.impiegato_taglie = True
    npc.db.ostile = False
    return npc


def crea_ufficio_taglie():
    """Crea (se non esiste gia') l'ufficio e il suo impiegato, collegati
    alla stanza di RECALL di Dylath-Leen. Idempotente."""
    hub = stanza_per_ruolo("dylath_reformatory", "recall")
    ufficio = _get_or_create_ufficio()
    _get_or_create_impiegato(ufficio)

    if hub:
        esiste_uscita = any(
            e.destination and e.destination.id == ufficio.id for e in hub.exits
        )
        if not esiste_uscita:
            create.create_object(
                "typeclasses.exits.Exit", key="taglie", aliases=["ufficio"],
                location=hub, destination=ufficio,
            )
        esiste_ritorno = any(
            e.destination and e.destination.id == hub.id for e in ufficio.exits
        )
        if not esiste_ritorno:
            create.create_object(
                "typeclasses.exits.Exit", key="fuori", aliases=["f"],
                location=ufficio, destination=hub,
            )
        _allinea_uscite(hub, ufficio)
    return ufficio
