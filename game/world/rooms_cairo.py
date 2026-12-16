"""
Il Cairo del gioco (Fase E, quarta tornata), ricostruito dalla guida
testuale ufficiale (cthulhumud.com/guides_cairo) - non da una mappa
visiva: quella (cairo.gif, citata nel Dossier Miskatonic) non ci e'
mai stata fornita in questa sessione. La guida testuale e' pero'
piuttosto ricca: cinque macro-aree e sette negozi nominati nel Bazaar,
piu' quattro siti esterni alla citta'.

A differenza di Arkham (indirizzi puntuali per 73 edifici), qui la
fonte parla di AREE, non di singoli edifici con indirizzo: la fedelta'
possibile e' quindi a livello di quartiere, non di singola bottega -
un edificio per area invece di uno per via, con l'eccezione del
Bazaar che elenca esplicitamente 7 esercizi.

NOTA: Cairo e' ora collegata ad Arkham via nave (Moli sul Nilo <->
"In Mare Aperto" <-> Moli Passeggeri di Arkham), coerentemente con la
guida ufficiale ("vessels traveling to America and England"). I Moli
Passeggeri di Arkham ospitano quindi due collegamenti indipendenti
(chiavi diverse, nessun conflitto): "largo" verso il relitto del
sommergibile, "nave" verso l'Egitto.
"""

from evennia.utils import create, search

from world.altri_mondi_lingua import allinea, it
from world.lingua import T

TAG_CATEGORY = "cairo_room"

ROOMS = {
    "bazaar": (
        T("Il Bazaar del Cairo", "The Cairo Bazaar"),
        T("Il centro pulsante della citta', gremito di venditori "
          "ambulanti, portatori d'acqua e cittadini che contrattano ad "
          "alta voce. L'aria e' densa di spezie, fumo di narghile' e "
          "polvere dorata sollevata da mille sandali.",
          "The throbbing heart of the city, crowded with street vendors, water "
          "carriers and townsfolk haggling at the top of their voices. The air "
          "is thick with spices, hookah smoke and golden dust kicked up by a "
          "thousand sandals."),
    ),
    "docks": (
        T("I Moli sul Nilo", "The Nile Docks"),
        T("Battelli da pesca e piroscafi diretti verso l'America e "
          "l'Inghilterra sono ormeggiati lungo la riva fangosa del "
          "Nilo. Facchini scalzi caricano casse sotto il sole "
          "implacabile.",
          "Fishing boats and steamers bound for America and England are moored "
          "along the muddy bank of the Nile. Barefoot porters load crates "
          "under the merciless sun."),
    ),
    "city_gates": (
        T("Le Porte della Città", "The City Gates"),
        T("Un massiccio arco di pietra segna il confine settentrionale "
          "del Cairo. Oltre le porte, la città lascia il posto alla "
          "sabbia e alla foschia dell'altopiano.",
          "A massive stone arch marks the northern boundary of Cairo. Beyond "
          "the gates, the city gives way to the sand and haze of the plateau."),
    ),
    "pyramids": (
        T("Le Piramidi di Giza", "The Pyramids of Giza"),
        T("Le grandi piramidi si ergono sull'altopiano di Giza, "
          "immense e silenziose. Il vento del deserto porta con se' un "
          "silenzio che nessuna guida turistica riesce mai a "
          "descrivere davvero.",
          "The great pyramids rise on the Giza plateau, immense and silent. "
          "The desert wind carries with it a silence that no tour guide ever "
          "truly manages to describe."),
    ),
    "sphinx": (
        T("La Sfinge", "The Sphinx"),
        T("Il volto consumato dalla Sfinge osserva l'orizzonte da "
          "millenni, a sud-est delle piramidi. Alcuni studiosi "
          "dell'università Miskatonic sosterrebbero che osservi "
          "qualcosa di ben più specifico dell'orizzonte.",
          "The worn face of the Sphinx has gazed at the horizon for millennia, "
          "southeast of the pyramids. Some scholars of Miskatonic University "
          "would argue that it is watching something far more specific than "
          "the horizon."),
    ),
    "administrative_area": (
        T("L'Area Amministrativa", "The Administrative Area"),
        T("Uffici coloniali dalle facciate imbiancate ospitano "
          "l'amministrazione del Khedivè. Soldati in uniforme "
          "sorvegliano gli ingressi con aria annoiata.",
          "Colonial offices with whitewashed facades house the administration "
          "of the Khedive. Uniformed soldiers guard the entrances with a bored "
          "air."),
    ),
    "british_citadel": (
        T("La Cittadella Britannica", "The British Citadel"),
        T("Il quartier generale delle forze del Khedivè, una fortezza "
          "di pietra chiara che domina la parte orientale della città. "
          "Le sentinelle non lasciano passare nessuno senza un buon "
          "motivo.",
          "The headquarters of the Khedive's forces, a fortress of pale stone "
          "that dominates the eastern part of the city. The sentries let no "
          "one through without good reason."),
    ),
    "residential_ne": (
        T("Quartiere Residenziale di Nord-Est", "Northeast Residential Quarter"),
        T("Case dai balconi intagliati in legno ospitano mercanti e "
          "commercianti benestanti. Il profumo di gelsomino aleggia "
          "nei cortili interni.",
          "Houses with carved wooden balconies are home to wealthy merchants "
          "and traders. The scent of jasmine lingers in the inner courtyards."),
    ),
    "residential_se": (
        T("Quartiere Residenziale di Sud-Est", "Southeast Residential Quarter"),
        T("Un quartiere simile a quello di nord-est ma piu' tranquillo, "
          "dove vivono soprattutto famiglie di funzionari e piccoli "
          "proprietari terrieri.",
          "A quarter much like the northeastern one but quieter, home mostly "
          "to the families of officials and small landowners."),
    ),
    "slums": (
        T("Gli Slums", "The Slums"),
        T("Vicoli stretti e case fatiscenti ospitano i cittadini piu' "
          "poveri del Cairo. Qui la legge del Khedivè conta molto meno "
          "di quella della strada.",
          "Narrow alleys and crumbling houses shelter the poorest citizens of "
          "Cairo. Here the Khedive's law counts for far less than the law of "
          "the street."),
    ),
    "causeway": (
        T("La Strada Rialzata", "The Causeway"),
        T("Un'antica strada rialzata sul livello delle inondazioni "
          "annuali del Nilo, che conduce verso sud, fuori dai confini "
          "della città.",
          "An ancient causeway raised above the level of the Nile's yearly "
          "floods, leading south, out beyond the city limits."),
    ),
    "great_mosque": (
        T("La Grande Moschea", "The Great Mosque"),
        T("In fondo alla strada rialzata, i minareti della Grande "
          "Moschea si stagliano contro il cielo. Il richiamo alla "
          "preghiera risuona cinque volte al giorno su tutta la città.",
          "At the end of the causeway, the minarets of the Great Mosque stand "
          "out against the sky. The call to prayer rings out over the whole "
          "city five times a day."),
    ),
}

BAZAAR_SHOPS = {
    "anubis_hotel": (
        T("Anubis Hotel", "Anubis Hotel"),
        "hotel anubis",  # non tradurre: chiave dell'uscita (l'inglese e' in USCITE_NEGOZI_EN)
        "anubis",
        T("Un albergo modesto ma pulito, con una grande statua di Anubi "
          "all'ingresso che alcuni ospiti giurano muova la testa quando "
          "nessuno guarda direttamente.",
          "A modest but clean hotel, with a great statue of Anubis at the "
          "entrance that some guests swear turns its head when no one is "
          "looking straight at it."),
    ),
    "cloth_merchant": (
        T("Mercante di Stoffe", "Cloth Merchant"),
        "mercante di stoffe",  # non tradurre: chiave dell'uscita (l'inglese e' in USCITE_NEGOZI_EN)
        "stoffe",
        T("Rotoli di lino egiziano di ogni colore riempiono la bottega, "
          "impilati fino al soffitto basso.",
          "Bolts of Egyptian linen in every color fill the shop, stacked up to "
          "the low ceiling."),
    ),
    "farmers_stall": (
        T("Bancarella dei Contadini", "Farmers' Stall"),
        "bancarella dei contadini",  # non tradurre: chiave dell'uscita (l'inglese e' in USCITE_NEGOZI_EN)
        "bancarella",
        T("Frutta e verdura fresca, appena portata dai campi lungo il "
          "Nilo, sono esposte su teli colorati stesi a terra.",
          "Fresh fruit and vegetables, just brought in from the fields along "
          "the Nile, are laid out on colorful cloths spread on the ground."),
    ),
    "abduls_armoury": (
        T("Armeria di Abdul", "Abdul's Armory"),  # audit del 15 dicembre 2026 (LIN-11b): ortografia americana
        "armeria di abdul",  # non tradurre: chiave dell'uscita (l'inglese e' in USCITE_NEGOZI_EN)
        "abdul",
        T("Sciabole curve e fucili d'ordinanza sono appesi alle pareti. "
          "Abdul rifornisce soprattutto i soldati del Khedivè, ma non "
          "fa troppe domande ad altri clienti paganti.",
          "Curved sabers and service rifles hang on the walls. Abdul mainly "
          "supplies the Khedive's soldiers, but he does not ask too many "
          "questions of other paying customers."),
    ),
    "winemakers_shop": (
        T("Bottega del Vinaio", "Winemaker's Shop"),
        "bottega del vinaio",  # non tradurre: chiave dell'uscita (l'inglese e' in USCITE_NEGOZI_EN)
        "vinaio",
        T("Anfore di vino egiziano riempiono gli scaffali di questa "
          "piccola bottega, il cui proprietario ne decanta le virtu' "
          "con entusiasmo forse eccessivo.",
          "Amphorae of Egyptian wine fill the shelves of this small shop, "
          "whose owner extols their virtues with perhaps excessive enthusiasm."),
    ),
    "falcon_armory": (
        T("Falcon Armory", "Falcon Armory"),
        "falcon armory",  # non tradurre: chiave dell'uscita (l'inglese e' in USCITE_NEGOZI_EN)
        "falcon",
        T("Un'armeria piu' moderna delle altre, che vende anche armi da "
          "fuoco importate dall'Europa a chi puo' permettersele.",
          "An armory more modern than the others, which also sells firearms "
          "imported from Europe to those who can afford them."),
    ),
    "bakery": (
        T("Panetteria del Bazaar", "Bazaar Bakery"),
        "panetteria",
        "pane",
        T("L'odore di pane appena sfornato e dolci al miele si diffonde "
          "per tutto il Bazaar, richiamando una fila costante di "
          "clienti.",
          "The smell of freshly baked bread and honey pastries spreads through "
          "the whole Bazaar, drawing a steady line of customers."),
    ),
}

# Le uscite dal Bazaar verso i negozi, in inglese: nome e alias in piu'
# (quelli italiani restano). Controllati contro i comandi del gioco
# (world/comandi_italiano.py:verifica_collisioni): nessuna collisione.
USCITE_NEGOZI_EN = {
    "anubis_hotel": ("anubis hotel", ("hotel",)),  # non tradurre
    "cloth_merchant": ("cloth merchant", ("cloth",)),  # non tradurre
    "farmers_stall": ("farmers stall", ("stall", "farmers")),  # non tradurre
    # revisione della tornata 4 (LIN-11): "armory" come il nome della stanza;
    # la vecchia grafia resta come alias per chi la scrive
    "abduls_armoury": ("abduls armory", ("armoury", "abduls armoury")),  # non tradurre
    "winemakers_shop": ("winemakers shop", ("winemaker", "wine")),  # non tradurre
    "falcon_armory": ("falcon armory", ()),  # non tradurre
    "bakery": ("bakery", ("bread",)),  # non tradurre
}

# Le uscite della traversata (nave/imbarco), in inglese
USCITA_NAVE_EN = ("ship", ("embark",))

CONNECTIONS = [
    ("bazaar", "nord", "docks"),
    ("docks", "nord", "city_gates"),
    ("city_gates", "nord", "pyramids"),
    ("pyramids", "est", "sphinx"),
    ("bazaar", "est", "administrative_area"),
    ("administrative_area", "est", "british_citadel"),
    ("administrative_area", "sud", "residential_se"),
    ("docks", "est", "residential_ne"),
    ("bazaar", "ovest", "slums"),
    ("bazaar", "sud", "causeway"),
    ("causeway", "sud", "great_mosque"),
]

OPPOSTA = {"nord": "sud", "sud": "nord", "est": "ovest", "ovest": "est"}


def _get_or_create_room(chiave):
    tag_key = f"cairo_{chiave}"
    existing = search.search_tag(tag_key, category=TAG_CATEGORY)
    nome, descrizione = ROOMS[chiave]
    if existing:
        return allinea(existing[0], nome=nome, desc=descrizione)
    room = create.create_object("typeclasses.rooms.Room", key=it(nome))
    room.db.desc = it(descrizione)
    room.tags.add(tag_key, category=TAG_CATEGORY)
    return allinea(room, nome=nome, desc=descrizione)


def _get_or_create_exit(origine, destinazione, chiave, alias, inglese=None):
    """inglese: (nome, alias) inglesi delle uscite che non sono direzioni
    (le direzioni li prendono da sole, vedi typeclasses/exits.py)."""
    uscita = None
    for obj in origine.exits:
        if obj.destination and obj.destination.id == destinazione.id:
            uscita = obj
            break
    if uscita is None:
        uscita = create.create_object(
            "typeclasses.exits.Exit",
            key=chiave,
            aliases=[alias] if alias else [],
            location=origine,
            destination=destinazione,
        )
    if inglese and uscita.key == chiave:
        nome_en, alias_en = inglese
        allinea(uscita, nome=T(chiave, nome_en), alias=alias_en)  # non tradurre
    return uscita


def _get_or_create_shop(chiave, bazaar_room):
    tag_key = f"cairo_shop_{chiave}"
    existing = search.search_tag(tag_key, category=TAG_CATEGORY)
    nome, uscita, alias, descrizione = BAZAAR_SHOPS[chiave]
    if existing:
        room = allinea(existing[0], nome=nome, desc=descrizione)
        # l'uscita dal Bazaar esiste gia': le si da' solo l'inglese
        _get_or_create_exit(bazaar_room, room, uscita, alias, USCITE_NEGOZI_EN.get(chiave))
        return room
    room = create.create_object("typeclasses.rooms.Room", key=it(nome))
    room.db.desc = it(descrizione)
    room.tags.add(tag_key, category=TAG_CATEGORY)
    allinea(room, nome=nome, desc=descrizione)
    _get_or_create_exit(bazaar_room, room, uscita, alias, USCITE_NEGOZI_EN.get(chiave))
    _get_or_create_exit(room, bazaar_room, "fuori", "fu")
    return room


def _collega_arkham():
    """
    Collega i Moli sul Nilo ai Moli Passeggeri di Arkham, coerentemente
    con la guida ufficiale ("vessels traveling to America and
    England"): un lungo viaggio per nave, con una stanza intermedia
    che rappresenta la traversata. Idempotente; se Arkham non e'
    ancora stata costruita, non fa nulla e viene ritentato alla
    prossima chiamata di crea_cairo().
    """
    arkham_docks = search.search_tag("building_passenger_docks", category="arkham_building")
    if not arkham_docks:
        return None
    arkham_docks = arkham_docks[0]

    cairo_docks = _get_or_create_room("docks")

    nome_mare = T("In Mare Aperto", "On the High Seas")
    desc_mare = T("Settimane di navigazione attraverso il Mediterraneo e "
                  "l'Atlantico separano l'Egitto dalle coste del "
                  "Massachusetts. L'equipaggio conosce la rotta a memoria; "
                  "i passeggeri, molto meno.",
                  "Weeks of sailing across the Mediterranean and the Atlantic separate "
                  "Egypt from the coast of Massachusetts. The crew knows the route by "
                  "heart; the passengers, far less.")
    existing = search.search_tag("cairo_high_seas", category=TAG_CATEGORY)
    if existing:
        mare_aperto = existing[0]
    else:
        mare_aperto = create.create_object(
            "typeclasses.rooms.Room", key=it(nome_mare)
        )
        mare_aperto.db.desc = it(desc_mare)
        mare_aperto.tags.add("cairo_high_seas", category=TAG_CATEGORY)
    allinea(mare_aperto, nome=nome_mare, desc=desc_mare)

    _get_or_create_exit(cairo_docks, mare_aperto, "nave", "imbarco", USCITA_NAVE_EN)
    _get_or_create_exit(mare_aperto, cairo_docks, "cairo", None)
    _get_or_create_exit(mare_aperto, arkham_docks, "arkham", None)
    _get_or_create_exit(arkham_docks, mare_aperto, "nave", "imbarco", USCITA_NAVE_EN)

    return mare_aperto


def crea_cairo():
    """
    Crea (se non esistono gia') tutte le aree del Cairo e i 7 negozi
    del Bazaar. Idempotente. Ritorna {chiave: Room} con tutte le aree
    e i negozi (chiavi separate, nessuna sovrapposizione di nomi).
    """
    aree = {chiave: _get_or_create_room(chiave) for chiave in ROOMS}

    for chiave_a, direzione, chiave_b in CONNECTIONS:
        room_a = aree[chiave_a]
        room_b = aree[chiave_b]
        direzione_opposta = OPPOSTA[direzione]
        _get_or_create_exit(room_a, room_b, direzione, direzione[0])
        _get_or_create_exit(room_b, room_a, direzione_opposta, direzione_opposta[0])

    negozi = {chiave: _get_or_create_shop(chiave, aree["bazaar"]) for chiave in BAZAAR_SHOPS}

    _collega_arkham()

    problemi = []
    for room in list(aree.values()) + list(negozi.values()):
        chiavi = [e.key for e in room.exits]
        if len(set(chiavi)) != len(chiavi):
            problemi.append((room.key, chiavi))
    if problemi:
        raise RuntimeError(f"Conflitti di direzione al Cairo: {problemi}")  # non tradurre

    risultato = dict(aree)
    risultato.update(negozi)
    return risultato
