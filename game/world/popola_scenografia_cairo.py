"""
Oggetti di scena del Cairo (Fase I, quarta e ultima tornata): vedi
world/scenografia.py per il meccanismo e le tranche precedenti per il
metodo. Ogni ED e' radicato in un dettaglio GIA' presente nella
descrizione originale della stanza (world/rooms_cairo.py).

Zona a rischio collisioni quanto Zoog Village: tutte e 12 le aree
generali hanno un NPC di ambientazione nominato (facchino, guida
turistica, sentinella, donna che innaffia i gelsomini, muezzin...) e
tutte e 7 le botteghe del Bazaar hanno un negoziante reale e veri
articoli in vendita (sciabole, vino, pane...). Parole chiave scelte
per evitare entrambi, verificato con lo stesso controllo dal vivo
usato per Arkham e Zoog Village.

Copertura: tutte le 19 stanze (12 aree + 7 botteghe del Bazaar). Con
questa tranche, tutte e sei le zone della lista originale hanno una
prima copertura di oggetti di scena (182 stanze in totale: 23+6+7+
108+19+19).
"""

from evennia.utils import search

from world.lingua import T
from world.scenografia import aggiungi_ed

# {chiave_area: [(parole, T(testo), parole_en), ...]}
ED_AREE = {
    "bazaar": [
        (["spezie"], T("Sacchi aperti di cumino, cannella e zafferano colorano l'aria di polvere dorata a ogni colpo di vento.",
            "Open sacks of cumin, cinnamon and saffron color the air with golden dust at every gust of wind."),
         ["spices"]),
        (["narghile"], T("Il fumo dolciastro si arrotola pigro sopra le teste della folla, mai abbastanza denso da coprire del tutto l'odore di spezie e sudore.",
            "The sweetish smoke curls lazily above the heads of the crowd, never quite thick enough to cover the smell of spices and sweat."),
         ["hookah", "smoke"]),
    ],
    "docks": [
        (["battelli"], T("Ormeggiati fianco a fianco lungo la riva fangosa, scricchiolano appena a ogni onda sollevata dal passaggio dei piroscafi piu' grandi.",
            "Moored side by side along the muddy bank, they creak faintly with every wave raised by the passing of the larger steamers."),
         ["boats"]),
        (["casse"], T("Impilate sotto il sole, alcune segnate con destinazioni lontane - Boston, Providence, Londra - altre senza alcuna etichetta.",
            "Stacked under the sun, some marked with distant destinations - Boston, Providence, London - others with no label at all."),
         ["crates"]),
    ],
    "city_gates": [
        (["arco"], T("Pietra massiccia, consumata da secoli di carovane in transito. Iscrizioni troppo antiche per essere lette restano incise vicino alla sommita'.",
            "Massive stone, worn by centuries of passing caravans. Inscriptions too ancient to be read remain carved near the top."),
         ["arch"]),
        (["foschia"], T("Si alza dall'altopiano oltre le porte, tremolante nel calore, abbastanza densa da inghiottire ogni sagoma a poca distanza.",
            "It rises from the plateau beyond the gates, shimmering in the heat, thick enough to swallow any shape a short way off."),
         ["haze"]),
    ],
    "pyramids": [
        (["vento"], T("Caldo e costante, porta con se' un silenzio innaturale che nessuna guida turistica riesce mai a descrivere davvero.",
            "Hot and steady, it carries with it an unnatural silence that no tour guide ever truly manages to describe."),
         ["wind"]),
    ],
    "sphinx": [
        (["volto"], T("Consumato dal tempo e dalla sabbia, gli occhi di pietra sembrano fissare un punto ben preciso dell'orizzonte, non l'orizzonte in generale.",
            "Worn by time and sand, the stone eyes seem to stare at one very precise point on the horizon, not at the horizon in general."),
         ["face"]),
        (["orizzonte"], T("Piatto e bruciato dal sole, interrotto solo dalla sagoma lontana delle piramidi.",
            "Flat and scorched by the sun, broken only by the distant outline of the pyramids."),
         ["horizon"]),
    ],
    "administrative_area": [
        (["facciate"], T("Imbiancate di fresco, gia' segnate da crepe sottili che l'intonaco non riesce a nascondere del tutto.",
            "Freshly whitewashed, already marked by fine cracks that the plaster cannot quite hide."),
         ["facades"]),
    ],
    "british_citadel": [
        (["pietra"], T("Chiara e squadrata, tagliata con una precisione che tradisce mani e strumenti non locali.",
            "Pale and squared, cut with a precision that betrays hands and tools that are not local."),
         ["stone"]),
    ],
    "residential_ne": [
        (["balconi"], T("Intagliati a mano in motivi geometrici complessi, si affacciano su cortili interni all'ombra.",
            "Hand-carved in complex geometric patterns, they look out over shaded inner courtyards."),
         ["balconies"]),
        (["cortili"], T("Freschi anche nelle ore piu' calde del giorno, nascosti alla vista dalla strada principale.",
            "Cool even in the hottest hours of the day, hidden from view from the main street."),
         ["courtyards"]),
    ],
    "residential_se": [
        (["case"], T("Piu' modeste di quelle a nord-est, ma curate con la stessa dignitosa attenzione da chi le abita.",
            "Humbler than those in the northeast, but kept with the same dignified care by those who live in them."),
         ["houses"]),
    ],
    "slums": [
        (["vicoli"], T("Stretti abbastanza da toccare entrambe le pareti allargando le braccia, si intrecciano in un labirinto che nessuna mappa ufficiale registra per intero.",
            "Narrow enough to touch both walls with your arms outstretched, they twist into a labyrinth that no official map records in full."),
         ["alleys"]),
        (["case"], T("Fatiscenti, alcune sorrette da travi di fortuna che sembrano poter cedere da un momento all'altro.",
            "Crumbling, some propped up by makeshift beams that look as if they could give way at any moment."),
         ["houses"]),
    ],
    "causeway": [
        (["inondazioni"], T("I segni lasciati dalle piene annuali del Nilo sono visibili come linee scure sulla pietra della strada rialzata, sempre piu' in alto di quanto ci si aspetterebbe.",
            "The marks left by the Nile's yearly floods show as dark lines on the stone of the causeway, always higher than you would expect."),
         ["floods"]),
    ],
    "great_mosque": [
        (["minareti"], T("Svettano contro il cielo, la pietra chiara quasi accecante sotto il sole di mezzogiorno.",
            "They soar against the sky, the pale stone almost blinding under the noonday sun."),
         ["minarets"]),
    ],
    "anubis_hotel": [
        (["statua"], T("Anubi a grandezza naturale, lo sguardo rivolto verso l'ingresso. Alcuni ospiti giurano che muova la testa quando nessuno guarda direttamente.",
            "A life-size Anubis, its gaze turned toward the entrance. Some guests swear it turns its head when no one is looking straight at it."),
         ["statue"]),
    ],
    "cloth_merchant": [
        (["soffitto"], T("Basso abbastanza da sfiorare la testa dei clienti piu' alti, a stento visibile sotto le pile di stoffa che arrivano quasi a toccarlo.",
            "Low enough to brush the heads of the tallest customers, barely visible under the piles of cloth that almost reach it."),
         ["ceiling"]),
    ],
    "farmers_stall": [
        (["teli"], T("Colorati, stesi a terra con cura per proteggere il raccolto dalla polvere sollevata dal viavai del bazaar.",
            "Colorful, carefully spread on the ground to protect the produce from the dust raised by the bustle of the bazaar."),
         ["cloths"]),
    ],
    "abduls_armoury": [
        (["pareti"], T("Coperte fino all'ultimo centimetro libero, ogni oggetto appeso con un ordine che tradisce anni di pratica.",
            "Covered down to the last free inch, every item hung in an order that betrays years of practice."),
         ["walls"]),
    ],
    "winemakers_shop": [
        (["scaffali"], T("Di legno scuro, piegano leggermente sotto il peso di decine di anfore allineate con cura.",
            "Of dark wood, they bend slightly under the weight of dozens of carefully lined-up amphorae."),
         ["shelves"]),
    ],
    "falcon_armory": [
        (["europa"], T("Le casse di importazione portano ancora etichette doganali europee, alcune scritte in lingue che i clienti abituali non sanno leggere.",
            "The import crates still bear European customs labels, some written in languages the regular customers cannot read."),
         ["europe", "crates"]),
    ],
    "bakery": [
        (["odore"], T("Pane caldo e miele si mescolano in una nube che si sente ben prima di vedere l'ingresso della panetteria, richiamando chiunque passi nel raggio di qualche isolato.",
            "Warm bread and honey blend into a cloud you can smell well before you see the bakery's entrance, drawing in anyone who passes within a few blocks."),
         ["smell"]),
    ],
}


def _imposta_eds(stanza, voci):
    """Voci (parole, T(testo), parole_en): vedi world/scenografia.py,
    aggiungi_ed(stanza, parole, testo, parole_en). Rilanciare sostituisce
    le voci, non le duplica."""
    for voce in voci:
        parole, testo = voce[0], voce[1]
        parole_en = voce[2] if len(voce) > 2 else ()
        try:
            aggiungi_ed(stanza, parole, testo, parole_en)
        except TypeError:
            # world/scenografia.py senza ancora le parole inglesi (prima
            # dell'unione col ramo arkham): almeno l'italiano
            aggiungi_ed(stanza, parole, testo)


def popola_eds_cairo():
    n = 0
    for chiave, voci in ED_AREE.items():
        tag = f"cairo_shop_{chiave}" if chiave in (
            "anubis_hotel", "cloth_merchant", "farmers_stall",
            "abduls_armoury", "winemakers_shop", "falcon_armory", "bakery",
        ) else f"cairo_{chiave}"
        stanze = search.search_tag(tag, category="cairo_room")
        if not stanze:
            continue
        _imposta_eds(stanze[0], voci)
        n += 1
    return n
