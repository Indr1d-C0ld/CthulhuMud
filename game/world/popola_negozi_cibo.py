"""
Popolamento negozi - categoria Cibo e locali (Fase F, terza tornata): i
5 locali rimanenti di questa categoria ad Arkham (il Mercato del Pesce
era gia' stato popolato nella prima dimostrazione). Jazz Club, Sala da
Ballo e Pub sono trattati come locande/taverne: vendono da bere e da
mangiare, oltre a un ingresso simbolico per i due locali notturni.

Inventari ampliati in tornate successive fino a 7 articoli per
negozio (solo economico/di ambientazione: vedi nota in
world/popola_negozi.py). Fase G: gli articoli effettivamente
commestibili/bevibili hanno ricevuto "cibo"/"bevanda" (vedi
world/sopravvivenza.py) - oggetti puramente di ambientazione
(ingressi, sigari, dadi, candele...) restano senza.
"""

from evennia.utils import search

from world.economia import allinea_mercante, crea_mercante
from world.lingua import T

NEGOZI = [
    (
        "building_barlows_butcher",
        "Barlow",
        T("Un uomo massiccio dal grembiule macchiato, che maneggia la mannaia con "
          "la disinvoltura di chi lo fa da una vita.",
          "A massive man in a stained apron, who handles the cleaver with the ease "
          "of someone who has done it all his life."),
        [
            {"chiave": T("manzo", "beef"),
             "nome": T("un taglio di carne di manzo", "a cut of beef"),
             "prezzo": 6,
             "descrizione": T("Un taglio di manzo fresco, ancora umido di sangue.",
                              "A cut of fresh beef, still damp with blood."),
             "cibo": 25},
            {"chiave": T("salsicce", "sausages"),
             "nome": T("una treccia di salsicce", "a braid of sausages"),
             "prezzo": 4,
             "descrizione": T("Salsicce speziate, legate a treccia.",
                              "Spiced sausages, tied in a braid."),
             "cibo": 20},
            {"chiave": T("prosciutto", "ham"),
             "nome": T("un prosciutto stagionato", "a cured ham"),
             "prezzo": 10,
             "descrizione": T("Un intero prosciutto, stagionato a dovere.",
                              "A whole ham, properly cured."),
             "cibo": 25},
            {"chiave": T("pollo", "chicken"),
             "nome": T("un pollo intero spennato", "a whole plucked chicken"),
             "prezzo": 5,
             "descrizione": T("Un pollo pronto per la pentola, ancora freddo di cella.",
                              "A chicken ready for the pot, still cold from the cold room."),
             "cibo": 25},
            {"chiave": T("lardo", "lard"),
             "nome": T("un blocco di lardo salato", "a block of salted lard"),
             "prezzo": 3,
             "descrizione": T("Lardo bianco, avvolto in carta da macellaio.",
                              "White lard, wrapped in butcher's paper."),
             "cibo": 15},
            {"chiave": T("agnello", "lamb"),
             "nome": T("un cosciotto d'agnello", "a leg of lamb"),
             "prezzo": 9,
             "descrizione": T("Un cosciotto ben frollato, legato con spago da cucina.",
                              "A well-hung leg of lamb, tied with kitchen string."),
             "cibo": 25},
            {"chiave": T("trippa", "tripe"),
             "nome": T("un sacchetto di trippa", "a bag of tripe"),
             "prezzo": 3,
             "descrizione": T("Trippa gia' pulita, pronta per essere cucinata a lungo.",
                              "Tripe already cleaned, ready for long cooking."),
             "cibo": 20},
        ],
    ),
    (
        "building_black_dahlia",
        T("Il barista del Black Dahlia", "The Black Dahlia bartender"),
        T("Un uomo dall'aria complice, che serve i drink senza fare troppe domande "
          "su chi li ordina o perche'.",
          "A man with a knowing air, who serves drinks without asking too many "
          "questions about who orders them or why."),
        [
            {"chiave": "whiskey",
             "nome": T("un bicchiere di whiskey di contrabbando", "a glass of bootleg whiskey"),
             "prezzo": 8,
             "descrizione": T("Whiskey chiaramente non tassato, ma di ottima qualita'.",
                              "Whiskey that has clearly never been taxed, but of excellent quality."),
             "bevanda": 15},
            {"chiave": T("sigaretta", "cigarette"),
             "nome": T("un pacchetto di sigarette", "a pack of cigarettes"),
             "prezzo": 3,
             "descrizione": T("Sigarette dall'aroma forte, avvolte in carta sottile.",
                              "Strong-smelling cigarettes, rolled in thin paper.")},
            {"chiave": T("ingresso", "entrance"),
             "nome": T("un gettone d'ingresso al Black Dahlia", "an entrance token for the Black Dahlia"),
             "prezzo": 5,
             "descrizione": T("Un piccolo gettone di metallo, necessario per entrare nelle sere piu' esclusive.",
                              "A small metal token, needed to get in on the most exclusive nights.")},
            {"chiave": "gin",
             "nome": T("un bicchierino di gin scadente", "a shot of cheap gin"),
             "prezzo": 4,
             "descrizione": T("Gin distillato in qualche retrobottega, meglio non chiedere dove.",
                              "Gin distilled in some back room; better not to ask where."),
             "bevanda": 15},
            {"chiave": T("noccioline", "peanuts"),
             "nome": T("una ciotola di noccioline salate", "a bowl of salted peanuts"),
             "prezzo": 1,
             "descrizione": T("Noccioline tostate, offerte gratis solo ai clienti abituali.",
                              "Roasted peanuts, free only for the regulars."),
             "cibo": 10},
            {"chiave": T("assenzio", "absinthe"),
             "nome": T("un bicchiere di assenzio verde", "a glass of green absinthe"),
             "prezzo": 10,
             "descrizione": T("Un liquore torbido e forte, servito con un cucchiaino forato.",
                              "A cloudy, strong liquor, served with a slotted spoon."),
             "bevanda": 15},
            {"chiave": T("carte", "cards"),
             "nome": T("un mazzo di carte da gioco usato", "a used deck of playing cards"),
             "prezzo": 3,
             "descrizione": T("Un mazzo consumato, buono per una partita a poker al bancone.",
                              "A worn deck, good for a game of poker at the bar.")},
        ],
    ),
    (
        "building_blue_ballroom",
        T("Il maitre della Sala da Ballo Blu", "The maitre d' of the Blue Ballroom"),
        T("Un uomo in frac impeccabile, che valuta ogni ospite con un solo sguardo "
          "prima di decidere quanto essere cordiale.",
          "A man in an impeccable tailcoat, who sizes up every guest with a single "
          "glance before deciding how cordial to be."),
        [
            {"chiave": "champagne",
             "nome": T("una coppa di champagne", "a coupe of champagne"),
             "prezzo": 12,
             "descrizione": T("Champagne freddo, servito in una coppa di cristallo.",
                              "Chilled champagne, served in a crystal coupe."),
             "bevanda": 15},
            {"chiave": T("biglietto", "ticket"),
             "nome": T("un biglietto d'ingresso alla Sala Blu", "an entrance ticket to the Blue Ballroom"),
             "prezzo": 15,
             "descrizione": T("Un cartoncino elegante che garantisce l'accesso alla serata.",
                              "An elegant card that grants admission to the evening.")},
            {"chiave": T("fiore", "flower"),
             "nome": T("un fiore all'occhiello", "a buttonhole flower"),
             "prezzo": 4,
             "descrizione": T("Un piccolo fiore bianco, perfetto per un'occasione elegante.",
                              "A small white flower, perfect for an elegant occasion.")},
            {"chiave": T("sigaro", "cigar"),
             "nome": T("un sigaro da fumatoio", "a smoking-room cigar"),
             "prezzo": 9,
             "descrizione": T("Un sigaro fine, da fumare tra una danza e l'altra.",
                              "A fine cigar, to be smoked between one dance and the next.")},
            {"chiave": T("programma", "program"),
             "nome": T("un programma di sala stampato", "a printed dance program"),
             "prezzo": 2,
             "descrizione": T("Un elegante foglio con l'ordine delle danze della serata.",
                              "An elegant sheet listing the order of the evening's dances.")},
            {"chiave": T("cioccolatini", "chocolates"),
             "nome": T("una scatola di cioccolatini", "a box of chocolates"),
             "prezzo": 8,
             "descrizione": T("Cioccolatini ripieni, in una scatola con fiocco di raso.",
                              "Filled chocolates, in a box tied with a satin bow."),
             "cibo": 15},
            {"chiave": T("guantielegan", "gloves"),
             "nome": T("un paio di guanti da ballo", "a pair of dancing gloves"),
             "prezzo": 6,
             "descrizione": T("Guanti corti, in raso bianco immacolato.",
                              "Short gloves of spotless white satin.")},
        ],
    ),
    (
        "building_cat_and_fiddle",
        T("Il taverniere", "The tavern keeper"),
        T("Un uomo robusto con un grembiule da lavoro, che asciuga boccali con uno "
          "straccio sempre un po' troppo sporco per essere davvero utile.",
          "A burly man in a work apron, who dries tankards with a rag that is "
          "always a little too dirty to be of any real use."),
        [
            {"chiave": T("birra", "beer"),
             "nome": T("un boccale di birra scura", "a tankard of dark beer"),
             "prezzo": 3,
             "descrizione": T("Birra scura e corposa, servita fino all'orlo.",
                              "Dark, full-bodied beer, poured to the brim."),
             "bevanda": 15},
            {"chiave": T("stufato", "stew"),
             "nome": T("una scodella di stufato", "a bowl of stew"),
             "prezzo": 5,
             "descrizione": T("Uno stufato denso, di carne e patate.",
                              "A thick stew of meat and potatoes."),
             "cibo": 30},
            {"chiave": T("sidro", "cider"),
             "nome": T("un boccale di sidro", "a tankard of cider"),
             "prezzo": 3,
             "descrizione": T("Sidro di mele, dolce e frizzante.",
                              "Apple cider, sweet and fizzy."),
             "bevanda": 15},
            {"chiave": T("pane", "bread"),
             "nome": T("una pagnotta di pane casereccio", "a loaf of country bread"),
             "prezzo": 2,
             "descrizione": T("Pane rustico, buono per fare la scarpetta nello stufato.",
                              "Rustic bread, good for mopping up the stew."),
             "cibo": 15},
            {"chiave": T("formaggio", "cheese"),
             "nome": T("un tagliere di formaggi locali", "a board of local cheeses"),
             "prezzo": 6,
             "descrizione": T("Un assortimento di formaggi stagionati, serviti con miele.",
                              "An assortment of aged cheeses, served with honey."),
             "cibo": 20},
            {"chiave": T("torta", "pie"),
             "nome": T("una fetta di torta di mele", "a slice of apple pie"),
             "prezzo": 4,
             "descrizione": T("Una fetta generosa, ancora tiepida di forno.",
                              "A generous slice, still warm from the oven."),
             "cibo": 15},
            {"chiave": T("dadi", "dice"),
             "nome": T("un set di dadi da taverna", "a set of tavern dice"),
             "prezzo": 3,
             "descrizione": T("Dadi consumati, buoni per una partita mentre si aspetta lo stufato.",
                              "Worn dice, good for a game while you wait for the stew.")},
        ],
    ),
    (
        "building_dovers_groceries",
        "Dover",
        T("Un uomo anziano dai modi gentili, che conosce ogni cliente per nome e "
          "non manca mai di chiedere notizie della famiglia.",
          "A kindly old man who knows every customer by name and never fails to "
          "ask after their family."),
        [
            {"chiave": T("farina", "flour"),
             "nome": T("un sacco di farina", "a sack of flour"),
             "prezzo": 4,
             "descrizione": T("Farina bianca macinata di fresco.",
                              "Freshly milled white flour.")},
            {"chiave": T("conserve", "preserves"),
             "nome": T("un vasetto di conserve", "a jar of preserves"),
             "prezzo": 3,
             "descrizione": T("Conserve di frutta, fatte in casa secondo una vecchia ricetta.",
                              "Fruit preserves, homemade from an old recipe."),
             "cibo": 15},
            {"chiave": T("uova", "eggs"),
             "nome": T("una dozzina di uova", "a dozen eggs"),
             "prezzo": 2,
             "descrizione": T("Uova fresche, ancora tiepide.",
                              "Fresh eggs, still warm."),
             "cibo": 15},
            {"chiave": T("latte", "milk"),
             "nome": T("una bottiglia di latte fresco", "a bottle of fresh milk"),
             "prezzo": 2,
             "descrizione": T("Latte appena consegnato, ancora freddo di ghiacciaia.",
                              "Milk just delivered, still cold from the icebox."),
             "bevanda": 15},
            {"chiave": T("zucchero", "sugar"),
             "nome": T("un sacchetto di zucchero", "a bag of sugar"),
             "prezzo": 3,
             "descrizione": T("Zucchero bianco raffinato, in un sacchetto di carta.",
                              "Refined white sugar, in a paper bag.")},
            {"chiave": T("caffe", "coffee"),
             "nome": T("un sacchetto di caffe' macinato", "a bag of ground coffee"),
             "prezzo": 4,
             "descrizione": T("Caffe' tostato di fresco, dall'aroma intenso.",
                              "Freshly roasted coffee with a rich aroma."),
             "bevanda": 10},
            {"chiave": T("candela", "candle"),
             "nome": T("una candela di sego", "a tallow candle"),
             "prezzo": 1,
             "descrizione": T("Una candela semplice, buona per illuminare la dispensa.",
                              "A simple candle, good for lighting the pantry."),
             "luce": True},
        ],
    ),
]


def popola_negozi_cibo():
    """Crea (se non esistono gia') i mercanti dei 5 locali di cibo/svago rimanenti."""
    creati = []
    for tag_chiave, nome, descrizione, inventario in NEGOZI:
        stanze = search.search_tag(tag_chiave, category="arkham_building")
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
