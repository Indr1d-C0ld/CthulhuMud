"""
Prima tornata di popolamento negozi (Fase F): un piccolo gruppo di 5
negozi (Arkham + Cairo) riceve per primo un mercante NPC con
inventario reale in vendita, a dimostrazione del sistema di
compravendita (world/economia.py, commands/cthulhu_shop.py).

Tornate successive (Fase F, quarta-nona; vedi world/popola_negozi_cibo.py,
_abbigliamento.py, _generici.py, _cairo.py, _zoog.py,
world/espandi_inventari_negozi.py) hanno completato TUTTI i restanti
negozi: 35/35 ad Arkham (cibo, abbigliamento, negozio), 6/7 a Cairo
(manca solo Anubis Hotel, escluso di proposito: e' un albergo, una
meccanica di alloggio diversa dalla compravendita - stessa scelta per
i 3 alberghi di Arkham; la meccanica di alloggio e' stata poi
costruita in Fase K, quattordicesima tornata: vedi
world/popola_alberghi.py, world/posizione.py, commands/cthulhu_inn.py
ALLOGGIA), 6/6 a Zoog Village. 47 mercanti in tutto (a cui si aggiunge Maro, il fabbro di
Ulthar, costruito a parte per la Forgiatura). Inventari ampliati fino
a 7 articoli per negozio (nessuna fonte originale verificabile sul
numero esatto di articoli per negozio: vedi nota in
world/economia.py). Confermato invece dal sito originale
(guides_equipment/guides_newbieschool) che nell'originale gli oggetti
avevano anche un uso meccanico reale (WEAR/WIELD, usura, riparazione):
per gli articoli di questi negozi che sono armi/armature vere (es.
Abdul a Cairo, Chorl a Zoog Village) i campi slot/tipo_arma/dado_min/
dado_max/bonus_danno/classe_armatura/livello sono gia' impostati e
funzionano con world/equipment.py - per il resto (cibo, ninnoli,
vestiti) restano solo economici/di ambientazione, coerentemente con la
loro natura.
"""

from evennia.utils import search

from world.economia import allinea_mercante, crea_mercante
from world.lingua import T

# tag_categoria, tag_chiave -> (nome_mercante, descrizione, inventario)
NEGOZI_DA_POPOLARE = [
    (
        "arkham_building",
        "building_fish_market",
        T("Sarah, la pescivendola", "Sarah, the fishmonger"),
        T("Una donna robusta dalle mani callose, che pesa il pesce con gesti "
          "rapidi e sicuri, senza mai smettere di guardare i clienti negli occhi.",
          "A sturdy woman with calloused hands, who weighs the fish with quick, "
          "sure gestures, never once taking her eyes off her customers."),
        [
            {"chiave": T("pesce", "fish"),
             "nome": T("un pesce fresco", "a fresh fish"),
             "prezzo": 3,
             "descrizione": T("Un pesce dagli occhi ancora lucidi, pescato questa mattina.",
                              "A fish with its eyes still bright, caught this morning."),
             "cibo": 20},
            {"chiave": T("aringa", "herring"),
             "nome": T("un'aringa affumicata", "a smoked herring"),
             "prezzo": 2,
             "descrizione": T("Un'aringa dall'odore intenso, avvolta in carta oleata.",
                              "A strong-smelling herring, wrapped in waxed paper."),
             "cibo": 15},
            {"chiave": T("ostriche", "oysters"),
             "nome": T("un cesto di ostriche", "a basket of oysters"),
             "prezzo": 8,
             "descrizione": T("Un cesto di ostriche fresche, ancora chiuse.",
                              "A basket of fresh oysters, still closed."),
             "cibo": 20},
            {"chiave": T("granchio", "crab"),
             "nome": T("un granchio vivo in un secchio", "a live crab in a bucket"),
             "prezzo": 5,
             "descrizione": T("Un granchio che continua a muovere le chele, poco convinto della sua sorte.",
                              "A crab that keeps waving its claws, unconvinced of its fate."),
             "cibo": 20},
            {"chiave": T("olio", "oil"),
             "nome": T("una boccetta di olio di fegato di merluzzo", "a vial of cod liver oil"),
             "prezzo": 4,
             "descrizione": T("Un tonico dal sapore terribile, che Sarah giura faccia miracoli.",
                              "A tonic that tastes dreadful, and which Sarah swears works miracles.")},
            {"chiave": T("anguilla", "eel"),
             "nome": T("un'anguilla affumicata", "a smoked eel"),
             "prezzo": 6,
             "descrizione": T("Un'anguilla intera, affumicata con legno di melo.",
                              "A whole eel, smoked over applewood."),
             "cibo": 20},
            {"chiave": T("esca", "bait"),
             "nome": T("un secchiello di esche vive", "a bucket of live bait"),
             "prezzo": 2,
             "descrizione": T("Vermi e piccoli crostacei, buoni per chi vuole pescare da solo.",
                              "Worms and small shellfish, good for anyone who wants to do their own fishing.")},
        ],
    ),
    (
        "arkham_building",
        "building_prentices_books",
        T("Prentice, il libraio", "Prentice, the bookseller"),
        T("Un uomo magro con gli occhiali spessi, che sistema i volumi con una "
          "cura quasi religiosa. Alcuni scaffali dietro il bancone restano sempre chiusi a chiave.",
          "A thin man with thick spectacles, who arranges the volumes with an "
          "almost religious care. Some of the shelves behind the counter are always kept locked."),
        [
            {"chiave": T("romanzo", "novel"),
             "nome": T("un romanzo economico", "a cheap novel"),
             "prezzo": 4,
             "descrizione": T("Un romanzo d'appendice dalla copertina consumata.",
                              "A serial novel with a worn cover.")},
            {"chiave": T("manuale", "handbook"),
             "nome": T("un manuale di storia locale", "a handbook of local history"),
             "prezzo": 12,
             "descrizione": T("Una storia di Arkham scritta da uno storico dilettante.",
                              "A history of Arkham written by an amateur historian.")},
            {"chiave": T("tomo", "tome"),
             "nome": T("un tomo dall'aria proibita", "a forbidden-looking tome"),
             "prezzo": 50,
             "descrizione": T("Un tomo rilegato in pelle scura, senza titolo sul dorso. Prentice te lo "
                              "vende solo dopo averti fissato a lungo negli occhi.",
                              "A tome bound in dark leather, with no title on the spine. Prentice only "
                              "sells it to you after staring you in the eyes for a long while.")},
            {"chiave": T("mappa", "map"),
             "nome": T("una mappa di Arkham e dintorni", "a map of Arkham and its surroundings"),
             "prezzo": 6,
             "descrizione": T("Una mappa stampata di recente, con le vie della citta' vecchia segnate a inchiostro.",
                              "A recently printed map, with the streets of the old town marked in ink.")},
            {"chiave": T("rivista", "magazine"),
             "nome": T("un numero arretrato di un pulp d'avventura", "a back issue of an adventure pulp"),
             "prezzo": 2,
             "descrizione": T("Una rivista dalla copertina sgargiante, pagine ingiallite.",
                              "A magazine with a garish cover and yellowed pages.")},
            {"chiave": T("penna", "pen"),
             "nome": T("una penna stilografica", "a fountain pen"),
             "prezzo": 8,
             "descrizione": T("Una penna elegante, con il pennino leggermente consumato.",
                              "An elegant pen, its nib slightly worn.")},
            {"chiave": T("segnalibro", "bookmark"),
             "nome": T("un segnalibro di seta ricamato", "an embroidered silk bookmark"),
             "prezzo": 1,
             "descrizione": T("Un piccolo segnalibro, con una nappa dorata.",
                              "A small bookmark with a golden tassel.")},
        ],
    ),
    (
        "arkham_building",
        "building_strausbergs_tobacco",
        T("Strausberg, il tabaccaio", "Strausberg, the tobacconist"),
        T("Un uomo dai baffi curati, che avvolge ogni acquisto con la stessa "
          "lentezza cerimoniosa, come se il tempo non contasse affatto nella sua bottega.",
          "A man with a well-groomed mustache, who wraps every purchase with the "
          "same ceremonious slowness, as if time did not matter at all in his shop."),
        [
            {"chiave": T("sigari", "cigars"),
             "nome": T("una scatola di sigari pregiati", "a box of fine cigars"),
             "prezzo": 15,
             "descrizione": T("Sigari avvolti in foglie scure, dall'aroma intenso.",
                              "Cigars rolled in dark leaves, with a rich aroma.")},
            {"chiave": T("pipa", "pipe"),
             "nome": T("una pipa di radica", "a briar pipe"),
             "prezzo": 20,
             "descrizione": T("Una pipa intagliata a mano, dal fornello ben stagionato.",
                              "A hand-carved pipe with a well-seasoned bowl.")},
            {"chiave": T("tabacco", "tobacco"),
             "nome": T("un sacchetto di tabacco aromatico", "a pouch of aromatic tobacco"),
             "prezzo": 6,
             "descrizione": T("Tabacco trinciato fine, dal profumo dolciastro.",
                              "Finely cut tobacco with a sweetish scent.")},
            {"chiave": T("accendino", "lighter"),
             "nome": T("un accendino a benzina", "a petrol lighter"),
             "prezzo": 5,
             "descrizione": T("Un accendino d'ottone lucido, con lo scatto secco e affidabile.",
                              "A polished brass lighter, with a crisp and reliable click.")},
            {"chiave": T("portasigari", "cigarcase"),
             "nome": T("un portasigari in pelle", "a leather cigar case"),
             "prezzo": 9,
             "descrizione": T("Un astuccio rigido, foderato di legno di cedro.",
                              "A rigid case lined with cedarwood.")},
            {"chiave": T("fiammiferi", "matches"),
             "nome": T("una scatola di fiammiferi", "a box of matches"),
             "prezzo": 1,
             "descrizione": T("Fiammiferi di legno, in una scatola scorrevole di cartone.",
                              "Wooden matches in a sliding cardboard box.")},
            {"chiave": T("portatabacco", "pouch"),
             "nome": T("un portatabacco impermeabile", "a waterproof tobacco pouch"),
             "prezzo": 4,
             "descrizione": T("Una sacca di gomma, per tenere il tabacco al riparo dall'umidita'.",
                              "A rubber pouch to keep tobacco safe from the damp.")},
        ],
    ),
    (
        "cairo_room",
        "cairo_shop_bakery",
        T("Yusuf, il fornaio", "Yusuf, the baker"),
        T("Un uomo dal sorriso facile, sempre coperto di farina fino ai gomiti. Il "
          "forno alle sue spalle non smette mai di lavorare.",
          "A man with an easy smile, always covered in flour up to the elbows. The "
          "oven behind him never stops working."),
        [
            {"chiave": T("pane", "bread"),
             "nome": T("una pagnotta di pane arabo", "a loaf of Arabic bread"),
             "prezzo": 2,
             "descrizione": T("Pane appena sfornato, ancora caldo al tatto.",
                              "Freshly baked bread, still warm to the touch."),
             "cibo": 15},
            {"chiave": T("dolce", "sweet"),
             "nome": T("un dolce al miele", "a honey pastry"),
             "prezzo": 3,
             "descrizione": T("Un dolce appiccicoso, fradicio di miele e acqua di rose.",
                              "A sticky pastry, soaked in honey and rosewater."),
             "cibo": 10},
            {"chiave": "baklava",
             "nome": T("un vassoio di baklava", "a tray of baklava"),
             "prezzo": 10,
             "descrizione": T("Strati sottilissimi di pasta, miele e pistacchi tritati.",
                              "Paper-thin layers of pastry, honey and chopped pistachios."),
             "cibo": 15},
            {"chiave": T("biscotti", "biscuits"),
             "nome": T("un sacchetto di biscotti al sesamo", "a bag of sesame biscuits"),
             "prezzo": 3,
             "descrizione": T("Biscotti croccanti, ricoperti di semi di sesamo tostati.",
                              "Crunchy biscuits covered in toasted sesame seeds."),
             "cibo": 10},
            {"chiave": T("te", "tea"),
             "nome": T("un bricco di te' alla menta", "a pot of mint tea"),
             "prezzo": 2,
             "descrizione": T("Te' verde bollente, servito con foglie di menta fresca.",
                              "Piping hot green tea, served with fresh mint leaves."),
             "bevanda": 10},
            {"chiave": T("formaggio", "cheese"),
             "nome": T("una forma di formaggio fresco di capra", "a round of fresh goat cheese"),
             "prezzo": 3,
             "descrizione": T("Formaggio bianco e morbido, avvolto in un panno umido.",
                              "Soft white cheese, wrapped in a damp cloth."),
             "cibo": 15},
            {"chiave": T("olive", "olives"),
             "nome": T("un vasetto di olive in salamoia", "a jar of olives in brine"),
             "prezzo": 2,
             "descrizione": T("Olive nere, conservate in una salamoia speziata.",
                              "Black olives, preserved in a spiced brine."),
             "cibo": 10},
        ],
    ),
    (
        "cairo_room",
        "cairo_shop_cloth_merchant",
        T("Fatima, la mercante di stoffe", "Fatima, the cloth merchant"),
        T("Una donna dagli occhi attenti, che misura ogni taglio di stoffa con un "
          "metro di legno consumato dall'uso.",
          "A woman with watchful eyes, who measures every cut of cloth with a "
          "wooden yardstick worn smooth with use."),
        [
            {"chiave": T("lino", "linen"),
             "nome": T("un taglio di lino egiziano", "a length of Egyptian linen"),
             "prezzo": 8,
             "descrizione": T("Lino leggerissimo, ideale per il caldo del deserto.",
                              "Very light linen, ideal for the desert heat.")},
            {"chiave": T("seta", "silk"),
             "nome": T("una sciarpa di seta colorata", "a colorful silk scarf"),
             "prezzo": 15,
             "descrizione": T("Una sciarpa dai colori vivaci, morbidissima al tatto.",
                              "A brightly colored scarf, very soft to the touch.")},
            {"chiave": T("tappeto", "rug"),
             "nome": T("un piccolo tappeto tessuto a mano", "a small hand-woven rug"),
             "prezzo": 40,
             "descrizione": T("Un tappeto con motivi geometrici intricati, tessuto a mano.",
                              "A rug with intricate geometric patterns, woven by hand.")},
            {"chiave": T("cotone", "cotton"),
             "nome": T("un rotolo di cotone grezzo", "a bolt of raw cotton"),
             "prezzo": 6,
             "descrizione": T("Cotone semplice, robusto, adatto a ogni uso quotidiano.",
                              "Plain, sturdy cotton, suitable for any everyday use.")},
            {"chiave": T("turbante", "turban"),
             "nome": T("un turbante di lino bianco", "a white linen turban"),
             "prezzo": 10,
             "descrizione": T("Un copricapo avvolto con cura, adatto a proteggersi dal sole.",
                              "A carefully wrapped headdress, good for keeping off the sun.")},
            {"chiave": T("veloda", "veil"),
             "nome": T("un velo da testa ricamato", "an embroidered head veil"),
             "prezzo": 12,
             "descrizione": T("Un velo leggero, orlato con fili dorati.",
                              "A light veil, hemmed with golden threads.")},
            {"chiave": T("bottoni", "buttons"),
             "nome": T("una scatola di bottoni di madreperla", "a box of mother-of-pearl buttons"),
             "prezzo": 4,
             "descrizione": T("Piccoli bottoni iridescenti, tagliati da conchiglie del Mar Rosso.",
                              "Small iridescent buttons, cut from Red Sea shells.")},
        ],
    ),
]


def popola_negozi_demo():
    """
    Crea (se non esiste gia') un mercante con inventario in ognuno dei
    5 negozi scelti per questa prima tornata. Idempotente: controlla
    per ogni stanza se esiste gia' un mercante prima di crearne uno
    nuovo.
    """
    creati = []
    for tag_categoria, tag_chiave, nome, descrizione, inventario in NEGOZI_DA_POPOLARE:
        stanze = search.search_tag(tag_chiave, category=tag_categoria)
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
        mercante = crea_mercante(stanza, nome, descrizione, inventario)
        creati.append(mercante)
    return creati
