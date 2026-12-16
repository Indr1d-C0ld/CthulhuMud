"""
Terapeuti (Fase G, sesta tornata): confermato dalla fonte
("Most newbie areas have a therapist, and there are several others
scattered throughout the game" - helps/therapy.txt) che ogni area
newbie ha il proprio NPC per il recupero sanity. Qui: uno per ognuno
degli 8 hub newbie gia' costruiti (world/rooms_newbie.py), nella
stanza di RECALL (il luogo dove i personaggi tornano piu' spesso).
"""

from evennia.utils import create

from world.lingua import T, imposta_bilingue, imposta_inglese
from world.rooms_newbie import HUBS, stanza_per_ruolo

DESCRIZIONI_TERAPEUTA = {
    "arkham_miskatonic": (T("il dottor Wilmarth", "Dr. Wilmarth"),
                          T("Un uomo dallo sguardo gentile ma stanco, che "
                            "ascolta ogni paziente con la pazienza di chi ne ha sentite di ogni tipo.",
                            "A man with a kind but tired gaze, who listens to every patient with "
                            "the patience of someone who has heard it all.")),
    "yhanthlei": (T("un anziano cantore Profondo", "an old Deep One chanter"),
                  T("Una figura anfibia che intona litanie sommesse, "
                    "capaci di calmare le menti piu' turbate.",
                    "An amphibious figure intoning hushed litanies, able to calm "
                    "the most troubled minds.")),
    "migo_mothership": (T("un chirurgo mentale Mi-Go", "a Mi-Go mind surgeon"),
                        T("Una creatura fungina che osserva i pensieri "
                          "altrui con strumenti che nessun umano saprebbe nominare.",
                          "A fungoid creature that observes the thoughts of others with "
                          "instruments no human could name.")),
    "yuggoth_training": (T("un istruttore Mi-Go", "a Mi-Go instructor"),
                         T("Una creatura paziente, abituata a ricomporre menti "
                           "spezzate dal viaggio interstellare.",
                           "A patient creature, used to piecing back together minds "
                           "shattered by interstellar travel.")),
    "ulthar_temple": (T("un sacerdote del tempio", "a temple priest"),
                      T("Un uomo in veste bianca, che accarezza un gatto "
                        "addormentato mentre ascolta i tormenti dei visitatori.",
                        "A man in a white robe who strokes a sleeping cat while "
                        "listening to the torments of visitors.")),
    "dylath_reformatory": (T("un custode del riformatorio", "a reformatory warden"),
                           T("Un uomo severo ma non scortese, che ha "
                             "visto passare piu' menti spezzate di quante ne ricordi.",
                             "A stern but not unkind man, who has seen more broken minds "
                             "pass through than he can remember.")),
    "zoog_village": (T("un vecchio Zoog saggio", "a wise old Zoog"),
                     T("Uno Zoog dal pelo grigio, che ascolta le paure "
                       "altrui con un'attenzione insolita per la sua specie.",
                       "A gray-furred Zoog who listens to the fears of others with "
                       "an attentiveness unusual for its kind.")),
    "yithian_library": (T("un bibliotecario Yithiano", "a Yithian librarian"),
                        T("Un'entita' che scandisce pensieri come pagine, "
                          "cercando quelli fuori posto da rimettere in ordine.",
                          "An entity that leafs through thoughts like pages, looking "
                          "for those out of place to put back in order.")),
}

TERAPEUTA_GENERICO = (T("un terapeuta", "a therapist"),
                      T("Una figura tranquilla, pronta ad ascoltare.",
                        "A calm figure, ready to listen."))

# alias inglesi di una parola, per "look wilmarth", "therapy priest"...
ALIAS_EN = {
    "arkham_miskatonic": ("wilmarth", "doctor"),
    "yhanthlei": ("chanter",),
    "migo_mothership": ("surgeon",),
    "yuggoth_training": ("instructor",),
    "ulthar_temple": ("priest",),
    "dylath_reformatory": ("warden",),
    "zoog_village": ("zoog",),
    "yithian_library": ("librarian",),
}


def _allinea(npc, hub_id, nome, descrizione):
    """Nome e descrizione inglesi del terapeuta (idempotente). Un
    terapeuta con un nome diverso da quello previsto (cambiato a mano)
    non si tocca."""
    if npc.key != nome.per("it"):
        return
    imposta_inglese(npc, nome=nome.per("en"), alias=ALIAS_EN.get(hub_id, ()) + ("therapist",))
    imposta_bilingue(npc, "desc", descrizione)


def popola_terapeuti():
    """Crea (se non esiste gia' un terapeuta) un NPC terapeuta nella
    stanza di RECALL di ognuno degli 8 hub newbie. Idempotente."""
    creati = []
    saltati = []
    for hub_id in HUBS:
        stanza = stanza_per_ruolo(hub_id, "recall")
        if not stanza:
            continue
        esistente = [obj for obj in stanza.contents if obj.db.terapeuta]
        nome, descrizione = DESCRIZIONI_TERAPEUTA.get(hub_id, TERAPEUTA_GENERICO)
        if esistente:
            _allinea(esistente[0], hub_id, nome, descrizione)
            saltati.append((stanza.key, esistente[0].key))
            creati.append(esistente[0])
            continue
        npc = create.create_object("typeclasses.npcs.NPC", key=nome.per("it"), location=stanza)
        _allinea(npc, hub_id, nome, descrizione)
        npc.db.ostile = False
        npc.db.is_practice_trainer = False
        npc.db.terapeuta = True
        creati.append(npc)
    return creati, saltati
