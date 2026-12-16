"""
Popolamento negozi - categoria Abbigliamento (Fase F, seconda tornata):
i 6 negozi di abbigliamento di Arkham, tutti gia' costruiti in
world/rooms_arkham_edifici.py, ricevono ora un mercante con inventario
reale.

Inventari ampliati in tornate successive fino a 7 articoli per
negozio (solo economico/di ambientazione: vedi nota in
world/popola_negozi.py sul perche' non ci sono ancora slot
WEAR/WIELD).
"""

from evennia.utils import search

from world.economia import allinea_mercante, crea_mercante
from world.lingua import T

NEGOZI = [
    (
        "building_bridal_boutique",
        T("Madame Duval, la sarta da sposa", "Madame Duval, the bridal dressmaker"),
        T("Una donna elegante dai modi misurati, che valuta ogni cliente con "
          "occhio esperto prima ancora che apra bocca.",
          "An elegant woman of measured manners, who sizes up every customer with "
          "an expert eye before they even open their mouth."),
        [
            {"chiave": T("velo", "veil"),
             "nome": T("un velo da sposa ricamato", "an embroidered bridal veil"),
             "prezzo": 25,
             "descrizione": T("Un velo di pizzo finissimo, orlato a mano.",
                              "A veil of the finest lace, hemmed by hand.")},
            {"chiave": T("abito", "gown"),
             "nome": T("un abito da sposa color avorio", "an ivory wedding gown"),
             "prezzo": 120,
             "descrizione": T("Un abito elegante, cucito su misura per l'occasione piu' importante.",
                              "An elegant gown, made to measure for the most important occasion.")},
            {"chiave": T("guanti", "gloves"),
             "nome": T("un paio di guanti di pizzo", "a pair of lace gloves"),
             "prezzo": 10,
             "descrizione": T("Guanti lunghi fino al gomito, delicati al tatto.",
                              "Elbow-length gloves, delicate to the touch.")},
            {"chiave": T("scarpette", "slippers"),
             "nome": T("un paio di scarpette da sposa in raso", "a pair of satin bridal slippers"),
             "prezzo": 18,
             "descrizione": T("Scarpette bianche, con un piccolo tacco e una fibbia di perle.",
                              "White slippers with a small heel and a pearl buckle.")},
            {"chiave": T("diadema", "tiara"),
             "nome": T("un diadema di fiori d'arancio finti", "a tiara of artificial orange blossoms"),
             "prezzo": 14,
             "descrizione": T("Un piccolo diadema, da portare sotto il velo.",
                              "A small tiara, to be worn under the veil.")},
            {"chiave": T("giarrettiera", "garter"),
             "nome": T("una giarrettiera di raso azzurro", "a pale blue satin garter"),
             "prezzo": 6,
             "descrizione": T("\"Qualcosa di blu\", come vuole la tradizione.",
                              "\"Something blue\", as tradition demands.")},
            {"chiave": "bouquet",
             "nome": T("un bouquet di fiori di seta", "a bouquet of silk flowers"),
             "prezzo": 9,
             "descrizione": T("Un mazzo di fiori artificiali, che non appassira' mai.",
                              "A bunch of artificial flowers that will never wilt.")},
        ],
    ),
    (
        "building_giovanni_clothing",
        "Giovanni",
        T("Un sarto energico dall'accento italiano marcato, che misura ogni "
          "cliente con un metro da sarto sempre al collo.",
          "An energetic tailor with a strong Italian accent, who measures every "
          "customer with the tape measure always hanging around his neck."),
        [
            {"chiave": T("completo", "suit"),
             "nome": T("un completo di lana pettinata", "a worsted wool suit"),
             "prezzo": 45,
             "descrizione": T("Un completo elegante da uomo, taglio moderno.",
                              "An elegant men's suit, in a modern cut.")},
            {"chiave": T("bombetta", "bowler"),
             "nome": T("un cappello a bombetta", "a bowler hat"),
             "prezzo": 12,
             "descrizione": T("Un cappello rigido dalla tesa curva, molto in voga.",
                              "A stiff hat with a curved brim, very much in fashion.")},
            {"chiave": T("cravatta", "tie"),
             "nome": T("una cravatta di seta", "a silk tie"),
             "prezzo": 8,
             "descrizione": T("Una cravatta dai colori sobri, adatta a ogni occasione.",
                              "A tie in sober colors, suitable for any occasion.")},
            {"chiave": T("camicia", "shirt"),
             "nome": T("una camicia di cotone bianco", "a white cotton shirt"),
             "prezzo": 10,
             "descrizione": T("Una camicia inamidata, con i polsini rigidi.",
                              "A starched shirt with stiff cuffs.")},
            {"chiave": T("gilet", "vest"),
             "nome": T("un gilet a righe sottili", "a pinstriped vest"),
             "prezzo": 16,
             "descrizione": T("Un gilet elegante, da abbinare al completo.",
                              "An elegant vest, to match the suit.")},
            {"chiave": T("bretelle", "suspenders"),
             "nome": T("un paio di bretelle in pelle", "a pair of leather suspenders"),
             "prezzo": 5,
             "descrizione": T("Bretelle robuste, con fibbie regolabili in ottone.",
                              "Sturdy suspenders with adjustable brass buckles.")},
            {"chiave": T("fazzoletto", "handkerchief"),
             "nome": T("un fazzoletto da taschino", "a pocket square"),
             "prezzo": 3,
             "descrizione": T("Un fazzoletto di seta, piegato con cura in tre punte.",
                              "A silk handkerchief, carefully folded into three points.")},
        ],
    ),
    (
        "building_hans_yodin",
        "Hans Yodin",  # non tradurre
        T("Un calzolaio dalle mani segnate dal lavoro, che giudica il carattere "
          "delle persone dalle loro scarpe, o cosi' dice lui.",
          "A cobbler with work-worn hands, who judges people's character by their "
          "shoes, or so he says."),
        [
            {"chiave": T("scarpe", "shoes"),
             "nome": T("un paio di scarpe in cuoio", "a pair of leather shoes"),
             "prezzo": 18,
             "descrizione": T("Scarpe robuste, cucite a mano con cura maniacale.",
                              "Sturdy shoes, hand-stitched with obsessive care.")},
            {"chiave": T("stivali", "boots"),
             "nome": T("un paio di stivali da lavoro", "a pair of work boots"),
             "prezzo": 22,
             "descrizione": T("Stivali pesanti, pensati per durare anni.",
                              "Heavy boots, made to last for years.")},
            {"chiave": T("lucido", "polish"),
             "nome": T("un barattolo di lucido da scarpe", "a tin of shoe polish"),
             "prezzo": 2,
             "descrizione": T("Lucido nero, dall'odore intenso di cera.",
                              "Black polish with a strong smell of wax.")},
            {"chiave": T("lacci", "laces"),
             "nome": T("un paio di lacci di ricambio", "a pair of spare laces"),
             "prezzo": 1,
             "descrizione": T("Lacci di cuoio robusto, tagliati su misura.",
                              "Laces of sturdy leather, cut to measure.")},
            {"chiave": T("solette", "insoles"),
             "nome": T("un paio di solette imbottite", "a pair of padded insoles"),
             "prezzo": 3,
             "descrizione": T("Solette di feltro, per rendere le scarpe piu' comode.",
                              "Felt insoles, to make shoes more comfortable.")},
            {"chiave": T("ghette", "spats"),
             "nome": T("un paio di ghette in tela", "a pair of canvas spats"),
             "prezzo": 7,
             "descrizione": T("Ghette chiare, da abbottonare sopra la caviglia.",
                              "Light-colored spats, buttoned over the ankle.")},
            {"chiave": T("pantofole", "slippers"),
             "nome": T("un paio di pantofole di feltro", "a pair of felt slippers"),
             "prezzo": 6,
             "descrizione": T("Pantofole morbide, comode per le sere fredde.",
                              "Soft slippers, comfortable on cold evenings.")},
        ],
    ),
    (
        "building_miss_ann",
        "Miss Ann",  # non tradurre
        T("Una donna dal sorriso professionale, che consiglia ogni cliente con un "
          "tono che non ammette repliche.",
          "A woman with a professional smile, who advises every customer in a tone "
          "that brooks no argument."),
        [
            {"chiave": T("vestito", "dress"),
             "nome": T("un vestito da giorno", "a day dress"),
             "prezzo": 20,
             "descrizione": T("Un vestito pratico ma elegante, adatto a ogni occasione.",
                              "A practical but elegant dress, suitable for any occasion.")},
            {"chiave": T("cappellino", "cloche"),
             "nome": T("un cappellino con veletta", "a small hat with a veil"),
             "prezzo": 15,
             "descrizione": T("Un piccolo cappello con una veletta scura, molto alla moda.",
                              "A small hat with a dark veil, very fashionable.")},
            {"chiave": T("ventaglio", "fan"),
             "nome": T("un ventaglio dipinto a mano", "a hand-painted fan"),
             "prezzo": 9,
             "descrizione": T("Un ventaglio di seta con motivi floreali.",
                              "A silk fan with floral patterns.")},
            {"chiave": T("borsetta", "handbag"),
             "nome": T("una borsetta di pelle scamosciata", "a suede handbag"),
             "prezzo": 12,
             "descrizione": T("Una piccola borsetta con chiusura a scatto d'ottone.",
                              "A small handbag with a brass snap clasp.")},
            {"chiave": T("calze", "stockings"),
             "nome": T("un paio di calze di seta", "a pair of silk stockings"),
             "prezzo": 6,
             "descrizione": T("Calze sottilissime, confezionate in una scatola di carta velina.",
                              "Very sheer stockings, packed in a tissue-paper box.")},
            {"chiave": T("scialle", "shawl"),
             "nome": T("uno scialle di lana leggera", "a light wool shawl"),
             "prezzo": 14,
             "descrizione": T("Uno scialle morbido, con le frange annodate a mano.",
                              "A soft shawl with hand-knotted fringes.")},
            {"chiave": T("spilla", "brooch"),
             "nome": T("una spilla a forma di farfalla", "a butterfly brooch"),
             "prezzo": 8,
             "descrizione": T("Una spilla smaltata, dai colori vivaci.",
                              "An enameled brooch in bright colors.")},
        ],
    ),
    (
        "building_carrington_milliner",
        "V. Carrington",  # non tradurre
        T("Un uomo dai modi affettati, che parla di cappelli come altri "
          "parlerebbero d'arte.",
          "A man of affected manners, who talks about hats the way others would talk about art."),
        [
            {"chiave": T("cilindro", "tophat"),
             "nome": T("un cappello a cilindro", "a top hat"),
             "prezzo": 30,
             "descrizione": T("Un cilindro nero lucente, per le occasioni piu' formali.",
                              "A shiny black top hat, for the most formal occasions.")},
            {"chiave": T("cappello", "hat"),
             "nome": T("un elegante cappello da donna", "an elegant lady's hat"),
             "prezzo": 24,
             "descrizione": T("Un cappello a tesa larga, decorato con nastri.",
                              "A wide-brimmed hat, decorated with ribbons.")},
            {"chiave": T("spilla", "hatpin"),
             "nome": T("una spilla per cappello", "a hatpin"),
             "prezzo": 6,
             "descrizione": T("Una spilla d'argento a forma di libellula.",
                              "A silver hatpin in the shape of a dragonfly.")},
            {"chiave": T("coppola", "flatcap"),
             "nome": T("una coppola di tweed", "a tweed flat cap"),
             "prezzo": 9,
             "descrizione": T("Un berretto morbido, adatto alla vita di tutti i giorni.",
                              "A soft cap, suited to everyday life.")},
            {"chiave": T("piuma", "feather"),
             "nome": T("una piuma decorativa", "a decorative feather"),
             "prezzo": 4,
             "descrizione": T("Una piuma colorata, da applicare su qualsiasi cappello.",
                              "A colorful feather, to be added to any hat.")},
            {"chiave": T("nastro", "ribbon"),
             "nome": T("un nastro di raso colorato", "a colorful satin ribbon"),
             "prezzo": 3,
             "descrizione": T("Un nastro lucido, da annodare intorno alla falda.",
                              "A shiny ribbon, to be tied around the brim.")},
            {"chiave": T("velino", "hatveil"),
             "nome": T("un piccolo velo da cappello", "a small hat veil"),
             "prezzo": 7,
             "descrizione": T("Un velo corto, da appuntare sul bordo della tesa.",
                              "A short veil, to be pinned to the edge of the brim.")},
        ],
    ),
    (
        "building_watkins_formal",
        "Watkins",
        T("Un uomo compassato in abito scuro, che sistema gli smoking sugli "
          "appendini con precisione militare.",
          "A composed man in a dark suit, who arranges the tuxedos on their "
          "hangers with military precision."),
        [
            {"chiave": T("smoking", "tuxedo"),
             "nome": T("uno smoking nero", "a black tuxedo"),
             "prezzo": 60,
             "descrizione": T("Uno smoking impeccabile, per le serate piu' importanti.",
                              "An impeccable tuxedo, for the most important evenings.")},
            {"chiave": T("papillon", "bowtie"),
             "nome": T("un papillon bianco", "a white bow tie"),
             "prezzo": 5,
             "descrizione": T("Un papillon di seta bianca, perfettamente stirato.",
                              "A white silk bow tie, perfectly pressed.")},
            {"chiave": T("guantibianchi", "whitegloves"),
             "nome": T("un paio di guanti bianchi", "a pair of white gloves"),
             "prezzo": 7,
             "descrizione": T("Guanti bianchi immacolati, da abbinare allo smoking.",
                              "Spotless white gloves, to go with the tuxedo.")},
            {"chiave": T("gemelli", "cufflinks"),
             "nome": T("un paio di gemelli d'argento", "a pair of silver cufflinks"),
             "prezzo": 14,
             "descrizione": T("Piccoli gemelli da polsino, incisi con iniziali non tue.",
                              "Small cufflinks, engraved with initials that are not yours.")},
            {"chiave": T("sciarpa", "scarf"),
             "nome": T("una sciarpa di seta bianca", "a white silk scarf"),
             "prezzo": 11,
             "descrizione": T("Una sciarpa lunga, da portare sopra il cappotto da sera.",
                              "A long scarf, to be worn over the evening coat.")},
            {"chiave": T("bastone", "cane"),
             "nome": T("un bastone da passeggio con pomo d'argento", "a silver-topped walking cane"),
             "prezzo": 25,
             "descrizione": T("Un accessorio elegante, piu' che un vero sostegno.",
                              "An elegant accessory, more than a real support.")},
            {"chiave": T("mantello", "cloak"),
             "nome": T("un mantello da sera foderato di seta", "a silk-lined evening cloak"),
             "prezzo": 40,
             "descrizione": T("Un mantello nero, caldo e teatrale.",
                              "A black cloak, warm and theatrical.")},
        ],
    ),
]


def popola_negozi_abbigliamento():
    """Crea (se non esistono gia') i mercanti dei 6 negozi di abbigliamento."""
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
