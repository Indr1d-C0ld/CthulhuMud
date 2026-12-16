"""
Popolamento negozi - Cairo, resto del Bazaar (Fase F, quinta tornata):
i 4 negozi rimanenti tra i 7 elencati nella guida ufficiale (Bakery e
Cloth Merchant erano gia' stati popolati nella prima dimostrazione).
Anubis Hotel resta senza mercante: e' un albergo (meccanica di
alloggio, non di compravendita), coerente con la stessa scelta gia'
fatta per gli alberghi di Arkham. La meccanica di alloggio (e un NPC
albergatore, non un mercante) e' stata costruita in Fase K,
quattordicesima tornata: vedi world/popola_alberghi.py,
world/posizione.py, commands/cthulhu_inn.py ALLOGGIA.

Inventari ampliati in tornate successive fino a 7 articoli per
negozio (solo economico/di ambientazione: vedi nota in
world/popola_negozi.py).
"""

from evennia.utils import search

from world.economia import allinea_mercante, crea_mercante
from world.lingua import T

NEGOZI = [
    (
        "cairo_shop_farmers_stall",
        T("un contadino", "a farmer"),
        T("Un uomo dalla pelle scurita dal sole, che grida i prezzi della sua "
          "merce con voce roca, contrattando volentieri con chiunque si fermi abbastanza a lungo.",
          "A man with sun-darkened skin, who shouts the prices of his wares in a "
          "hoarse voice and gladly haggles with anyone who stops long enough."),
        [
            {"chiave": T("datteri", "dates"),
             "nome": T("un cesto di datteri", "a basket of dates"),
             "prezzo": 3,
             "descrizione": T("Datteri dolcissimi, appena raccolti.",
                              "Very sweet dates, freshly picked."),
             "cibo": 15},
            {"chiave": T("melograno", "pomegranate"),
             "nome": T("un melograno maturo", "a ripe pomegranate"),
             "prezzo": 2,
             "descrizione": T("Un melograno dai chicchi rosso rubino.",
                              "A pomegranate with ruby-red seeds."),
             "cibo": 15},
            {"chiave": T("lenticchie", "lentils"),
             "nome": T("un sacchetto di lenticchie", "a bag of lentils"),
             "prezzo": 2,
             "descrizione": T("Lenticchie secche, ottime per una zuppa.",
                              "Dried lentils, excellent for a soup."),
             "cibo": 20},
            {"chiave": T("fichi", "figs"),
             "nome": T("un cesto di fichi secchi", "a basket of dried figs"),
             "prezzo": 3,
             "descrizione": T("Fichi essiccati al sole, appiccicosi e dolcissimi.",
                              "Sun-dried figs, sticky and very sweet."),
             "cibo": 15},
            {"chiave": T("spezie", "spices"),
             "nome": T("un sacchetto di spezie miste", "a bag of mixed spices"),
             "prezzo": 5,
             "descrizione": T("Un misto di cumino, coriandolo e cannella, dall'odore intenso.",
                              "A strong-smelling mix of cumin, coriander and cinnamon.")},
            {"chiave": T("limoni", "lemons"),
             "nome": T("una rete di limoni", "a net of lemons"),
             "prezzo": 2,
             "descrizione": T("Limoni piccoli e profumati, dalla buccia sottile.",
                              "Small, fragrant lemons with thin peel."),
             "cibo": 10},
            {"chiave": T("ceci", "chickpeas"),
             "nome": T("un sacchetto di ceci secchi", "a bag of dried chickpeas"),
             "prezzo": 2,
             "descrizione": T("Ceci di ottima qualita', perfetti per l'hummus.",
                              "Chickpeas of excellent quality, perfect for hummus."),
             "cibo": 20},
        ],
    ),
    (
        "cairo_shop_abduls_armoury",
        "Abdul",
        T("Un uomo robusto con i baffi ben curati, che rifornisce soldati e "
          "viaggiatori senza fare troppe domande su chi sia davvero il cliente.",
          "A burly man with a well-kept mustache, who supplies soldiers and "
          "travelers without asking too many questions about who the customer really is."),
        [
            {"chiave": T("sciabola", "saber"),
             "nome": T("una sciabola curva", "a curved saber"),
             "prezzo": 35,
             "descrizione": T("Una sciabola dalla lama ricurva, affilata di recente.",
                              "A saber with a curved blade, recently sharpened."),
             "slot": 'arma',
             "tipo_arma": 'sword',
             "dado_min": 2,
             "dado_max": 6,
             "bonus_danno": 1,
             "livello": 5},
            {"chiave": T("pugnale", "dagger"),
             "nome": T("un pugnale cerimoniale", "a ceremonial dagger"),
             "prezzo": 18,
             "descrizione": T("Un pugnale dall'elsa decorata, piu' bello che pratico.",
                              "A dagger with an ornate hilt, more beautiful than practical."),
             "slot": 'arma',
             "tipo_arma": 'dagger',
             "dado_min": 1,
             "dado_max": 4,
             "bonus_danno": 0,
             "livello": 1},
            {"chiave": T("scudo", "shield"),
             "nome": T("un piccolo scudo di cuoio", "a small leather shield"),
             "prezzo": 20,
             "descrizione": T("Uno scudo leggero, rinforzato con borchie di ottone.",
                              "A light shield, reinforced with brass studs."),
             "slot": 'scudo',
             "classe_armatura": 3,
             "livello": 1},
            {"chiave": T("lancia", "spear"),
             "nome": T("una lancia corta da caccia", "a short hunting spear"),
             "prezzo": 15,
             "descrizione": T("Una lancia leggera, con la punta di ferro ben forgiata.",
                              "A light spear with a well-forged iron point."),
             "slot": 'arma',
             "tipo_arma": 'spear',
             "dado_min": 2,
             "dado_max": 5,
             "bonus_danno": 0,
             "livello": 3},
            {"chiave": T("corazza", "breastplate"),
             "nome": T("una corazza di cuoio borchiato", "a studded leather breastplate"),
             "prezzo": 28,
             "descrizione": T("Una protezione leggera, adatta a chi viaggia nel deserto.",
                              "Light protection, suited to those who travel the desert."),
             "slot": 'corpo',
             "classe_armatura": 5,
             "livello": 3},
            {"chiave": T("elmo", "helmet"),
             "nome": T("un elmo di cuoio rinforzato", "a reinforced leather helmet"),
             "prezzo": 22,
             "descrizione": T("Un elmo semplice, con una striscia di metallo lungo la fronte.",
                              "A simple helmet, with a strip of metal along the brow."),
             "slot": 'testa',
             "classe_armatura": 2,
             "livello": 1},
            {"chiave": T("faretra", "quiver"),
             "nome": T("una faretra con frecce", "a quiver of arrows"),
             "prezzo": 16,
             "descrizione": T("Una faretra di cuoio, piena di frecce dalle piume colorate.",
                              "A leather quiver full of arrows with colorful fletching.")},
        ],
    ),
    (
        "cairo_shop_winemakers_shop",
        T("il vinaio", "the wine seller"),
        T("Un uomo dal naso rubizzo, che decanta le qualita' del suo vino con un "
          "entusiasmo forse un po' eccessivo per un prodotto locale.",
          "A man with a ruddy nose, who extols the virtues of his wine with an "
          "enthusiasm perhaps a little excessive for a local product."),
        [
            {"chiave": T("vino", "wine"),
             "nome": T("un'anfora di vino egiziano", "an amphora of Egyptian wine"),
             "prezzo": 10,
             "descrizione": T("Vino locale, dal sapore forte e un po' aspro.",
                              "Local wine, with a strong, slightly sour taste."),
             "bevanda": 15},
            {"chiave": T("birraegizia", "barleybeer"),
             "nome": T("una brocca di birra d'orzo", "a jug of barley beer"),
             "prezzo": 4,
             "descrizione": T("Una birra scura, prodotta secondo un'antica ricetta.",
                              "A dark beer, brewed to an ancient recipe."),
             "bevanda": 15},
            {"chiave": T("coppa", "cup"),
             "nome": T("una coppa decorata", "a decorated cup"),
             "prezzo": 6,
             "descrizione": T("Una coppa di ceramica dipinta a mano.",
                              "A hand-painted ceramic cup.")},
            {"chiave": "brandy",
             "nome": T("una bottiglia di brandy di datteri", "a bottle of date brandy"),
             "prezzo": 14,
             "descrizione": T("Un distillato dolce e forte, ottenuto dai datteri fermentati.",
                              "A sweet, strong spirit made from fermented dates."),
             "bevanda": 15},
            {"chiave": T("otre", "wineskin"),
             "nome": T("un otre di pelle per il vino", "a leather wineskin"),
             "prezzo": 5,
             "descrizione": T("Un otre robusto, utile per portare il vino durante i viaggi.",
                              "A sturdy wineskin, useful for carrying wine on journeys.")},
            {"chiave": T("narghile", "hookah"),
             "nome": T("un narghile' d'ottone", "a brass hookah"),
             "prezzo": 18,
             "descrizione": T("Una pipa ad acqua elaborata, con tubi di cuoio intrecciato.",
                              "An elaborate water pipe with braided leather hoses.")},
            {"chiave": T("melassa", "molasses"),
             "nome": T("una brocca di melassa di canna", "a jug of cane molasses"),
             "prezzo": 4,
             "descrizione": T("Uno sciroppo scuro e denso, usato per dolcificare il te'.",
                              "A thick, dark syrup used to sweeten tea."),
             "cibo": 10},
        ],
    ),
    (
        "cairo_shop_falcon_armory",
        T("il mercante d'armi europee", "the European arms dealer"),
        T("Un uomo con un accento straniero marcato, che tratta le sue armi da "
          "fuoco con un rispetto quasi reverenziale.",
          "A man with a heavy foreign accent, who treats his firearms with an "
          "almost reverent respect."),
        [
            {"chiave": T("pistola", "pistol"),
             "nome": T("una pistola semi-automatica", "a semi-automatic pistol"),
             "prezzo": 50,
             "descrizione": T("Un'arma moderna, importata dall'Europa a caro prezzo.",
                              "A modern weapon, imported from Europe at great expense."),
             "slot": 'arma',
             "tipo_arma": 'handgun',
             "dado_min": 3,
             "dado_max": 8,
             "bonus_danno": 1,
             "livello": 9},
            {"chiave": T("fucile", "rifle"),
             "nome": T("un fucile da guerra", "a military rifle"),
             "prezzo": 70,
             "descrizione": T("Un fucile militare, di provenienza non del tutto chiara.",
                              "A military rifle of not entirely clear origin."),
             "slot": 'arma',
             "tipo_arma": 'gun',
             "dado_min": 4,
             "dado_max": 10,
             "bonus_danno": 2,
             "livello": 12},
            {"chiave": T("proiettili", "bullets"),
             "nome": T("una scatola di proiettili", "a box of bullets"),
             "prezzo": 12,
             "descrizione": T("Munizioni moderne, di fabbricazione europea.",
                              "Modern ammunition of European make.")},
            {"chiave": T("fondina", "holster"),
             "nome": T("una fondina di cuoio", "a leather holster"),
             "prezzo": 9,
             "descrizione": T("Una fondina robusta, cucita per adattarsi a diverse pistole.",
                              "A sturdy holster, stitched to fit several kinds of pistol.")},
            {"chiave": T("binocolo", "binoculars"),
             "nome": T("un binocolo da campo", "a pair of field binoculars"),
             "prezzo": 22,
             "descrizione": T("Un binocolo ottico di precisione, con lenti tedesche.",
                              "Precision optical binoculars with German lenses.")},
            {"chiave": T("baionetta", "bayonet"),
             "nome": T("una baionetta da fucile", "a rifle bayonet"),
             "prezzo": 17,
             "descrizione": T("Una lama lunga e sottile, pensata per essere innestata su un fucile.",
                              "A long, thin blade designed to be fixed to a rifle."),
             "slot": 'arma',
             "tipo_arma": 'dagger',
             "dado_min": 2,
             "dado_max": 5,
             "bonus_danno": 0,
             "livello": 7},
            {"chiave": T("cartuccera", "bandolier"),
             "nome": T("una cartucciera da cintura", "an ammunition belt"),
             "prezzo": 11,
             "descrizione": T("Una cintura con alloggi per munizioni, in cuoio consumato.",
                              "A belt with loops for ammunition, in worn leather.")},
        ],
    ),
]


def popola_negozi_cairo():
    """Crea (se non esistono gia') i mercanti dei 4 negozi rimanenti del Bazaar."""
    creati = []
    for tag_chiave, nome, descrizione, inventario in NEGOZI:
        stanze = search.search_tag(tag_chiave, category="cairo_room")
        if not stanze:
            continue
        stanza = stanze[0]
        esistente = [
            obj for obj in stanza.contents
            if obj.attributes.has("negozio") and obj.db.negozio
        ]
        if esistente:
            # due lingue: il mercante gia' presente riceve nome, descrizione e
            # voci inglesi (TRADUZIONE.md 3.4)
            creati.append(allinea_mercante(esistente[0], nome, descrizione, inventario))
            continue
        creati.append(crea_mercante(stanza, nome, descrizione, inventario))
    return creati
