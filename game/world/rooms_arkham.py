"""
La griglia stradale di Arkham (Fase D, prima tornata: le vie, non ancora
i 73 edifici che vi si affacciano - quelli arrivano nella tornata
successiva, categoria per categoria).

Schema deciso col committente: "una stanza per via" - ogni via nominata
diventa un'unica stanza percorribile; dove il catalogo mostra edifici
su entrambi i lati di un riferimento (Garrison Street per Est/Ovest, il
fiume Miskatonic per Nord/Sud), la via viene sdoppiata in due stanze
(es. "Via Derby Est" e "Via Derby Ovest").

Analisi del catalogo (world/arkham_catalog.py) per decidere quali vie
sdoppiare:
    Vie a un solo lato (16, una stanza ciascuna):
        Armitage(O), Bad Water Road(S), Boundary(S), Crane(O), Curwen(O),
        Federal(N), Fishe(N), French Hill(S), Hyde(O), Jenkin(N), Lich(E),
        Main(O), Miskatonic Avenue(O), Parsonage(S), Powder Mill(S), River(O)
    Vie su due lati (8, due stanze ciascuna):
        Church(E/O), College(E/O), Derby(E/O), Garrison(N/S - e' lei
        stessa il riferimento Est/Ovest, quindi si sdoppia per Nord/Sud
        rispetto al fiume), Peabody Avenue(N/S - fusa con "Peabody
        Street" del catalogo, quasi certamente la stessa via chiamata
        in due modi sul sito originale), Pickman(E/O), Washington(E/O),
        West Street(N/S - come Garrison, corre nord-sud e attraversa
        il fiume)
    Totale dal catalogo: 16 + 8*2 = 32 stanze. A queste si aggiungono 4
    vie di puro collegamento visibili sulle mappe ma senza esercizi
    catalogati (Whatley, Goode Lane, Apple Lane, Water Street) -
    necessarie per tenere la griglia percorribile. Totale reale: 36.

Le tre vie che attraversano il fiume con un ponte (Garrison, Peabody
Avenue, West Street - le uniche cui il catalogo assegna indirizzi sia a
Nord che a Sud) fanno da "spina dorsale" verticale che tiene insieme
Arkham Nord e Arkham Sud, esattamente come si vede nelle mappe (tre
ponti sul Miskatonic).

NOTA DI METODO (come per il sottomarino): il catalogo ci da' via per
via QUALI edifici vi si affacciano, ma non la topologia esatta
isolato-per-isolato del sito originale. La disposizione qui sotto e'
una nostra ricostruzione ragionevole e internamente coerente, basata
sia sul catalogo sia sull'ispezione visiva delle mappe cittadine
(arkham.gif / arkham-new.jpg): le vie di Arkham Nord (Derby, Curwen,
Hyde, Armitage in sequenza da nord a sud, piu' Federal/Fishe/Jenkin
nel quadrante dell'universita'/parco) e quelle di Arkham Sud (River,
Main, Church, College, Pickman, Miskatonic Avenue, Washington in
sequenza), unite dalle tre vie-ponte.
"""

from evennia.utils import create, search

from world.lingua import DIREZIONI, T, imposta_bilingue, imposta_inglese

TAG_CATEGORY = "arkham_street"

# chiave_via -> (nome_stanza, descrizione), in italiano e in inglese
# (i nomi inglesi sono quelli dell'originale: "North Garrison Street")
STREETS = {
    # --- Le tre vie-ponte (spina dorsale Nord/Sud) ---
    "garrison_nord": (
        T("Via Garrison Nord", "North Garrison Street"),
        T("Il grande viale che taglia in due Arkham Nord, separando "
          "convenzionalmente l'Est dall'Ovest cittadino. Verso sud, oltre "
          "il ponte, si intravede la sponda opposta del Miskatonic.",
          "The great avenue that cuts North Arkham in two, by custom "
          "dividing the town's East from its West. To the south, beyond "
          "the bridge, the far bank of the Miskatonic can just be made "
          "out."),
    ),
    "garrison_sud": (
        T("Via Garrison Sud", "South Garrison Street"),
        T("La prosecuzione meridionale di Garrison Street, dall'altra "
          "parte del fiume. Il traffico di carrozze e automobili è più "
          "fitto qui, vicino al cuore commerciale della città.",
          "The southern stretch of Garrison Street, on the other side of "
          "the river. The traffic of carriages and automobiles is heavier "
          "here, close to the commercial heart of the town."),
    ),
    "peabody_nord": (
        T("Viale Peabody Nord", "North Peabody Avenue"),
        T("Un viale alberato che corre verso il fiume, con la sagoma "
          "squadrata dell'osservatorio visibile in lontananza verso "
          "ovest.",
          "A tree-lined avenue running toward the river, with the squat "
          "silhouette of the observatory visible in the distance to the "
          "west."),
    ),
    "peabody_sud": (
        T("Viale Peabody Sud", "South Peabody Avenue"),
        T("La sponda meridionale del viale Peabody, animata dal viavai "
          "verso il commissariato di polizia.",
          "The southern bank of Peabody Avenue, busy with the comings and "
          "goings around the police station."),
    ),
    "west_nord": (
        T("Via West Nord", "North West Street"),
        T("Una via residenziale nella parte occidentale di Arkham Nord, "
          "che scende dolcemente verso il fiume.",
          "A residential street in the western part of North Arkham, "
          "sloping gently down toward the river."),
    ),
    "west_sud": (
        T("Via West Sud", "South West Street"),
        T("La prosecuzione meridionale di West Street, fiancheggiata da "
          "edifici pubblici e case signorili.",
          "The southern stretch of West Street, lined with public "
          "buildings and fine houses."),
    ),

    # --- Arkham Nord: vie orizzontali ad ovest di Garrison ---
    "derby_ovest": (
        T("Via Derby Ovest", "West Derby Street"),
        T("Una via commerciale vivace, la più a nord di Arkham, "
          "fiancheggiata da negozi di ogni genere.",
          "A lively shopping street, the northernmost in Arkham, lined "
          "with stores of every kind."),
    ),
    "derby_est": (
        T("Via Derby Est", "East Derby Street"),
        T("Il tratto orientale di Derby Street, oltre Garrison, con un "
          "carattere più tranquillo e residenziale.",
          "The eastern stretch of Derby Street, past Garrison, quieter "
          "and more residential in character."),
    ),
    "curwen_ovest": (
        T("Via Curwen Ovest", "West Curwen Street"),
        T("Una via stretta che porta il nome di un'antica e controversa "
          "famiglia di Arkham. Le case qui sembrano più vecchie che "
          "altrove.",
          "A narrow street bearing the name of an old and notorious "
          "Arkham family. The houses here seem older than anywhere else."),
    ),
    "hyde_ovest": (
        T("Via Hyde Ovest", "West Hyde Street"),
        T("Una via tranquilla, con negozi di mobili e forniture per la "
          "casa.",
          "A quiet street of furniture stores and household suppliers."),
    ),
    "armitage_ovest": (
        T("Via Armitage Ovest", "West Armitage Street"),
        T("Corre verso la stazione ferroviaria, il cui fischio dei treni "
          "si sente distintamente da qui.",
          "It runs toward the railroad station, and the whistle of the "
          "trains can be heard clearly from here."),
    ),

    # --- Arkham Nord: quadrante universitario/parco (est) ---
    "federal_nord": (
        T("Via Federal Nord", "North Federal Street"),
        T("Una piccola via nel quadrante nord-orientale della città, "
          "vicino al porto sul fiume.",
          "A small street in the northeastern quarter of town, near the "
          "river harbor."),
    ),
    "fishe_nord": (
        T("Via Fishe Nord", "North Fishe Street"),
        T("Una via di artigiani e piccoli negozi, non lontana dal molo.", "A street of craftsmen and small shops, not far from the wharf."),
    ),
    "jenkin_nord": (
        T("Via Jenkin Nord", "North Jenkin Street"),
        T("Una via elegante, con il Grand Hotel di Arkham che domina "
          "l'incrocio.",
          "An elegant street, with the Grand Hotel of Arkham looming over "
          "the crossing."),
    ),
    "whatley_nord": (
        T("Via Whatley", "Whatley Street"),
        T("Una via secondaria che prende il nome da un'altra famiglia "
          "nota da queste parti, per ragioni non sempre lusinghiere.",
          "A side street named after another family well known in these "
          "parts, and not always for flattering reasons."),
    ),
    "goode_nord": (
        T("Vicolo Goode", "Goode Lane"),
        T("Uno stretto vicolo vicino alla riva del fiume, all'estremità "
          "orientale della città.",
          "A narrow lane near the riverbank, at the eastern edge of town."),
    ),
    "apple_nord": (
        T("Vicolo Apple", "Apple Lane"),
        T("Un vicoletto ombreggiato da meli, all'estremità occidentale "
          "di Arkham Nord.",
          "A little lane shaded by apple trees, at the western edge of "
          "North Arkham."),
    ),
    "water_nord": (
        T("Via Water", "Water Street"),
        T("Corre lungo l'argine settentrionale del Miskatonic, "
          "affacciata sui tre ponti che portano alla città vecchia.",
          "It runs along the northern embankment of the Miskatonic, "
          "overlooking the three bridges that lead to the old town."),
    ),

    # --- Arkham Sud: vie orizzontali, dalla più vicina al fiume ---
    "river_ovest": (
        T("Via River Ovest", "West River Street"),
        T("La prima via a sud del fiume, appena oltre i ponti.", "The first street south of the river, just past the bridges."),
    ),
    "main_ovest": (
        T("Via Main Ovest", "West Main Street"),
        T("L'arteria commerciale principale della città vecchia.", "The main commercial artery of the old town."),
    ),
    "church_ovest": (
        T("Via Church Ovest", "West Church Street"),
        T("Il cuore della città vecchia: qui sorge l'ingresso della "
          "Miskatonic University, tra negozi e case di culto.",
          "The heart of the old town: here stands the entrance to "
          "Miskatonic University, among shops and houses of worship."),
    ),
    "church_est": (
        T("Via Church Est", "East Church Street"),
        T("Il tratto orientale di Church Street, più residenziale, "
          "verso il quartiere di French Hill.",
          "The eastern stretch of Church Street, more residential, "
          "heading toward the French Hill district."),
    ),
    "college_ovest": (
        T("Via College Ovest", "West College Street"),
        T("Fiancheggiata da edifici pubblici e istituzioni cittadine, "
          "vicino al campus universitario.",
          "Lined with public buildings and civic institutions, close to "
          "the university campus."),
    ),
    "college_est": (
        T("Via College Est", "East College Street"),
        T("Il tratto orientale di College Street, verso la prima banca "
          "di Arkham.",
          "The eastern stretch of College Street, toward the First Bank "
          "of Arkham."),
    ),
    "pickman_ovest": (
        T("Via Pickman Ovest", "West Pickman Street"),
        T("Una via dal nome inquietante per chi conosce certe voci sulla "
          "città, fiancheggiata da alberghi modesti.",
          "A street with an unsettling name for anyone who knows certain "
          "rumors about the town, lined with modest hotels."),
    ),
    "pickman_est": (
        T("Via Pickman Est", "East Pickman Street"),
        T("Il tratto orientale di Pickman Street, verso il porto "
          "passeggeri.",
          "The eastern stretch of Pickman Street, toward the passenger "
          "docks."),
    ),
    "miskatonic_ovest": (
        T("Viale Miskatonic Ovest", "West Miskatonic Avenue"),
        T("Un ampio viale che porta il nome del fiume e dell'università, "
          "con l'osservatorio cittadino in fondo alla vista.",
          "A broad avenue named after the river and the university, with "
          "the town observatory closing the view at its far end."),
    ),
    "washington_ovest": (
        T("Via Washington Ovest", "West Washington Street"),
        T("La via più meridionale della città vecchia, tranquilla e "
          "residenziale.",
          "The southernmost street of the old town, quiet and "
          "residential."),
    ),
    "washington_est": (
        T("Via Washington Est", "East Washington Street"),
        T("Il tratto orientale di Washington Street, con l'Istituto "
          "d'Arte di Arkham in vista.",
          "The eastern stretch of Washington Street, with the Arkham "
          "Institute of Art in sight."),
    ),

    # --- Arkham Sud: vie minori a un solo lato ---
    "bad_water_sud": (
        T("Strada Bad Water", "Bad Water Road"),
        T("Una strada periferica dal nome poco invitante, all'estremità "
          "occidentale della città vecchia.",
          "An outlying road with an uninviting name, at the western edge "
          "of the old town."),
    ),
    "boundary_sud": (
        T("Via Boundary", "Boundary Street"),
        T("Come dice il nome, segna uno dei confini della città vecchia.", "As the name says, it marks one of the boundaries of the old town."),
    ),
    "crane_ovest": (
        T("Via Crane Ovest", "West Crane Street"),
        T("Una via tranquilla nella parte occidentale della città "
          "vecchia.",
          "A quiet street in the western part of the old town."),
    ),
    "lich_est": (
        T("Via Lich", "Lich Street"),
        T("Una via dal nome sinistro, non a caso adiacente al vecchio "
          "cimitero cittadino.",
          "A street with a sinister name, and not by chance: it runs "
          "beside the old town cemetery."),
    ),
    "powder_mill_sud": (
        T("Via Powder Mill", "Powder Mill Street"),
        T("Prende il nome da un vecchio mulino da polvere da sparo, "
          "ormai scomparso.",
          "It takes its name from an old gunpowder mill, long since "
          "vanished."),
    ),
    "parsonage_sud": (
        T("Via Parsonage", "Parsonage Street"),
        T("Una via tranquilla nei pressi della basilica di San Genesio.", "A quiet street near St. Genisius' Basilica."),
    ),
    "french_hill_sud": (
        T("Via French Hill", "French Hill Street"),
        T("Sale dolcemente verso la collina che le da' il nome, "
          "affacciata sui moli passeggeri.",
          "It climbs gently toward the hill that gives it its name, "
          "overlooking the passenger docks."),
    ),
}

# (chiave_a, direzione_da_a_a_b, chiave_b)
CONNECTIONS = [
    # spina dorsale: i tre ponti sul Miskatonic
    ("garrison_nord", "sud", "garrison_sud"),
    ("peabody_nord", "sud", "peabody_sud"),
    ("west_nord", "sud", "west_sud"),

    # Arkham Nord, fascia ovest (Derby/Curwen/Hyde/Armitage), in sequenza
    # nord->sud, con West Street a ovest e Garrison a est
    ("derby_ovest", "sud", "curwen_ovest"),
    ("curwen_ovest", "sud", "hyde_ovest"),
    ("hyde_ovest", "sud", "armitage_ovest"),
    ("derby_ovest", "ovest", "west_nord"),
    ("curwen_ovest", "ovest", "apple_nord"),
    ("derby_ovest", "est", "garrison_nord"),
    ("armitage_ovest", "sud", "water_nord"),

    # Derby Est, oltre Garrison
    ("garrison_nord", "est", "derby_est"),

    # Arkham Nord, quadrante universitario/parco (est di Garrison,
    # verso Peabody/Whatley/Fishe/Federal)
    ("garrison_nord", "nord", "jenkin_nord"),
    ("jenkin_nord", "est", "peabody_nord"),
    ("peabody_nord", "nord", "whatley_nord"),
    ("whatley_nord", "est", "fishe_nord"),
    ("fishe_nord", "nord", "federal_nord"),
    ("federal_nord", "est", "goode_nord"),
    ("peabody_nord", "est", "water_nord"),

    # Arkham Sud, in sequenza nord->sud (dal fiume verso Washington),
    # lato ovest
    ("river_ovest", "nord", "west_sud"),
    ("river_ovest", "sud", "main_ovest"),
    ("main_ovest", "sud", "church_ovest"),
    ("church_ovest", "sud", "college_ovest"),
    ("college_ovest", "sud", "pickman_ovest"),
    ("pickman_ovest", "sud", "miskatonic_ovest"),
    ("miskatonic_ovest", "sud", "washington_ovest"),

    # lato est di Arkham Sud, oltre Garrison
    ("church_ovest", "est", "church_est"),
    ("college_ovest", "est", "college_est"),
    ("pickman_ovest", "est", "pickman_est"),
    ("washington_ovest", "est", "washington_est"),
    ("church_est", "sud", "college_est"),
    ("college_est", "sud", "pickman_est"),
    ("pickman_est", "sud", "washington_est"),
    ("college_est", "est", "garrison_sud"),
    ("river_ovest", "est", "peabody_sud"),

    # vie minori a un solo lato, agganciate al punto piu' sensato
    ("river_ovest", "ovest", "bad_water_sud"),
    ("main_ovest", "ovest", "boundary_sud"),
    ("church_ovest", "ovest", "crane_ovest"),
    ("church_est", "est", "lich_est"),
    ("garrison_sud", "sud", "powder_mill_sud"),
    ("pickman_est", "est", "parsonage_sud"),
    ("washington_est", "est", "french_hill_sud"),
]

OPPOSTA = {
    "nord": "sud", "sud": "nord",
    "est": "ovest", "ovest": "est",
}


def _allinea_via(room, chiave):
    """Nome e descrizione inglesi della stanza-via (idempotente)."""
    nome, descrizione = STREETS[chiave]
    imposta_bilingue(room, "desc", descrizione)
    imposta_inglese(room, nome=nome.per("en"))


def _get_or_create_street(chiave):
    """Trova la stanza-via <chiave>, o la crea. In tutti e due i casi le
    da' nome e descrizione inglesi."""
    tag_key = f"street_{chiave}"
    existing = search.search_tag(tag_key, category=TAG_CATEGORY)
    if existing:
        _allinea_via(existing[0], chiave)
        return existing[0]
    nome, descrizione = STREETS[chiave]
    room = create.create_object("typeclasses.rooms.Room", key=nome.per("it"))
    room.tags.add(tag_key, category=TAG_CATEGORY)
    room.tags.add(f"arkham_via_{chiave}", category="arkham_location")
    _allinea_via(room, chiave)
    return room


def _allinea_direzione(uscita):
    """Nome e alias inglesi di un'uscita-direzione (north/n...)."""
    voce = DIREZIONI.get((uscita.key or "").strip().lower())
    if voce:
        imposta_inglese(uscita, nome=voce[0], alias=voce[1])
    return uscita


def _get_or_create_exit(origine, destinazione, chiave, alias):
    """Crea un'uscita da origine a destinazione se non esiste gia'."""
    for obj in origine.exits:
        if obj.destination and obj.destination.id == destinazione.id:
            return _allinea_direzione(obj)
    return _allinea_direzione(create.create_object(
        "typeclasses.exits.Exit",
        key=chiave,
        aliases=[alias] if alias else [],
        location=origine,
        destination=destinazione,
    ))


def crea_vie_arkham():
    """
    Crea (se non esistono gia') tutte le 32 stanze-via di Arkham e i
    loro collegamenti. Idempotente. Non crea ancora gli edifici: quelli
    sono affrontati in world/rooms_arkham_edifici.py.

    Ritorna il dizionario {chiave_via: Room}.
    """
    vie = {chiave: _get_or_create_street(chiave) for chiave in STREETS}

    problemi = []
    for chiave_a, direzione, chiave_b in CONNECTIONS:
        room_a = vie[chiave_a]
        room_b = vie[chiave_b]
        direzione_opposta = OPPOSTA[direzione]
        _get_or_create_exit(room_a, room_b, direzione, direzione[0])
        _get_or_create_exit(room_b, room_a, direzione_opposta, direzione_opposta[0])

    for chiave, room in vie.items():
        direzioni = [e.key for e in room.exits]
        if len(set(direzioni)) != len(direzioni):
            problemi.append((chiave, direzioni))

    if problemi:
        raise RuntimeError(f"Conflitti di direzione rilevati: {problemi}")  # non tradurre

    return vie
