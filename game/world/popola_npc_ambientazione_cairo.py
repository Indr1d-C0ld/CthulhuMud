"""
Popolamento NPC di ambientazione - Cairo (Fase F, undicesima tornata):
le 12 aree di Cairo che non sono negozi (vedi world/rooms_cairo.py,
ROOMS) erano rimaste scenografia vuota - stesso problema gia' risolto
per Arkham con world/popola_npc_ambientazione.py, qui replicato.

Anubis Hotel resta senza NPC (albergo self-service, come gli hotel di
Arkham) e cosi' "In Mare Aperto" (stanza di solo transito verso
Arkham): nessuna delle due e' un'area "abitata".
"""

from evennia.utils import create

from world.altri_mondi_lingua import allinea, it
from world.lingua import T

# (tag_chiave, nome, descrizione)
NPC_DA_CREARE = [
    ("cairo_bazaar", T("un incantatore di serpenti", "a snake charmer"),
     T("Un uomo seduto a gambe incrociate, che suona un piffero stonato "
       "davanti a un cesto chiuso, con aria piu' annoiata che minacciosa.",
       "A man sitting cross-legged, playing an out-of-tune pipe in front of "
       "a closed basket, looking more bored than menacing.")),
    ("cairo_docks", T("un facchino", "a porter"),
     T("Un uomo dalla schiena curva, che carica casse su piccole spalle "
       "scalze senza mai fermarsi a riprendere fiato.",
       "A stooped man loading crates onto his small bare shoulders without "
       "ever stopping to catch his breath.")),
    ("cairo_city_gates", T("una guardia di frontiera", "a border guard"),
     T("Un uomo in uniforme sbiadita dal sole, che controlla i "
       "documenti dei viaggiatori con un'attenzione ormai puramente "
       "meccanica.",
       "A man in a sun-faded uniform, checking travelers' papers with an "
       "attention that has long since become purely mechanical.")),
    ("cairo_pyramids", T("una guida turistica", "a tour guide"),
     T("Un uomo instancabile, che ripete la stessa spiegazione sulle "
       "piramidi a ogni gruppo di visitatori, con un entusiasmo sempre "
       "identico e sempre un po' esagerato.",
       "A tireless man who repeats the same explanation of the pyramids to "
       "every group of visitors, with an enthusiasm that is always "
       "identical and always a little overdone.")),
    ("cairo_sphinx", T("uno studioso distratto", "an absent-minded scholar"),
     T("Un uomo con taccuino e matita, che misura ostinatamente gli "
       "angoli del volto della Sfinge, come se cercasse una risposta "
       "che il monumento non da' volentieri.",
       "A man with notebook and pencil, stubbornly measuring the angles of "
       "the Sphinx's face, as if looking for an answer the monument does "
       "not willingly give.")),
    ("cairo_administrative_area", T("un impiegato coloniale", "a colonial clerk"),
     T("Un uomo in giacca chiara sudata, che timbra documenti dietro "
       "una scrivania all'ombra di un ventilatore che gira troppo "
       "piano per essere utile.",
       "A man in a sweat-stained pale jacket, stamping documents behind a "
       "desk in the shade of a fan that turns too slowly to be of any use.")),
    ("cairo_british_citadel", T("una sentinella britannica", "a British sentry"),
     T("Un soldato immobile sull'attenti, che osserva ogni passante con "
       "un'espressione che non lascia spazio a domande.",
       "A soldier standing motionless at attention, watching every passerby "
       "with an expression that leaves no room for questions.")),
    ("cairo_residential_ne", T("una donna che innaffia i gelsomini",
                               "a woman watering the jasmine"),
     T("Una donna anziana, che si prende cura delle piante del cortile "
       "con una cura che sembra riservare solo a loro.",
       "An old woman tending the courtyard plants with a care she seems to "
       "reserve for them alone.")),
    ("cairo_residential_se", T("un funzionario in pensione", "a retired official"),
     T("Un uomo che siede all'ombra del proprio portico, a osservare la "
       "strada con l'aria di chi ha visto sfilare abbastanza vite per "
       "un'intera carriera.",
       "A man sitting in the shade of his porch, watching the street with "
       "the air of someone who has seen enough lives go by for a whole "
       "career.")),
    ("cairo_slums", T("un borsaiolo", "a pickpocket"),
     T("Un ragazzo magro dagli occhi svegli, che si tiene sempre a "
       "distanza di sicurezza, valutando ogni passante con interesse "
       "professionale.",
       "A skinny, sharp-eyed boy who always keeps a safe distance, sizing "
       "up every passerby with professional interest.")),
    ("cairo_causeway", T("un cammelliere", "a camel driver"),
     T("Un uomo dal volto scurito dal sole, che conduce un cammello "
       "carico verso sud, incurante del caldo.",
       "A man with a sun-darkened face, leading a laden camel south, "
       "heedless of the heat.")),
    ("cairo_great_mosque", T("il muezzin", "the muezzin"),
     T("Un uomo dalla voce profonda, che riposa all'ombra del minareto "
       "in attesa della prossima chiamata alla preghiera.",
       "A man with a deep voice, resting in the shade of the minaret while "
       "he waits for the next call to prayer.")),
]

# Alias inglesi in piu' (la parola che si scrive: "look charmer")
ALIAS_EN = {
    "cairo_bazaar": ("snake charmer", "charmer"),  # non tradurre
    "cairo_docks": ("porter",),
    "cairo_city_gates": ("border guard", "guard"),  # non tradurre
    "cairo_pyramids": ("tour guide", "guide"),  # non tradurre
    "cairo_sphinx": ("scholar",),
    "cairo_administrative_area": ("colonial clerk", "clerk"),  # non tradurre
    "cairo_british_citadel": ("british sentry", "sentry", "soldier"),  # non tradurre
    "cairo_residential_ne": ("woman", "old woman"),  # non tradurre
    "cairo_residential_se": ("retired official", "official"),  # non tradurre
    "cairo_slums": ("pickpocket", "boy"),
    "cairo_causeway": ("camel driver", "driver"),  # non tradurre
    "cairo_great_mosque": ("muezzin",),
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


def popola_npc_ambientazione_cairo():
    """Crea (se non esiste gia' un NPC nella stanza) un NPC di
    ambientazione per ognuna delle 12 aree non commerciali di Cairo."""
    from evennia.utils import search

    creati = []
    saltati = []
    for tag_chiave, nome, descrizione in NPC_DA_CREARE:
        stanze = search.search_tag(tag_chiave, category="cairo_room")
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
