"""
Oggetti di scena di Zoog Village (Fase I, terza tornata): vedi
world/scenografia.py per il meccanismo e world/popola_scenografia.py /
world/popola_scenografia_arkham.py per le tranche precedenti. Ogni ED
e' radicato in un dettaglio GIA' presente nella descrizione originale
della stanza (world/rooms_zoogvillage.py).

Attenzione particolare in questa zona: quasi ogni stanza nomina uno
Zoog residente specifico (Slorril, Jhilorin, Thussis, Klorl, Flaerr,
Silaer, Chorl, Merith, Hok, Durnith, Goryth) quasi certamente gia'
presente come vero NPC di ambientazione, e diverse stanze sono botteghe
con veri oggetti in vendita - le parole chiave sono state scelte per
evitare entrambi (niente nomi propri, niente sostantivi che potrebbero
coincidere con articoli venduti), verificato con lo stesso controllo
di collisione dal vivo usato per Arkham.

Copertura: tutte le 19 stanze nominate della mappa. Deliberatamente
esclusi, come per le altre zone, gli hub newbie condivisi (Radura
Aperta/respawn, Ceppo/morgue, Sotto le Radici/recall).

Con questa tranche, le sei zone gia' esplorate (sommergibile, Dreamlands
overworld, Ulthar, Arkham, e ora Zoog Village) hanno tutte una prima
copertura di oggetti di scena; resta Cairo (19 stanze) per completare
l'elenco originale.
"""

from evennia.utils import search

from world.lingua import T
from world.scenografia import aggiungi_ed

# {chiave_stanza: [(parole, T(testo), parole_en), ...]}
ED_ZOOG = {
    "north_gate": [
        (["radici", "tende"], T("Sottili e chiare, pendono dall'arco come tende vive, muovendosi appena anche quando non c'e' vento.",
            "Thin and pale, they hang from the arch like living curtains, stirring faintly even when there is no wind."),
         ["roots", "curtains"]),
    ],
    "in_the_pond": [
        (["bolle", "fondo"], T("Salgono di continuo dal fondo melmoso, in gruppetti irregolari, come se qualcosa la' sotto respirasse lentamente.",
            "They rise constantly from the muddy bottom, in irregular little clusters, as if something down there were breathing slowly."),
         ["bubbles", "bottom"]),
    ],
    "cozy_pond": [
        (["felci"], T("Morbide al tatto, formano un cerchio quasi perfetto attorno all'acqua, come se qualcuno le avesse disposte cosi' apposta.",
            "Soft to the touch, they form an almost perfect circle around the water, as if someone had arranged them that way on purpose."),
         ["ferns"]),
    ],
    "tree_of_souls": [
        (["tronco", "volti"], T("Contorto in forme che ricordano vagamente volti - alcuni sembrano cambiare espressione, di poco, se li si osserva a lungo.",
            "Twisted into shapes that vaguely resemble faces - some seem to change expression, ever so slightly, if you watch them long enough."),
         ["trunk", "faces"]),
        (["offerte"], T("Piccoli oggetti lasciati alla base del tronco: sassolini, piume, cocci colorati, ciascuno con un nome sussurrato che nessuno ripete ad alta voce due volte.",
            "Small objects left at the foot of the trunk: pebbles, feathers, colored shards, each with a whispered name that no one repeats aloud twice."),
         ["offerings"]),
    ],
    "high_temple": [
        (["rami", "muschio"], T("Intrecciati con una precisione che non sembra casuale, formano pareti spesse che la luce del giorno non attraversa mai del tutto.",
            "Woven with a precision that does not seem accidental, they form thick walls that daylight never fully pierces."),
         ["branches", "moss"]),
    ],
    "chamber_elders": [
        (["radici"], T("Foderano ogni parete della cavita', spesse e contorte, quasi a formare sedili naturali attorno al centro della stanza.",
            "They line every wall of the hollow, thick and twisted, almost forming natural seats around the middle of the room."),
         ["roots"]),
    ],
    "slorril_home": [
        (["sassolini"], T("Colorati, incastonati nelle pareti di terra battuta in un ordine che nessun visitatore e' mai riuscito a decifrare del tutto.",
            "Colorful, set into the walls of packed earth in an order no visitor has ever managed to fully decipher."),
         ["pebbles"]),
        (["pareti"], T("Terra battuta levigata con cura, fresca al tatto anche nelle giornate piu' calde.",
            "Packed earth smoothed with care, cool to the touch even on the hottest days."),
         ["walls"]),
    ],
    "jhilorin_burrow": [
        (["ingresso"], T("Cosi' basso da costringere chiunque non sia uno Zoog a entrare carponi, la terra intorno consumata da innumerevoli passaggi.",
            "So low that anyone who is not a Zoog has to crawl in on all fours, the earth around it worn by countless comings and goings."),
         ["entrance"]),
    ],
    "thussis_shop": [
        (["tronco"], T("Cavo, abbastanza ampio da ospitare l'intero emporio. Le pareti interne sono coperte di ripiani improvvisati, ciascuno stracolmo.",
            "Hollow, wide enough to hold the whole store. The inner walls are covered with makeshift shelves, each one crammed full."),
         ["trunk"]),
    ],
    "klorl_shop": [
        (["ceste"], T("Intrecciate a mano, disposte in file ordinate lungo le pareti della piccola tana.",
            "Hand-woven, set out in tidy rows along the walls of the small burrow."),
         ["baskets"]),
    ],
    "flaerr_shop": [
        (["chiosco"], T("Costruito con assi recuperate da chissa' dove, incastrate insieme senza un vero progetto ma con sorprendente solidita'.",
            "Built of planks salvaged from who knows where, fitted together with no real plan but with surprising sturdiness."),
         ["stall"]),
    ],
    "bakery_silaer": [
        (["odore"], T("Pane caldo e miele di fiori onirici, un profumo che si insinua nei vestiti di chi si sofferma anche solo un momento.",
            "Warm bread and dream-flower honey, a scent that creeps into the clothes of anyone who lingers even for a moment."),
         ["smell"]),
    ],
    "blacksmith_chorl": [
        (["scintille", "calore"], T("Volano a ogni colpo di martello, illuminando per un istante ogni angolo della piccola tana prima di spegnersi nel buio.",
            "They fly at every hammer blow, lighting up every corner of the small burrow for an instant before dying out in the dark."),
         ["sparks", "heat"]),
    ],
    "gem_cavern": [
        (["pareti"], T("Scintillano di cristalli onirici a ogni movimento della luce, in un gioco di riflessi che cambia continuamente colore.",
            "They glitter with dream crystals at every shift of the light, in a play of reflections that keeps changing color."),
         ["walls"]),
    ],
    "in_the_fungus": [
        (["funghi giganteschi", "bosco"], T("Alcuni piu' alti di uno Zoog adulto, formano un bosco nel bosco - le loro cappelle oscurano quasi del tutto il cielo sopra il sentiero.",  # non tradurre: parole chiave
            "Some taller than a grown Zoog, they form a wood within the wood - their caps almost entirely blot out the sky above the path."),
         ["giant mushrooms", "wood"]),  # non tradurre: parole chiave
    ],
    "deposito": [
        (["cavita", "chiavi"], T("La cavita' sotterranea e' fresca e asciutta, perfetta per conservare provviste. Un mazzo di chiavi di legno intagliato pende da un gancio vicino all'entrata.",
            "The underground hollow is cool and dry, perfect for keeping provisions. A bunch of carved wooden keys hangs from a hook near the entrance."),
         ["hollow", "keys"]),
    ],
    "durnith_log": [
        (["muschio"], T("Cresce fitto attorno all'ingresso del tronco, punteggiato da funghi luminosi che pulsano debolmente nella penombra.",
            "It grows thick around the entrance of the log, dotted with glowing mushrooms that pulse faintly in the half-light."),
         ["moss"]),
    ],
    "goryth": [
        (["radura"], T("Piccola e silenziosa, l'erba schiacciata in un unico punto dove qualcuno siede, immobile, per ore ogni giorno.",
            "Small and silent, the grass flattened in a single spot where someone sits, motionless, for hours every day."),
         ["clearing"]),
    ],
    "empty_house": [
        (["cunicolo", "zoogtunnel"], T("Si restringe rapidamente e si perde nel buio sottoterra. L'aria che ne esce e' piu' fredda di quella della tana, e porta un debole odore di terra smossa di recente.",
            "It narrows quickly and vanishes into the dark underground. The air that comes out of it is colder than the burrow's, and carries a faint smell of freshly turned earth."),
         ["tunnel", "zoogtunnel"]),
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


def popola_eds_zoog():
    n = 0
    for chiave, voci in ED_ZOOG.items():
        stanze = search.search_tag(f"zv_{chiave}", category="zoogvillage_room")
        if not stanze:
            continue
        _imposta_eds(stanze[0], voci)
        n += 1
    return n
