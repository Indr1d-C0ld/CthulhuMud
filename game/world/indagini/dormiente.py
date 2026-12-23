"""
Il dormiente (23 dicembre 2026), il terzo caso del motore delle indagini
(world/indagini/motore.py). Storia ORIGINALE del porting.

ATTENZIONE: da qui in giu' c'e' tutta la soluzione.

Nella stanza nove della Casa di Riposo un uomo dorme da trentacinque anni
senza invecchiare. Una mattina ha le occhiaie, e gli altri ospiti hanno
smesso di svegliarsi. La verita':

- Silas Wren faceva la vedetta notturna dei vigili del fuoco. Quando sua
  moglie Ada si ammalo' di sonno, la nona notte scese a cercarla nel sogno.
  Ada si sveglio' da sola la mattina dopo: non l'aveva mai incontrato;
- nel sogno Silas ha trovato un letto con dentro qualcosa, l'ha preso per
  Ada e lo veglia da allora. Per lui e' ancora la nona notte;
- quella cosa dorme PERCHE' lui la veglia. Un suo respiro dura nove minuti e
  fa tremare l'acqua nei bicchieri di Arkham;
- Ada, invecchiata, si e' fatta passare per una vicina di stanza e gli legge
  il giornale ogni sera. Lui la sente attraverso il muro e non sa chi sia;
- Silas non ce la fa piu'. Gli ospiti, vivi e morti, scendono a tenerlo
  sveglio, e sarebbero felici di fare a turno. Ma una vedetta non lascia il
  posto per gentilezza: lo lascia quando sale il cambio.

LA CASA HA DUE LATI, quello sveglio e quello sognato (DREAM nella stanza
nove, WAKE per tornare): i nessi uniscono un indizio di quassu' e uno di
laggiu' (SOPRA e SOTTO).

Bastano "attesa" e "forma" per poter scegliere. I finali:

- cambio: si da' il cambio a Silas come si fa sulla torre, e gli ospiti
          montano di guardia. E' il migliore, la parola bisogna trovarla e
          bisogna sapere chi chiamare ("insieme");
- sedia:  si prende il suo posto;
- verita: gli si dice tutto, lui torna su, e la sedia resta vuota;
- bugia:  gli si chiede un'altra notte.
"""

from world.colori import orrore
from world.indagini.motore import (
    CONCLUSO, NON_INIZIATO, PREFISSO_SOGNO, RITORNO, Abitante, Battuta, Caso, Deduzione, Dettaglio, Indizio, Sogno,
    Stanza, Stato, Uscita, luogo_di,
)
from world.lingua import T

ID = "il_dormiente"  # non tradurre

RIPOSO = "building_home_elderly"
OSPEDALE = "building_medical_center"
POMPIERI = "building_fire_department"
CORRIDOIO = "caso_corridoio_riposo"
NOVE = "caso_stanza_nove"
SOGNO_CORRIDOIO = PREFISSO_SOGNO + "corridoio"
SOGNO_NOVE = PREFISSO_SOGNO + "nove"

ADA = "caso_png_ada"
UOMO = "caso_png_uomo"
TILDA = "caso_png_tilda"
SILAS = "caso_png_silas"

SANITA_FINALE = {"cambio": 2, "sedia": 6, "verita": 8, "bugia": 4}  # non tradurre
ALLINEAMENTO_FINALE = {"cambio": 50, "sedia": 50, "verita": 0, "bugia": -100}  # non tradurre
SOGLIA_ISTRUZIONE = 30
SOGLIA_SOGNO = 20

# Le parole con cui una vedetta lascia il posto: basta una
CAMBIO = {"cambio", "turno", "turni", "smonta", "smontare", "relief", "relieve", "relieved", "shift", "shifts",
          "turn", "turns", "change", "rota", "roster"}  # non tradurre


def _finito(stato):
    return stato.fase in (RITORNO, CONCLUSO)


def _concluso(finale):
    return lambda stato: stato.fase == CONCLUSO and stato.finale == finale


def _torna(finale):
    return lambda stato: stato.fase == RITORNO and stato.finale == finale


def _andata(*finali):
    return lambda stato: _finito(stato) and stato.finale in finali


# ---------------------------------------------------------------------
# Luoghi
# ---------------------------------------------------------------------
STANZE = {
    CORRIDOIO: Stanza(
        T("Il corridoio delle camere", "The Residents' Hallway"),
        T("Linoleum lucido, odore di cera e di minestra. Otto |wporte|n socchiuse, quattro per lato, e una in fondo: "
          "la |wnove|n. Le |wfotografie|n alle pareti pendono tutte dalla stessa parte. Dalle camere arriva un "
          "|wmormorio|n basso, a piu' voci.",
          "Polished linoleum, a smell of wax and soup. Eight |wdoors|n stand ajar, four to a side, and one at the far "
          "end: number |wnine|n. The |wphotographs|n on the walls all hang to the same side. A low |wmurmur|n, in "
          "several voices, comes from the rooms.")),
    NOVE: Stanza(
        T("La stanza nove", "Room Nine"),
        T("Una stanza stretta, con la carta da parati ingiallita. C'e' un |wletto|n di ferro con la |wcartella|n "
          "appesa ai piedi, un comodino con un |wbicchiere|n d'acqua e una |wsedia|n di legno. Il |wgiornale|n di "
          "oggi e' gia' stato letto. Qualcuno, qui dentro, viene tutte le sere da molto tempo.",
          "A narrow room with yellowed wallpaper. There is an iron |wbed|n with the |wchart|n hanging from its foot, a "
          "bedside table with a |wglass|n of water, and a wooden |wchair|n. Today's |wnewspaper|n has already been "
          "read. Someone has been coming here every evening for a very long time.")),
    SOGNO_CORRIDOIO: Stanza(
        T("Il corridoio, di la'", "The Hallway, Down There"),
        T("Lo stesso linoleum, lo stesso odore di minestra. Ma le |wporte|n non sono otto: continuano finche' l'occhio "
          "le segue, e sotto ognuna c'e' luce. Gente in |wvestaglia|n passa in punta di piedi con una lampada in mano. "
          "Le |wfotografie|n sono dritte. In fondo c'e' la |wnove|n. Alle tue spalle una |wscala|n sale nel buio.",
          "The same linoleum, the same smell of soup. But the |wdoors|n are not eight: they go on for as far as the "
          "eye can follow, and there is light under every one. People in dressing |wgowns|n go by on tiptoe, each with "
          "a lamp. The |wphotographs|n hang straight. At the far end is number |wnine|n. Behind you a |wstaircase|n "
          "climbs into the dark.")),
    SOGNO_NOVE: Stanza(
        T("La stanza nove, di la'", "Room Nine, Down There"),
        T("La stessa stanza, con la carta da parati nuova. Una |wlampada|n a petrolio, una |wsedia|n, e un uomo seduto "
          "con la schiena troppo dritta. Nel letto, sotto un |wlenzuolo|n tirato fin sopra la testa, c'e' la forma di "
          "una donna. Oltre il |wmuro|n qualcuno parla a bassa voce. Oltre la |wfinestra|n non c'e' Arkham.",
          "The same room, with the wallpaper new. An oil |wlamp|n, a |wchair|n, and a man sitting in it with his back "
          "too straight. In the bed, under a |wsheet|n pulled up over the head, is the shape of a woman. Beyond the "
          "|wwall|n someone is speaking softly. Beyond the |wwindow|n there is no Arkham.")),
}

USCITE = (
    Uscita(RIPOSO, "corridoio", "hallway", ("corridor",), CORRIDOIO, "corridoio",  # non tradurre
           T("L'infermiera alza una mano: gli ospiti riposano. Forse, se le |wchiedi|n perche' ha quella faccia...",
             "The nurse raises a hand: the residents are resting. Perhaps if you |wask|n her why she looks like "
             "that...")),
    Uscita(CORRIDOIO, "ingresso", "entrance", ("lobby",), RIPOSO),  # non tradurre
    Uscita(CORRIDOIO, "nove", "nine", ("room nine",), NOVE),  # non tradurre
    Uscita(NOVE, "corridoio", "hallway", ("corridor",), CORRIDOIO),  # non tradurre
    Uscita(SOGNO_CORRIDOIO, "nove", "nine", ("room nine",), SOGNO_NOVE),  # non tradurre
    Uscita(SOGNO_NOVE, "corridoio", "hallway", ("corridor",), SOGNO_CORRIDOIO),  # non tradurre
)


# ---------------------------------------------------------------------
# Chi vive qui, e soltanto qui
# ---------------------------------------------------------------------
def _aspetto_ada(stato):
    if _andata("cambio")(stato):
        return T("Una donna di sessantasei anni, minuta, con due fedi al collo appese a un filo. Una delle due, "
                 "adesso, la sta infilando al dito di qualcun altro. Ci vuole del sapone.",
                 "A small woman of sixty-six, with two wedding rings on a string around her neck. One of the two, "
                 "right now, she is easing onto someone else's finger. It takes some soap.")
    if _andata("sedia", "verita")(stato):
        return T("Una donna di sessantasei anni, minuta. Il filo che portava al collo e' vuoto. Tiene per mano un uomo "
                 "che potrebbe essere suo figlio, e lo guarda come si guarda un marito in ritardo.",
                 "A small woman of sixty-six. The string she wore around her neck is empty. She is holding hands with "
                 "a man who could be her son, and looking at him the way you look at a husband who is late.")
    if _andata("bugia")(stato):
        return T("Una donna di sessantasei anni, minuta, con due fedi al collo appese a un filo. Il giornale e' "
                 "chiuso, sulle ginocchia.",
                 "A small woman of sixty-six, with two wedding rings on a string around her neck. The newspaper lies "
                 "folded in her lap.")
    return None


def _aspetto_uomo(stato):
    if _andata("cambio")(stato):
        return T("Un uomo di sessantotto anni, sveglio. Guarda fuori dalla finestra come se la pioggia fosse un "
                 "regalo. Ogni tanto si tocca le rughe, una per una, e ride.",
                 "A man of sixty-eight, awake. He looks out of the window as if the rain were a present. Now and then "
                 "he touches his wrinkles, one by one, and laughs.")
    if _andata("sedia")(stato):
        return T("Un uomo di trentatre' anni, sveglio, seduto accanto a una donna che potrebbe essere sua madre. Non "
                 "le lascia la mano. Ti guarda gli occhi, vede le occhiaie, e abbassa i suoi.",
                 "A man of thirty-three, awake, sitting beside a woman who could be his mother. He will not let go of "
                 "her hand. He looks at your eyes, sees the circles under them, and lowers his own.")
    if _andata("verita")(stato):
        return T("Un uomo di trentatre' anni, sveglio, in piedi. Non si siede mai. Tiene la testa piegata, come chi "
                 "ascolta qualcuno al piano di sotto. Qui non c'e' un piano di sotto.",
                 "A man of thirty-three, awake, on his feet. He never sits down. He keeps his head tilted, like "
                 "someone listening to the floor below. There is no floor below.")
    if _andata("bugia")(stato):
        return T("Un uomo sui trent'anni, steso sotto una coperta grigia. Le occhiaie sono piu' scure di ieri. "
                 "Sorride: sta aspettando una buona notizia.",
                 "A man of about thirty, lying under a gray blanket. The circles under his eyes are darker than "
                 "yesterday. He is smiling: he is waiting for good news.")
    return None


def _scosso(stato):
    if _andata("cambio", "sedia", "verita")(stato):
        return T("E' gia' sveglio. Lo sono in pochi, ad Arkham, quanto lui.",
                 "He is already awake. Few people in Arkham are as awake as he is.")
    return T("Lo scuoti per una spalla, piano, poi meno piano. Non si sveglia. Ma per un istante le mani si stringono "
             "sulla coperta e tutto il corpo si raddrizza, come fa chi stava per cadere da una sedia.",
             "You shake him by the shoulder, gently, then less gently. He does not wake. But for an instant his hands "
             "clench on the blanket and his whole body straightens, the way you do when you nearly fall off a chair.")


ABITANTI = {
    ADA: Abitante(
        NOVE, T("la signora Pruett", "Mrs. Pruett"),
        T("Una donna di sessantasei anni, minuta, con gli occhiali sulla punta del naso e un giornale piegato in "
          "quattro. Al collo, appese a un filo, porta due fedi.",
          "A small woman of sixty-six, with her glasses on the tip of her nose and a newspaper folded in four. On a "
          "string around her neck she wears two wedding rings."),
        aspetto=_aspetto_ada),
    UOMO: Abitante(
        NOVE, T("l'uomo della stanza nove", "the man in room nine"),
        T("Un uomo sui trent'anni, steso sotto una coperta grigia. Non ha un capello bianco. Ha le occhiaie di chi non "
          "dorme da una vita. Le mani, sopra la coperta, sono chiuse su qualcosa che non c'e': due braccioli.",
          "A man of about thirty, lying under a gray blanket. He does not have a single white hair. He has the dark "
          "circles of someone who has not slept in a lifetime. His hands, on top of the blanket, are closed around "
          "something that is not there: the arms of a chair."),
        ("uomo", "dormiente", "silas", "wren"), ("man", "sleeper", "silas", "wren"),  # non tradurre
        aspetto=_aspetto_uomo, scosso=_scosso),
    TILDA: Abitante(
        SOGNO_CORRIDOIO, T("Tilda Crane", "Tilda Crane"),
        T("Una ragazza di diciannove anni, in vestaglia, con una lampada in mano. Cammina come chi ha riavuto indietro "
          "le gambe da poco, e non vuole sprecarle.",
          "A girl of nineteen in a dressing gown, with a lamp in her hand. She walks like someone who has only lately "
          "been given back her legs, and does not mean to waste them."),
        ("signorina",), ("miss",)),  # non tradurre
    SILAS: Abitante(
        SOGNO_NOVE, T("Silas Wren", "Silas Wren"),
        T("Un uomo di trentatre' anni, con la faccia di chi e' sveglio da molto di piu'. Tiene la schiena dritta come "
          "un chiodo, una mano sul bordo del letto e l'altra sulla lampada.",
          "A man of thirty-three, with the face of someone who has been awake far longer. He holds his back as "
          "straight as a nail, one hand on the edge of the bed and the other on the lamp."),
        ("uomo",), ("man",)),  # non tradurre
}


# ---------------------------------------------------------------------
# Il sogno
# ---------------------------------------------------------------------
def _discesa(personaggio):
    if Stato(personaggio, ID).dati.get("discese", 0) <= 1:
        return orrore(T(
            "Ti siedi ai piedi del letto e chiudi gli occhi. Settanta gradini, dicono quelli che li hanno contati. Li "
            "conti. In fondo c'e' odore di cera e di minestra: e' la Casa di Riposo, con tutte le luci accese.\n",
            "You sit down at the foot of the bed and close your eyes. Seventy steps, say those who have counted them. "
            "You count them. At the bottom there is a smell of wax and soup: it is the Home, with every light on.\n"))
    return orrore(T(
        "Ti siedi ai piedi del letto e chiudi gli occhi. Stavolta non conti: i gradini ti conoscono.\n",
        "You sit down at the foot of the bed and close your eyes. This time you do not count: the steps know you.\n"))


def _risveglio(personaggio):
    if Stato(personaggio, ID).dati.get("discese", 0) <= 1:
        return orrore(T(
            "Risali i gradini a due a due. Quando apri gli occhi sei ai piedi del letto, e la signora Pruett ha appena "
            "voltato pagina.\n",
            "You climb the steps two at a time. When you open your eyes you are at the foot of the bed, and Mrs. "
            "Pruett has only just turned a page.\n"))
    return orrore(T(
        "Apri gli occhi ai piedi del letto. Nel vetro della finestra ti guardi un momento: hai le occhiaie.\n",
        "You open your eyes at the foot of the bed. You look at yourself for a moment in the window pane: there are "
        "dark circles under your eyes.\n"))


# ---------------------------------------------------------------------
# Indizi e deduzioni
# ---------------------------------------------------------------------
SOPRA = ("occhiaie", "cartella", "mormorio", "bicchiere", "ricovero", "insonnia", "giornale", "consegna")
SOTTO = ("porte", "compagnia", "sposa", "respiro", "vicina")

INDIZI = {
    "occhiaie": Indizio(
        ("occhiaie",), ("circles", "eyes"),
        T("L'uomo della stanza nove dorme da trentacinque anni e non e' invecchiato di un giorno. Stamattina aveva le "
          "occhiaie. E da domenica tre ospiti non si svegliano.",
          "The man in room nine has been asleep for thirty-five years and has not aged a day. This morning he had dark "
          "circles under his eyes. And since Sunday three residents will not wake.")),
    "cartella": Indizio(
        ("cartella",), ("chart",),
        T("Silas Wren, 33 anni, vedetta notturna dei vigili del fuoco. Sonno profondo, causa ignota. L'ha portato la "
          "moglie, Ada, trentacinque anni fa. Il peso non e' mai cambiato di un grammo.",
          "Silas Wren, 33, night lookout for the Fire Department. Deep sleep, cause unknown. Brought in by his wife, "
          "Ada, thirty-five years ago. His weight has never changed by an ounce.")),
    "mormorio": Indizio(
        ("mormorio",), ("murmur", "murmurs"),
        T("Gli ospiti addormentati si rispondono da una camera all'altra: \"Ha chiuso gli occhi?\" \"No, sta dritto.\" "
          "\"Raccontagli quella del cavallo.\" \"L'ho gia' raccontata io. Tocca a te.\"",
          "The sleeping residents answer each other from room to room: \"Has he closed his eyes?\" \"No, he is sitting "
          "straight.\" \"Tell him the one about the horse.\" \"I already told him that one. It is your go.\"")),
    "bicchiere": Indizio(
        ("bicchiere", "acqua"), ("glass", "water"),
        T("L'acqua sul comodino della nove trema da sola. Un tremito lungo, ogni nove minuti.",
          "The water on the bedside table in room nine trembles by itself. One long tremor, every nine minutes.")),
    "ricovero": Indizio(
        ("ricovero",), ("admission",),
        T("Trentacinque anni fa Ada Wren, nata Pruett, dormi' per nove giorni. Il marito la vegliava. La decima "
          "mattina lei apri' gli occhi e chiese due uova. Lui dormiva sulla sedia, e non si e' piu' svegliato.",
          "Thirty-five years ago Ada Wren, born Pruett, slept for nine days. Her husband sat up with her. On the tenth "
          "morning she opened her eyes and asked for two eggs. He was asleep in the chair, and he never woke again.")),
    "insonnia": Indizio(
        ("insonnia",), ("insomnia",),
        T("La signora Pruett passa ogni notte accanto all'uomo della nove. Non sogna da trentacinque anni: da quando "
          "si e' svegliata da una febbre.",
          "Mrs. Pruett spends every night beside the man in room nine. She has not dreamed for thirty-five years: not "
          "since she woke up from a fever.")),
    "giornale": Indizio(
        ("giornale",), ("newspaper", "paper"),
        T("Ogni sera la signora Pruett gli legge il giornale ad alta voce, dalla prima pagina all'ultima. Stasera in "
          "via Derby hanno perso un cane bianco di nome Ammiraglio.",
          "Every evening Mrs. Pruett reads him the newspaper aloud, from the first page to the last. Tonight someone "
          "on Derby Street has lost a white dog called Admiral.")),
    "consegna": Indizio(
        ("consegna", "vedetta"), ("orders", "lookout"),
        T("Una vedetta ha una consegna sola: non si scende finche' non sale il cambio. A Wren \"vai a casa\" non "
          "bastava. Bisognava dirgli la parola.",
          "A lookout has only one standing order: you do not come down until your relief comes up. For Wren \"go "
          "home\" was not enough. You had to say the word.")),
    "porte": Indizio(
        ("porte", "targhette"), ("doors", "nameplates"),
        T("Di la' il corridoio ha centinaia di porte, una per ognuno che ha dormito nella Casa di Riposo, anche chi e' "
          "morto da un pezzo. Sull'ultima c'e' il tuo nome, a matita.",
          "Down there the hallway has hundreds of doors, one for everyone who ever slept in the Home, even those long "
          "dead. The last one bears your name, in pencil.")),
    "compagnia": Indizio(
        ("compagnia",), ("company",),
        T("Di la' gli ospiti fanno compagnia a Silas perche' non si addormenti. Due settimane fa ha chiuso gli occhi "
          "un momento, e quello che c'e' nel letto si e' girato.",
          "Down there the residents keep Silas company so that he will not fall asleep. Two weeks ago he closed his "
          "eyes for a moment, and what is in the bed turned over.")),
    "sposa": Indizio(
        ("sposa", "moglie"), ("wife", "bride"),
        T("Silas e' sceso a cercare la moglie, Ada, trentun anni, malata di sonno. E' convinto che nel letto ci sia "
          "lei, e che questa sia la nona notte.",
          "Silas went down to look for his wife, Ada, thirty-one, sick with sleep. He is sure that she is the one in "
          "the bed, and that this is the ninth night.")),
    "respiro": Indizio(
        ("respiro", "lenzuolo"), ("breath", "sheet"),
        T("Di la', sotto il lenzuolo, qualcosa respira una volta ogni nove minuti.",
          "Down there, under the sheet, something breathes once every nine minutes.")),
    "vicina": Indizio(
        ("vicina", "muro"), ("neighbor", "wall"),
        T("Oltre il muro Silas sente una vecchia signora che legge il giornale. Stasera hanno perso un cane: "
          "Ammiraglio.",
          "Through the wall Silas hears an old lady reading the newspaper. Tonight someone has lost a dog: Admiral.")),
}


def _coppie_attesa(stato):
    """Per capire chi e' la signora Pruett ci vuole qualcosa che parli di lei:
    la cartella, da sola, dice solo che Ada era sveglia."""
    coppie = (("ricovero", "sposa"), ("insonnia", "sposa"))
    return coppie + (("cartella", "sposa"),) if stato.ha("ricovero") or stato.ha("insonnia") else coppie


def _mancato(stato, uno, due):
    """Perche' due indizi non si legano: di solito, stanno dalla stessa parte."""
    if {uno, due} == {"cartella", "sposa"}:
        return T(
            "La moglie l'ha portato qui, e lui dice che la moglie dorme. Una delle due cose non torna. Che fine ha "
            "fatto Ada Wren? Qualcuno deve saperlo, da questa parte.",
            "His wife brought him here, and he says that his wife is asleep. One of the two does not add up. What "
            "became of Ada Wren? Someone must know, on this side.")
    if {uno, due} <= set(SOPRA) or {uno, due} <= set(SOTTO):
        return T(
            "Vengono tutti e due dalla stessa parte della casa, e da soli si guardano in faccia senza capirsi. A "
            "questa storia servono due lati: uno da sveglio e uno in sogno.",
            "They both come from the same side of the house, and on their own they stare at each other without "
            "understanding. This story needs two sides: one waking, one dreaming.")
    return None


DEDUZIONI = {
    "insieme": Deduzione(
        (("mormorio", "porte"), ("mormorio", "compagnia"), ("occhiaie", "compagnia")),
        T("Non e' una malattia. Quassu' sono vecchi che parlano nel sonno; laggiu' sono un corridoio intero, in "
          "vestaglia, che si passa una lampada di mano in mano. Sorridono perche' di la' hanno vent'anni. E non si "
          "svegliano perche' c'e' da tenere sveglio un uomo che non ce la fa piu'.",
          "It is not an illness. Up here they are old people talking in their sleep; down there they are a whole "
          "hallway in dressing gowns, handing a lamp from one to the next. They smile because down there they are "
          "twenty. And they will not wake because there is a man to be kept awake, and he cannot go on much longer."),
        T("Gli ospiti non sono malati: scendono tutti nello stesso corridoio, insieme a chi e' morto qui, per tenere "
          "sveglio Silas. Se qualcuno li chiamasse, verrebbero.",
          "The residents are not ill: they all go down to the same hallway, along with those who died here, to keep "
          "Silas awake. If someone called them, they would come.")),
    "attesa": Deduzione(
        _coppie_attesa,
        T("E' sceso a prendere sua moglie, e lei era gia' tornata. Si e' svegliata la mattina dopo, e da trentacinque "
          "anni gli siede accanto con il cognome di prima, a farsi credere una vicina. Ognuno dei due veglia l'altro. "
          "Ma Ada non sogna: laggiu' non c'e' mai piu' stata. E allora, sotto quel lenzuolo, chi c'e'?",
          "He went down to fetch his wife, and she had already come back. She woke up the next morning, and for "
          "thirty-five years she has sat beside him under her maiden name, letting everyone think she is a neighbor. "
          "Each of them is watching over the other. But Ada does not dream: she has never been down there again. Then "
          "who is under that sheet?"),
        T("La signora Pruett e' Ada Wren, la moglie di Silas, sveglia da trentacinque anni. Nel letto che lui veglia "
          "non c'e' lei.",
          "Mrs. Pruett is Ada Wren, Silas's wife, and has been awake for thirty-five years. She is not the one in the "
          "bed he is watching.")),
    "forma": Deduzione(
        (("bicchiere", "respiro"), ("bicchiere", "compagnia")),
        T("Nove minuti. Laggiu' si alza un lenzuolo, quassu' trema un bicchiere. Un respiro solo, e arriva fin qui. "
          "Quello che c'e' in quel letto ha la forma di Ada come il mare ha la forma della baia. E dorme. Dorme come "
          "dorme un bambino: finche' qualcuno gli siede accanto con la lampada accesa.",
          "Nine minutes. Down there a sheet rises, up here a glass trembles. A single breath, and it carries all the "
          "way to us. What lies in that bed has the shape of Ada the way the sea has the shape of the bay. And it is "
          "asleep. It sleeps the way a child sleeps: as long as someone sits beside it with the lamp lit."),
        T("Sotto il lenzuolo dorme qualcosa di enorme, e dorme perche' Silas lo veglia. Se la sedia resta vuota, si "
          "sveglia. Di la', nella stanza nove, si puo' |wSCEGLIERE|n che cosa fare di lui.",
          "Something enormous is asleep under the sheet, and it sleeps because Silas watches over it. If the chair is "
          "left empty, it wakes. Down there, in room nine, you can |wCHOOSE|n what to do about him.")),
    "muro": Deduzione(
        (("giornale", "vicina"),),
        T("Ammiraglio. Lo stesso cane, la stessa sera. Lei legge, e si chiede se lui la sente. Lui ascolta, e si "
          "chiede chi sia quella signora che non salta mai una riga. Fra loro, da trentacinque anni, c'e' un muro "
          "sottile come un giornale.",
          "Admiral. The same dog, the same evening. She reads, and wonders whether he can hear her. He listens, and "
          "wonders who that lady is who never skips a line. Between them, for thirty-five years, there has been a wall "
          "as thin as a newspaper."),
        T("Silas sente Ada ogni sera, attraverso il muro, e non sa che e' lei. Neanche lei lo sa.",
          "Silas hears Ada every evening, through the wall, and does not know it is her. She does not know it "
          "either.")),
    "cambio": Deduzione(
        (("consegna", "compagnia"), ("consegna", "sposa")),
        T("Undici anni di notti su una torre, e una regola sola. Di la' glielo chiedono da sempre, per favore: vada a "
          "stendersi, ci stiamo noi. Lui ringrazia e resta. Non e' testardo. Aspetta che qualcuno glielo dica come si "
          "deve.",
          "Eleven years of nights on a tower, and only one rule. Down there they have always asked him, please: go and "
          "lie down, we will sit here. He thanks them and stays. He is not stubborn. He is waiting for someone to tell "
          "him properly."),
        T("Silas non lascera' mai la sedia per gentilezza. La lascerebbe a chi sapesse la parola giusta, e avesse "
          "qualcuno da metterci.",
          "Silas will never leave the chair out of kindness. He would leave it to someone who knew the right word, and "
          "had someone to put there.")),
}


# ---------------------------------------------------------------------
# Dettagli da guardare
# ---------------------------------------------------------------------
def _cartella(personaggio):
    testo = T(
        "\"WREN, Silas. Anni 33. Vedetta notturna, Vigili del Fuoco. Sonno profondo, causa ignota. Accompagnato dalla "
        "moglie, Ada.\" Sotto ci sono trentacinque anni di righe, in dodici calligrafie diverse, e dicono tutte la "
        "stessa cosa: \"dorme\". L'ultima, di stamattina, ha un punto interrogativo.",
        "\"WREN, Silas. Age 33. Night lookout, Fire Department. Deep sleep, cause unknown. Accompanied by his wife, "
        "Ada.\" Below are thirty-five years of entries, in twelve different hands, and they all say the same thing: "
        "\"asleep\". The last one, from this morning, has a question mark.")
    if _andata("cambio", "sedia", "verita")(Stato(personaggio, ID)):
        testo += T(" Sotto, la stessa mano ha aggiunto: \"sveglio\", e l'ha sottolineato due volte.",
                   " Below it, the same hand has added: \"awake\", and underlined it twice.")
    if personaggio.skill_rating("education") >= SOGLIA_ISTRUZIONE:
        testo += T(
            " |g(Istruzione)|n Oggi direbbero encefalite letargica. Ma quella malattia ha dieci anni, e questa "
            "cartella ne ha trentacinque.",
            " |g(Education)|n Today they would call it sleeping sickness. But that illness is ten years old, and this "
            "chart is thirty-five.")
    return testo


def _lenzuolo(personaggio):
    testo = T(
        "Aspetti che si muova. Aspetti a lungo. Poi il lenzuolo si alza, piano, e continua ad alzarsi quando un petto "
        "si sarebbe gia' fermato, e la fiamma della lampada si piega verso il letto. Ci vogliono nove minuti. Il "
        "lembo, all'altezza del viso, non e' mai stato scostato: Silas dice che Ada non vuole.",
        "You wait for it to move. You wait a long time. Then the sheet rises, slowly, and keeps rising when a chest "
        "would already have stopped, and the flame of the lamp leans toward the bed. It takes nine minutes. The edge, "
        "where the face should be, has never been turned back: Silas says that Ada does not want him to.")
    if personaggio.skill_rating("dreaming") >= SOGLIA_SOGNO:
        testo += T(
            " |g(Arte del Sogno)|n Nei sogni nessuno dorme. Chi dorme in un sogno ne sta facendo un altro, piu' giu'.",
            " |g(Dreaming)|n No one sleeps in a dream. Whoever sleeps in a dream is having another one, further down.")
    return testo


def _porte_di_la(personaggio):
    return T(
        "Ogni porta ha una targhetta d'ottone. Le prime otto le conosci. Le altre hanno due date sotto il nome, e la "
        "seconda e' passata da un pezzo; eppure sotto la porta c'e' luce, e qualcuno fischietta. Vai avanti finche' ti "
        "reggono le gambe. L'ultima targhetta e' di carta. C'e' scritto |w{nome}|n, a matita.",
        "Every door has a brass nameplate. The first eight you know. The others have two dates under the name, and the "
        "second is long past; yet there is light under the door, and someone is whistling. You walk on for as long as "
        "your legs will carry you. The last nameplate is made of paper. It says |w{nome}|n, in pencil.").format(
            nome=personaggio.key)


MORMORIO = ("mormorio", "camere", "voci", "ospiti")
MORMORIO_EN = ("murmur", "murmurs", "rooms", "voices", "residents")

DETTAGLI = {
    CORRIDOIO: [
        Dettaglio(MORMORIO, MORMORIO_EN, T(
            "Ti fermi in mezzo al corridoio e ascolti. Dalla tre, una voce di vecchia: \"Ha chiuso gli occhi?\" Dalla "
            "cinque: \"No, no. Sta dritto.\" Dalla due, ridendo: \"Raccontagli quella del cavallo.\" E di nuovo la "
            "tre: \"L'ho gia' raccontata io. Tocca a te.\" Accosti l'occhio alle porte, una per una. Dormono tutti.",
            "You stop in the middle of the hallway and listen. From number three, an old woman's voice: \"Has he "
            "closed his eyes?\" From number five: \"No, no. He is sitting straight.\" From number two, laughing: "
            "\"Tell him the one about the horse.\" And number three again: \"I already told him that one. It is your "
            "go.\" You put your eye to the doors, one by one. They are all asleep."), "mormorio",
                  se=lambda s: not _andata("cambio", "sedia", "verita")(s)),
        Dettaglio(MORMORIO, MORMORIO_EN, T(
            "Sono svegli, adesso, e parlano come prima. \"Ha chiuso gli occhi?\" chiede la tre. \"No\", dice la "
            "cinque. Aspettano un po'. \"E adesso?\" Non dicono piu' il nome di nessuno.",
            "They are awake now, and they talk as they did before. \"Any closed eyes?\" asks number three. \"No\", "
            "says number five. They wait a while. \"And now?\" They no longer say anyone's name."),
                  se=_andata("verita")),
        Dettaglio(MORMORIO, MORMORIO_EN, T(
            "Carte da gioco, un grammofono, la maestra Hale accusata di barare. Dalla tre, mentre passi, una voce di "
            "vecchia: \"Stanotte le teniamo compagnia\".",
            "Playing cards, a gramophone, Miss Hale being accused of cheating. From number three, as you go by, an old "
            "woman's voice: \"We will keep you company tonight\"."), se=_andata("sedia")),
        Dettaglio(MORMORIO, MORMORIO_EN, T(
            "Carte da gioco, un grammofono, la maestra Hale accusata di barare. Sulla porta della tre c'e' un foglio a "
            "quadretti: \"da mezzanotte alle due, Crane\".",
            "Playing cards, a gramophone, Miss Hale being accused of cheating. On the door of number three there is a "
            "sheet of squared paper: \"midnight to two, Crane\".")),
        Dettaglio(("fotografie", "fotografia", "quadri", "pareti"), ("photographs", "photograph", "photos", "walls"), T(
            "Gite, compleanni, un Natale. Pendono tutte dalla stessa parte, come dopo una scossa. Su una cornice "
            "l'infermiera ha annotato a matita: \"cadute tutte insieme, due settimane fa, alle quattro di notte\".",
            "Outings, birthdays, a Christmas. They all hang to the same side, as if after a tremor. On one frame the "
            "nurse has noted in pencil: \"all fell down together, two weeks ago, four in the morning\".")),
        Dettaglio(("porte", "porta", "targhette", "targhetta"), ("doors", "door", "nameplates", "nameplate"), T(
            "Otto porte, otto targhette d'ottone: Dunn, Hale, Crane, Moss, Locke... Sull'ottava c'e' scritto Pruett. "
            "Il letto, la' dentro, e' rifatto, e sul cuscino c'e' la polvere.",
            "Eight doors, eight brass nameplates: Dunn, Hale, Crane, Moss, Locke... The eighth says Pruett. The bed in "
            "there is made, and there is dust on the pillow.")),
    ],
    NOVE: [
        Dettaglio(("cartella",), ("chart",), _cartella, "cartella"),
        Dettaglio(("bicchiere", "acqua", "comodino"), ("glass", "water", "table"), T(
            "Lo guardi per un po' e non succede niente. Poi l'acqua trema, dal bordo verso il centro, una volta sola e "
            "a lungo. Aspetti con l'orologio in mano. Nove minuti dopo lo rifa'. Non c'e' treno che passi ogni nove "
            "minuti.",
            "You watch it for a while and nothing happens. Then the water trembles, from the rim toward the center, "
            "once only, and for a long time. You wait with your watch in hand. Nine minutes later it does it again. "
            "There is no train that goes by every nine minutes."), "bicchiere",
                  se=lambda s: not _andata("verita")(s)),
        Dettaglio(("bicchiere", "acqua", "comodino"), ("glass", "water", "table"), T(
            "Aspetti nove minuti. Ne aspetti altri nove. L'acqua e' ferma come il ghiaccio.",
            "You wait nine minutes. You wait another nine. The water is as still as ice.")),
        Dettaglio(("giornale", "annuncio", "cane"), ("newspaper", "paper", "notice", "dog"), T(
            "L'Osservatore di oggi, letto da cima a fondo: ogni pagina e' piegata in quattro. In fondo c'e' un "
            "annuncio cerchiato: \"Smarrito in via Derby cane bianco. Risponde al nome di Ammiraglio\". La signora "
            "Pruett legge tutto ad alta voce, anche i prezzi delle mele.",
            "Today's Observer, read from top to bottom: every page has been folded in four. At the end a notice is "
            "circled: \"Lost on Derby Street, white dog. Answers to the name of Admiral\". Mrs. Pruett reads "
            "everything aloud, even the price of apples."), "giornale"),
        Dettaglio(("sedia", "braccioli", "bracciolo"), ("chair", "arms", "arm"), T(
            "Trentacinque anni di gomiti hanno scavato il bracciolo dalla parte del letto. L'altro e' come nuovo.",
            "Thirty-five years of elbows have hollowed out the arm on the side of the bed. The other is like new.")),
        Dettaglio(("letto", "coperta", "ferro"), ("bed", "blanket", "iron"), T(
            "Sulla coperta grigia ci sono ancora le iniziali dell'ospedale. Ai piedi del letto c'e' un posto libero, e "
            "l'incavo di qualcuno che ci si e' seduto spesso a occhi chiusi, senza riuscire ad addormentarsi.",
            "The gray blanket still bears the hospital's initials. At the foot of the bed there is room to sit, and "
            "the hollow left by someone who has often sat there with her eyes closed, unable to fall asleep.")),
        Dettaglio(("fedi", "fede", "anelli", "anello"), ("rings", "ring"), T(
            "Una piccola e una grande. Dentro la grande, consumata, si legge ancora mezza scritta: \"...WREN\".",
            "A small one and a large one. Inside the large one, worn down, you can still read half an inscription: "
            "\"...WREN\".")),
    ],
    SOGNO_CORRIDOIO: [
        Dettaglio(("porte", "porta", "targhette", "targhetta", "nomi", "matita"),
                  ("doors", "door", "nameplates", "nameplate", "names", "pencil"), _porte_di_la, "porte"),
        Dettaglio(("vestaglia", "vestaglie", "gente", "ospiti", "lampada", "lampade"),
                  ("gown", "gowns", "people", "residents", "lamp", "lamps"), T(
            "Hanno vent'anni, trenta al massimo, e le vestaglie troppo larghe che portano di sopra. Entrano nella nove "
            "a due a due, restano un'oretta e ne escono scuotendo la testa. Nessuno si lamenta. Uno ti offre un "
            "biscotto.",
            "They are twenty, thirty at most, in the oversized dressing gowns they wear upstairs. They go into number "
            "nine two by two, stay for an hour or so, and come out shaking their heads. No one complains. One of them "
            "offers you a biscuit.")),
        Dettaglio(("fotografie", "fotografia"), ("photographs", "photograph", "photos"), T(
            "Le stesse di sopra: le gite, i compleanni, il Natale. Qui pero' sono dritte, e nelle fotografie sono "
            "tutti vecchi.",
            "The same as upstairs: the outings, the birthdays, the Christmas. Only, here they hang straight, and "
            "everyone in the photographs is old.")),
        Dettaglio(("scala", "gradini", "buio"), ("staircase", "stairs", "steps", "dark"), T(
            "Settanta gradini, in salita. Per rifarli basta una parola: |wSVEGLIATI|n.",
            "Seventy steps, going up. One word is enough to climb them: |wWAKE|n.")),
    ],
    SOGNO_NOVE: [
        Dettaglio(("lenzuolo", "letto", "forma", "donna", "respiro", "viso"),
                  ("sheet", "bed", "shape", "woman", "breath", "face"), _lenzuolo, "respiro"),
        Dettaglio(("muro", "parete", "carta", "voce"), ("wall", "wallpaper", "voice"), T(
            "Accosti l'orecchio. E' una voce di donna anziana, ferma, che non salta una riga: il prezzo delle mele, il "
            "battello di Kingsport in ritardo, un cane bianco perso in via Derby. Si chiama Ammiraglio. Poi un "
            "fruscio, come di pagina voltata.",
            "You put your ear to it. It is the voice of an elderly woman, steady, never skipping a line: the price of "
            "apples, the Kingsport boat running late, a white dog lost on Derby Street. It is called Admiral. Then a "
            "rustle, like a page being turned."), "vicina"),
        Dettaglio(("sedia", "braccioli", "bracciolo", "tacche"), ("chair", "arms", "arm", "notches"), T(
            "Sul bracciolo Silas ha inciso con l'unghia una tacca per ogni notte. Sono nove. L'ultima e' profonda come "
            "un dito: ci ripassa sopra da trentacinque anni.",
            "On the arm Silas has scratched one notch for every night with his fingernail. There are nine. The last is "
            "as deep as a finger: he has been going over it for thirty-five years.")),
        Dettaglio(("lampada", "fiamma"), ("lamp", "flame"), T(
            "Non c'e' petrolio, dentro. Resta accesa perche' lui la guarda.",
            "There is no oil in it. It stays lit because he looks at it.")),
        Dettaglio(("finestra",), ("window",), T(
            "Una strada bianca, un crocevia, e in fondo delle torri nere in riva a un mare che non conosci. Qualche "
            "ospite, la' fuori, ci va a passeggiare. Tornano tutti prima che faccia buio.",
            "A white road, a crossroads, and in the distance black towers on the shore of a sea you do not know. Some "
            "of the residents go for walks out there. They all come back before dark.")),
    ],
}


# ---------------------------------------------------------------------
# Chi risponde a che cosa
# ---------------------------------------------------------------------
def _apre(caso, personaggio, png):
    caso.inizia(personaggio)


def _chiude(caso, personaggio, png):
    caso.concludi(personaggio)


def _senza_e_su(parole, testo, **altro):
    """La stessa risposta senza argomento e quando si chiede di `parole`."""
    return [Battuta((), testo, **altro), Battuta(parole, testo, **altro)]


WREN = ("wren", "silas", "ada", "pruett", "nove", "dormiente", "vedetta", "torre", "nine", "sleeper", "lookout",
        "tower")
CHI_DORME = ("lui", "uomo", "silas", "wren", "dormiente", "nove", "him", "he", "man", "sleeper", "nine")
GENTE = WREN + ("signora", "ospiti", "uomo", "occhiaie", "tilda", "crane", "man", "circles", "residents", "lady")
DI_LEI = ("ada", "moglie", "marito", "sposa", "fedi", "fede", "anelli", "anello", "nome", "verita", "verità", "wife",
          "husband", "rings", "ring", "name", "truth")

BATTUTE = {
    RIPOSO: [
        Battuta((), T(
            "Parli piano. Da domenica tre ospiti non si svegliano: respirano, sorridono, e non si svegliano. Ma non e' "
            "per loro che ho paura. L'uomo della stanza |wnove|n dorme da trentacinque anni. Dormiva gia' quando "
            "questo turno lo faceva mia madre. Stamattina gli ho lavato la faccia, e aveva le occhiaie. Il "
            "|wcorridoio|n e' di la'. Vada a vedere lei, per favore.",
            "Keep your voice down. Since Sunday three residents will not wake: they breathe, they smile, and they will "
            "not wake. But they are not the ones who frighten me. The man in room |wnine|n has been asleep for "
            "thirty-five years. He was already asleep when my mother worked this shift. This morning I washed his "
            "face, and he had dark circles under his eyes. The |whallway|n is through there. Please, go and see for "
            "yourself."),
                "occhiaie", segno="corridoio", se=lambda s: s.fase == NON_INIZIATO, dopo=_apre),
        *_senza_e_su(GENTE, T(
            "Ha suonato il campanello. In trentacinque anni la nove non aveva mai suonato il campanello. Sono corsa, e "
            "c'era un signore coi capelli bianchi che chiedeva scusa per il disturbo, e se per caso c'erano due uova: "
            "per la moglie. Gli altri si sono svegliati tutti a colazione. La signorina Crane dice che stasera va a "
            "letto presto, perche' monta di guardia. Non ho chiesto dove.",
            "He rang the bell. In thirty-five years number nine had never rung the bell. I ran, and there was a "
            "white-haired gentleman apologizing for the trouble, and were there by any chance two eggs: for his wife. "
            "The others all woke up for breakfast. Miss Crane says she is going to bed early tonight, because she is "
            "on watch. I did not ask where."), se=_torna("cambio"), dopo=_chiude),
        *_senza_e_su(GENTE, T(
            "Camminano su e giu' per il corridoio, a braccetto. Lui ha la faccia di un ragazzo, e lei gli dice di "
            "mettersi la sciarpa. Gli altri si sono svegliati tutti. Non so come ringraziare, e non so chi. Mi scusi, "
            "ma... lei dorme, la notte? Ha due occhiaie.",
            "They are walking up and down the hallway, arm in arm. He has the face of a boy, and she is telling him to "
            "put his scarf on. The others have all woken up. I do not know how to say thank you, or to whom. Forgive "
            "me, but... do you sleep at night? You have such dark circles."), se=_torna("sedia"), dopo=_chiude),
        *_senza_e_su(GENTE, T(
            "Si e' svegliato. L'ha chiamata per nome, e per un'ora qui dentro hanno pianto tutti. Poi la signorina "
            "Crane si e' messa a sedere sul letto e ha chiesto: \"E adesso chi c'e', giu'?\" Da allora non dorme piu' "
            "nessuno. Neanche le case di fronte: ho visto le finestre. Neanche io. Lei ha chiuso occhio, stanotte?",
            "He woke up. He called her by name, and for an hour everyone in here was crying. Then Miss Crane sat up in "
            "bed and asked: \"And who is down there now?\" Since then no one sleeps. Not even in the houses across the "
            "street: I have seen the windows. Not even me. Did you get any sleep last night?"),
                se=_torna("verita"), dopo=_chiude),
        *_senza_e_su(GENTE, T(
            "Stamattina aveva la faccia piu' distesa. Le occhiaie ci sono ancora. La signora Pruett non ha letto il "
            "giornale: e' la prima volta da quando la conosco. No, gli altri dormono sempre. Solo che non sono piu' "
            "tre. Da stanotte sono cinque.",
            "This morning his face was more peaceful. The dark circles are still there. Mrs. Pruett did not read the "
            "newspaper: that is the first time since I have known her. No, the others are still asleep. Only, there "
            "are not three of them any more. Since last night there are five."), se=_torna("bugia"), dopo=_chiude),
        *_senza_e_su(GENTE, T(
            "Due uova, tutte le mattine. Gli altri ospiti si alzano riposati, uno alla volta, e chi si alza per ultimo "
            "dice a tutti la stessa cosa: \"Niente da segnalare\".",
            "Two eggs, every morning. The other residents get up well rested, one at a time, and whoever is last to "
            "rise says the same thing to everyone: \"Nothing to report\"."), se=_concluso("cambio")),
        *_senza_e_su(GENTE, T(
            "Se vuole stendersi un'ora, la otto e' libera. Il letto e' rifatto. Con quella faccia non chiedo nemmeno "
            "il documento.",
            "If you want to lie down for an hour, number eight is free. The bed is made. With a face like yours I will "
            "not even ask for your papers."), se=_concluso("sedia")),
        *_senza_e_su(GENTE, T(
            "Le notti sono lunghe, adesso che le facciamo tutti. Giochiamo a carte. Ogni nove minuti ci fermiamo, e "
            "nessuno dice perche'.",
            "The nights are long, now that we all sit through them. We play cards. Every nine minutes we stop, and no "
            "one says why."), se=_concluso("verita")),
        *_senza_e_su(GENTE, T(
            "Sette, da ieri. Sorridono. Io gli cambio l'acqua nei bicchieri, e trema.",
            "Seven, as of yesterday. They are smiling. I change the water in their glasses, and it trembles."),
                se=_concluso("bugia")),
        Battuta(("nove", "uomo", "dormiente", "occhiaie", "silas", "wren", "nine", "man", "sleeper", "circles"), T(
            "Non invecchia. Due volte l'anno prendo le forbici per tagliargli i capelli, e le rimetto via. E adesso le "
            "occhiaie. Me lo dica lei: uno che dorme da trentacinque anni, di che cosa puo' essere stanco?",
            "He does not age. Twice a year I take out the scissors to cut his hair, and put them away again. And now "
            "the dark circles. You tell me: a man who has been asleep for thirty-five years, what can he be tired of?"),
                se=lambda s: s.aperto),
        Battuta(("ospiti", "crane", "tilda", "sonno", "sogni", "residents", "sleep", "dreams"), T(
            "La signorina Crane della tre, il signor Locke della cinque, la maestra Hale. Si sono addormentati "
            "ridendo, domenica, come chi va a una festa. Il dottore dice: l'eta'. Io dico che a quell'eta' non si ride "
            "cosi'.",
            "Miss Crane in number three, Mr. Locke in number five, Miss Hale the schoolteacher. They fell asleep "
            "laughing, on Sunday, like people on their way to a party. The doctor says: age. I say that at their age "
            "no one laughs like that."), se=lambda s: s.aperto),
        Battuta(("pruett", "signora", "vicina", "lady", "neighbor"), T(
            "Ha la stanza otto, ma quel letto non l'ha mai disfatto. Si siede da lui la sera e la ritrovo li' la "
            "mattina, con il giornale. Le ho chiesto se era una parente. Ha riso, e poi ha smesso.",
            "She has room eight, but she has never slept in that bed. She sits down beside him in the evening, and in "
            "the morning I find her there, with the newspaper. I asked her if she was a relative. She laughed, and "
            "then she stopped."), se=lambda s: s.aperto),
        Battuta((), T(
            "Ha visto la |wnove|n? La signora |wPruett|n c'e' di sicuro, c'e' sempre. Degli |wospiti|n non mi chieda i "
            "nomi ad alta voce: rispondono.",
            "Have you seen number |wnine|n? Mrs. |wPruett|n is sure to be there, she always is. Do not ask me the "
            "names of the |wresidents|n out loud: they answer."), se=lambda s: s.aperto),
    ],
    ADA: [
        # Dopo la scelta
        Battuta((), T(
            "L'ho visto invecchiare in un minuto, senza lasciargli la mano. Trentacinque anni tutti insieme. Io ci ho "
            "messo molto di piu', e nessuno mi teneva niente. Glielo rinfaccero' per sempre: e' una parola che adesso "
            "ha di nuovo un senso.",
            "I watched him grow old in a minute, without letting go of his hand. Thirty-five years, all at once. It "
            "took me a great deal longer, and no one was holding mine. I will hold it against him forever: that is a "
            "word that means something again."), se=_andata("cambio"), sempre=True),
        Battuta((), T(
            "Ho sessantasei anni e un marito di trentatre'. Le infermiere hanno smesso di fare domande: hanno "
            "cominciato a fare i conti. Lei pero' si riposi, quando puo'. So che cosa vuol dire stare su quella sedia. "
            "Io stavo su quell'altra.",
            "I am sixty-six and I have a husband of thirty-three. The nurses have stopped asking questions: they have "
            "started doing sums. But you must rest, when you can. I know what it is to sit in that chair. I was "
            "sitting in the other one."), se=_andata("sedia"), sempre=True),
        Battuta((), T(
            "E' tornato. Mi ha chiesto scusa, mi ha chiesto del cane, mi ha chiesto se sentivo anch'io. Gli ho detto "
            "di no. La notte gli tengo la mano, e tutti e due facciamo finta che sia per l'affetto.",
            "He came back. He asked me to forgive him, he asked about the dog, he asked if I could hear it too. I told "
            "him no. At night I hold his hand, and we both pretend that it is for "
            "love."), se=_andata("verita"), sempre=True),
        Battuta((), T(
            "Lei mi ha detto che sta bene, e che non mi ha nominata. Ci ho pensato su. A una delle due cose credo. Mi "
            "scusi, stasera non leggo.",
            "You told me that he is well, and that he did not mention me. I have been thinking it over. I believe one "
            "of the two. Forgive me, I am not reading tonight."), se=_andata("bugia"), sempre=True),
        # A caso aperto
        Battuta(("giornale", "cane", "ammiraglio", "leggere", "lettura", "sente", "newspaper", "paper", "dog",
                 "admiral", "reading", "hear", "hears"), T(
            "Ammiraglio. Ha detto proprio Ammiraglio. Trentacinque anni che mi chiedo se parlo a un muro... E un muro "
            "c'era, ma dall'altra parte ascoltava. L'hanno ritrovato, sa? Il cane. Glielo leggo domani.",
            "Admiral. He really said Admiral. Thirty-five years I have been asking myself whether I was talking to a "
            "wall... And there was a wall, but on the other side he was listening. They found him, you know. The dog. "
            "I will read it to him tomorrow."), "giornale", se=lambda s: s.aperto and s.ha("vicina")),
        Battuta(("giornale", "cane", "leggere", "lettura", "newspaper", "paper", "dog", "reading"), T(
            "Tutto, dalla prima pagina all'ultima, senza saltare una riga. Stasera le mele sono aumentate, il battello "
            "di Kingsport e' in ritardo, e in via Derby hanno perso un cane bianco. Ammiraglio, si chiama. Chissa' se "
            "certe cose gli arrivano.",
            "Everything, from the first page to the last, without skipping a line. Tonight apples have gone up, the "
            "Kingsport boat is late, and on Derby Street someone has lost a white dog. Admiral, he is called. I wonder "
            "if such things ever reach him."), "giornale", se=lambda s: s.aperto),
        Battuta(("sonno", "sogno", "sogni", "dormire", "sognare", "insonnia", "febbre", "sleep", "dream", "dreams",
                 "sleeping", "insomnia", "fever"), T(
            "Dormo tre ore, quando va bene, e non sogno. Una volta sognavo come tutti. Poi ho avuto una febbre, mi "
            "sono svegliata, e da quella mattina la porta e' chiusa. Altrimenti sarei gia' scesa a prenderlo, le pare? "
            "Provi lei. Ai piedi del letto c'e' posto: basta chiudere gli occhi (|wSOGNA|n). Settanta gradini, diceva "
            "lui.",
            "I sleep three hours, on a good night, and I do not dream. Once I dreamed like everyone else. Then I had a "
            "fever, I woke up, and since that morning the door has been shut. Otherwise I would have gone down to "
            "fetch him long ago, do you not think? You try. There is room at the foot of the bed: just close your eyes "
            "(|wDREAM|n). Seventy steps, he used to say."), "insonnia", se=lambda s: s.aperto),
        Battuta(DI_LEI, T(
            "Allora ha letto le carte. Ada Wren, si'. A quarant'anni ero sua moglie, a cinquanta sua sorella, a "
            "sessanta mi hanno chiesto se ero la madre. Una vicina di stanza, invece, non fa contare gli anni a "
            "nessuno. Lui non lo sa, che mi sono svegliata. E' l'unica cosa che avrei voluto dirgli.",
            "So you have read the papers. Ada Wren, yes. At forty I was his wife, at fifty his sister, at sixty they "
            "asked me if I was his mother. A neighbor, on the other hand, does not set anyone counting the years. He "
            "does not know that I woke up. It is the only thing I ever wanted to tell him."),
                se=lambda s: s.aperto and (s.ha("ricovero") or s.sa("attesa"))),
        Battuta(DI_LEI, T(
            "Le due fedi? Una e' la mia. L'altra gliela tengo io, perche' di notte stringe i pugni. No, non mi chieda "
            "altro: all'ospedale hanno le |wcarte|n, e le carte non si commuovono.",
            "The two rings? One is mine. The other I keep for him, because at night he clenches his fists. No, do not "
            "ask me any more: the hospital has the |wpapers|n, and papers do not get upset."), se=lambda s: s.aperto),
        Battuta(("carte", "ospedale", "papers", "hospital"), T(
            "Al Centro Medico, in via West Sud. Chieda di Wren. Ne troveranno due.",
            "At the Medical Center, on South West Street. Ask for Wren. They will find two."), se=lambda s: s.aperto),
        Battuta(CHI_DORME, T(
            "Faceva la vedetta, di notte, sulla torre dei vigili del fuoco. Undici anni, e mai un colpo di |wsonno|n. "
            "Buffo, vero? Se passa in caserma, qualcuno che se lo ricorda c'e' ancora.",
            "He was a lookout, at night, on the Fire Department tower. Eleven years, and he never once nodded off to "
            "|wsleep|n. Funny, is it not? If you go by the fire station, there is still someone who remembers him."),
                se=lambda s: s.aperto),
        Battuta((), T(
            "L'ha visto. Glielo leggo negli occhi. No, non mi dica come sta. Mi dica una cosa sola: il |wgiornale|n, "
            "lo sente?",
            "You have seen him. I can read it in your eyes. No, do not tell me how he is. Tell me one thing only: the "
            "|wnewspaper|n, does he hear it?"), se=lambda s: s.aperto and s.ha("vicina")),
        Battuta((), T(
            "Si sieda sul letto, a lui non da' fastidio. La sedia no, mi perdoni: e' mia da trentacinque anni. Gli "
            "stavo leggendo il |wgiornale|n. Se vuole sapere di |wlui|n, abbassi la voce. Non perche' dorme. Perche' "
            "potrebbe sentire.",
            "Sit on the bed, it does not bother him. Not the chair, forgive me: it has been mine for thirty-five "
            "years. I was reading him the |wnewspaper|n. If you want to know about |whim|n, lower your voice. Not "
            "because he is asleep. Because he might hear."), se=lambda s: s.aperto),
    ],
    UOMO: [
        Battuta((), T(
            "Ho sessantotto anni da stamattina. Mi fanno male le ginocchia, non leggo piu' senza occhiali, e fuori "
            "piove. E' tutto magnifico. Se di la' vede la signorina Crane, le dica che la lampada fuma, se la tiene "
            "troppo bassa.",
            "I have been sixty-eight since this morning. My knees hurt, I cannot read without glasses any more, and it "
            "is raining. It is all magnificent. If you see Miss Crane down there, tell her the lamp smokes if she "
            "keeps it too low."), se=_andata("cambio"), sempre=True),
        Battuta((), T(
            "Schiena dritta, lampada accesa, e quando viene sonno si contano le strade. Se una notte non ce la fa "
            "piu', salga a dirmelo. La parola la conosco. Non gliel'ho detta prima perche' mi vergognavo di sperare.",
            "Back straight, lamp lit, and when sleep comes you count the streets. If one night you cannot go on, come "
            "up and tell me. I know the word. I did not tell you before because I was ashamed of hoping."),
                se=_andata("sedia"), sempre=True),
        Battuta((), T(
            "Non riesco a stare seduto. Appena mi siedo conto le strade di Arkham, e me ne avanza una. Ieri non c'era. "
            "L'ha sentita anche lei, stanotte, quella voce che ci chiamava tutti con il nome giusto?",
            "I cannot sit still. As soon as I sit down I count the streets of Arkham, and there is one too many. It "
            "was not there yesterday. Did you hear it too, last night, the voice that was calling us all by our right "
            "names?"),
                se=_andata("verita"), sempre=True),
        Battuta((), T(
            "...ancora una notte. Una notte la faccio.",
            "...one more night. I can do one more night."), se=_andata("bugia"), sempre=True),
        Battuta((), T(
            "Sono sveglio. Sono sveglio. Sono sveglio.",
            "I am awake. I am awake. I am awake."), sempre=True),
    ],
    TILDA: [
        Battuta(("sveglio", "svegliarsi", "svegli", "compagnia", "perche", "perché", "cavallo", "festa", "wake",
                 "awake", "company", "why", "horse", "party"), T(
            "E lasciarlo solo? E' trentacinque anni che quel ragazzo sta su una sedia. Due settimane fa ha chiuso gli "
            "occhi, un momento, e quello che c'e' nel letto si e' girato. Di sopra sono cadute tutte le fotografie. "
            "Cosi' scendiamo a fargli compagnia, vivi e morti: gli raccontiamo i mariti, i cavalli, le strade. E' una "
            "bella fatica. Ma si ride.",
            "And leave him all alone? That boy has been sitting on a chair for thirty-five years. Two weeks ago he "
            "closed his eyes, just for a moment, and what is in the bed turned over. Upstairs all the photographs "
            "fell. So we come down to keep him company, the living and the dead: we tell him about husbands, horses, "
            "streets. It is hard work. But we do laugh."), "compagnia"),
        Battuta(("nove", "lui", "silas", "wren", "letto", "nine", "him", "he", "bed"), T(
            "Seduto, come sempre. Gli parli, gli parli molto: gli fa bene. E non guardi troppo il letto. Il letto se "
            "ne accorge.",
            "Sitting down, as always. Talk to him, talk a great deal: it does him good. And do not look at the bed too "
            "much. The bed notices.")),
        Battuta(("cambio", "turno", "turni", "stendersi", "riposo", "riposare", "aiuto", "sedia", "parola", "consegna",
                 "relief", "shift", "shifts", "turn", "rest", "help", "chair", "word", "orders"), T(
            "Glielo diciamo da una vita: vada a stendersi, ci stiamo noi. \"Grazie, signorina\", e non si muove. Siamo "
            "in trecento, con tutta la notte davanti, e non ce n'e' uno che sappia dirglielo nel modo giusto.",
            "We have been telling him for a lifetime: go and lie down, we will sit here. \"Thank you, miss\", and he "
            "does not move. There are three hundred of us, with the whole night ahead, and not one who knows the right "
            "way to say it.")),
        Battuta(("porte", "porta", "nomi", "nome", "matita", "targhette", "doors", "door", "names", "name",
                 "pencil"), T(
            "Chi ha dormito qui una volta ha la sua porta, e puo' andarsene quando vuole. Fuori c'e' una bella strada. "
            "Pero' si resta: come si fa? La sua e' a matita, l'ha visto? A matita vuol dire che non e' un obbligo.",
            "Whoever has slept here once has a door of their own, and can leave whenever they like. There is a fine "
            "road outside. But we stay: how could we not? Yours is in pencil, did you see? Pencil means that you do "
            "not have to.")),
        Battuta((), T(
            "Visite! Faccia piano. Sono Tilda, stanza tre. Di sopra ho novantun anni e un'anca che predice la pioggia; "
            "qui ne ho diciannove. Se vuole sapere perche' non mi |wsveglio|n, me lo chieda camminando. Se cerca lui, "
            "e' nella |wnove|n.",
            "Visitors! Walk softly. I am Tilda, room three. Upstairs I am ninety-one, with a hip that forecasts the "
            "rain; down here I am nineteen. If you want to know why I do not |wwake|n, ask me while we walk. If you "
            "are looking for him, he is in number |wnine|n.")),
    ],
    SILAS: [
        Battuta(("moglie", "ada", "sposa", "nona", "notte", "notti", "dottore", "wife", "ninth", "night", "nights",
                 "doctor"), T(
            "Ada. Ha trentun anni, e rideva di tutto. Si e' addormentata un giovedi' e non l'ha svegliata nessuno. "
            "Allora sono sceso a prenderla, e l'ho trovata qui, sotto quel |wlenzuolo|n. Non risponde, ma respira. "
            "Ogni tanto mi lascia la mano. E' fredda, e certe notti ha troppe dita. Dev'essere la febbre. La mia.",
            "Ada. She is thirty-one, and she used to laugh at everything. She fell asleep on a Thursday and no one "
            "could wake her. So I came down to fetch her, and I found her here, under that |wsheet|n. She does not "
            "answer, but she breathes. Now and then she lets me hold her hand. It is cold, and some nights it has too "
            "many fingers. It must be the fever. Mine."), "sposa"),
        Battuta(("muro", "voce", "giornale", "signora", "vicina", "cane", "wall", "voice", "newspaper", "lady",
                 "neighbor", "dog"), T(
            "Una signora anziana, credo. Legge il giornale tutte le sere, e non salta mai una riga. Stasera hanno "
            "perso un cane: Ammiraglio, si chiama. Ada ne vorrebbe uno. Quando si sveglia glielo dico. Mi tiene "
            "compagnia, quella voce. Non so perche', ma e' l'unica che mi fa venire voglia di tornare a casa.",
            "An elderly lady, I think. She reads the newspaper every evening, and she never skips a line. Tonight "
            "someone has lost a dog: Admiral, he is called. Ada would like one. I will tell her when she wakes up. It "
            "keeps me company, that voice. I do not know why, but it is the only one that makes me want to go "
            "home."), "vicina"),
        Battuta(("lenzuolo", "letto", "viso", "respiro", "sheet", "bed", "face", "breath"), T(
            "Non lo tiri su, la prego. Dice che la luce le da' noia. Cioe', non lo dice. Ma si capisce.",
            "Do not lift it, please. She says that the light bothers her. That is, she does not say it. But one can "
            "tell.")),
        Battuta(("cambio", "turno", "turni", "torre", "vedetta", "sedia", "posto", "casa", "consegna", "relief",
                 "shift", "shifts", "turn", "tower", "lookout", "chair", "post", "home", "orders"), T(
            "Alla torre il cambio saliva alle sei, con il caffe'. Qui si affacciano in tanti, tutti gentili, e mi "
            "dicono di andare a stendermi. Ma la gentilezza non e' una consegna.",
            "At the tower my relief came up at six, with the coffee. Here a great many people look in, all of them "
            "kind, and tell me to go and lie down. But kindness is not an order.")),
        Battuta(("sonno", "occhi", "occhiaie", "stanco", "lampada", "strade", "dormire", "sleep", "eyes", "tired",
                 "lamp", "streets"), T(
            "Schiena dritta, lampada accesa, e quando viene sonno si contano le strade. Derby, Church, College, "
            "Pickman... Me ne manca sempre una. Se chiudo gli occhi la sento girarsi, e fuori trema tutto.",
            "Back straight, lamp lit, and when sleep comes you count the streets. Derby, Church, College, Pickman... "
            "There is always one missing. If I close my eyes I hear her turn over, and everything outside shakes.")),
        Battuta((), T(
            "Parli, parli pure: mi fa un favore. Se sto zitto mi si chiudono gli |wocchi|n. Mia |wmoglie|n dorme. E' "
            "la nona notte, e il dottore dice che alla decima si decide. Se sente leggere, viene di la' dal |wmuro|n. "
            "Non da' noia. Anzi.",
            "Talk, please, do talk: you would be doing me a favor. If I am quiet my |weyes|n close. My |wwife|n is "
            "asleep. It is the ninth night, and the doctor says that the tenth will decide. If you hear someone "
            "reading, it comes from beyond the |wwall|n. It does not bother me. Quite the opposite.")),
    ],
    OSPEDALE: [
        Battuta(WREN, T(
            "Wren? Due cartelle, e nessuna delle due dice di che cosa fossero malati. Una e' chiusa. L'altra, per me, "
            "non l'hanno mai aperta davvero.",
            "Wren? Two charts, and neither of them says what they were sick with. One is closed. The other, if you ask "
            "me, was never really opened."), se=_finito),
        Battuta(WREN, T(
            "Wren... Ne ho due. Trentacinque anni fa ricoverano la moglie: Ada, nata Pruett, nove giorni di sonno. Il "
            "marito non si muove dalla sedia. La decima mattina lei apre gli occhi e chiede due uova. Lui dormiva. "
            "L'infermiera gli ha messo addosso una coperta, per non svegliarlo. E' la coperta che ha ancora adesso.",
            "Wren... I have two. Thirty-five years ago the wife is admitted: Ada, born Pruett, asleep for nine days. "
            "The husband does not leave the chair. On the tenth morning she opens her eyes and asks for two eggs. He "
            "was asleep. The nurse put a blanket over him, so as not to wake him. It is the blanket he still has now."),
                "ricovero", se=lambda s: s.aperto),
        Battuta((), T(
            "Se e' per |wWren|n, l'uomo che dorme alla Casa di Riposo: prima di arrivare la' stava qui.",
            "If this is about |wWren|n, the man asleep in the Home for the Elderly: before he went there, he was "
            "here."),
                se=lambda s: s.aperto and s.ha("cartella") and not s.ha("ricovero")),
    ],
    POMPIERI: [
        Battuta(WREN, T(
            "Wren. Sulla torre c'e' ancora il suo nome, inciso con l'unghia. Mi hanno detto com'e' andata. Stamattina "
            "la campana delle sei l'ho suonata io, anche se la torre e' chiusa da vent'anni.",
            "Wren. His name is still up on the tower, scratched with a fingernail. They told me how it went. This "
            "morning I rang the six o'clock bell myself, although the tower has been closed for twenty "
            "years."), se=_finito),
        Battuta(WREN, T(
            "Wren? Mio padre ci ha lavorato insieme. Undici anni di notti sulla torre, e una consegna sola: non si "
            "scende finche' non sale il cambio. Una volta, a gennaio, il cambio se lo sono scordato. E' rimasto su "
            "fino a mezzogiorno con i ghiaccioli ai baffi. Da sotto gli gridavano: \"Silas, va' a casa!\" Niente. "
            "Bisognava salire e dirgli la parola.",
            "Wren? My father worked with him. Eleven years of nights on the tower, and only one standing order: you do "
            "not come down until your relief comes up. Once, in January, they forgot to send the relief. He stayed up "
            "there until noon, with icicles in his mustache. They shouted from below: \"Silas, go home!\" Nothing. You "
            "had to climb up and say the word to him."), "consegna", se=lambda s: s.aperto),
        Battuta((), T(
            "Lo so, lei non viene per un incendio. Se e' per |wWren|n, si sieda: la storia e' vecchia ma e' buona.",
            "I know, you have not come about a fire. If this is about |wWren|n, sit down: it is an old story, but a "
            "good one."), se=lambda s: s.aperto and s.ha("cartella") and not s.ha("consegna")),
    ],
}


# ---------------------------------------------------------------------
# La scelta
# ---------------------------------------------------------------------
def _sa_abbastanza(stato):
    return stato.sa("attesa", "forma")


def _scelte(caso, personaggio, stato):
    """Le possibilita' davanti alla sedia, o None se non e' il momento."""
    if luogo_di(personaggio) != SOGNO_NOVE or not stato.aperto or not _sa_abbastanza(stato):
        return None
    testo = T(
        "La testa di Silas scende piano, e risale di scatto. Nel letto il lenzuolo si e' fermato, come chi tende "
        "l'orecchio. Non reggera' un'altra notte.\n"
        "  |wSCEGLI VERITA|n   gli dici che Ada si e' svegliata trentacinque anni fa, e lo lasci andare da lei\n"
        "  |wSCEGLI SEDIA|n   gli prendi il posto\n"
        "  |wSCEGLI BUGIA|n   gli dici che Ada sta per svegliarsi, e che basta ancora una notte",
        "Silas's head sinks slowly, and jerks up again. In the bed the sheet has gone still, like someone listening. "
        "He will not last another night.\n"
        "  |wCHOOSE TRUTH|n   tell him that Ada woke up thirty-five years ago, and let him go to her\n"
        "  |wCHOOSE CHAIR|n   take his place\n"
        "  |wCHOOSE LIE|n   tell him that Ada is about to wake up, and that one more night will do")
    if stato.sa("cambio"):
        testo += T(
            "\nOppure glielo dici come glielo dicevano sulla torre. Se sai qual e' la parola, |wSCEGLI <parola>|n.",
            "\nOr you tell him the way they used to tell him on the tower. If you know the word, |wCHOOSE <word>|n.")
    return testo


FINALE_CAMBIO = T(
    "\n\"Cambio\", dici, con la voce di chi ha appena salito tutte le scale. Silas gira la testa. Nel corridoio si "
    "affacciano le lampade, una dopo l'altra, fin dove l'occhio non arriva. Tilda entra per prima, con un foglio a "
    "quadretti: trentacinque anni di turni, gia' scritti, mai consegnati. \"Da mezzanotte alle due, io. Poi Locke, che "
    "tanto non dorme.\" Silas guarda lei. Guarda la sedia. Si alza, e gli scricchiolano le ginocchia. \"Niente da "
    "segnalare\", dice. E' la formula. Tilda si siede. Sotto il lenzuolo qualcosa sospira, e resta dov'e'.\n"
    "Quando riapri gli occhi, li sta aprendo anche lui. Ci mette un minuto, e in quel minuto gli arrivano addosso "
    "trentacinque anni: i capelli, le mani, le rughe. Ada lo guarda invecchiare senza lasciargli la mano. \"Sei in "
    "ritardo\", dice. \"Aspettavo il cambio\", dice lui. Raccontalo all'infermiera, all'|wingresso|n.",
    "\n\"Relief\", you say, in the voice of someone who has just climbed all the stairs. Silas turns his head. In the "
    "hallway the lamps appear, one after another, farther than the eye can reach. Tilda comes in first, with a sheet "
    "of squared paper: thirty-five years of shifts, already written out, never delivered. \"Midnight to two, me. Then "
    "Locke, he never sleeps anyway.\" Silas looks at her. He looks at the chair. He gets up, and his knees creak. "
    "\"Nothing to report\", he says. It is the formula. Tilda sits down. Under the sheet something sighs, and stays "
    "where it is.\nWhen you open your eyes, he is opening his. It takes him a minute, and in that minute thirty-five "
    "years come down on him: the hair, the hands, the wrinkles. Ada watches him grow old without letting go of his "
    "hand. \"You are late\", she says. \"I was waiting for my relief\", he says. Tell the nurse, at the |wentrance|n.")
FINALE_SEDIA = T(
    "\n\"Ci sto io\", dici. Silas ti guarda a lungo, come si guarda chi monta per la prima volta. Ti insegna il "
    "mestiere in tre frasi: schiena dritta, lampada accesa, e quando viene sonno conta le strade. Poi si alza. La "
    "sedia e' ancora calda. Senti i suoi passi salire, settanta, sempre piu' in fretta, e in cima una donna che grida "
    "un nome. Sotto il lenzuolo qualcosa ti cerca la mano.\n"
    "Ti svegli, perche' ti e' concesso, finche' e' giorno. Nella stanza nove due persone piangono e ridono, e nessuna "
    "delle due ti vede: ed e' giusto cosi'. Nel vetro della finestra hai le occhiaie. Stanotte, appena chiuderai gli "
    "occhi, saprai dove andare. Raccontalo all'infermiera, all'|wingresso|n.",
    "\n\"I will sit here\", you say. Silas looks at you for a long time, the way you look at someone standing their "
    "first watch. He teaches you the trade in three sentences: back straight, lamp lit, and when sleep comes, count "
    "the streets. Then he gets up. The chair is still warm. You hear his steps going up, seventy of them, faster and "
    "faster, and at the top a woman crying out a name. Under the sheet something is feeling for your hand.\n"
    "You wake up, because you are allowed to, as long as there is daylight. In room nine two people are crying and "
    "laughing, and neither of them sees you: and that is as it should be. In the window pane there are dark circles "
    "under your eyes. Tonight, as soon as you close them, you will know where to go. Tell the nurse, at the "
    "|wentrance|n.")
FINALE_VERITA = T(
    "\nGli dici tutto: le due uova, i trentacinque anni, di chi e' la voce oltre il muro. Silas non chiede prove. "
    "Guarda il lenzuolo. \"E allora questa\", dice piano, \"chi e'?\" Nessuno dei due lo solleva. Si alza cosi' in "
    "fretta che la sedia cade, e i suoi passi fanno i gradini a tre a tre. Tu resti un momento in piu', quanto basta "
    "per vedere la lampada spegnersi, e il letto vuoto.\n"
    "Nella stanza nove Silas Wren ha gli occhi aperti, e Ada ripete il suo nome come una domanda. E' notte fonda, ma "
    "nelle camere sono tutti seduti sul letto, le mani in grembo, in ascolto. L'acqua nel bicchiere e' immobile. Ci "
    "metti un momento a capire perche' ti fa paura: non e' che abbia smesso di respirare. E' che non dorme piu'. "
    "Raccontalo all'infermiera, all'|wingresso|n.",
    "\nYou tell him everything: the two eggs, the thirty-five years, whose voice it is beyond the wall. Silas does not "
    "ask for proof. He looks at the sheet. \"Then this one\", he says softly, \"who is it?\" Neither of you lifts it. "
    "He gets up so fast that the chair falls over, and his steps take the stairs three at a time. You stay a moment "
    "longer, just long enough to see the lamp go out, and the bed empty.\n"
    "In room nine Silas Wren has his eyes open, and Ada is repeating his name like a question. It is the dead of "
    "night, but in every room they are sitting up in bed, hands in their laps, listening. The water in the glass is "
    "perfectly still. It takes you a moment to understand why that frightens you: it is not that it has stopped "
    "breathing. It is that it is no longer asleep. Tell the nurse, at the |wentrance|n.")
FINALE_BUGIA = T(
    "\n\"Sta per svegliarsi\", dici. \"Ancora una notte.\" Silas raddrizza la schiena. Ha l'aria di chi ha ricevuto un "
    "regalo. \"Una notte la faccio\", dice, e ripassa con l'unghia la nona tacca. Sotto il lenzuolo il respiro "
    "ricomincia, lungo, contento. Nel corridoio Tilda ti guarda passare e non ti offre la lampada.\n"
    "Quando apri gli occhi, Ada ha smesso di leggere. \"Sta bene?\" chiede. Dici di si'. \"Mi ha nominata?\" Dici di "
    "no: ti sembra la cosa piu' gentile. E' la seconda bugia della notte, e costa meno della prima. Raccontalo "
    "all'infermiera, all'|wingresso|n.",
    "\n\"She is about to wake up\", you say. \"One more night.\" Silas straightens his back. He looks like someone who "
    "has been given a present. \"I can do one more night\", he says, and goes over the ninth notch with his "
    "fingernail. Under the sheet the breathing starts again, long and content. In the hallway Tilda watches you go by, "
    "and does not offer you her lamp.\n"
    "When you open your eyes, Ada has stopped reading. \"Is he well?\" she asks. You say yes. \"Did he mention me?\" "
    "You say no: it seems the kindest thing. It is the second lie of the night, and it costs less than the first. Tell "
    "the nurse, at the |wentrance|n.")


def _scegli(caso, personaggio, stato, parole):
    """CHOOSE <...> davanti alla sedia."""
    parole = set(parole)
    if CAMBIO & parole and not stato.sa("insieme"):
        personaggio.msg(T(
            "\"Cambio\", dici. Silas si alza a meta', di scatto, e guarda la porta. Poi guarda te. \"E chi monta?\" "
            "chiede. Non sai che cosa rispondere: non hai ancora capito chi sia tutta quella gente nel corridoio, e "
            "che cosa ci faccia. Si rimette seduto, piano.",
            "\"Relief\", you say. Silas half rises, with a start, and looks at the door. Then he looks at you. \"And "
            "who is taking over?\" he asks. You do not know what to answer: you have not yet understood who all those "
            "people in the hallway are, and what they are doing there. He sits down again, slowly."))
        return
    if CAMBIO & parole:
        finale, testo = "cambio", FINALE_CAMBIO  # non tradurre
    elif {"sedia", "posto", "chair", "place", "seat"} & parole:
        finale, testo = "sedia", FINALE_SEDIA  # non tradurre
    elif {"verita", "verità", "truth"} & parole:
        finale, testo = "verita", FINALE_VERITA  # non tradurre
    elif {"bugia", "menzogna", "lie"} & parole:
        finale, testo = "bugia", FINALE_BUGIA  # non tradurre
    else:
        personaggio.msg(T(
            "Silas ascolta con educazione, ringrazia, e torna a guardare il letto. Non e' questo che gli serve.",
            "Silas listens politely, thanks you, and goes back to watching the bed. This is not what he needs."))
        return
    from world.sanita import perdi_sanita

    caso.risolvi(personaggio, finale, orrore(testo))
    perdi_sanita(personaggio, SANITA_FINALE[finale])
    personaggio.db.alignment = max(-1000, min(1000, (personaggio.db.alignment or 0) + ALLINEAMENTO_FINALE[finale]))
    caso.sposta(personaggio, NOVE)


# ---------------------------------------------------------------------
# Aiuti: dal piu' urgente
# ---------------------------------------------------------------------
AIUTI = (
    (lambda s: s.fase == RITORNO, T(
        "L'infermiera aspetta di sapere com'e' andata: |wCHIEDI INFERMIERA|n, all'ingresso della Casa di Riposo.",
        "The nurse is waiting to hear how it went: |wASK NURSE|n, at the entrance of the Home for the Elderly.")),
    (lambda s: not s.ha("mormorio", "cartella", "bicchiere"), T(
        "Alla Casa di Riposo, in via Derby Est, non hai ancora guardato tutto. Nel corridoio c'e' un mormorio; nella "
        "stanza nove, una cartella e un bicchiere.",
        "You have not looked at everything in the Home for the Elderly, on East Derby Street. There is a murmur in the "
        "hallway; in room nine, a chart and a glass.")),
    (lambda s: not s.ha("insonnia", "giornale"), T(
        "La signora Pruett passa le notti nella stanza nove. |wCHIEDI PRUETT GIORNALE|n, e poi |wCHIEDI PRUETT "
        "SONNO|n.",
        "Mrs. Pruett spends her nights in room nine. |wASK PRUETT NEWSPAPER|n, and then |wASK PRUETT SLEEP|n.")),
    (lambda s: not s.ha("ricovero"), T(
        "Prima della Casa di Riposo, l'uomo della nove e' stato al Centro Medico, in via West Sud: |wCHIEDI INFERMIERA "
        "WREN|n.",
        "Before the Home, the man in room nine was at the Medical Center, on South West Street: |wASK NURSE WREN|n.")),
    (lambda s: not s.ha("consegna"), T(
        "Silas Wren faceva la vedetta. Alla caserma dei vigili del fuoco, in via Garrison Sud, se lo ricordano: "
        "|wCHIEDI VIGILE WREN|n.",
        "Silas Wren was a lookout. They remember him at the fire station, on South Garrison Street: |wASK FIREFIGHTER "
        "WREN|n.")),
    (lambda s: not s.dati.get("discese"), T(
        "Da svegli si vede solo meta' della casa. Nella stanza nove, ai piedi del letto: |wSOGNA|n. Per tornare: "
        "|wSVEGLIATI|n.",
        "Awake, you only see half of the house. In room nine, at the foot of the bed: |wDREAM|n. To come back: "
        "|wWAKE|n.")),
    (lambda s: not s.ha("porte", "compagnia"), T(
        "Di la', nel corridoio, guarda le porte, e chiedi a Tilda perche' non si sveglia: |wCHIEDI TILDA COMPAGNIA|n.",
        "Down there, in the hallway, look at the doors, and ask Tilda why she does not wake up: |wASK TILDA "
        "COMPANY|n.")),
    (lambda s: not s.ha("sposa", "vicina", "respiro"), T(
        "Di la', nella stanza nove: |wCHIEDI SILAS MOGLIE|n, |wCHIEDI SILAS MURO|n e |wGUARDA LENZUOLO|n.",
        "Down there, in room nine: |wASK SILAS WIFE|n, |wASK SILAS WALL|n and |wLOOK SHEET|n.")),
    (lambda s: not s.sa("attesa"), T(
        "Silas veglia la moglie. Ma che fine ha fatto Ada Wren, da questa parte? Collega quello che dice lui a quello "
        "che dicono le carte.",
        "Silas is watching over his wife. But what became of Ada Wren, on this side? Combine what he says with what "
        "the papers say.")),
    (lambda s: not s.sa("forma"), T(
        "C'e' qualcosa che succede ogni nove minuti da tutte e due le parti.",
        "There is something that happens every nine minutes on both sides.")),
    (lambda s: not s.sa("insieme"), T(
        "Gli ospiti che non si svegliano parlano fra loro. Collega quello che dicono di sopra a quello che fanno di "
        "sotto.",
        "The residents who will not wake talk to each other. Combine what they say up here with what they do down "
        "there.")),
    (lambda s: not s.sa("muro"), T(
        "Una signora legge, e qualcuno ascolta. Il cane ha lo stesso nome da tutte e due le parti.",
        "A lady reads, and someone listens. The dog has the same name on both sides.")),
    (lambda s: not s.sa("cambio"), T(
        "Silas e' una vedetta, e una vedetta ha una consegna. Chiediti che cosa c'entri con chi gli fa compagnia.",
        "Silas is a lookout, and a lookout has his orders. Ask yourself what they have to do with those who keep him "
        "company.")),
    (lambda s: True, T(
        "Di la', nella stanza nove, puoi |wSCEGLIERE|n. Tre strade si vedono. La quarta e' una parola: quella che il "
        "vigile del fuoco non ti ha detto, ma quasi.",
        "Down there, in room nine, you can |wCHOOSE|n. Three ways are in plain sight. The fourth is a word: the one "
        "the firefighter did not tell you, or almost.")),
)

FINALI = {
    "cambio": T("Caso risolto: Silas Wren ha avuto il cambio, ed e' tornato a casa. Di la' si veglia a turno. Il "
                "giovedi', se ti va, tocca a te: e' scritto a matita.",
                "Case solved: Silas Wren was relieved, and went home. Down there they keep watch in shifts. Thursdays, "
                "if you feel like it, are yours: it is written in pencil."),
    "sedia": T("Caso risolto: Silas Wren e' tornato a casa. La sedia, di notte, e' tua.",
               "Case solved: Silas Wren went home. At night, the chair is yours."),
    "verita": T("Caso chiuso: Silas Wren si e' svegliato. Non e' stato il solo.",
                "Case closed: Silas Wren woke up. He was not the only one."),
    "bugia": T("Caso chiuso con una bugia: Silas Wren veglia ancora, ed e' ancora la nona notte.",
               "Case closed with a lie: Silas Wren is still keeping watch, and it is still the ninth night."),
}

CASO = Caso(
    id=ID,
    id_en="the_sleeper",  # non tradurre
    titolo=T("Il dormiente", "The Sleeper"),
    deed="deed_20004",
    inizio=T("Per cominciare: |wCHIEDI INFERMIERA|n, alla Casa di Riposo di Arkham, via Derby Est.",
             "To begin: |wASK NURSE|n, at the Arkham Home for the Elderly, East Derby Street."),
    stanze=STANZE, uscite=USCITE, abitanti=ABITANTI, indizi=INDIZI, deduzioni=DEDUZIONI, dettagli=DETTAGLI,
    battute=BATTUTE, aiuti=AIUTI, finali=FINALI, scelte=_scelte, scegli=_scegli, mancato=_mancato,
    sogno=Sogno(da=NOVE, a=SOGNO_CORRIDOIO, discesa=_discesa, risveglio=_risveglio),
    xp=400, oro=200, practice=4,
)
