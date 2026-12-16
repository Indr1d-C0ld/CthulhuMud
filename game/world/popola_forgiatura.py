"""
Popolamento Forgiatura (Fase G, terza tornata): l'incudine di Maro a
Ulthar (gia' costruita in world/rooms_ulthar.py) e la sua bottega di
materiali, piu' un'incudine nella Fucina di Chorl a Zoog Village (gia'
descritta come una forgia - vedi world/rooms_zoogvillage.py - ma finora
priva di un'incudine vera e propria).
"""

from evennia.utils import search

from world.economia import allinea_mercante, crea_mercante
from world.lingua import T, imposta_bilingue, imposta_inglese
from world.rooms_ulthar import crea_ulthar, FUCINA_MARO_TAG, TAG_CATEGORY as ULTHAR_TAG_CATEGORY

# Nome e descrizione di Maro (bilingui: vedi world/economia.py).
MARO = (
    T("Maro, il fabbro", "Maro, the blacksmith"),
    T("Un uomo dalle spalle larghe e le braccia coperte di cicatrici da "
      "ustione, che valuta ogni cliente dalla presa della stretta di mano.",
      "A broad-shouldered man with arms covered in burn scars, who judges "
      "every customer by the grip of their handshake."),
)

MATERIALI_MARO = [
    {"chiave": T("cristallo", "crystal"), "nome": T("un cristallo grezzo", "a raw crystal"), "prezzo": 25,
     "descrizione": T("Un cristallo dalle sfaccettature irregolari, buono per forgiare.",
                      "A crystal with uneven facets, good for forging."),
     "materiale_forgiatura": 10},
    {"chiave": T("oro", "gold"), "nome": T("una pepita d'oro", "a gold nugget"), "prezzo": 45,
     "descrizione": T("Una pepita d'oro grezzo, pesante in mano.",
                      "A nugget of raw gold, heavy in the hand."),
     "materiale_forgiatura": 20},
    {"chiave": T("diamante", "diamond"), "nome": T("un diamante grezzo", "a rough diamond"), "prezzo": 80,
     "descrizione": T("Un diamante non tagliato, che cattura la luce della forgia.",
                      "An uncut diamond that catches the light of the forge."),
     "materiale_forgiatura": 35},
    {"chiave": "mithril", "nome": T("una scheggia di mithril", "a mithril shard"), "prezzo": 150,
     "descrizione": T("Un frammento di un metallo leggerissimo e freddo al tatto, "
                      "raro anche nelle Dreamlands.",
                      "A fragment of a very light metal, cold to the touch, "
                      "rare even in the Dreamlands."),
     "materiale_forgiatura": 50},
]

NOME_INCUDINE = T("un'incudine", "an anvil")
DESC_INCUDINE = T("Una pesante incudine di ferro, annerita da anni di lavoro.",
                  "A heavy iron anvil, blackened by years of work.")


def _allinea_incudine(incudine):
    if incudine.key == NOME_INCUDINE.per("it"):
        imposta_inglese(incudine, nome=NOME_INCUDINE.per("en"), alias=("anvil",),
                        desc=DESC_INCUDINE.per("en") if incudine.db.desc == DESC_INCUDINE.per("it") else None)
    return incudine


def _crea_incudine(stanza):
    from evennia.utils import create

    esistente = [o for o in stanza.contents if o.db.incudine]
    if esistente:
        return _allinea_incudine(esistente[0])
    incudine = create.create_object(
        "typeclasses.objects.Object",
        key=NOME_INCUDINE.per("it"),
        location=stanza,
    )
    imposta_bilingue(incudine, "desc", DESC_INCUDINE)
    incudine.db.incudine = True
    incudine.locks.add("get:false()")
    return _allinea_incudine(incudine)


def popola_forgiatura():
    """Crea (se non gia' presenti) l'incudine + il mercante di materiali
    a Ulthar, e l'incudine nella Fucina di Chorl a Zoog Village.
    Idempotente."""
    crea_ulthar()  # assicura che la Fucina di Maro esista

    fucina_maro = search.search_tag(FUCINA_MARO_TAG, category=ULTHAR_TAG_CATEGORY)[0]
    _crea_incudine(fucina_maro)

    maro_esistente = [
        obj for obj in fucina_maro.contents
        if obj.attributes.has("negozio") and obj.db.negozio
    ]
    if maro_esistente:
        maro = allinea_mercante(maro_esistente[0], MARO[0], MARO[1], MATERIALI_MARO)
    else:
        maro = crea_mercante(
            fucina_maro,
            MARO[0],
            MARO[1],
            MATERIALI_MARO,
        )
        maro.db.skills_insegnabili = ["forging", "lore"]
        maro.db.is_practice_trainer = True

    fucina_chorl = search.search_tag("zv_blacksmith_chorl", category="zoogvillage_room")
    incudine_chorl = None
    if fucina_chorl:
        incudine_chorl = _crea_incudine(fucina_chorl[0])

    return maro, incudine_chorl
