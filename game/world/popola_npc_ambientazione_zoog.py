"""
Popolamento NPC di ambientazione - Zoog Village (Fase F, undicesima
tornata): le 12 location non commerciali di Zoog Village che avevano
gia' un abitante NOMINATO nella propria descrizione (vedi
world/rooms_zoogvillage.py, ROOMS) restano scenografia vuota finche'
quell'abitante non viene davvero creato. Qui si chiude il cerchio:
Slorril, Jhilorin, Hok, Merith, Durnith e Goryth prendono vita, insieme
a qualche Zoog senza nome per le aree comuni (cancello, stagni, Albero
delle Anime, Alto Tempio, Camera degli Anziani).

"La Casa Vuota" (empty_house) resta deliberatamente priva di NPC: la
sua stessa descrizione ("nessuno Zoog ammette volentieri di sapere
dove porti") la vuole disabitata e leggermente inquietante, non
scenografia dimenticata.
"""

from evennia.utils import create

from world.altri_mondi_lingua import allinea, it
from world.lingua import T

# (tag_chiave, nome, descrizione)
NPC_DA_CREARE = [
    ("zv_north_gate", T("un giovane Zoog di guardia", "a young Zoog on watch"),
     T("Uno Zoog che dondola appeso a testa in giu' da una radice "
       "dell'arco, tenendo d'occhio chiunque entri o esca dal villaggio "
       "con piu' curiosita' che diligenza.",
       "A Zoog swinging upside down from a root of the arch, keeping an eye "
       "on whoever enters or leaves the village with more curiosity than "
       "diligence.")),
    ("zv_in_the_pond", T("uno Zoog che sguazza nello stagno", "a Zoog splashing in the pond"),
     T("Uno Zoog fradicio fino alle orecchie, che rincorre le bolle che "
       "salgono dal fondo melmoso senza mai chiedersi da dove vengano.",
       "A Zoog soaked up to the ears, chasing the bubbles that rise from "
       "the muddy bottom without ever wondering where they come from.")),
    ("zv_cozy_pond", T("un vecchio Zoog assopito", "a dozing old Zoog"),
     T("Uno Zoog rannicchiato tra le felci, che russa piano: si dice "
       "che qui racconti le storie piu' incredibili di tutto il "
       "villaggio, quando e' sveglio.",
       "A Zoog curled up among the ferns, snoring softly: they say he tells "
       "the most incredible stories in the whole village here, when he is "
       "awake.")),
    ("zv_tree_of_souls", T("un giovane Zoog in silenziosa venerazione",
                           "a young Zoog in silent worship"),
     T("Uno Zoog che sistema con cura una piccola offerta ai piedi "
       "dell'albero, sussurrando un nome che non ripete a nessuno.",
       "A Zoog carefully arranging a small offering at the foot of the "
       "tree, whispering a name he repeats to no one.")),
    ("zv_high_temple", T("un sacerdote Zoog", "a Zoog priest"),
     T("Uno Zoog avvolto in una veste di muschio intrecciato, che si "
       "muove nella penombra del tempio con una solennita' insolita "
       "per la sua specie.",
       "A Zoog wrapped in a robe of woven moss, moving through the twilight "
       "of the temple with a solemnity unusual for his kind.")),
    ("zv_chamber_elders", T("un anziano Zoog", "an elderly Zoog"),
     T("Uno Zoog dal pelo brizzolato, che ride di una battuta che "
       "nessun altro nella camera sembra aver sentito.",
       "A gray-furred Zoog laughing at a joke that no one else in the "
       "chamber seems to have heard.")),
    ("zv_slorril_home", "Slorril",
     T("Uno Zoog che riordina per l'ennesima volta la propria "
       "collezione di sassolini colorati, con un criterio comprensibile "
       "solo a lui.",
       "A Zoog rearranging his collection of colored pebbles for the "
       "umpteenth time, by a logic only he understands.")),
    ("zv_jhilorin_burrow", "Jhilorin",
     T("Uno Zoog minuto, che si muove carponi nella propria tana bassa "
       "con la disinvoltura di chi ci e' nato dentro.",
       "A tiny Zoog who crawls about his low burrow with the ease of one "
       "born in it.")),
    ("zv_in_the_fungus", "Hok",
     T("Uno Zoog dall'aria distratta, che parla sottovoce ai funghi "
       "giganti come se ogni tanto, in effetti, rispondessero.",
       "An absent-minded Zoog who talks under his breath to the giant "
       "mushrooms as if, every now and then, they actually answered.")),
    ("zv_deposito", "Merith",
     T("Uno Zoog meticoloso, che tiene il conto di ogni chicco messo da "
       "parte con un'attenzione che nessun altro Zoog condivide.",
       "A meticulous Zoog who keeps count of every grain set aside with an "
       "attention no other Zoog shares.")),
    ("zv_durnith_log", "Durnith",
     T("Uno Zoog che intreccia nuovo muschio luminoso intorno "
       "all'ingresso del proprio tronco, soddisfatto del risultato.",
       "A Zoog weaving fresh glowing moss around the entrance of his log, "
       "pleased with the result.")),
    ("zv_goryth", "Goryth",
     T("Uno Zoog piu' silenzioso della media, che osserva il bosco "
       "senza mai spiegare cosa stia cercando.",
       "A Zoog quieter than most, who watches the wood without ever "
       "explaining what he is looking for.")),
]

# Alias inglesi in piu' (la parola che si scrive: "look zoog")
ALIAS_EN = {
    "zv_north_gate": ("zoog", "young zoog"),  # non tradurre
    "zv_in_the_pond": ("zoog",),
    "zv_cozy_pond": ("zoog", "old zoog"),  # non tradurre
    "zv_tree_of_souls": ("zoog", "young zoog"),  # non tradurre
    "zv_high_temple": ("zoog", "priest"),
    "zv_chamber_elders": ("zoog", "elder"),
}


def _crea_npc(location, nome, descrizione):
    npc = create.create_object(
        "typeclasses.npcs.NPC",
        key=it(nome),
        location=location,
    )
    npc.db.desc = it(descrizione)
    npc.db.ostile = False
    npc.db.is_practice_trainer = False
    return npc


def popola_npc_ambientazione_zoog():
    """Crea (se non esiste gia' un NPC nella stanza) un NPC di
    ambientazione per ognuna delle 12 location non commerciali di Zoog
    Village (escluso empty_house, deliberatamente disabitato)."""
    from evennia.utils import search

    creati = []
    saltati = []
    for tag_chiave, nome, descrizione in NPC_DA_CREARE:
        stanze = search.search_tag(tag_chiave, category="zoogvillage_room")
        if not stanze:
            continue
        stanza = stanze[0]
        esistente = [
            obj for obj in stanza.contents
            if obj.is_typeclass("typeclasses.npcs.NPC", exact=False)
        ]
        # l'inglese anche all'NPC gia' presente, se e' proprio il nostro
        for obj in esistente:
            if obj.key == it(nome):
                allinea(obj, nome=nome, desc=descrizione, alias=ALIAS_EN.get(tag_chiave, ()))
        if esistente:
            saltati.append((stanza.key, esistente[0].key))
            creati.append(esistente[0])
            continue
        creati.append(allinea(_crea_npc(stanza, nome, descrizione),
                              nome=nome, desc=descrizione, alias=ALIAS_EN.get(tag_chiave, ())))
    return creati, saltati
