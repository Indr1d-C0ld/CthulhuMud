"""
Zoog Village, il villaggio degli Zoog nel Bosco Incantato delle
Dreamlands (Fase E, seconda tornata), ricostruito dalla mappa del sito
ufficiale (new_zoogville.gif, attribuita a "Aemilia" nel Dossier
Miskatonic). Punto di partenza delle professioni newbie Mageling e
Zephyr (razza Zoog).

La mappa originale e' una fitta griglia con moltissime celle generiche
"ZV" (radure senza nome) e una ventina di location nominate. Qui
manteniamo fedelmente tutte le location nominate leggibili sulla mappa,
collegate in una struttura piu' snella (non l'intera griglia cella per
cella) - lo stesso approccio di semplificazione ragionata gia' usato
per il sommergibile e per le vie di Arkham.

Integrazione con l'hub newbie gia' esistente (world/rooms_newbie.py,
hub "zoog_village"): "Open Glade" e "Tree Stump" sulla mappa
corrispondono esattamente ai nomi gia' coniati per RESPAWN ("La Radura
Aperta") e MORGUE ("Sulla Cima del Ceppo") - non vengono duplicate,
solo agganciate alla nuova struttura. "Sotto le Radici" (RECALL) non
corrisponde a una cella specifica della mappa, ed e' stata inserita
nel punto piu' sensato: accanto alle altre tane private (Slorril Home,
Jhilorin's Burrow).
"""

from evennia.utils import create, search

from world.altri_mondi_lingua import allinea, it
from world.lingua import T  # noqa: F401 (i dati qui sopra)

TAG_CATEGORY = "zoogvillage_room"

# chiave -> (nome, descrizione)
ROOMS = {
    "north_gate": (
        T("Il Cancello Settentrionale", "The North Gate"),
        T("Due tronchi ricurvi, intrecciati fino a formare un arco "
          "naturale, segnano il confine del villaggio degli Zoog. Radici "
          "sottili pendono dall'arco come tende vive.",
          "Two curved trunks, intertwined to form a natural arch, mark the "
          "boundary of the Zoog village. Thin roots hang from the arch like "
          "living curtains."),
    ),
    "in_the_pond": (
        T("Nello Stagno", "In the Pond"),
        T("L'acqua scura di uno stagno del bosco arriva fin quasi alle "
          "ginocchia. Piccole bolle salgono di continuo dal fondo "
          "melmoso, per ragioni che nessuno Zoog si e' mai preso la "
          "briga di indagare.",
          "The dark water of a woodland pond comes almost up to your knees. "
          "Small bubbles rise constantly from the muddy bottom, for reasons no "
          "Zoog has ever bothered to look into."),
    ),
    "cozy_pond": (
        T("Lo Stagno Accogliente", "The Cozy Pond"),
        T("Uno stagno più piccolo e tranquillo, circondato da felci "
          "morbide. Gli Zoog vi si radunano nelle sere calde per "
          "raccontarsi storie sempre più incredibili.",
          "A smaller, quieter pond, ringed with soft ferns. The Zoogs gather "
          "here on warm evenings to tell each other ever more incredible "
          "stories."),
    ),
    "tree_of_souls": (
        T("L'Albero delle Anime", "The Tree of Souls"),
        T("Un albero immenso, dal tronco contorto in forme che ricordano "
          "vagamente volti. Gli Zoog vi lasciano piccole offerte, "
          "sussurrando nomi di parenti scomparsi nel sogno.",
          "An immense tree, its trunk twisted into shapes that vaguely "
          "resemble faces. The Zoogs leave small offerings here, whispering "
          "the names of kin lost in the dream."),
    ),
    "high_temple": (
        T("L'Alto Tempio", "The High Temple"),
        T("Un tempio costruito interamente con rami intrecciati e "
          "muschio, che si innalza più in alto di qualunque altra "
          "struttura del villaggio. Il suo interno è perennemente in "
          "penombra.",
          "A temple built entirely of woven branches and moss, rising higher "
          "than any other structure in the village. Its interior lies in "
          "perpetual twilight."),
    ),
    "chamber_elders": (
        T("La Camera degli Anziani", "The Chamber of Elders"),
        T("Una cavità naturale nel terreno, foderata di radici, dove i "
          "pochi Zoog davvero anziani si riuniscono per discutere - a "
          "modo loro, tra risatine e battibecchi - le questioni piu' "
          "importanti del villaggio.",
          "A natural hollow in the ground, lined with roots, where the few "
          "truly old Zoogs gather to discuss - in their own way, amid giggles "
          "and squabbles - the most important matters of the village."),
    ),
    "slorril_home": (
        T("La Casa di Slorril", "Slorril's Home"),
        T("Una tana ben tenuta, con pareti di terra battuta decorate da "
          "sassolini colorati. Slorril e' fiero della sua collezione, "
          "anche se nessun altro ne capisce il criterio.",
          "A well-kept burrow, its walls of packed earth decorated with "
          "colored pebbles. Slorril is proud of his collection, even if no one "
          "else understands its logic."),
    ),
    "jhilorin_burrow": (
        T("La Tana di Jhilorin", "Jhilorin's Burrow"),
        T("Una tana più modesta delle altre, con un ingresso cosi' "
          "basso da costringere chiunque non sia uno Zoog a entrare "
          "carponi.",
          "A burrow humbler than the others, with an entrance so low that "
          "anyone who is not a Zoog has to crawl in on all fours."),
    ),
    "thussis_shop": (
        T("La Bottega di Thussis", "Thussis' Shop"),
        T("Un piccolo emporio ricavato dentro un tronco cavo, dove "
          "Thussis vende di tutto un po' - soprattutto cose che nessuno "
          "sapeva di aver bisogno finche' non le ha viste.",
          "A small general store hollowed out of a tree trunk, where Thussis "
          "sells a bit of everything - mostly things nobody knew they needed "
          "until they saw them."),
    ),
    "klorl_shop": (
        T("La Bottega di Klorl", "Klorl's Shop"),
        T("Klorl commercia funghi rari e radici luminescenti, disposti "
          "in ceste intrecciate. Alcuni funghi, se fissati troppo a "
          "lungo, sembrano fissare a loro volta.",
          "Klorl deals in rare mushrooms and glowing roots, laid out in woven "
          "baskets. Some of the mushrooms, if stared at too long, seem to "
          "stare back."),
    ),
    "flaerr_shop": (
        T("La Bottega di Flaerr", "Flaerr's Shop"),
        T("Un piccolo chiosco all'estremità del villaggio, dove Flaerr "
          "ripara utensili e vende cianfrusaglie recuperate da sogni "
          "altrui naufragati nel bosco.",
          "A small stall at the edge of the village, where Flaerr mends tools "
          "and sells odds and ends salvaged from other people's dreams wrecked "
          "in the wood."),
    ),
    "bakery_silaer": (
        T("Il Forno di Silaer", "Silaer's Bakery"),
        T("L'odore di pane caldo e miele di fiori onirici riempie "
          "l'aria. Silaer sforna dolci che, dicono gli Zoog piu' "
          "anziani, sanno sempre un po' del sogno di chi li mangia.",
          "The smell of warm bread and dream-flower honey fills the air. "
          "Silaer bakes pastries that, the older Zoogs say, always taste a "
          "little of the dream of whoever eats them."),
    ),
    "blacksmith_chorl": (
        T("La Fucina di Chorl", "Chorl's Forge"),
        T("Il calore di una piccola forgia scalda questa tana. Chorl "
          "batte il metallo con una forza sorprendente per la sua "
          "piccola statura, forgiando lame sottili come aghi.",
          "The heat of a small forge warms this burrow. Chorl hammers the "
          "metal with a strength surprising for his small stature, forging "
          "blades as thin as needles."),
    ),
    "gem_cavern": (
        T("La Caverna delle Gemme", "The Gem Cavern"),
        T("Una piccola grotta le cui pareti scintillano di cristalli "
          "onirici. Gli Zoog li raccolgono per gioco più che per "
          "valore, anche se qualche mercante di passaggio direbbe il "
          "contrario.",
          "A small grotto whose walls glitter with dream crystals. The Zoogs "
          "gather them for fun more than for their worth, though a passing "
          "merchant might say otherwise."),
    ),
    "in_the_fungus": (
        T("Nel Fungheto", "In the Fungus"),
        T("Funghi giganteschi, alcuni piu' alti di uno Zoog adulto, "
          "formano un bosco nel bosco. Hok, uno Zoog dall'aria "
          "distratta, vive qui da solo, e pare parlare ai funghi come "
          "se rispondessero.",
          "Gigantic mushrooms, some taller than a grown Zoog, form a wood "
          "within the wood. Hok, an absent-minded Zoog, lives here alone, and "
          "seems to talk to the mushrooms as if they answered."),
    ),
    "deposito": (
        T("Il Deposito degli Zoog", "The Zoog Storehouse"),
        T("Una cavità sotterranea dove il villaggio custodisce provviste "
          "e oggetti di valore comune. Merith ne tiene le chiavi, e il "
          "conto di ogni singolo chicco messo da parte.",
          "An underground hollow where the village keeps its provisions and "
          "common valuables. Merith holds the keys, and the tally of every "
          "single grain set aside."),
    ),
    "durnith_log": (
        T("Il Tronco di Durnith", "Durnith's Log"),
        T("Un enorme tronco caduto, cavo all'interno, che Durnith ha "
          "trasformato nella propria abitazione. Muschio e funghi "
          "luminosi ne decorano l'ingresso.",
          "A huge fallen trunk, hollow inside, which Durnith has turned into "
          "his home. Moss and glowing mushrooms decorate the entrance."),
    ),
    "goryth": (
        T("Presso Goryth", "Goryth's Glade"),
        T("Una piccola radura dove vive Goryth, uno Zoog piu' silenzioso "
          "della media, che passa le giornate a osservare il bosco senza "
          "mai spiegare cosa stia cercando.",
          "A small clearing where Goryth lives, a Zoog quieter than most, who "
          "spends his days watching the wood without ever explaining what he "
          "is looking for."),
    ),
    "empty_house": (
        T("La Casa Vuota", "The Empty House"),
        T("Una tana abbandonata da tempo, il cui ingresso si restringe "
          "in un cunicolo - uno zoogtunnel - che si perde nel buio "
          "sottoterra. Nessuno Zoog ammette volentieri di sapere dove "
          "porti.",
          "A long-abandoned burrow, whose entrance narrows into a "
          "burrow-passage - a zoogtunnel - that vanishes into the dark "
          "underground. No Zoog willingly admits to knowing where it leads."),
    ),
}

# (chiave_a, direzione_da_a_a_b, chiave_b) - collega solo le nuove
# stanze tra loro; l'aggancio agli hub esistenti avviene in crea_zoogvillage()
CONNECTIONS = [
    ("in_the_pond", "est", "cozy_pond"),
    ("cozy_pond", "sud", "tree_of_souls"),
    ("tree_of_souls", "sud", "high_temple"),
    ("high_temple", "sud", "chamber_elders"),
    ("chamber_elders", "sud", "slorril_home"),
    ("slorril_home", "sud", "jhilorin_burrow"),
    ("chamber_elders", "est", "thussis_shop"),
    ("thussis_shop", "est", "klorl_shop"),
    ("klorl_shop", "nord", "flaerr_shop"),
    ("klorl_shop", "sud", "bakery_silaer"),
    ("bakery_silaer", "sud", "blacksmith_chorl"),
    ("blacksmith_chorl", "est", "gem_cavern"),
    ("in_the_fungus", "sud", "deposito"),
    ("deposito", "sud", "durnith_log"),
    ("durnith_log", "ovest", "goryth"),
    ("goryth", "sud", "empty_house"),
]

OPPOSTA = {"nord": "sud", "sud": "nord", "est": "ovest", "ovest": "est"}

RECALL_TAG = "zoog_village_recall"
RESPAWN_TAG = "zoog_village_respawn"
MORGUE_TAG = "zoog_village_morgue"


def _get_or_create_room(chiave):
    tag_key = f"zv_{chiave}"
    existing = search.search_tag(tag_key, category=TAG_CATEGORY)
    nome, descrizione = ROOMS[chiave]
    if existing:
        return allinea(existing[0], nome=nome, desc=descrizione)
    room = create.create_object("typeclasses.rooms.Room", key=it(nome))
    room.db.desc = it(descrizione)
    room.tags.add(tag_key, category=TAG_CATEGORY)
    return allinea(room, nome=nome, desc=descrizione)


def _get_or_create_exit(origine, destinazione, chiave, alias):
    for obj in origine.exits:
        if obj.destination and obj.destination.id == destinazione.id:
            return obj
    return create.create_object(
        "typeclasses.exits.Exit",
        key=chiave,
        aliases=[alias] if alias else [],
        location=origine,
        destination=destinazione,
    )


def _get_hub_room(tag_key):
    rooms = search.search_tag(tag_key, category="start_room")
    return rooms[0] if rooms else None


def crea_zoogvillage():
    """
    Crea (se non esistono gia') tutte le location nominate di Zoog
    Village e le aggancia agli hub newbie gia' esistenti (Open Glade =
    respawn, Tree Stump = morgue, e "Sotto le Radici" = recall, messo
    accanto alle altre tane). Idempotente.

    Ritorna il dizionario {chiave: Room} delle nuove stanze (non
    include gli hub esistenti, reperibili con _get_hub_room).
    """
    stanze = {chiave: _get_or_create_room(chiave) for chiave in ROOMS}

    for chiave_a, direzione, chiave_b in CONNECTIONS:
        room_a = stanze[chiave_a]
        room_b = stanze[chiave_b]
        direzione_opposta = OPPOSTA[direzione]
        _get_or_create_exit(room_a, room_b, direzione, direzione[0])
        _get_or_create_exit(room_b, room_a, direzione_opposta, direzione_opposta[0])

    open_glade = _get_hub_room(RESPAWN_TAG)
    tree_stump = _get_hub_room(MORGUE_TAG)
    sotto_radici = _get_hub_room(RECALL_TAG)

    if open_glade:
        if tree_stump:
            _get_or_create_exit(open_glade, tree_stump, "sud", "s")
            _get_or_create_exit(tree_stump, open_glade, "nord", "n")
        _get_or_create_exit(open_glade, stanze["in_the_pond"], "est", "e")
        _get_or_create_exit(stanze["in_the_pond"], open_glade, "ovest", "o")
        _get_or_create_exit(open_glade, stanze["north_gate"], "nord", "n")
        _get_or_create_exit(stanze["north_gate"], open_glade, "sud", "s")

    if tree_stump:
        _get_or_create_exit(tree_stump, stanze["in_the_fungus"], "ovest", "o")
        _get_or_create_exit(stanze["in_the_fungus"], tree_stump, "est", "e")

    if sotto_radici:
        _get_or_create_exit(stanze["chamber_elders"], sotto_radici, "ovest", "o")
        _get_or_create_exit(sotto_radici, stanze["chamber_elders"], "est", "e")

    problemi = []
    tutte = list(stanze.values())
    for extra in (open_glade, tree_stump, sotto_radici):
        if extra:
            tutte.append(extra)
    for room in tutte:
        chiavi = [e.key for e in room.exits]
        if len(set(chiavi)) != len(chiavi):
            problemi.append((room.key, chiavi))
    if problemi:
        raise RuntimeError(f"Conflitti di direzione a Zoog Village: {problemi}")  # non tradurre

    return stanze
