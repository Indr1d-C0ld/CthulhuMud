"""
Il necrologio di domani (22 dicembre 2026), il primo caso del motore delle
indagini (world/indagini/motore.py). Storia ORIGINALE del porting.

ATTENZIONE: da qui in giu' c'e' tutta la soluzione.

All'Osservatore di Arkham arrivano necrologi esatti, un giorno prima della
morte. Quattro persone sono gia' morte; il quinto necrologio e' quello del
giocatore. La verita', in quattro nessi:

- mani:   i necrologi li scrivono le vittime stesse, nel sonno;
- piombo: i caratteri della tipografia sono fusi dalla bara di piombo di uno
          stampatore impiccato nel 1793;
- ora:    i necrologi non prevedono la morte: la danno, quando si stampano;
- nome:   ogni necrologio ha una lettera capovolta, e in ordine di morte
          fanno C-R-E-W-E, il nome che la citta' aveva cancellato.

Basta "ora" per poter scegliere. I finali:

- nome:    si compone il necrologio di Crewe, nel suo stesso piombo. E' il
           migliore, e il solo che il gioco non suggerisce: bisogna scrivere
           il nome;
- fusione: si fondono i caratteri. Crewe e' fermato, ma con il piombo se ne
           va anche il ricordo dei quattro morti;
- scambio: si mette un altro nome al posto del proprio.
"""

from world.colori import orrore
from world.indagini.motore import (
    CONCLUSO, NON_INIZIATO, RITORNO, Battuta, Caso, Deduzione, Dettaglio, Indizio, Stanza, Uscita, luogo_di,
)
from world.lingua import T

GIORNALE = "building_arkham_observer"
POSTA = "building_post_office"
OSPEDALE = "building_medical_center"
CIMITERO = "building_olde_towne_cemetery"
STORIA = "building_historical_society"
PENSIONE = "building_dombrowski_boarding"
TIPOGRAFIA = "caso_tipografia"
FOSSA = "caso_fossa"
STANZA_REED = "caso_stanza_reed"

NOME_DELLO_STAMPATORE = "crewe"  # non tradurre
SANITA_FINALE = {"nome": 2, "fusione": 4, "scambio": 6}  # non tradurre
ALLINEAMENTO_FINALE = {"nome": 50, "fusione": 0, "scambio": -150}  # non tradurre
SOGLIA_ISTRUZIONE = 30
SOGLIA_OCCULTISMO = 20


# ---------------------------------------------------------------------
# Luoghi
# ---------------------------------------------------------------------
STANZE = {
    TIPOGRAFIA: Stanza(
        T("La tipografia dell'Osservatore", "The Observer's Composing Room"),
        T("Un seminterrato basso, senza finestre, che sa d'inchiostro e di metallo caldo. "
          "Le casse dei |wcaratteri|n coprono una parete; di fronte aspetta la rotativa, "
          "con una |wbozza|n gia' appuntata al telaio e il |wregistro|n delle tirature appeso "
          "a uno spago. In un angolo borbotta il |wcrogiolo|n del piombo.",
          "A low, windowless basement that smells of ink and hot metal. The cases of "
          "|wtype|n cover one wall; opposite them the press is waiting, with a |wproof|n "
          "already pinned to its frame and the pressroom |wlogbook|n hanging from a "
          "string. In a corner the lead |wcrucible|n mutters to itself.")),
    FOSSA: Stanza(
        T("La fossa dello stampatore", "The Printer's Grave"),
        T("L'angolo piu' vecchio del cimitero, oltre una siepe che nessuno pota. Una "
          "|wfossa|n lunga e stretta e' rimasta aperta, le pareti ancora segnate dalle "
          "vanghe. La |wlapide|n e' stesa di fianco, a faccia in su, come se qualcuno "
          "avesse voluto leggerla con comodo.",
          "The oldest corner of the cemetery, past a hedge that no one trims. A long, "
          "narrow |wpit|n has been left open, its sides still scored by the spades. The "
          "|wheadstone|n lies beside it, face up, as if someone had wanted to read it at "
          "leisure.")),
    STANZA_REED: Stanza(
        T("La stanza di Tobias Reed", "Tobias Reed's Room"),
        T("Una camera da facchino: un letto, un catino, una finestra sui tetti. Le "
          "|wlenzuola|n sono macchiate di nero. Sullo |wscrittoio|n, che nessuno si "
          "aspetterebbe qui, c'e' una |wcartasuga|n usata una volta sola.",
          "A porter's room: a bed, a washbasin, a window over the rooftops. The |wsheets|n "
          "are stained black. On the writing |wdesk|n, the last thing you would expect "
          "here, lies a |wblotter|n that has been used only once.")),
}

USCITE = (
    Uscita(GIORNALE, "tipografia", "composing room", ("composing", "basement"), TIPOGRAFIA, "tipografia",  # non tradurre
           T("Una porta con scritto VIETATO L'INGRESSO. Il giornalista ti guarda: forse basta "
             "|wchiedere|n.",
             "A door marked NO ADMITTANCE. The reporter is watching you: perhaps you only need "
             "to |wask|n.")),
    Uscita(TIPOGRAFIA, "redazione", "newsroom", (), GIORNALE),  # non tradurre
    Uscita(CIMITERO, "siepe", "hedge", (), FOSSA, "fossa",  # non tradurre
           T("Il custode si schiarisce la voce: \"Di la' non si va, senza un motivo.\" Forse, "
             "se glielo |wchiedi|n...",
             "The caretaker clears his throat: \"No one goes back there without a reason.\" "
             "Perhaps if you |wask|n him...")),
    Uscita(FOSSA, "cimitero", "cemetery", ("graveyard",), CIMITERO),  # non tradurre
    Uscita(PENSIONE, "scale", "stairs", ("upstairs",), STANZA_REED, "stanza",  # non tradurre
           T("La signora Dombrowski ti sbarra il passo: di sopra ci vanno solo i pensionanti. "
             "Forse, se le |wchiedi|n di uno di loro...",
             "Mrs. Dombrowski bars your way: only lodgers go upstairs. Perhaps if you |wask|n "
             "her about one of them...")),
    Uscita(STANZA_REED, "pensione", "boarding house", ("downstairs",), PENSIONE),  # non tradurre
)


# ---------------------------------------------------------------------
# Indizi e deduzioni
# ---------------------------------------------------------------------
INDIZI = {
    "necrologi": Indizio(
        ("necrologi", "necrologio"), ("obituaries", "obituary"),
        T("Quattro necrologi esatti, arrivati ciascuno un giorno prima della morte: Abigail Thorne, "
          "Enoch Pell, Martha Quill, Tobias Reed. Il quinto porta il tuo nome.",
          "Four accurate obituaries, each delivered a day before the death: Abigail Thorne, Enoch "
          "Pell, Martha Quill, Tobias Reed. The fifth bears your name.")),
    "refusi": Indizio(
        ("refusi", "refuso", "lettere"), ("misprints", "misprint", "letters"),
        T("In ogni necrologio stampato c'e' una lettera capovolta. Thorne: C. Pell: R. Quill: E. "
          "Reed: W.",
          "Every printed obituary has one letter set upside down. Thorne: C. Pell: R. Quill: E. "
          "Reed: W.")),
    "mittente": Indizio(
        ("mittente",), ("sender",),
        T("L'impiegato delle poste ha visto chi ha portato l'ultima busta: Tobias Reed in persona, "
          "di notte, in camicia, con gli occhi chiusi.",
          "The postal clerk saw who brought the last envelope: Tobias Reed himself, at night, in "
          "his shirt, with his eyes closed.")),
    "cartasuga": Indizio(
        ("cartasuga",), ("blotter",),
        T("La cartasuga di Reed, letta allo specchio, e' il suo necrologio. Nella sua calligrafia.",
          "Reed's blotter, read in the mirror, is his own obituary. In his own handwriting.")),
    "dita": Indizio(
        ("dita",), ("fingers",),
        T("Tutti e quattro i morti avevano le dita nere di piombo, come chi compone a mano.",
          "All four of the dead had fingers black with lead, like someone who sets type by hand.")),
    "orario": Indizio(
        ("orario", "ora"), ("time", "hour"),
        T("Sono morti tutti e quattro alle quattro e dieci del mattino. Al minuto.",
          "All four of them died at ten past four in the morning. To the minute.")),
    "bara": Indizio(
        ("bara",), ("coffin",),
        T("Quando hanno spostato la tomba, la bara di piombo era vuota. L'hanno venduta a peso, "
          "come rottame.",
          "When the grave was moved, the lead coffin was empty. They sold it by weight, for scrap.")),
    "lapide": Indizio(
        ("lapide",), ("headstone",),
        T("La lapide di uno stampatore, 1793. Il nome e' stato scalpellato via con cura: restava "
          "posto per cinque lettere.",
          "A printer's headstone, 1793. The name has been carefully chiseled away: there was room "
          "for five letters.")),
    "caratteri": Indizio(
        ("caratteri", "piombo"), ("type", "lead"),
        T("I caratteri nuovi dell'Osservatore, comprati in ottobre, sono di piombo di recupero. Sono "
          "tiepidi al tatto.",
          "The Observer's new type, bought in October, is cast from salvaged lead. It is warm to "
          "the touch.")),
    "registro": Indizio(
        ("registro", "tirature"), ("logbook", "log"),
        T("La rotativa parte ogni notte alla stessa ora: le quattro e dieci.",
          "The press starts at the same time every night: ten past four.")),
    "bozza": Indizio(
        ("bozza",), ("proof",),
        T("La bozza del tuo necrologio. La lettera capovolta e' una E, e la busta l'hai scritta tu.",
          "The proof of your obituary. The upside-down letter is an E, and the envelope is in your "
          "own hand.")),
    "stampatore": Indizio(
        ("stampatore", "crewe"), ("printer", "crewe"),
        T("Obadiah Crewe stampava annunci di morte prima delle morti. L'hanno impiccato, e hanno "
          "cancellato il suo nome perche' nessuno potesse mai comporlo.",
          "Obadiah Crewe printed death notices before the deaths. They hanged him, and erased his "
          "name so that no one could ever set it in type.")),
}

DEDUZIONI = {
    "mani": Deduzione(
        (("cartasuga", "dita"), ("mittente", "dita"), ("mittente", "cartasuga")),
        T("Le dita nere, la cartasuga, l'uomo che cammina a occhi chiusi. Nessuno manda quei "
          "necrologi: li scrivono i morti. Ciascuno il suo, la notte prima, dormendo. Qualcuno "
          "ha bisogno delle loro mani.",
          "The black fingers, the blotter, the man walking with his eyes closed. No one is "
          "sending those obituaries: the dead write them. Each their own, the night before, "
          "asleep. Someone needs their hands."),
        T("I necrologi li hanno scritti le vittime, nel sonno.",
          "The victims wrote the obituaries themselves, in their sleep.")),
    "piombo": Deduzione(
        (("bara", "caratteri"), ("lapide", "caratteri"), ("stampatore", "caratteri")),
        T("Una bara di piombo venduta a peso. Una cassa di caratteri di piombo comprata a peso. Il "
          "giornale stampa ogni notte con quello che restava di un morto.",
          "A lead coffin sold by weight. A case of lead type bought by weight. Every night the "
          "newspaper prints with what was left of a dead man."),
        T("I caratteri della tipografia sono fusi dalla bara dello stampatore.",
          "The composing room's type was cast from the printer's coffin.")),
    "ora": Deduzione(
        (("orario", "registro"),),
        T("Le quattro e dieci. Non muoiono e poi il giornale lo stampa: il giornale lo stampa, e "
          "muoiono. Quei necrologi non prevedono niente. Danno ordini.",
          "Ten past four. They do not die and then the paper prints it: the paper prints it, and "
          "they die. Those obituaries predict nothing. They give orders."),
        T("Cio' che si stampa con quei caratteri diventa vero. Finche' la rotativa e' ferma, il "
          "tuo necrologio e' solo carta. In tipografia puoi |wSCEGLIERE|n che cosa farne.",
          "Whatever is printed with that type comes true. As long as the press stands still, your "
          "obituary is only paper. In the composing room you can |wCHOOSE|n what to do with it.")),
    "nome": Deduzione(
        (("refusi", "bozza"), ("refusi", "lapide")),
        T("Le lettere capovolte non sono errori. In ordine di morte sono una parola che si sta "
          "scrivendo da sola, una lettera per ogni funerale: cinque in tutto. Una firma. La quinta "
          "sei tu.",
          "The upside-down letters are not mistakes. In order of death they are a word writing "
          "itself, one letter for every funeral: five in all. A signature. The fifth is you."),
        T("Le lettere capovolte, in ordine di morte, compongono un cognome di cinque lettere. "
          "Qualcuno in citta' conserva i nomi vecchi.",
          "The upside-down letters, in order of death, spell a surname of five letters. Someone in "
          "town keeps the old names.")),
}


# ---------------------------------------------------------------------
# Dettagli da guardare
# ---------------------------------------------------------------------
def _bozza(personaggio):
    return T(
        "\"Questa notte Arkham ha perduto {nome}, che faceva troppe domande. Ne danno il triste "
        "annuncio quelli che verranno dopo.\" E' ancora umida. Una lettera e' capovolta: la |wE|n "
        "di \"domande\". Appuntata sotto c'e' la busta in cui e' arrivato il testo. Conosci quella "
        "calligrafia. E' la tua.",
        "\"Tonight Arkham lost {nome}, who asked too many questions. The sad news is announced by "
        "those who will come after.\" It is still wet. One letter is upside down: the |wE|n in "
        "\"questions\". Pinned beneath it is the envelope the text came in. You know that "
        "handwriting. It is yours.").format(nome=personaggio.key)


def _caratteri(personaggio):
    testo = T(
        "Il piombo dovrebbe essere freddo: questo e' tiepido, come una mano. Sulla cassa c'e' "
        "ancora il cartellino del robivecchi: \"ottobre, piombo di recupero, a peso\".",
        "Lead should be cold: this is warm, like a hand. The case still carries the junk dealer's "
        "tag: \"October, salvaged lead, by weight\".")
    if personaggio.skill_rating("occult") >= SOGLIA_OCCULTISMO:
        testo += T(
            " |g(Occultismo)|n Sai di che cosa e' fatto il piombo che resta caldo: di qualcosa che ci ha "
            "dormito dentro. E un nome composto nel piombo di un morto lega chi lo porta, vivo o no.",
            " |g(Occult)|n You know what lead that stays warm is made of: of something that has slept in "
            "it. And a name set in a dead man's lead binds whoever bears it, living or not.")
    return testo


DETTAGLI = {
    GIORNALE: [
        Dettaglio(("necrologi", "necrologio", "ritagli", "refusi", "bacheca"),
                  ("obituaries", "obituary", "clippings", "misprints", "board"), T(
            "Quattro ritagli in fila, con la data di stampa e quella di arrivo. Qualcuno ha "
            "cerchiato in rosso una lettera capovolta in ognuno: la |wC|n per la vedova Thorne, la |wR|n per "
            "Pell l'orologiaio, la |wE|n per la maestra Quill, la |wW|n per Reed. Accanto, a matita: "
            "\"chi corregge le bozze?!\"",
            "Four clippings in a row, with the date of printing and the date of arrival. In each, "
            "someone has circled in red a letter set upside down: the |wC|n for the widow Thorne, the |wR|n "
            "for Pell the watchmaker, the |wE|n for Miss Quill the schoolteacher, the |wW|n for Reed. Beside "
            "them, in pencil: \"who is reading the proofs?!\""), "refusi"),
        Dettaglio(("buste", "busta"), ("envelopes", "envelope"), T(
            "Buste da pochi soldi, comprate allo sportello. Il francobollo c'e', il timbro no: chi le "
            "ha portate le ha lasciate all'ufficio postale di persona, fuori orario.",
            "Cheap envelopes, bought over the counter. They have a stamp but no postmark: whoever "
            "brought them left them at the post office in person, after hours.")),
    ],
    TIPOGRAFIA: [
        Dettaglio(("bozza", "busta", "telaio"), ("proof", "envelope", "frame"), _bozza, "bozza"),
        Dettaglio(("caratteri", "casse", "cassa", "piombo", "cartellino"),
                  ("type", "cases", "case", "lead", "tag"), _caratteri, "caratteri"),
        Dettaglio(("registro", "tirature"), ("logbook", "log"), T(
            "Una riga per notte, sempre la stessa grafia: \"in macchina ore 4.10\". Non un ritardo, non "
            "un guasto. A ottobre, accanto alla prima riga con i caratteri nuovi, il capo macchinista "
            "ha scritto: \"parte da sola\".",
            "One line a night, always in the same hand: \"on press 4:10\". Never a delay, never a "
            "breakdown. In October, next to the first line with the new type, the pressman wrote: \"it "
            "starts by itself\"."), "registro"),
        Dettaglio(("crogiolo",), ("crucible",), T(
            "Serve a rifondere i caratteri consumati. E' acceso, ed e' abbastanza grande per tutte le "
            "casse.",
            "It is for melting down worn type. It is lit, and large enough for every case in the "
            "room.")),
        Dettaglio(("rotativa", "macchina"), ("press", "machine"), T(
            "Ferma, per adesso. Hai l'impressione che stia trattenendo il fiato.",
            "Still, for now. You have the feeling that it is holding its breath.")),
    ],
    FOSSA: [
        Dettaglio(("lapide", "nome"), ("headstone", "stone", "name"), T(
            "\"...stampatore in questa citta'. 1793.\" Il nome non l'ha mangiato il tempo: l'hanno tolto "
            "con lo scalpello, lettera per lettera, senza toccare il resto. A misurarlo con le dita, "
            "erano cinque.",
            "\"...printer in this town. 1793.\" Time did not eat the name: it was taken off with a "
            "chisel, letter by letter, leaving the rest untouched. Measured with your fingers, there "
            "were five."), "lapide"),
        Dettaglio(("fossa", "pareti", "vanghe"), ("pit", "sides", "spades", "grave"), T(
            "Troppo stretta per una bara di legno: questa era di metallo, cucita addosso al morto. Sul "
            "fondo la terra conserva l'impronta, comprese le mani. Le mani premevano verso l'alto.",
            "Too narrow for a wooden coffin: this one was metal, fitted tight around the dead man. At "
            "the bottom the earth still holds its print, hands included. The hands were pushing "
            "upward.")),
    ],
    STANZA_REED: [
        Dettaglio(("cartasuga",), ("blotter",), T(
            "La accosti allo specchio sopra il catino e le parole si raddrizzano: \"Questa notte Arkham "
            "ha perduto Tobias Reed\". E' la stessa scrittura della lista della spesa inchiodata al "
            "muro. L'ha scritto lui, e la data e' quella della sera prima.",
            "You hold it up to the mirror over the washbasin and the words turn the right way round: "
            "\"Tonight Arkham lost Tobias Reed\". It is the same hand as the shopping list nailed to the "
            "wall. He wrote it himself, and the date is the evening before."), "cartasuga"),
        Dettaglio(("lenzuola", "letto", "macchie"), ("sheets", "bed", "stains"), T(
            "Impronte di dita nere, a decine, come se Reed avesse cercato di pulirsi nel sonno. Non e' "
            "inchiostro: e' lucido, e pesa.",
            "Black fingerprints, dozens of them, as if Reed had tried to wipe his hands in his sleep. "
            "It is not ink: it shines, and it has weight.")),
        Dettaglio(("scrittoio",), ("desk",), T(
            "Penna, inchiostro e una busta di riserva. La signora Dombrowski dira' che Reed sapeva a "
            "malapena firmare.",
            "Pen, ink and a spare envelope. Mrs. Dombrowski will tell you that Reed could barely sign "
            "his name.")),
    ],
}


# ---------------------------------------------------------------------
# Chi risponde a che cosa
# ---------------------------------------------------------------------
def _aperto(stato):
    return stato.aperto


def _finale(*quali):
    return lambda stato: stato.fase == CONCLUSO and stato.finale in quali


def _apre(caso, personaggio, png):
    caso.inizia(personaggio)


def _chiude(caso, personaggio, png):
    caso.concludi(personaggio)


BATTUTE = {
    GIORNALE: [
        Battuta((), T(
            "Chiuda la porta. Lei crede alle coincidenze? Quattro volte, da ottobre, ci e' arrivato il "
            "necrologio di qualcuno che stava benissimo. Quattro volte l'abbiamo stampato per sbaglio, "
            "e quattro volte, al mattino, era vero. I ritagli sono in |wbacheca|n. Stasera ne e' "
            "arrivato un quinto. Mi dispiace. E' il suo.",
            "Close the door. Do you believe in coincidences? Four times since October we have been sent "
            "the obituary of someone in perfect health. Four times we printed it by mistake, and four "
            "times, by morning, it was true. The clippings are on the |wboard|n. Tonight a fifth one "
            "came. I am sorry. It is yours."),
                "necrologi", se=lambda s: s.fase == NON_INIZIATO, dopo=_apre),
        Battuta((), T(
            "Ha la faccia di chi e' tornato da un funerale. Il suo. Ho visto l'edizione di stamattina: "
            "in fondo alla pagina c'era un necrologio di centotrent'anni fa, e nessun altro. Non le "
            "chiedo come ha saputo quel nome. Lo tenga lei, e lo tenga spento.",
            "You look like someone back from a funeral. Your own. I saw this morning's edition: at the "
            "foot of the page there was an obituary a hundred and thirty years late, and no other. I "
            "will not ask how you learned that name. Keep it, and keep it out of the light."),
                se=lambda s: s.fase == RITORNO and s.finale == "nome", dopo=_chiude),
        Battuta((), T(
            "Le casse sono vuote e il giornale esce con due pagine in meno. Va bene cosi'. Solo una "
            "cosa: in bacheca ci sono quattro ritagli bianchi, e io non ricordo perche' li tenevo. Lei "
            "lo sa? No, non me lo dica. Ha gli occhi di chi lo sa.",
            "The cases are empty and the paper is two pages short. So be it. Just one thing: there are "
            "four blank clippings on the board, and I cannot remember why I kept them. Do you know? No, "
            "do not tell me. You have the eyes of someone who does."),
                se=lambda s: s.fase == RITORNO and s.finale == "fusione", dopo=_chiude),
        Battuta((), T(
            "Una notizia ce l'abbiamo, come si dice nel mestiere: Elias Norbury, via Lich, trovato alle quattro e "
            "dieci. Aveva il suo stesso numero di lettere, piu' o meno. Io non faccio domande. Ma da "
            "oggi, quando arriva una busta, la apro con lei nella stanza.",
            "Well, we have a story, as we say in the trade: Elias Norbury, Lich Street, found at ten past "
            "four. About as many letters as your own name, give or take. I ask no questions. But from "
            "now on, when an envelope comes, I open it with you in the room."),
                se=lambda s: s.fase == RITORNO and s.finale == "scambio", dopo=_chiude),
        Battuta((), T(
            "Da quando ha messo a posto quella faccenda, la rotativa ogni tanto si inceppa. Non sono mai "
            "stato cosi' contento di un guasto.",
            "Ever since you settled that business, the press jams now and then. I have never been so "
            "happy about a breakdown."), se=_finale("nome", "fusione")),
        Battuta((), T(
            "Norbury aveva due figlie. L'ho scritto io, il pezzo. Desidera altro?",
            "Norbury had two daughters. I wrote the piece myself. Will there be anything else?"),
                se=_finale("scambio")),
        Battuta(("tipografia", "rotativa", "caratteri", "stampa", "bozza", "composing", "press", "type",
                 "basement", "printing", "proof"), T(
            "Scenda pure, la porta e' aperta. Abbiamo caratteri nuovi da ottobre: un affare. La |wbozza|n "
            "della sua... insomma, quella pagina e' gia' sul telaio. Il capo macchinista si e' "
            "licenziato, quindi non tocchi niente.",
            "Go on down, the door is open. We have had new type since October: a bargain. The |wproof|n of "
            "your... well, that page is already on the frame. The pressman has quit, so do not touch "
            "anything."), segno="tipografia", se=_aperto),
        Battuta(("buste", "busta", "lettera", "lettere", "posta", "mittente", "envelopes", "envelope",
                 "letter", "letters", "post", "mail", "sender"), T(
            "Guardi le |wbuste|n: francobollo si', timbro no. All'ufficio postale, in via Church Ovest, "
            "sapranno chi le ha lasciate.",
            "Look at the |wenvelopes|n: a stamp, but no postmark. At the post office, on West Church "
            "Street, they must know who left them."), se=_aperto),
        Battuta(("thorne", "pell", "quill", "morti", "vittime", "vedova", "maestra", "orologiaio", "dead",
                 "victims", "widow", "teacher", "watchmaker"), T(
            "Una vedova, un orologiaio, una maestra e un facchino. Niente in comune, a parte l'obitorio "
            "del Centro Medico. L'ultimo, |wReed|n, stava alla pensione Dombrowski.",
            "A widow, a watchmaker, a schoolteacher and a porter. Nothing in common, except the morgue at "
            "the Medical Center. The last one, |wReed|n, lodged at Dombrowski's."), se=_aperto),
        Battuta(("reed", "tobias", "facchino", "porter"), T(
            "Facchino al porto. Pensione Dombrowski, via Pickman Est. La padrona non ha ancora "
            "riaffittato la stanza: dice che le lenzuola non tornano bianche.",
            "A dock porter. Dombrowski's, East Pickman Street. The landlady has not let the room again "
            "yet: she says the sheets will not come clean."), se=_aperto),
        Battuta((), T(
            "L'edizione non va in macchina finche' non me lo dice lei, ma non posso tenerla ferma per "
            "sempre. Posso dirle delle |wbuste|n, dei |wmorti|n, di |wReed|n, della |wtipografia|n.",
            "The edition will not go to press until you say so, but I cannot hold it forever. I can tell "
            "you about the |wenvelopes|n, the |wdead|n, |wReed|n, the |wpress|n."), se=_aperto),
    ],
    POSTA: [
        Battuta(("buste", "busta", "necrologio", "necrologi", "mittente", "giornale", "reed", "osservatore",
                 "envelopes", "envelope", "obituary", "obituaries", "sender", "newspaper", "observer"), T(
            "Quelle senza timbro. Le trovo sul bancone all'apertura. L'ultima volta mi sono fermato fino a "
            "tardi, per vedere. E' entrato Tobias Reed, quello del porto, in camicia da notte. Ha comprato "
            "la busta, ha pagato giusto, ha scritto l'indirizzo. Aveva gli occhi chiusi, dall'inizio "
            "alla fine.",
            "The ones with no postmark. I find them on the counter when we open. Last time I stayed late, "
            "to see. In came Tobias Reed, from the docks, in his nightshirt. He bought the envelope, paid "
            "the right money, wrote the address. His eyes were closed, from beginning to end."),
                "mittente", se=_aperto),
        Battuta((), T(
            "Se e' per quelle |wbuste|n dell'Osservatore, io ho solo fatto il mio lavoro.",
            "If this is about those |wenvelopes|n for the Observer, I was only doing my job."), se=_aperto),
    ],
    OSPEDALE: [
        Battuta(("dita", "mani", "nere", "piombo", "fingers", "hands", "black", "lead"), T(
            "Nere fino alla seconda falange. Il dottore ha scritto \"inchiostro\", ma l'inchiostro si lava. "
            "Quello era piombo: lo vedevo da ragazza, sulle mani di mio padre. Componeva a mano, al "
            "giornale.",
            "Black up to the second knuckle. The doctor wrote \"ink\", but ink washes off. That was lead: I "
            "used to see it as a girl, on my father's hands. He set type for the newspaper."),
                "dita", se=_aperto),
        Battuta(("ora", "orario", "quando", "orologio", "time", "hour", "when", "clock"), T(
            "Le quattro e dieci. Tutti e quattro. L'orologiaio, Pell, aveva in mano un orologio fermo a "
            "quel minuto. Ho pensato: almeno lui lo sapeva.",
            "Ten past four. All four of them. The watchmaker, Pell, was holding a watch stopped at that "
            "very minute. I thought: at least he knew."), "orario", se=_aperto),
        Battuta(("morti", "vittime", "thorne", "pell", "quill", "reed", "obitorio", "necrologi", "dead",
                 "victims", "morgue", "bodies", "obituaries"), T(
            "Li ho preparati io, tutti e quattro. Nessuna ferita, nessuna malattia. Due cose sole non "
            "tornavano: le |wdita|n, e l'|wora|n.",
            "I laid them out myself, all four. No wounds, no illness. Only two things did not add up: the "
            "|wfingers|n, and the |wtime|n."), se=_aperto),
        Battuta((), T(
            "Lei ha l'aria di stare bene. Ce l'avevano anche gli altri |wmorti|n dell'Osservatore.",
            "You do not look ill, but neither did the other |wdead|n from the Observer."), se=_aperto),
    ],
    CIMITERO: [
        Battuta((), T(
            "Stanotte, dietro la siepe, la fossa si e' chiusa da sola. Ci ho messo un fiore. Senza nome, "
            "naturalmente.",
            "Last night, behind the hedge, the pit closed by itself. I put a flower on it. No name, of "
            "course."), se=_finale("nome")),
        Battuta((), T(
            "Ho quattro lapidi nuove, laggiu', e sono lisce. Giurerei di averci letto qualcosa, la "
            "settimana scorsa.",
            "I have four new headstones over there, and they are blank. I could swear there was "
            "something written on them last week."), se=_finale("fusione")),
        Battuta((), T(
            "Norbury lo mettiamo in fondo a destra. E' venuta tanta gente. Solo lei non ha voluto "
            "avvicinarsi.",
            "We are putting Norbury at the far right. Many people came. You were the only one who did not "
            "come any closer."), se=_finale("scambio")),
        Battuta(("fossa", "siepe", "stampatore", "tomba", "1793", "lapide", "pit", "hedge", "printer", "grave",
                 "headstone", "tomb"), T(
            "Dietro la |wsiepe|n. Era uno stampatore, del 1793: altro non so, il nome gliel'hanno tolto. In "
            "settembre l'hanno aperta per farci passare un tubo. La |wbara|n l'ho vista io. Vada, vada a "
            "guardare: io da quella parte non poto piu'.",
            "Behind the |whedge|n. He was a printer, from 1793: that is all I know, they took his name off "
            "him. In September they opened it up to lay a pipe. I saw the |wcoffin|n myself. Go, go and look: I "
            "do not trim on that side any more."), segno="fossa", se=_aperto),
        Battuta(("bara", "piombo", "robivecchi", "coffin", "lead", "scrap", "junk"), T(
            "Di piombo, saldata tutt'intorno. L'hanno aperta e dentro non c'era niente, nemmeno polvere. Il "
            "comune l'ha venduta a peso a un robivecchi. Buon piombo, diceva. Ancora caldo.",
            "Lead, soldered all the way round. They opened it and there was nothing inside, not even dust. "
            "The town sold it by weight to a junk dealer. Good lead, he said. Still warm."), "bara", se=_aperto),
        Battuta(("thorne", "pell", "quill", "reed", "morti", "necrologi", "dead", "obituaries"), T(
            "I quattro dell'Osservatore? Li ho sotterrati io. Da quando hanno aperto quella |wfossa|n, "
            "dietro la siepe, non faccio altro.",
            "The four from the Observer? I buried them. Ever since they opened that |wpit|n, behind the "
            "hedge, I have done nothing else."), se=_aperto),
        Battuta((), T(
            "Quattro funerali da ottobre, e prima ancora quella |wfossa|n da spostare. Non mi piace quando "
            "ne esce uno e ne entrano quattro.",
            "Four funerals since October, and before that the |wpit|n they had me move. I do not like it "
            "when one comes out and four go in."), se=_aperto),
    ],
    PENSIONE: [
        Battuta(("reed", "tobias", "stanza", "camera", "scale", "facchino", "lenzuola", "room", "stairs",
                 "porter", "sheets", "lodger"), T(
            "Bravo ragazzo, pagava il lunedi'. Sapeva a malapena firmare, e l'ultima sera mi chiede penna e "
            "calamaio. Dormiva gia', capisce? Me li ha chiesti dormendo. Salga, salga: |wscale|n, prima "
            "porta.",
            "A good boy, he paid on Mondays. He could barely sign his name, and on his last evening he asks me "
            "for pen and ink. He was already asleep, you understand? He asked me in his sleep. Go on up: "
            "|wstairs|n, first door."), segno="stanza", se=_aperto),
        Battuta((), T(
            "Le stanze sono pulite. Tutte tranne quella di |wReed|n: quelle lenzuola non tornano bianche.",
            "The rooms are clean. All but |wReed|n's: those sheets will not come white again."), se=_aperto),
    ],
    STORIA: [
        Battuta((NOME_DELLO_STAMPATORE, "obadiah"), T(
            "Dove ha trovato quel nome? Obadiah Crewe. Stampava annunci di morte, e li stampava prima. Nel "
            "1793 lo impiccarono e lo chiusero nel suo stesso piombo. Poi tolsero il nome da ogni registro, "
            "perche' nessuno potesse piu' comporlo: credevano che un uomo cosi', se il suo nome fosse "
            "finito fra i morti, a stampa, sarebbe stato morto davvero. E avevano paura che toccasse a loro "
            "farlo.",
            "Where did you find that name? Obadiah Crewe. He printed death notices, and he printed them "
            "first. In 1793 they hanged him and sealed him in his own lead. Then they struck the name from "
            "every record, so that no one could ever set it in type: they believed that a man like that, if "
            "his name were ever printed among the dead, would be dead for good. And they were afraid of "
            "being the ones to do it."), "stampatore", se=_aperto),
        Battuta(("stampatore", "1793", "lapide", "tomba", "piombo", "nome", "nomi", "printer", "headstone", "grave",
                 "lead", "name", "names"), T(
            "Uno stampatore, impiccato. Le carte ci sono, ma il |wnome|n e' stato raschiato da tutte. Ho un "
            "indice dei cognomi estinti: |g(Istruzione)|n lei sa come si legge, vede? Comincia per C e ha "
            "cinque lettere. Me lo dica intero, e le trovo la pagina.",
            "A printer, hanged. The papers are here, but the |wname|n has been scraped off every one. I keep an "
            "index of extinct surnames: |g(Education)|n you know how to read one, you see? It begins with C and "
            "has five letters. Tell me the whole of it, and I will find you the page."),
                se=lambda s: s.aperto and s.abilita("education") >= SOGLIA_ISTRUZIONE),
        Battuta(("stampatore", "1793", "lapide", "tomba", "piombo", "nome", "nomi", "printer", "headstone", "grave",
                 "lead", "name", "names"), T(
            "Uno stampatore, impiccato. Le carte ci sono, ma il |wnome|n e' stato raschiato da tutte. Senza "
            "quello non posso cercare. Se lo scopre, venga a chiedermi di lui: |wCHIEDI ARCHIVISTA <nome>|n.",
            "A printer, hanged. The papers are here, but the |wname|n has been scraped off every one. Without it "
            "I cannot search. If you find it out, come and ask me about him: |wASK ARCHIVIST <name>|n."),
                se=_aperto),
        Battuta((), T(
            "Conservo i |wnomi|n vecchi della citta'. Alcuni sarebbe meglio non conservarli.",
            "I keep the old |wnames|n of the town. Some of them would be better not kept."), se=_aperto),
    ],
}


# ---------------------------------------------------------------------
# La scelta
# ---------------------------------------------------------------------
def _scelte(caso, personaggio, stato):
    """Le possibilita' davanti alla rotativa, o None se non e' il momento."""
    if luogo_di(personaggio) != TIPOGRAFIA or not stato.aperto or not stato.sa("ora"):
        return None
    testo = T(
        "La rotativa aspetta. Quello che metti sul telaio, stanotte, sara' vero.\n"
        "  |wSCEGLI SCAMBIO|n   togli il tuo nome e ne componi un altro, il primo che ti viene in mente",
        "The press is waiting. Whatever you put on the frame tonight will be true.\n"
        "  |wCHOOSE SWAP|n   take out your name and set another, the first that comes to mind")
    if stato.sa("piombo"):
        testo += T(
            "\n  |wSCEGLI FUSIONE|n   rovesci tutte le casse nel crogiolo: niente caratteri, niente ordini",
            "\n  |wCHOOSE MELT|n   tip every case into the crucible: no type, no orders")
    if stato.sa("nome") or stato.ha("stampatore"):
        testo += T(
            "\nE c'e' un'altra possibilita': un necrologio che in questa citta' nessuno ha mai osato "
            "comporre. Se sai di chi, |wSCEGLI <cognome>|n.",
            "\nAnd there is another way: an obituary that no one in this town has ever dared to set. If "
            "you know whose, |wCHOOSE <surname>|n.")
    return testo


FINALE_NOME = T(
    "\nComponi cinque lettere, una alla volta, tutte per il verso giusto. Il piombo si raffredda sotto le "
    "dita. Quando abbassi la leva la rotativa urla come un uomo, stampa una copia sola e si ferma: "
    "\"Obadiah Crewe, stampatore, e' morto\". E' vero da centotrent'anni. Adesso e' anche stampato. Il "
    "tuo necrologio, sul telaio, e' un foglio bianco. Torna in |wredazione|n.",
    "\nYou set five letters, one at a time, every one the right way up. The lead goes cold beneath your "
    "fingers. When you pull the lever the press screams like a man, prints a single copy and stops: "
    "\"Obadiah Crewe, printer, is dead\". It has been true for a hundred and thirty years. Now it is in "
    "print as well. Your obituary, on the frame, is a blank sheet. Go back to the |wnewsroom|n.")
FINALE_FUSIONE = T(
    "\nRovesci le casse una dopo l'altra. Il piombo non si scioglie: si dibatte. Per un attimo, sulla "
    "superficie, vedi due mani che cercano il bordo, poi e' solo metallo. Con lui se ne va tutto quello che ha "
    "stampato: provi a ricordare i nomi dei quattro morti, e al loro posto trovi un silenzio pulito. Il "
    "tuo necrologio e' cenere. Torna in |wredazione|n.",
    "\nYou tip in the cases one after another. The lead does not melt: it struggles. For a moment, on the "
    "surface, you see two hands groping for the rim, then it is only metal. Everything it ever printed goes "
    "with it: you try to remember the names of the four dead, and in their place you find a clean silence. "
    "Your obituary is ash. Go back to the |wnewsroom|n.")
FINALE_SCAMBIO = T(
    "\nTogli il tuo nome e ne componi un altro, senza pensarci. Le lettere scattano al loro posto da sole, "
    "come se aspettassero. Elias Norbury, via Lich. Non sai nemmeno se esiste. Alle quattro e dieci la "
    "rotativa parte, e adesso sai che esisteva. Dalla pila delle buste vuote ne manca una. Torna in "
    "|wredazione|n.",
    "\nYou take out your name and set another, without thinking. The letters snap into place by themselves, "
    "as if they had been waiting. Elias Norbury, Lich Street. You do not even know whether he exists. At ten "
    "past four the press starts, and now you know that he did. One envelope is missing from the empty pile. "
    "Go back to the |wnewsroom|n.")


def _scegli(caso, personaggio, stato, parole):
    """CHOOSE <...> davanti alla rotativa."""
    if NOME_DELLO_STAMPATORE in parole:
        finale, testo = "nome", FINALE_NOME  # non tradurre
    elif {"fusione", "fondi", "crogiolo", "melt", "crucible"} & set(parole) and stato.sa("piombo"):
        finale, testo = "fusione", FINALE_FUSIONE  # non tradurre
    elif {"scambio", "scambia", "swap"} & set(parole):
        finale, testo = "scambio", FINALE_SCAMBIO  # non tradurre
    else:
        personaggio.msg(T(
            "Provi a comporlo. Le lettere ti scivolano dalle dita e tornano nella cassa, una dopo l'altra. "
            "Non e' questo.",
            "You try to set it. The letters slip through your fingers and go back into the case, one after "
            "another. This is not it."))
        return
    from world.sanita import perdi_sanita

    caso.risolvi(personaggio, finale, orrore(testo))
    perdi_sanita(personaggio, SANITA_FINALE[finale])
    personaggio.db.alignment = max(-1000, min(1000, (personaggio.db.alignment or 0) + ALLINEAMENTO_FINALE[finale]))


# ---------------------------------------------------------------------
# Aiuti: dal piu' urgente
# ---------------------------------------------------------------------
AIUTI = (
    (lambda s: s.fase == RITORNO, T(
        "Il giornalista aspetta di sapere com'e' andata: |wCHIEDI GIORNALISTA|n, in redazione.",
        "The reporter is waiting to hear how it went: |wASK REPORTER|n, in the newsroom.")),
    (lambda s: not s.ha("refusi"), T(
        "Comincia dalla redazione dell'Osservatore, in via College Est: |wGUARDA BACHECA|n.",
        "Start with the Observer's newsroom, on East College Street: |wLOOK BOARD|n.")),
    (lambda s: not s.segnato("tipografia"), T(
        "Sotto la redazione c'e' la tipografia. Il giornalista puo' fartici entrare: "
        "|wCHIEDI GIORNALISTA TIPOGRAFIA|n.",
        "Below the newsroom is the composing room. The reporter can let you in: "
        "|wASK REPORTER PRESS|n.")),
    (lambda s: not s.ha("bozza", "caratteri", "registro"), T(
        "In tipografia non hai ancora guardato tutto: la bozza, i caratteri, il registro.",
        "You have not looked at everything in the composing room yet: the proof, the type, the logbook.")),
    (lambda s: not s.ha("dita", "orario"), T(
        "I quattro morti sono passati dal Centro Medico, in via West Sud: |wCHIEDI INFERMIERA MORTI|n.",
        "The four dead passed through the Medical Center, on South West Street: |wASK NURSE DEAD|n.")),
    (lambda s: not s.sa("ora"), T(
        "I quattro morti hanno in comune un orario. Anche la rotativa ne ha uno.",
        "The four dead have a time in common. So does the press.")),
    (lambda s: not s.ha("bara"), T(
        "Il custode del cimitero, in fondo a via Lich, ha avuto molto da fare: |wCHIEDI CUSTODE BARA|n.",
        "The cemetery caretaker, at the end of Lich Street, has been busy: |wASK CARETAKER COFFIN|n.")),
    (lambda s: not s.sa("piombo"), T(
        "Una bara venduta a peso, dei caratteri comprati a peso.",
        "A coffin sold by weight, type bought by weight.")),
    (lambda s: not s.sa("nome"), T(
        "I refusi sono in ordine di morte. L'ultimo e' sulla tua bozza.",
        "The misprints are in order of death. The last one is on your proof.")),
    (lambda s: not s.ha("stampatore"), T(
        "Metti in fila le cinque lettere capovolte e porta quel cognome all'archivista della Societa' "
        "Storica, in via Church Ovest.",
        "Line up the five upside-down letters and take that surname to the archivist of the Historical "
        "Society, on West Church Street.")),
    (lambda s: True, T(
        "Sai abbastanza. In tipografia: |wSCEGLI|n.",
        "You know enough. In the composing room: |wCHOOSE|n.")),
)

FINALI = {
    "nome": T("Caso risolto: hai stampato il necrologio dello stampatore.",
              "Case solved: you printed the printer's own obituary."),
    "fusione": T("Caso risolto: hai fuso i caratteri, e con loro il ricordo dei quattro morti.",
                 "Case solved: you melted the type, and with it the memory of the four dead."),
    "scambio": T("Caso risolto: al tuo posto e' morto Elias Norbury.",
                 "Case solved: Elias Norbury died in your place."),
}

CASO = Caso(
    id="necrologio_di_domani",  # non tradurre
    id_en="tomorrows_obituary",  # non tradurre
    titolo=T("Il necrologio di domani", "Tomorrow's Obituary"),
    deed="deed_20002",
    inizio=T("Per cominciare: |wCHIEDI GIORNALISTA|n, all'Osservatore di Arkham, via College Est.",
             "To begin: |wASK REPORTER|n, at the Arkham Observer, East College Street."),
    stanze=STANZE, uscite=USCITE, indizi=INDIZI, deduzioni=DEDUZIONI, dettagli=DETTAGLI,
    battute=BATTUTE, aiuti=AIUTI, finali=FINALI, scelte=_scelte, scegli=_scegli,
    xp=300, oro=150, practice=3,
)
