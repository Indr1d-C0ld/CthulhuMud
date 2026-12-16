"""
Popolamento degli oggetti di scena (Fase I, prima tornata): vedi
world/scenografia.py per il meccanismo. Ogni voce qui sotto e'
radicata in un dettaglio GIA' presente nella descrizione della stanza
(coerente con la fonte: "Prominent features in your room description
should be given their own extended description").

Prima tranche (di quattro): il relitto del sommergibile (23 stanze -
la piu' ricca di dettagli atmosferici gia' scritti), le Dreamlands
overworld (6) e Ulthar (7) = 36 stanze. Le tornate successive (Fase I,
seconda-quarta) hanno completato anche Arkham (world/popola_scenografia_arkham.py,
108 stanze), Zoog Village (world/popola_scenografia_zoog.py, 19) e
Cairo (world/popola_scenografia_cairo.py, 19): tutte e sei le zone
sono complete, 182 stanze totali.
"""

from evennia.utils import search

from world.scenografia import aggiungi_ed
from world.lingua import T

# {numero_stanza: [(parole, testo), ...]}
ED_SOMMERGIBILE = {
    1: [
        (["scafo"], T("Il metallo e' piegato ma non squarciato, in questo tratto: le lamiere gemono appena sotto il peso dell'acqua, come se il relitto respirasse ancora, lentissimamente.", "The metal here is bent but not torn open: the plates groan faintly under the weight of the water, as if the wreck were still breathing, very, very slowly."), ["hull"]),
        (["fondale", "fondo"], T("Uno strato di limo grigiastro copre ogni superficie orizzontale, indisturbato da decenni. Qualcosa vi ha lasciato solchi paralleli, troppo regolari per essere corrente.", "A layer of grayish silt covers every horizontal surface, undisturbed for decades. Something has left parallel furrows in it, too regular to be the work of the current."), ["seabed", "bottom"]),
    ],
    2: [
        (["scaffali"], T("Il metallo arrugginito si sgretola al tocco. Un tempo reggevano ordinatamente manuali e carte nautiche; ora reggono solo poltiglia.", "The rusted metal crumbles at a touch. Once they neatly held manuals and nautical charts; now they hold nothing but pulp."), ["shelves"]),
        (["manuali", "mappe", "carte"], T("Pagine fuse in un unico blocco fradicio. Qui e la' si intravede ancora un frammento di rotta tracciata a matita, diretta verso un punto del mare senza nome.", "Pages fused into a single sodden block. Here and there you can still make out a fragment of a course traced in pencil, heading for a nameless point in the sea."), ["manuals", "maps", "charts"]),
    ],
    3: [
        (["cuccetta"], T("Stretta e rigida, ancora rifatta con cura militare. Le coperte sono rigonfie d'acqua ma intatte, come se il loro occupante potesse tornare da un momento all'altro.", "Narrow and rigid, still made up with military care. The blankets are swollen with water but intact, as if their occupant might return at any moment."), ["bunk"]),
        (["scrivania"], T("Avvitata al pavimento per resistere al moto ondoso. I cassetti sono bloccati dalla ruggine, tranne uno: vuoto, aperto, come svuotato in fretta.", "Bolted to the floor to withstand the roll of the sea. The drawers are rusted shut, all but one: empty, open, as if cleared out in haste."), ["desk"]),
        (["diario", "diario di bordo"], T("L'inchiostro e' sbiadito in macchie illeggibili, tranne l'ultima pagina scritta: poche righe frenetiche, poi nulla. Alcune pagine successive sono state strappate, non marcite.", "The ink has faded into illegible blotches, except on the last written page: a few frantic lines, then nothing. Some of the pages after it have been torn out, not rotted away."), ["diary", "logbook", "log"]),  # non tradurre
    ],
    4: [
        (["tubi", "tubi lanciasiluri"], T("Il metallo e' freddo al tatto anche attraverso i guanti. Uno dei due tubi porta ancora inciso, a stento leggibile, un numero di serie.", "The metal is cold to the touch even through gloves. One of the two tubes still bears an engraved serial number, barely legible."), ["tubes", "torpedo tubes"]),  # non tradurre
        (["oscurita"], T("Oltre lo squarcio nello scafo non si vede altro che nero assoluto - l'acqua qui e' piu' fonda di quanto la luce di una torcia possa mai rivelare.", "Beyond the breach in the hull there is nothing but absolute black - the water here is deeper than the light of any torch could ever reveal."), ["darkness", "dark"]),
    ],
    5: [
        (["lamiere"], T("Contorte verso l'interno, come piegate da una pressione applicata dall'esterno piuttosto che da un'esplosione dall'interno.", "Twisted inward, as if bent by a pressure applied from outside rather than by an explosion from within."), ["plates", "plating"]),
    ],
    6: [
        (["boccaporto"], T("La ruggine ha saldato la ghiera di chiusura in una massa unica e informe. Nessuna quantita' di forza sembra sufficiente a smuoverla.", "Rust has welded the locking ring into a single shapeless mass. No amount of force seems enough to budge it."), ["hatch"]),
    ],
    7: [
        (["ruota", "timone"], T("I raggi di ottone sono ancora lucidi al tatto, stranamente privi della patina verde che ricopre ogni altro metallo qui intorno. Qualcuno, o qualcosa, la tiene pulita.", "The brass spokes are still bright to the touch, strangely free of the green patina that coats every other metal around here. Someone, or something, keeps it clean."), ["wheel", "helm"]),
    ],
    8: [
        (["scaletta"], T("I pioli sono corrosi ma solidi. In alto, un cerchio di luce piu' scura si apre verso la torretta; in basso, l'oscurita' del corridoio principale.", "The rungs are corroded but solid. Above, a circle of darker light opens toward the conning tower; below, the darkness of the main corridor."), ["ladder"]),
    ],
    9: [
        (["periscopio"], T("L'ottica e' incrinata da cima a fondo. Guardandoci dentro si vede solo il proprio occhio riflesso, ingrandito e distorto.", "The optics are cracked from top to bottom. Looking into it, you see only your own eye reflected back, magnified and distorted."), ["periscope"]),
    ],
    10: [
        (["budello", "corridoio"], T("Appena piu' largo delle spalle di un uomo. Le pareti portano graffi orizzontali, all'altezza di una mano, ripetuti per tutta la lunghezza del corridoio.", "Barely wider than a man's shoulders. The walls bear horizontal scratches at the height of a hand, repeated along the whole length of the corridor."), ["passage", "corridor"]),
    ],
    11: [
        (["tubi", "grilletto"], T("I meccanismi di lancio sono ancora armati. Un cartellino d'ordinanza, ormai illeggibile, pende da un anello vicino al grilletto piu' vicino.", "The firing mechanisms are still armed. A regulation tag, long since illegible, hangs from a ring beside the nearest trigger."), ["tubes", "trigger"]),
    ],
    12: [
        (["brande"], T("Sovrapposte su tre livelli. Alcune sono sfatte come se nessuno le avesse mai toccate; altre, inspiegabilmente, sono rifatte con angoli militari perfetti.", "Stacked three high. Some lie unmade, as if no one had ever touched them; others, inexplicably, are made up with perfect military corners."), ["cots", "bunks"]),
    ],
    13: [
        (["tavolo"], T("Lungo abbastanza per l'intero equipaggio. Incisioni di noia - iniziali, piccole scacchiere, un calendario contato a graffi - ne coprono la superficie.", "Long enough for the whole crew. Carvings born of boredom - initials, little checkerboards, a calendar tallied in scratches - cover its surface."), ["table"]),
        (["piatti"], T("Di latta, impilati o sparsi a seconda di dove la pendenza del pavimento li ha fatti scivolare. In uno, ancora, i resti anneriti di un pasto mai finito.", "Tin plates, stacked or scattered wherever the slope of the floor has sent them sliding. In one, still, the blackened remains of a meal never finished."), ["plates", "dishes"]),
    ],
    14: [
        (["fornelli"], T("Il metallo e' incrostato di ruggine e sale. Una pentola e' ancora al suo posto sul fornello, il contenuto ridotto a una crosta nerastra.", "The metal is crusted with rust and salt. A pot still sits in its place on the stove, its contents reduced to a blackish crust."), ["stoves", "stove"]),
        (["barattoli", "conserve"], T("Gonfi fino quasi a scoppiare, alcuni gia' spaccati. L'odore, a distanza di decenni, resta inspiegabilmente presente nell'aria stagnante.", "Swollen almost to bursting, some already split open. The smell, decades later, inexplicably lingers in the stagnant air."), ["cans", "preserves", "tins"]),
    ],
    15: [
        (["falla", "squarcio"], T("I bordi del metallo sono piegati verso l'esterno, non verso l'interno - qualunque cosa sia successa qui, ha spinto da dentro verso fuori, oppure e' entrata con una forza enorme.", "The edges of the metal are bent outward, not inward - whatever happened here pushed from the inside out, or else came in with tremendous force."), ["breach", "gash"]),
    ],
    16: [
        (["cappotto"], T("Un cappotto d'ordinanza da ufficiale, ancora appeso a un gancio. I bottoni d'ottone sono anneriti ma intatti; le tasche, vuote.", "An officer's regulation greatcoat, still hanging from a hook. The brass buttons are blackened but intact; the pockets, empty."), ["greatcoat", "coat"]),
    ],
    17: [
        (["motori"], T("Due blocchi diesel enormi, silenziosi da decenni. Le valvole sono bloccate a meta' ciclo, come se il motore si fosse fermato di colpo, non gradualmente.", "Two enormous diesel blocks, silent for decades. The valves are frozen mid-cycle, as if the engine had stopped all at once rather than winding down."), ["engines", "motors"]),
    ],
    18: [
        (["batterie"], T("File di celle corrose, alcune spaccate. L'odore acre che ancora impregna l'aria non dovrebbe, per chimica, essere ancora presente dopo tutto questo tempo.", "Rows of corroded cells, some of them cracked. The acrid smell that still saturates the air should not, by any law of chemistry, linger after all this time."), ["batteries", "cells"]),
    ],
    19: [
        (["alghe"], T("Un sottile strato fosforescente ricopre i motori elettrici, pulsando debolmente nel buio - troppo regolare per essere naturale, quasi un respiro.", "A thin phosphorescent film coats the electric motors, pulsing faintly in the dark - too regular to be natural, almost like breathing."), ["algae", "seaweed"]),
    ],
    20: [
        (["compressori"], T("Immobili e silenziosi. Uno dei manometri, inspiegabilmente, segna ancora una pressione residua, l'ago fermo un poco sopra lo zero.", "Motionless and silent. One of the pressure gauges, inexplicably, still shows a residual pressure, its needle resting a little above zero."), ["compressors"]),
    ],
    21: [
        (["fessura"], T("Una crepa sottile nello scafo, da cui l'acqua nera filtra goccia a goccia verso l'esterno - o forse verso l'interno, e' difficile dirlo osservandola a lungo.", "A thin crack in the hull, through which black water seeps drop by drop toward the outside - or perhaps toward the inside; it is hard to tell after watching it for long."), ["crack", "fissure"]),
    ],
    22: [
        (["parete", "tubo"], T("Il metallo curvo del tubo e' freddo e umido. Impronte di unghie, poco profonde ma innegabili, corrono lungo la parete per tutta la sua lunghezza.", "The curved metal of the tube is cold and damp. Fingernail marks, shallow but undeniable, run along the wall for its entire length."), ["wall", "tube"]),
    ],
    23: [
        (["branda", "cinghie"], T("Le cinghie di contenimento sono consumate al centro, non ai bordi - come se qualcuno vi si fosse dibattuto contro, ripetutamente, per molto tempo.", "The restraining straps are worn thin at the center, not at the edges - as if someone had struggled against them, again and again, for a very long time."), ["cot", "straps"]),
    ],
}

# {chiave_stanza: [(parole, testo), ...]}
ED_DREAMLANDS = {
    "crocevia": [
        (["segnavia", "segnali"], T("Il legno e' consumato dal tempo onirico, non dagli agenti atmosferici. Le scritte cambiano leggermente ogni volta che si distoglie lo sguardo - mai abbastanza da perdersi, ma abbastanza da non fidarsi mai del tutto.", "The wood is worn by dream-time, not by weather. The lettering shifts slightly each time you look away - never enough to get you lost, but enough that you never trust it entirely."), ["signposts", "signs"]),
    ],
    "verso_ulthar": [
        (["gatti"], T("Decine di occhi, di ogni colore, osservano dai cespugli senza mai ammiccare. Nessuno di questi gatti sembra avere fretta, ne' paura.", "Dozens of eyes, of every color, watch from the bushes without ever blinking. None of these cats seems to be in a hurry, or afraid."), ["cats"]),
        (["mura", "ulthar"], T("Le mura di Ulthar, ancora lontane, sembrano piu' vicine ogni volta che si smette di fissarle direttamente.", "The walls of Ulthar, still far off, seem a little closer each time you stop staring straight at them."), ["walls", "ulthar"]),
    ],
    "presso_nir": [
        (["campi"], T("File ordinate di grano dorato che nessuno sembra mai raccogliere, e che pure non marcisce mai sui gambi.", "Orderly rows of golden wheat that no one ever seems to harvest, and that yet never rots on the stalk."), ["fields", "wheat"]),
        (["nir", "citta"], T("I tetti di Nir spuntano appena oltre il declivio, troppo lontani per distinguerne i dettagli - e forse e' meglio cosi'.", "The roofs of Nir peek just over the slope, too far off to make out any detail - and perhaps that is for the best."), ["nir", "town"]),
    ],
    "verso_bosco": [
        (["alberi", "tronchi"], T("Corteccia grigia, quasi metallica al tatto. Alcuni tronchi portano incisioni che assomigliano a volti, cancellati a meta' da chi li aveva iniziati.", "Gray bark, almost metallic to the touch. Some trunks bear carvings that resemble faces, half scraped away by whoever began them."), ["trees", "trunks"]),
        (["chiacchiericcio", "zoog"], T("Un brusio sommesso, fatto di voci troppo acute per essere umane, che si interrompe di colpo ogni volta che ci si ferma ad ascoltare.", "A low murmur of voices too shrill to be human, which breaks off abruptly every time you stop to listen."), ["chatter", "zoog", "zoogs"]),
    ],
    "presso_hatheg": [
        (["ponte"], T("Pietra levigata da secoli di passi, eppure priva di crepe o cedimenti. Nessuno ricorda chi l'abbia costruito.", "Stone worn smooth by centuries of footsteps, yet free of cracks or sagging. No one remembers who built it."), ["bridge"]),
        (["hatheg", "tetti"], T("I tetti di Hatheg, ai piedi del lontano Monte Hatheg-Kla, hanno lo stesso rosso cupo del tempio di Ulthar - una coincidenza che nessun viandante ha mai saputo spiegare.", "The roofs of Hatheg, at the foot of distant Mount Hatheg-Kla, share the same deep red as the temple of Ulthar - a coincidence no wayfarer has ever been able to explain."), ["hatheg", "roofs"]),
    ],
    "lungofiume_skai": [
        (["fiume", "skai", "acque"], T("La corrente scorre in una direzione che non corrisponde mai del tutto alla pendenza visibile del terreno. L'acqua e' fredda, scura, e stranamente silenziosa.", "The current flows in a direction that never quite matches the visible slope of the land. The water is cold, dark, and strangely silent."), ["river", "skai", "waters", "water"]),
        (["dylath-leen", "torri"], T("In lontananza, appena visibili contro il cielo, si stagliano le torri di basalto nero di Dylath-Leen - troppo regolari, troppo alte, per essere state innalzate da mani umane.", "In the distance, barely visible against the sky, rise the black basalt towers of Dylath-Leen - too regular, too tall, to have been raised by human hands."), ["dylath-leen", "towers"]),
    ],
}

# {chiave_stanza: [(parole, testo), ...]}
ED_ULTHAR = {
    "hatheg_way": [
        (["gatti"], T("Sonnecchiano sui davanzali di pietra in ogni colore immaginabile, aprendo un occhio solo quanto basta per verificare che il passante non porti cattive intenzioni.", "They doze on the stone windowsills in every color imaginable, opening one eye just long enough to make sure the passerby means no harm."), ["cats"]),
        (["case", "davanzali"], T("Pietra grigia levigata da secoli di zampe e code. Ogni davanzale sembra scolpito apposta per ospitare comodamente un gatto addormentato.", "Gray stone worn smooth by centuries of paws and tails. Every sill seems carved on purpose to cradle a sleeping cat in comfort."), ["houses", "windowsills", "sills"]),
    ],
    "barzai_street": [
        (["acciottolato"], T("Le pietre sono lisce e irregolari, disposte in un motivo che a tratti ricorda, se osservato da certi angoli, una costellazione.", "The stones are smooth and uneven, laid in a pattern that at times, seen from certain angles, recalls a constellation."), ["cobblestones", "cobbles"]),
        (["barzai"], T("Il nome del saggio che salio' troppo in alto per fare ritorno e' inciso, quasi cancellato dal tempo, su una piccola targa all'inizio della via.", "The name of the sage who climbed too high ever to return is carved, nearly worn away by time, on a small plaque at the head of the street."), ["barzai"]),
    ],
    "xarnes_street": [
        (["mercanti", "merci"], T("Bancarelle traboccanti di oggetti che sfidano una facile descrizione: bottiglie che contengono nuvole, chiavi che aprono porte inesistenti, specchi che riflettono un istante prima del dovuto.", "Stalls overflowing with objects that defy easy description: bottles that hold clouds, keys that open doors that do not exist, mirrors that reflect a moment too soon."), ["merchants", "wares", "goods"]),
    ],
    "atal_way": [
        (["atal"], T("Una statua modesta, quasi dimessa, raffigura il compagno di Barzai - l'unico tornato dalle vette proibite. Il suo sguardo di pietra e' rivolto verso il basso, non verso l'alto.", "A modest, almost humble statue depicts the companion of Barzai - the only one who came back from the forbidden peaks. Its stone gaze is turned downward, not upward."), ["atal", "statue"]),
    ],
    "calico_cross": [
        (["gatti"], T("Al crepuscolo si radunano a decine, maculati di ogni sfumatura possibile, in un silenzio quasi cerimoniale rivolto verso il grande tempio a nord.", "At dusk they gather by the dozen, mottled in every possible shade, in an almost ceremonial silence turned toward the great temple to the north."), ["cats"]),
        (["tempio"], T("Il tetto di tegole rosse domina la vista da qui, visibile sopra i tetti piu' bassi della via come un faro immobile.", "The red-tiled roof dominates the view from here, rising above the lower roofs of the street like a motionless beacon."), ["temple"]),
    ],
    "ulthar_temple_interior": [
        (["colonne"], T("Pietra bianca, lucidata fino a sembrare quasi calda al tocco nonostante la penombra del tempio.", "White stone, polished until it seems almost warm to the touch despite the half-light of the temple."), ["columns", "pillars"]),
        (["statue", "gatti"], T("Gatti di pietra, accovacciati lungo ogni parete, scolpiti con un realismo che a tratti fa dubitare che siano davvero solo statue.", "Stone cats, crouched along every wall, carved with a realism that at times makes you doubt they are truly only statues."), ["statues", "cats"]),
        (["incenso"], T("Il profumo e' dolce in superficie, ma sotto si avverte una nota piu' antica e mineraria - non del tutto sgradevole, ma innegabilmente estranea.", "The scent is sweet on the surface, but beneath it lies an older, mineral note - not wholly unpleasant, but undeniably alien."), ["incense"]),
    ],
    "ulthar_fucina_maro": [
        (["incudine"], T("Annerita da anni di calore e colpi, la superficie porta i solchi di innumerevoli forgiature - alcune, a giudicare dalla forma, per lame che nessun fabbro umano forgerebbe piu'.", "Blackened by years of heat and hammering, its face bears the grooves of countless forgings - some, judging by their shape, for blades no human smith would ever forge again."), ["anvil"]),
        (["attrezzi"], T("Appesi con una precisione quasi ossessiva, ciascuno nel proprio posto esatto, come se il minimo disordine fosse per Maro un affronto personale.", "Hung with an almost obsessive precision, each in its own exact place, as if the slightest disorder were a personal affront to Maro."), ["tools"]),
    ],
}


def _imposta_eds(stanza, voci):
    for voce in voci:
        parole, testo = voce[0], voce[1]
        parole_en = voce[2] if len(voce) > 2 else ()
        aggiungi_ed(stanza, parole, testo, parole_en)


def popola_eds_sommergibile():
    """Ritorna il numero di stanze aggiornate."""
    n = 0
    for numero, voci in ED_SOMMERGIBILE.items():
        stanze = search.search_tag(f"sub_{numero}", category="submarine_room")
        if not stanze:
            continue
        _imposta_eds(stanze[0], voci)
        n += 1
    return n


def popola_eds_dreamlands():
    n = 0
    for chiave, voci in ED_DREAMLANDS.items():
        stanze = search.search_tag(f"dlo_{chiave}", category="dreamlands_overworld")
        if not stanze:
            continue
        _imposta_eds(stanze[0], voci)
        n += 1
    return n


def popola_eds_ulthar():
    n = 0
    for chiave, voci in ED_ULTHAR.items():
        if chiave == "ulthar_temple_interior":
            stanze = search.search_tag(chiave, category="ulthar_room")
        elif chiave == "ulthar_fucina_maro":
            stanze = search.search_tag(chiave, category="ulthar_room")
        else:
            stanze = search.search_tag(f"street_{chiave}", category="ulthar_room")
        if not stanze:
            continue
        _imposta_eds(stanze[0], voci)
        n += 1
    return n


def popola_tutto():
    return {
        "sommergibile": popola_eds_sommergibile(),
        "dreamlands": popola_eds_dreamlands(),
        "ulthar": popola_eds_ulthar(),
    }
