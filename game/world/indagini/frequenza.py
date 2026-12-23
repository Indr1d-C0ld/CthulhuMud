"""
La frequenza morta (23 dicembre 2026), il secondo caso del motore delle
indagini (world/indagini/motore.py). Storia ORIGINALE del porting.

ATTENZIONE: da qui in giu' c'e' tutta la soluzione.

Radio WHPL spegne a mezzanotte, ma alle tre va in onda lo stesso: la voce e'
quella di Wanda Kowalski, la tecnica di notte, morta cadendo dal tetto.
Wanda aveva scoperto una frequenza su cui parlavano i morti, e di notte
faceva salire quattro persone ad ascoltare i loro. Poi aveva capito che i
morti non c'entravano: qualcosa ripeteva le voci che aveva sentito. Voleva
togliere il cristallo dal trasmettitore; uno dei quattro gliel'ha impedito.

IL COLPEVOLE CAMBIA da giocatore a giocatore: lo estrae _prepara quando il
caso si apre, e resta in stato.dati["colpevole"]. Tre prove dipendono da lui:

    sospettato     fiume   fuma        ora
    capostazione   nord    pipa        esatta
    attore         nord    sigarette   non la sa
    astronomo      sud     sigarette   esatta
    marinaio       sud     pipa        non la sa

Due prove qualsiasi bastano a indicare un nome solo, e la terza lo conferma;
un innocente ne ha sempre due su tre contrarie. Se si cambia la tabella, la
proprieta' va conservata: la controlla tests/test_indagini.py.

Si puo' chiedere la CONFESSIONE a uno solo dei quattro. Chi indovina riceve
il cristallo; chi sbaglia non lo vedra' piu'. I finali, in cabina:

- congedo:   con il cristallo, si insegna alla voce la buonanotte che Wanda
             non le aveva mai lasciato sentire. E' il migliore, e la parola
             bisogna trovarla;
- nome:      si dice alla voce chi e' stato, e la voce se lo prende;
- silenzio:  si strappano i cavi senza dire nessun nome;
- innocente: si dice il nome sbagliato.
"""

import random
from dataclasses import dataclass

from world.colori import orrore
from world.indagini.motore import (
    CONCLUSO, NON_INIZIATO, RITORNO, Battuta, Caso, Deduzione, Dettaglio, Indizio, Stanza, Stato, Uscita, luogo_di,
)
from world.lingua import T, unisci

ID = "frequenza_morta"  # non tradurre

RADIO = "building_whpl_radio"
CHIESA = "building_st_stanislaus"
OSPEDALE = "building_medical_center"
POLIZIA = "building_police_station"
CABINA = "caso_cabina_radio"
TETTO = "caso_tetto_radio"

SANITA_FINALE = {"congedo": 2, "nome": 5, "silenzio": 4, "innocente": 8}  # non tradurre
ALLINEAMENTO_FINALE = {"congedo": 50, "nome": -50, "silenzio": 0, "innocente": -150}  # non tradurre
# Le parole che chiudono le trasmissioni: basta una
BUONANOTTE = {"buonanotte", "notte", "chiusura", "congedo", "saluto", "goodnight", "night", "goodbye", "signoff",
              "sign"}  # non tradurre


# ---------------------------------------------------------------------
# I quattro visitatori
# ---------------------------------------------------------------------
@dataclass
class Sospettato:
    luogo: str
    en: str
    nord: bool
    pipa: bool
    orologio: bool
    chi: T
    dove: T
    scheda: T        # l'indizio
    saluto: T        # senza argomento
    racconto: T
    confessione: T
    smentita: T


SOSPETTATI = {
    "capostazione": Sospettato(
        "building_train_station", "stationmaster", nord=True, pipa=True, orologio=True,
        chi=T("il capostazione", "the stationmaster"),
        dove=T("alla stazione, in via Armitage Ovest", "at the train station, on West Armitage Street"),
        scheda=T("Stazione, a nord del fiume. Fuma la pipa e ha sempre l'orologio in mano. Andava a sentire suo "
                 "fratello Walter, morto sui binari.",
                 "Train station, north of the river. He smokes a pipe and always has his watch in hand. He went to "
                 "hear his brother Walter, who died on the tracks."),
        saluto=T("Il prossimo treno e' fra undici minuti. Se e' per |wWanda|n, gliene bastano due.",
                 "The next train is in eleven minutes. If this is about |wWanda|n, you will need only two."),
        racconto=T(
            "Ci andavo il giovedi', alle due e cinquanta in punto. Mio fratello Walter faceva il frenatore sui "
            "merci, finche' un merci non ha frenato in tempo. Su quella frequenza mi recitava gli orari, come da "
            "ragazzi. Permette? Senza la pipa non ragiono. Ecco: un minuto e quaranta. Non ho altro.",
            "I went on Thursdays, at two fifty sharp. My brother Walter was a brakeman on the freight trains, until "
            "one of them did not brake in time. On that frequency he recited the timetables to me, as we did when we "
            "were boys. May I? I cannot think without my pipe. There: one minute and forty. I have nothing more."),
        confessione=T(
            "Due e cinquantatre'. Le ho detto: ancora un minuto. Lei aveva gia' il cristallo nel pugno, sul tetto, e "
            "io l'ho afferrato. Non l'ho spinta. Ho tirato piu' forte, e poi non c'era piu' nessuno che tirasse. "
            "Da allora Walter mi parla ogni notte, e ogni notte mi dice gli stessi treni. Tenga. E' freddo, sente? "
            "Non e' mai stato lui.",
            "Two fifty-three. I told her: one more minute. She already had the crystal in her fist, up on the roof, "
            "and I grabbed it. I did not push her. I pulled harder, and then there was no one left pulling. Since "
            "then Walter talks to me every night, and every night he tells me the same trains. Take it. It is cold, "
            "do you feel it? It never was him."),
        smentita=T(
            "Io? Quella notte avevo un merci in ritardo di quattro ore, e finche' un treno e' in ritardo io non "
            "lascio il binario. C'e' il registro. Gli altri tre li avverto io: e' una cortesia fra colleghi di "
            "insonnia.",
            "Me? That night I had a freight train four hours late, and as long as a train is late I do not leave the "
            "platform. It is in the log. I will warn the other three myself: a courtesy among fellow insomniacs.")),
    "attore": Sospettato(
        "building_community_theatre", "actor", nord=True, pipa=False, orologio=False,
        chi=T("l'attore", "the actor"),
        dove=T("al Teatro Comunale, in via Garrison Nord", "at the Community Theatre, on North Garrison Street"),
        scheda=T("Teatro Comunale, a nord del fiume. Accende una sigaretta dall'altra e non porta orologio. Andava a "
                 "sentire Lillian, che recitava con lui.",
                 "Community Theatre, north of the river. He lights one cigarette from another and wears no watch. He "
                 "went to hear Lillian, who used to act with him."),
        saluto=T("Se cerca lo spettacolo, stasera si tace. Se cerca |wWanda|n, si sieda. Non in prima fila.",
                 "If you are here for the play, tonight we keep silent. If you are here for |wWanda|n, sit down. Not "
                 "in the front row."),
        racconto=T(
            "Mi teneva la sedia buona. Su quella frequenza c'era Lillian: il nostro secondo atto, parola per parola. "
            "E' morta in scena, lo sapeva? Il pubblico applaudiva. Mi fa accendere? Dev'essere la quinta sigaretta, o "
            "la decima. Che ore siano non glielo so dire: l'orologio, in teatro, porta male.",
            "She kept the good chair for me. On that frequency there was Lillian: our second act, word for word. She "
            "died on stage, did you know? The audience applauded. Have you got a light? This must be my fifth "
            "cigarette, or my tenth. What time it is I cannot say: a watch brings bad luck in a theater."),
        confessione=T(
            "Tre settimane che provo questa battuta, e adesso non la so. Aveva il cristallo nel pugno. L'ho pregata in "
            "ginocchio, la miglior scena della mia vita. Poi ho tirato, e lei era cosi' leggera. Da allora Lillian "
            "recita solo il secondo atto. Mai una parola sua, mai un \"come stai\". Lo prenda. Sipario.",
            "Three weeks I have been rehearsing this line, and now I do not know it. She had the crystal in her "
            "fist. I begged her on my knees, the best scene of my life. Then I pulled, and she was so light. Since "
            "then Lillian only ever plays the second act. Never a word of her own, never a \"how are you\". Take it. "
            "Curtain."),
        smentita=T(
            "Che entrata! Peccato per la battuta. Quella notte dormivo in camerino, ubriaco, davanti a quattro "
            "testimoni piu' ubriachi di me. Stasera lo racconto agli altri tre: non ridera' nessuno.",
            "What an entrance! Pity about the line. That night I was asleep in my dressing room, drunk, before four "
            "witnesses drunker than I was. Tonight I will tell the other three: no one will laugh.")),
    "astronomo": Sospettato(
        "building_observatory", "astronomer", nord=False, pipa=False, orologio=True,
        chi=T("l'astronomo", "the astronomer"),
        dove=T("all'Osservatorio, in viale Miskatonic Ovest", "at the Observatory, on West Miskatonic Avenue"),
        scheda=T("Osservatorio, a sud del fiume. Fuma sigarette, nascoste nel palmo, e annota tutto al minuto. "
                 "Andava a sentire il suo maestro, il professor Merrill.",
                 "Observatory, south of the river. He smokes cigarettes, hidden in his palm, and notes everything to "
                 "the minute. He went to hear his old teacher, Professor Merrill."),
        saluto=T("Non accenda la luce. E non dica |wWanda|n a voce alta: sotto la cupola rimbomba.",
                 "Do not turn on the light. And do not say |wWanda|n out loud: it echoes under the dome."),
        racconto=T(
            "Il martedi', dalle 2.48 alle 3.10: lo trova nei miei quaderni. Sentivo il professor Merrill, il mio "
            "maestro. Una notte mise l'occhio al telescopio e non lo stacco' piu'. Alla radio mi dettava le posizioni "
            "delle stelle. Ce n'era sempre una di troppo. Scusi la sigaretta: la tengo nel palmo, cosi' il cielo non "
            "la vede.",
            "On Tuesdays, from 2:48 to 3:10: you will find it in my notebooks. I listened to Professor Merrill, my old "
            "teacher. One night he put his eye to the telescope and never took it away. Over the radio he dictated the "
            "positions of the stars to me. There was always one too many. Forgive the cigarette: I keep it in my palm, "
            "so that the sky will not see it."),
        confessione=T(
            "Scriva: ore 2.53, tetto della WHPL, cielo sereno. Lei voleva spegnerlo. Ho preso il cristallo e lei non "
            "l'ha lasciato. Ho guardato in alto, per non vederla cadere. Il professore mi detta ancora le stelle, ma "
            "sono quelle di quel martedi'. Sempre quelle. Un morto, da dov'e', ne vedrebbe altre. Lo porti via.",
            "Write this down: 2:53, the roof of WHPL, clear sky. She wanted to switch him off. I took hold of the "
            "crystal and she would not let go. I looked up, so as not to see her fall. The professor still dictates "
            "the stars to me, but they are the stars of that Tuesday. Always the same ones. A dead man, from where "
            "he is, would see others. Take it away."),
        smentita=T(
            "Quella notte ho esposto quarantuno lastre, e su ognuna c'e' l'ora di mio pugno. Lei ha puntato la stella "
            "sbagliata. Gli altri tre lo sapranno prima dell'alba: lo annoto.",
            "That night I exposed forty-one plates, and the time is on every one of them in my own hand. You have "
            "pointed at the wrong star. The other three will know before dawn: I am making a note of it.")),
    "marinaio": Sospettato(
        "building_passenger_docks", "sailor", nord=False, pipa=True, orologio=False,
        chi=T("il marinaio", "the sailor"),
        dove=T("ai Moli Passeggeri, in via French Hill", "at the Passenger Docks, on French Hill Street"),
        scheda=T("Moli Passeggeri, a sud del fiume. Fuma la pipa e si regola con le maree: niente orologio. Andava a "
                 "sentire il suo gemello, caduto in mare.",
                 "Passenger Docks, south of the river. He smokes a pipe and goes by the tides: no watch. He went to "
                 "hear his twin brother, lost at sea."),
        saluto=T("Se ha in bocca il nome di |wWanda|n, lo dica piano. L'acqua lo riporta.",
                 "If you have |wWanda|n's name on your lips, say it softly. The water carries it back."),
        racconto=T(
            "Ci andavo quando lo diceva la marea, io l'orologio non ce l'ho mai avuto. La' dentro c'era mio "
            "fratello, il mio gemello. E' andato giu' davanti a Kingsport, e in quella radio respirava ancora. "
            "Questa pipa era la sua. La riempio, la fumo a meta', e l'altra meta' la lascio a lui.",
            "I went when the tide said so, I never owned a watch in my life. My brother was in there, my twin. He "
            "went down off Kingsport, and in that radio he was still breathing. This pipe was his. I fill it, I "
            "smoke half of it, and the other half I leave to him."),
        confessione=T(
            "Le ho detto: se lo spegni, affoga un'altra volta. Lei aveva il cristallo in mano, e io le mani ce l'ho "
            "grosse. Un uomo dal mare lo so ripescare. Da un tetto, no. Mio fratello, in quella radio, non mi ha mai "
            "chiamato per nome. Nemmeno una volta. Lo prenda lei. Io non lo voglio sentire piu'.",
            "I told her: if you switch it off, he drowns all over again. She had the crystal in her hand, and mine are "
            "big hands. I know how to fish a man out of the sea. Off a roof, no. My brother never called me by name in "
            "that radio. Not once. You take it. I do not want to hear it any more."),
        smentita=T(
            "Quella notte ero al largo, con sei uomini e un temporale. Lei ha sbagliato porto. Fra gente che non dorme "
            "certe cose si passano voce: stasera lo sanno anche gli altri tre.",
            "That night I was offshore, with six men and a storm. You have come to the wrong port. Among people who do "
            "not sleep, word gets around: by tonight the other three will know too.")),
}


def _prepara(stato):
    stato.dati["colpevole"] = random.choice(list(SOSPETTATI))  # non tradurre


def _dati(personaggio):
    return Stato(personaggio, ID).dati


def _colpevole(stato):
    """Il colpevole di questo giocatore. Senza un caso aperto (lo staff che
    entra in cabina) vale il primo della tabella."""
    return SOSPETTATI[stato.dati.get("colpevole") or "capostazione"]  # non tradurre


def _secondo(caratteristica, si, no):
    """Un testo che cambia con una caratteristica del colpevole."""
    return lambda personaggio: si if getattr(_colpevole(Stato(personaggio, ID)), caratteristica) else no


# ---------------------------------------------------------------------
# Luoghi
# ---------------------------------------------------------------------
STANZE = {
    CABINA: Stanza(
        T("La cabina di trasmissione", "The Control Room"),
        T("Uno stanzino foderato di sughero, dietro lo studio della WHPL. Il |wtrasmettitore|n arriva al soffitto: "
          "e' freddo, ma la spia e' accesa. Sul banco di Wanda c'e' un grammofono con un |wdisco|n gia' sul piatto, "
          "fra il |wregistro|n delle visite e un |wposacenere|n. Sopra il microfono e' inchiodato un |wcartello|n. "
          "Una |wscala|n di ferro sale sul tetto.",
          "A small cork-lined room behind the WHPL studio. The |wtransmitter|n reaches the ceiling: it is cold, but "
          "its lamp is lit. On Wanda's desk stands a gramophone with a |wrecord|n already on the turntable, between "
          "the visitors' |wregister|n and an |washtray|n. A |wsign|n is nailed above the microphone. An iron "
          "|wladder|n climbs to the roof.")),
    TETTO: Stanza(
        T("Il tetto della WHPL", "The Roof of WHPL"),
        T("Catrame, vento e un traliccio che canta da solo. Un |wtelaio|n di legno avvolto nel filo di rame gira su "
          "un perno, con una cuffia appesa al gancio. Tutt'intorno corre il |wparapetto|n. Piu' in la', il |wfiume|n "
          "taglia Arkham in due.",
          "Tar, wind and a mast that sings to itself. A wooden |wloop|n wound with copper wire turns on a pivot, "
          "with a pair of headphones hanging from its hook. The |wparapet|n runs all the way around. Beyond it, the "
          "|wriver|n cuts Arkham in two.")),
}

USCITE = (
    Uscita(RADIO, "cabina", "control room", ("control", "booth"), CABINA, "cabina",  # non tradurre
           T("La spia sopra la porta e' accesa, anche se non trasmette nessuno. Lo speaker scuote la testa: forse, "
             "se gli |wchiedi|n che cosa succede...",
             "The lamp above the door is lit, although no one is broadcasting. The announcer shakes his head: perhaps "
             "if you |wask|n him what is going on...")),
    Uscita(CABINA, "studio", "studio", (), RADIO),  # non tradurre
    Uscita(CABINA, "scala", "ladder", ("roof",), TETTO),  # non tradurre
    Uscita(TETTO, "cabina", "control room", ("control", "booth"), CABINA),  # non tradurre
)


# ---------------------------------------------------------------------
# Indizi e deduzioni
# ---------------------------------------------------------------------
INDIZI = {
    "trasmissione": Indizio(
        ("trasmissione", "voce"), ("broadcast", "voice"),
        T("Ogni notte alle tre WHPL, spenta, trasmette la voce di Wanda Kowalski, morta da tre settimane. Alla fine "
          "chiede: \"Chi e' stato?\"",
          "Every night at three WHPL, switched off, broadcasts the voice of Wanda Kowalski, dead these three weeks. At "
          "the end it asks: \"Who was it?\"")),
    "disco": Indizio(
        ("disco",), ("record",),
        T("Tre notti incise su disco. La stessa tosse, allo stesso secondo, e ogni notte una parola in piu'. Non dice "
          "mai buonanotte.",
          "Three nights cut on a record. The same cough, at the same second, and every night one more word. It never "
          "says goodnight.")),
    "visite": Indizio(
        ("visite", "visitatori"), ("visits", "visitors"),
        T("Quattro persone salivano di notte a sentire i loro morti: il capostazione, l'attore del Teatro Comunale, "
          "l'astronomo dell'Osservatorio, il marinaio dei Moli Passeggeri. L'ultima riga del registro e' strappata.",
          "Four people came up at night to hear their dead: the stationmaster, the actor from the Community Theatre, "
          "the astronomer from the Observatory, the sailor from the Passenger Docks. The last line of the register is "
          "torn off.")),
    "cristallo": Indizio(
        ("cristallo", "trasmettitore"), ("crystal", "transmitter"),
        T("Wanda ha smontato il cristallo che tiene la frequenza. In cabina non c'e' piu', e la voce va in onda lo "
          "stesso.",
          "Wanda took out the crystal that holds the frequency. It is no longer in the control room, and the voice "
          "goes on the air all the same.")),
    "cenere": Indizio(
        ("cenere", "posacenere"), ("ash", "ashtray"),
        _secondo("pipa",
                 T("Wanda non fumava. Nel suo posacenere qualcuno ha vuotato una pipa.",
                   "Wanda did not smoke. Someone emptied a pipe into her ashtray."),
                 T("Wanda non fumava. Nel suo posacenere qualcuno ha spento tre sigarette.",
                   "Wanda did not smoke. Someone put out three cigarettes in her ashtray."))),
    "antenna": Indizio(
        ("antenna", "telaio"), ("aerial", "antenna", "loop"),
        _secondo("nord",
                 T("Sul tetto, il telaio sente un respiro quando punta a nord del fiume.",
                   "On the roof, the loop picks up breathing when it points north of the river."),
                 T("Sul tetto, il telaio sente un respiro quando punta a sud del fiume.",
                   "On the roof, the loop picks up breathing when it points south of the river."))),
    "striscia": Indizio(
        ("striscia",), ("strip",),
        _secondo("orologio",
                 T("Nel pugno di Wanda c'era l'ultima riga del registro: \"Entrata: ore 2.53\". La firma manca.",
                   "In Wanda's fist was the last line of the register: \"Time in: 2:53\". The signature is missing."),
                 T("Nel pugno di Wanda c'era l'ultima riga del registro: \"Entrata: tardi, la luna e' gia' bassa\". La "
                   "firma manca.",
                   "In Wanda's fist was the last line of the register: \"Time in: late, the moon is low already\". The "
                   "signature is missing."))),
    "quaderno": Indizio(
        ("quaderno",), ("diary",),
        T("L'ultima pagina di Wanda: non sono i morti, e' qualcosa che ripete cio' che sente e ogni notte impara una "
          "parola. Voleva togliere il cristallo. La buonanotte non gliel'ha mai lasciata sentire.",
          "Wanda's last page: it is not the dead, it is something that repeats what it hears and learns one word every "
          "night. She meant to take out the crystal. She never let it hear her say goodnight.")),
    **{chiave: Indizio((chiave,), (voce.en,), voce.scheda) for chiave, voce in SOSPETTATI.items()},
    "confessione": Indizio(
        ("confessione",), ("confession",),
        lambda personaggio: T(
            "A uccidere Wanda e' stato {chi}. Ti ha dato il cristallo.",
            "It was {chi} who killed Wanda. He gave you the crystal.").format(
                chi=_colpevole(Stato(personaggio, ID)).chi)),
}

# Le tre prove che dipendono dal colpevole, e che cosa dicono di lui
PROVE = {"cenere": "pipa", "antenna": "nord", "striscia": "orologio"}  # non tradurre


def _combaciano(prova):
    """Le coppie (prova, sospettato) che tornano: due sospettati su quattro."""
    def coppie(stato):
        che_cosa = PROVE[prova]
        giusto = getattr(_colpevole(stato), che_cosa)
        return tuple((prova, chiave) for chiave, voce in SOSPETTATI.items() if getattr(voce, che_cosa) == giusto)

    return coppie


def _mancato(stato, uno, due):
    """Una prova accostata a chi non c'entra."""
    for prova, chiave in ((uno, due), (due, uno)):
        if prova in PROVE and chiave in SOSPETTATI:
            return T(
                "Non torna. Questa prova parla di qualcuno, ma non e' {chi}. Per un attimo avevi gia' deciso, e te ne "
                "resta l'amaro in bocca.",
                "It does not fit. This piece of evidence speaks of someone, but it is not {chi}. For a moment you had "
                "already made up your mind, and it leaves a bitter taste.").format(chi=SOSPETTATI[chiave].chi)
    return None


DEDUZIONI = {
    "imita": Deduzione(
        (("disco", "quaderno"), ("trasmissione", "quaderno")),
        T("La stessa tosse, allo stesso secondo. Ogni notte una parola in piu'. Quella non e' Wanda: e' qualcosa che "
          "l'ha ascoltata per due anni, e adesso la rifa'. Come rifaceva i morti degli altri. Non chiede un nome per "
          "avere giustizia. Lo chiede perche' un nome, di solito, ha una voce.",
          "The same cough, at the same second. Every night one more word. That is not Wanda: it is something that "
          "listened to her for two years, and now does her voice. Just as it did everyone else's dead. It is not "
          "asking for a name to get justice. It asks because a name usually comes with a voice."),
        T("Su quella frequenza non parla nessun morto: qualcosa ripete le voci che ha sentito, e ne vuole un'altra.",
          "No dead speak on that frequency: something repeats the voices it has heard, and it wants another one.")),
    "movente": Deduzione(
        (("cristallo", "quaderno"), ("cristallo", "visite"), ("visite", "quaderno")),
        T("Per Wanda era un guasto da riparare: via il cristallo, e fine. Per quattro persone era l'unico posto al "
          "mondo in cui sentire ancora qualcuno. Uno di loro l'ha seguita sul tetto, e il cristallo e' andato via "
          "con lui.",
          "To Wanda it was a fault to be repaired: out with the crystal, and that would be that. To four people it was "
          "the only place in the world where they could still hear someone. One of them followed her to the roof, and "
          "the crystal left with him."),
        T("Uno dei quattro visitatori ha ucciso Wanda per il cristallo, e l'ha portato via. Puoi chiedere a uno di "
          "loro la confessione, |wCHIEDI <chi> CONFESSIONE|n: a uno solo, perche' quei quattro si parlano.",
          "One of the four visitors killed Wanda for the crystal, and took it away. You can ask one of them to "
          "confess, |wASK <whom> CONFESSION|n: only one, because those four talk to each other.")),
    "fumo": Deduzione(
        _combaciano("cenere"),
        T("Combacia. Ma in quattro salivano quassu', e non e' il solo a fumare cosi'. Da sola, questa prova dimezza i "
          "nomi e basta.",
          "It fits. But four people used to come up here, and he is not the only one who smokes like that. On its own, "
          "this evidence only halves the names."),
        _secondo("pipa",
                 T("Chi ha ucciso Wanda fuma la pipa.", "Wanda's killer smokes a pipe."),
                 T("Chi ha ucciso Wanda fuma sigarette.", "Wanda's killer smokes cigarettes."))),
    "fiume": Deduzione(
        _combaciano("antenna"),
        T("Combacia. Il cristallo respira da quella parte del fiume, e lui sta da quella parte. Ma non e' il solo: ti "
          "serve un'altra prova.",
          "It fits. The crystal is breathing on that side of the river, and that is the side he is on. But he is not "
          "the only one: you need more evidence."),
        _secondo("nord",
                 T("Il cristallo e' finito a nord del fiume.", "The crystal ended up north of the river."),
                 T("Il cristallo e' finito a sud del fiume.", "The crystal ended up south of the river."))),
    "tempo": Deduzione(
        _combaciano("striscia"),
        T("Combacia. Quando si firma di fretta si scrive l'ora come la si pensa, e lui la pensa cosi'. Ma non e' il "
          "solo.",
          "It fits. When you sign in a hurry you write the time the way you think it, and that is how he thinks it. "
          "But he is not the only one."),
        _secondo("orologio",
                 T("Chi ha ucciso Wanda sa sempre che ore sono, al minuto.",
                   "Wanda's killer always knows what time it is, to the minute."),
                 T("Chi ha ucciso Wanda non porta l'orologio.", "Wanda's killer wears no watch."))),
}


# ---------------------------------------------------------------------
# Dettagli da guardare
# ---------------------------------------------------------------------
DETTAGLI = {
    CABINA: [
        Dettaglio(("disco", "dischi", "grammofono"), ("record", "records", "gramophone"), T(
            "Tre notti, tre solchi. La prima: \"Qui WHPL. Chi\". La seconda: \"Qui WHPL, Arkham. Chi e'\". La terza: "
            "\"Qui WHPL, Arkham. Chi e' stato?\" Al quarto secondo c'e' un colpo di tosse, sempre lo stesso. Alla fine "
            "la voce si ferma, come se le mancasse una riga. Non dice mai buonanotte.",
            "Three nights, three grooves. The first: \"This is WHPL. Who\". The second: \"This is WHPL, Arkham. Who "
            "was\". The third: \"This is WHPL, Arkham. Who was it?\" At the fourth second there is a cough, always the "
            "same one. At the end the voice stops, as if it were missing a line. It never says goodnight."), "disco"),
        Dettaglio(("registro", "visite", "visitatori", "pagina"), ("register", "visits", "visitors", "page"), T(
            "Quattro firme che ritornano, sempre dopo mezzanotte: il capostazione, l'attore del Teatro Comunale, "
            "l'astronomo dell'Osservatorio, il marinaio dei Moli Passeggeri. Accanto a ognuna Wanda ha scritto il nome "
            "di un morto. L'ultima riga non c'e': la pagina e' strappata di sbieco.",
            "Four signatures that keep coming back, always after midnight: the stationmaster, the actor from the "
            "Community Theatre, the astronomer from the Observatory, the sailor from the Passenger Docks. Beside each, "
            "Wanda wrote the name of someone dead. The last line is missing: the page is torn on a slant."), "visite"),
        Dettaglio(("posacenere", "cenere"), ("ashtray", "ash"), _secondo(
            "pipa",
            T("Il banco di Wanda e' pulito come una sala operatoria, posacenere compreso, tranne un tappo di tabacco "
              "nero pressato in tondo. Esce cosi' da una pipa, quando la si vuota battendola col tacco. Wanda non "
              "fumava: sul muro c'e' scritto VIETATO, di suo pugno.",
              "Wanda's desk is as clean as an operating room, ashtray included, except for a plug of black tobacco "
              "pressed into a round. That is how it comes out of a pipe when you knock it empty. Wanda did not "
              "smoke: NO SMOKING is written on the wall, in her own hand."),
            T("Il banco di Wanda e' pulito come una sala operatoria, posacenere compreso, tranne tre mozziconi di "
              "sigaretta, fumati fino alle dita e spenti uno sull'altro. Qualcuno ha aspettato qui, e non aveva "
              "pazienza. Wanda non fumava: sul muro c'e' scritto VIETATO, di suo pugno.",
              "Wanda's desk is as clean as an operating room, ashtray included, except for three cigarette butts, "
              "smoked down to the fingers and put out one on top of the other. Someone waited here, and had no "
              "patience. Wanda did not smoke: NO SMOKING is written on the wall, in her own hand.")), "cenere"),
        Dettaglio(("trasmettitore", "cristallo", "innesto", "spia"), ("transmitter", "crystal", "socket", "lamp"), T(
            "Al centro c'e' un innesto vuoto, grande come un'unghia: ci andava il cristallo che tiene la frequenza. "
            "Nemmeno un graffio, e' stato tolto con mano esperta. Sotto il banco e' rimasto un cacciavite con le "
            "iniziali W.K. Senza cristallo da qui non dovrebbe uscire niente.",
            "At the center is an empty socket the size of a fingernail: it held the crystal that keeps the "
            "frequency. Not a scratch, it was taken out by a practiced hand. Under the desk lies a screwdriver with "
            "the initials W.K. Without the crystal, nothing should be coming out of here."), "cristallo"),
        Dettaglio(("cartello", "chiusura", "microfono"), ("sign", "sign-off", "microphone"), T(
            "\"Qui WHPL, Arkham. Fine delle trasmissioni. Buonanotte.\" E' la chiusura di mezzanotte. Accanto, a "
            "matita, nella calligrafia di Wanda: \"PRIMA staccare l'altra frequenza. Non deve sentirla.\"",
            "\"This is WHPL, Arkham. End of transmission. Goodnight.\" It is the midnight sign-off. Beside it, in "
            "pencil, in Wanda's hand: \"FIRST disconnect the other frequency. It must not hear this.\"")),
    ],
    TETTO: [
        Dettaglio(("telaio", "antenna", "cuffia"), ("loop", "aerial", "antenna", "headphones"), _secondo(
            "nord",
            T("Ti metti la cuffia e giri il telaio piano, un palmo alla volta. Puntato a sud, oltre i ponti, non sente "
              "niente. Lo riporti di qua dal fiume, sui tetti di Arkham Nord, e il fruscio prende un ritmo. Sta "
              "respirando. Il cristallo e' da quella parte. Piu' preciso di cosi' il telaio non e'.",
              "You put on the headphones and turn the loop slowly, a hand's breadth at a time. Pointed south, past "
              "the bridges, it hears nothing. You bring it back to this side of the river, over the rooftops of "
              "North Arkham, and the hiss falls into a rhythm. It is breathing. The crystal is over there. The loop "
              "can tell you no more than that."),
            T("Ti metti la cuffia e giri il telaio piano, un palmo alla volta. Sui tetti di Arkham Nord non sente "
              "niente. Lo punti a sud, oltre i ponti, e il fruscio prende un ritmo. Sta respirando. Il cristallo e' "
              "di la' dal fiume. Piu' preciso di cosi' il telaio non e'.",
              "You put on the headphones and turn the loop slowly, a hand's breadth at a time. Over the rooftops of "
              "North Arkham it hears nothing. You point it south, past the bridges, and the hiss falls into a "
              "rhythm. It is "
              "breathing. The crystal is across the river. The loop can tell you no more than that.")), "antenna"),
        Dettaglio(("parapetto",), ("parapet",), T(
            "Ti arriva al petto. Da un parapetto cosi' non si scivola: bisogna essere in due, e che uno dei due tiri.",
            "It comes up to your chest. No one slips over a parapet like this: it takes two people, and one of them "
            "has to pull.")),
        Dettaglio(("fiume", "ponti", "citta", "città", "arkham"), ("river", "bridges", "town", "arkham"), T(
            "Da quassu' e' facile. A nord, dalla tua parte, il fumo della stazione e il tetto del teatro. A sud, "
            "oltre i ponti, la cupola dell'osservatorio e gli alberi delle navi ai moli.",
            "It is easy from up here. To the north, on your side, the smoke of the train station and the roof of the "
            "theater. To the south, past the bridges, the dome of the observatory and the masts of the ships at the "
            "docks.")),
    ],
}


# ---------------------------------------------------------------------
# Chi risponde a che cosa
# ---------------------------------------------------------------------
def _aperto(stato):
    return stato.aperto


def _finito(stato):
    return stato.fase in (RITORNO, CONCLUSO)


def _torna(finale):
    return lambda stato: stato.fase == RITORNO and stato.finale == finale


def _apre(caso, personaggio, png):
    caso.inizia(personaggio)


def _chiude(caso, personaggio, png):
    caso.concludi(personaggio)


CONFESSA = ("confessione", "confessa", "confession", "confess")  # non tradurre
WANDA = ("wanda", "kowalski", "radio", "whpl", "voce", "visite", "notte", "cristallo", "frequenza", "voice", "visits",
         "night", "crystal", "frequency")  # non tradurre

SVUOTATO = T(
    "Qui WHPL, Arkham. Qui... WHPL. Chi e' stato? Buona... buona... Qui WHPL, Arkham.",
    "This is WHPL, Arkham. This is... WHPL. Who was it? Good... good... This is WHPL, Arkham.")


def _accusa_giusta(caso, personaggio, png):
    caso.segna(personaggio, "confessato")  # non tradurre


def _accusa_sbagliata(caso, personaggio, png):
    caso.segna(personaggio, "bruciato")  # non tradurre
    personaggio.msg(orrore(T(
        "Prima di sera lo sapranno tutti e quattro. Chi ha il cristallo sa che lo cerchi: non lo rivedrai.",
        "Before nightfall all four will know. Whoever has the crystal knows you are after it: you will not see it "
        "again.")))


def _senza_e_su_wanda(testo, **altro):
    """La stessa risposta senza argomento e quando si chiede di Wanda."""
    return [Battuta((), testo, **altro), Battuta(WANDA, testo, **altro)]


def _battute_di(chiave):
    """Tutto quello che uno dei quattro puo' dire, nell'ordine in cui vale."""
    voce = SOSPETTATI[chiave]

    def e_lui(stato):
        return stato.dati.get("colpevole") == chiave

    def confessione(condizione):
        return lambda stato: stato.aperto and condizione(stato)

    return [
        # Dopo la scelta
        Battuta((), SVUOTATO, se=lambda s: _finito(s) and s.dati.get("preso") == chiave, sempre=True),
        *_senza_e_su_wanda(T(
            "Sono andato al commissariato e ho detto tutto, dall'inizio. Il sergente ha messo un timbro: \"caso chiuso "
            "senza spiegazione\". Mi ha offerto un caffe'. Adesso devo viverci, e la notte e' silenziosa.",
            "I went to the police station and told them everything, from the beginning. The sergeant used his stamp: "
            "\"case closed without explanation\". He offered me a coffee. Now I have to live with it, and the night is "
            "quiet."), se=lambda s: _finito(s) and s.finale == "congedo" and e_lui(s)),
        *_senza_e_su_wanda(T(
            "Quella notte alla radio ho aspettato il mio nome. Non e' arrivato. Lei lo sa, io lo so. Non mi chieda "
            "se la ringrazio.",
            "That night, on the radio, I waited for my name. It did not come. You know, and I know. Do not ask me "
            "whether I am grateful."), se=lambda s: _finito(s) and e_lui(s)),
        Battuta(WANDA, T(
            "Alle tre dormo, adesso. O almeno tengo gli occhi chiusi. Di lei non mi chieda piu'.",
            "At three I sleep, now. Or at least I keep my eyes shut. Do not ask me about her again."), se=_finito),
        # La confessione: una sola domanda per tutti e quattro
        Battuta(CONFESSA, T(
            "Gliel'ho gia' dato, il cristallo. Ne faccia quello che deve.",
            "I already gave you the crystal. Do what you have to do with it."),
                se=confessione(lambda s: s.segnato("confessato") and e_lui(s))),
        Battuta(CONFESSA, T(
            "Ha gia' trovato chi cercava, mi pare. Ci lasci in pace.",
            "You have already found the one you wanted, it seems. Leave us in peace."),
                se=confessione(lambda s: s.segnato("confessato"))),
        Battuta(CONFESSA, T(
            "Un'altra accusa? Le voci corrono. Quel cristallo, a quest'ora, e' in fondo al Miskatonic.",
            "Another accusation? Word gets around. By now that crystal is at the bottom of the Miskatonic."),
                se=confessione(lambda s: s.segnato("bruciato"))),
        Battuta(CONFESSA, T(
            "Confessare che cosa? Prima capisca che cosa e' successo a Wanda. Poi, se ha il coraggio, torni a "
            "chiedermelo.",
            "Confess to what? First understand what happened to Wanda. Then, if you have the courage, come back and ask "
            "me."), se=confessione(lambda s: not s.sa("movente"))),
        Battuta(CONFESSA, voce.confessione, "confessione", se=confessione(e_lui), dopo=_accusa_giusta),
        Battuta(CONFESSA, voce.smentita, se=_aperto, dopo=_accusa_sbagliata),
        # Quello che sa di Wanda
        Battuta(WANDA, voce.racconto, chiave, se=_aperto),
        Battuta((), T(
            "Non dormo da quando gliel'ho dato. Pero' non sento piu' niente. Vada in cabina, faccia presto.",
            "I have not slept since I gave it to you. But I no longer hear anything. Go to the control room, and be "
            "quick."), se=confessione(lambda s: s.segnato("confessato") and e_lui(s))),
        Battuta((), voce.saluto, se=_aperto),
    ]


# Ogni giocatore ha il suo colpevole, e le prove gli danno ragione: in citta'
# lo speaker comincia ad accorgersene. Il nome scelto dal giocatore lo conosce
# solo se l'ha sentito alla radio.
UN_ALTRO_NOME = T(
    " Ieri un'altra persona e' venuta a dirmi chi e' stato. Un nome diverso dal suo. Aveva le prove. Le ho guardate: "
    "erano giuste.",
    " Yesterday someone else came to tell me who did it. Not the name you gave. They had evidence. I looked at it: it "
    "was sound.")
DUE_NOMI = T(
    " Ieri sono venute due persone, una dopo l'altra, a dirmi chi e' stato. Due nomi diversi. Avevano le prove, tutte e "
    "due. Le ho guardate: erano giuste.",
    " Yesterday two people came, one after the other, to tell me who did it. Two different names. They both had "
    "evidence. I looked at it: it was sound.")
SENZA_CORRENTE = T(
    "Alle tre stacco la corrente a tutto il palazzo. Non serve, ma mi fa sentire un professionista.",
    "At three I cut the power to the whole building. It does no good, but it makes me feel like a professional.")

BATTUTE = {
    RADIO: [
        Battuta((), T(
            "Buonasera, Ark... No. Chiuda la porta. Noi spegniamo a mezzanotte. Alle tre andiamo in onda lo stesso, "
            "col trasmettitore freddo. E' la voce di Wanda Kowalski, la nostra tecnica di notte. Annuncia la "
            "stazione, poi chiede: \"Chi e' stato?\" Wanda e' caduta dal tetto tre settimane fa. Io leggo quello che "
            "mi mettono davanti, ma questo non lo so leggere. La |wcabina|n e' aperta: guardi lei.",
            "Good evening, Ark... No. Close the door. We sign off at midnight. At three we go on the air all the "
            "same, with a cold transmitter. It is the voice of Wanda Kowalski, our night engineer. She announces the "
            "station, then she asks: \"Who was it?\" Wanda fell from the roof three weeks ago. I read whatever they "
            "put in front of me, but this I cannot read. The |wbooth|n is open: go and look."),
                "trasmissione", segno="cabina", se=lambda s: s.fase == NON_INIZIATO, dopo=_apre),
        *_senza_e_su_wanda(T(
            "L'ho sentita dal corridoio. \"Buonanotte.\" E poi il silenzio, quello vero: faccio radio da dodici anni "
            "e non ne avevo mai trasmesso uno cosi'. Chi e' stato non me lo dica. Se vuole dirlo alla polizia, hanno "
            "ancora il timbro fuori.",
            "I heard it from the corridor. \"Goodnight.\" And then silence, the real kind: twelve years in radio, "
            "and I had never broadcast one like it. Do not tell me who it was. If you want to tell the police, they "
            "still have the stamp out."), se=_torna("congedo"), dopo=_chiude),
        *_senza_e_su_wanda(T(
            "Ha detto un nome nel mio microfono, e la voce l'ha ripetuto finche' non le e' venuto bene. Stamattina "
            "sono passato a vedere. Cammina, saluta, fa il suo lavoro. Ma quando apre bocca c'e' una pausa, prima. "
            "La conosco: e' la pausa di chi legge.",
            "You said a name into my microphone, and the voice repeated it until it got it right. This morning I "
            "went by to see. He walks, he nods, he does his job. But when he opens his mouth there is a pause first. "
            "I know that pause: it is the pause of someone reading."), se=_torna("nome"), dopo=_chiude),
        *_senza_e_su_wanda(T(
            "Siamo rimasti muti per tre giorni. Ieri abbiamo riacceso, e alle tre non c'era nessuna voce. C'era un "
            "respiro. Io le voci le riconosco, e' il mio mestiere, e anche i respiri. Quello era il suo.",
            "We were off the air for three days. Yesterday we switched back on, and at three there was no voice. There "
            "was breathing. I know voices, it is my trade, and I know breathing too. That was yours."),
                se=_torna("silenzio"), dopo=_chiude),
        *_senza_e_su_wanda(T(
            "Il nome l'ha detto bene, si sentiva in tutta la citta'. Solo che stanotte alle tre la voce c'era ancora. "
            "\"Chi e' stato?\" Non era Wanda, a chiederlo. Era la persona che ha nominato lei. Non aveva fatto niente, "
            "vero? Lo si sentiva dalla domanda.",
            "You said the name clearly, they heard it all over town. Only, last night at three the voice was still "
            "there. \"Who was it?\" It was not Wanda asking. It was the person you had named. He had done nothing, "
            "had he? You could tell from the question."), se=_torna("innocente"), dopo=_chiude),
        *_senza_e_su_wanda(T(
            "Alle tre si sente solo \"buonanotte\". Una volta, e poi piu' niente. Io ci dormo.",
            "At three you only hear \"goodnight\". Once, and then nothing more. I sleep to it.") + DUE_NOMI,
                se=lambda s: s.fase == CONCLUSO and s.finale == "congedo"),
        *_senza_e_su_wanda(SENZA_CORRENTE + DUE_NOMI, se=lambda s: s.fase == CONCLUSO and s.finale == "silenzio"),
        *_senza_e_su_wanda(SENZA_CORRENTE + UN_ALTRO_NOME, se=lambda s: s.fase == CONCLUSO),
        Battuta(("wanda", "kowalski", "tecnica", "ragazza", "engineer", "technician", "girl"), T(
            "Due anni di turni di notte, e mai una parola fuori posto. Appena smontava andava alla prima messa, a "
            "San Stanislao, in via Derby Est: se aveva un segreto, ce l'ha padre Wojcik. La |wpolizia|n dice che e' "
            "scivolata dal |wtetto|n.",
            "Two years of night shifts, and never a word out of place. As soon as she was off duty she went to early "
            "mass, at St. Stanislaus', on East Derby Street: if she had a secret, Father Wojcik has it now. The "
            "|wpolice|n say she slipped off the |wroof|n."), se=_aperto),
        Battuta(("polizia", "sergente", "caduta", "incidente", "corpo", "police", "sergeant", "fall", "accident",
                 "body"), T(
            "Hanno messo un timbro e se ne sono andati. Lei l'hanno portata al Centro Medico, in via West Sud, con "
            "quello che aveva addosso. Io non ho avuto il coraggio di chiedere.",
            "They used their stamp and left. They took her to the Medical Center, on South West Street, with "
            "whatever she had on her. I did not have the courage to ask."), se=_aperto),
        Battuta(("tetto", "antenna", "telaio", "roof", "aerial", "antenna", "loop"), T(
            "Ci si arriva dalla |wcabina|n, per la scala. Lassu' c'e' il telaio con cui Wanda cercava i disturbi: si "
            "gira, si ascolta, e dice da che parte arrivano.",
            "You get there from the |wbooth|n, up the ladder. Wanda's loop is up there, the one she used to track down "
            "interference: you turn it, you listen, and it tells you which side it comes from."), se=_aperto),
        Battuta(("visite", "visitatori", "registro", "notte", "visits", "visitors", "register", "night"), T(
            "Di notte faceva salire gente. L'ho saputo dopo. Non gente allegra. I nomi sono sul registro, in "
            "|wcabina|n.",
            "She let people come up at night. I only found out afterwards. Not cheerful people. The names are in the "
            "register, in the |wbooth|n."), se=_aperto),
        Battuta(("trasmissione", "voce", "tre", "disco", "broadcast", "voice", "three", "record"), T(
            "L'ho incisa, tre notti di fila. Il disco e' in |wcabina|n, sul piatto. Lo ascolti lei. Io alla terza "
            "notte ho avuto l'impressione che stesse ascoltando me.",
            "I recorded it, three nights in a row. The record is in the |wbooth|n, on the turntable. You listen to "
            "it. By the third night I had the feeling that it was listening to me."), se=_aperto),
        Battuta(("cabina", "trasmettitore", "cristallo", "booth", "control", "transmitter", "crystal"), T(
            "Di la', la porta e' aperta. Il trasmettitore e' freddo, glielo dico subito. E' questo che non mi piace.",
            "Through there, the door is open. The transmitter is cold, I will tell you that right away. That is the "
            "part I do not like."), se=_aperto),
        Battuta((), T(
            "Alle tre torna in onda. Posso dirle di |wWanda|n, delle |wvisite|n che riceveva, della "
            "|wtrasmissione|n, del |wtetto|n. Dopo mezzanotte posso dirle soltanto buonanotte.",
            "At three it will be back on the air. I can tell you about |wWanda|n, the |wvisitors|n she had, the "
            "|wbroadcast|n, the |wroof|n. After midnight, all I can tell you is goodnight."), se=_aperto),
    ],
    CHIESA: [
        Battuta(("wanda", "kowalski", "quaderno", "radio", "segreto", "morti", "voci", "diary", "secret", "dead",
                 "voices"), T(
            "Diceva che di notte faceva parlare i morti, e che le sembrava un'opera di carita'. L'ultima mattina mi "
            "ha lasciato il suo quaderno. L'ultima pagina la legga lei, io a voce alta non ci riesco: \"Non sono i "
            "morti. Ripete quello che sente, e ogni notte impara una parola. Domani tolgo il cristallo. Una cosa "
            "sola non le ho mai lasciato sentire: la buonanotte. Stacco sempre prima.\"",
            "She said that at night she made the dead speak, and that it seemed to her an act of charity. On her "
            "last morning she left me her diary. Read the last page yourself, I cannot do it aloud: \"It is not the "
            "dead. It repeats what it hears, and every night it learns a word. Tomorrow I take out the crystal. "
            "There is only one "
            "thing I never let it hear: goodnight. I always disconnect it first.\""), "quaderno", se=_aperto),
        Battuta(WANDA, T(
            "Stanotte non mi sono svegliato. La candela si era spenta da sola, alle tre. Riposa, adesso.",
            "Last night I did not wake up. The candle had gone out by itself, at three. She is at rest now."),
                se=lambda s: _finito(s) and s.finale == "congedo"),
        Battuta(WANDA, T(
            "Alle tre mi sveglio ancora. Adesso accendo due candele.",
            "I still wake up at three. I light two candles now."), se=_finito),
        Battuta((), T(
            "Alle tre di notte accendo una candela per |wWanda|n. Non metto la sveglia. Mi sveglio.",
            "At three in the morning I light a candle for |wWanda|n. I do not set an alarm. I wake up."), se=_aperto),
    ],
    OSPEDALE: [
        Battuta(("wanda", "kowalski", "radio", "tecnica", "caduta", "tetto", "pugno", "striscia", "engineer", "fall",
                 "roof", "fist", "strip"), _secondo(
            "orologio",
            T("Caduta dal tetto, dice il foglio. Le mani dicono altro. Chi cade le apre, e lei ne aveva una chiusa. "
              "Gliel'ho aperta io, un dito alla volta: una striscia di carta strappata, con scritto \"Entrata: ore "
              "2.53\". Non le tre, badi: due e cinquantatre'. La firma era sul pezzo che manca.",
              "Fell from the roof, says the form. Her hands say something else. People who fall open them, and she "
              "had one closed. I opened it myself, one finger at a time: a torn strip of paper that says \"Time in: "
              "2:53\". Not three o'clock, mind you: two fifty-three. The signature was on the part that is missing."),
            T("Caduta dal tetto, dice il foglio. Le mani dicono altro. Chi cade le apre, e lei ne aveva una chiusa. "
              "Gliel'ho aperta io, un dito alla volta: una striscia di carta strappata, con scritto \"Entrata: "
              "tardi, la luna e' gia' bassa\". Le sembra un'ora? La firma era sul pezzo che manca.",
              "Fell from the roof, says the form. Her hands say something else. People who fall open them, and she "
              "had one closed. I opened it myself, one finger at a time: a torn strip of paper that says \"Time in: "
              "late, the moon is low already\". Does that sound like a time to you? The signature was on the part "
              "that is missing.")),
                "striscia", se=_aperto),
        Battuta(WANDA, T(
            "Le sue cose le ha ritirate padre Wojcik. La striscia no. Quella l'ho tenuta io.",
            "Father Wojcik came for her things. Not for the strip. I kept that."), se=_finito),
        Battuta((), T(
            "Se e' per |wWanda|n, quella della radio, ho messo da parte una cosa che il dottore voleva buttare.",
            "If this is about |wWanda|n, the one from the radio, I kept something the doctor wanted to throw away."),
                se=_aperto),
    ],
    POLIZIA: [
        Battuta(("wanda", "kowalski", "radio", "caduta", "tetto", "incidente", "fall", "roof", "accident"), T(
            "Caduta accidentale. Come dice, il parapetto arriva al petto? Allora era una ragazza distratta e molto "
            "agile. Le sue cose sono al Centro Medico. Il caso e' chiuso: lo vede, il timbro?",
            "Accidental fall. What was that, the parapet is chest high? Then she was an absent-minded girl, and a very "
            "nimble one. Her things are at the Medical Center. The case is closed: do you see the stamp?"), se=_aperto),
        Battuta(WANDA, T(
            "Kowalski? Caso chiuso. Il timbro l'ha gia' visto.",
            "Kowalski? Case closed. You have already seen the stamp."), se=_finito),
    ],
    **{voce.luogo: _battute_di(chiave) for chiave, voce in SOSPETTATI.items()},
}


# ---------------------------------------------------------------------
# La scelta
# ---------------------------------------------------------------------
def _prove_raccolte(stato):
    return len({"fumo", "fiume", "tempo"} & set(stato.deduzioni))  # non tradurre


def _sa_abbastanza(stato):
    return stato.sa("imita", "movente") and (_prove_raccolte(stato) >= 2 or stato.ha("confessione"))


def _scelte(caso, personaggio, stato):
    """Le possibilita' davanti al microfono, o None se non e' il momento."""
    if luogo_di(personaggio) != CABINA or not stato.aperto or not _sa_abbastanza(stato):
        return None
    testo = T(
        "La lancetta e' sulle tre, qualunque ora fosse un momento fa. \"Qui WHPL, Arkham\", dice Wanda. \"Chi e' "
        "stato?\" Il microfono e' aperto. Quello che dici, la voce lo impara.\n  |wSCEGLI <chi>|n   le dici chi e' "
        "stato: CAPOSTAZIONE, ATTORE, ASTRONOMO o MARINAIO\n  |wSCEGLI SILENZIO|n   strappi i cavi, e non le dici "
        "nessun nome",
        "The hand stands at three, whatever time it was a moment ago. \"This is WHPL, Arkham\", says Wanda. \"Who was "
        "it?\" The microphone is open. Whatever you say, the voice will learn.\n"
        "  |wCHOOSE <whom>|n   tell it who did it: STATIONMASTER, ACTOR, ASTRONOMER or SAILOR\n"
        "  |wCHOOSE SILENCE|n   tear out the wires, and give it no name at all")
    if stato.ha("confessione"):
        testo += T(
            "\nE hai il cristallo. Rimesso al suo posto, la voce sentirebbe soltanto te: un'ultima parola, e "
            "ripeterebbe quella. Se sai quale le manca, |wSCEGLI <parola>|n.",
            "\nAnd you have the crystal. Back in its socket, the voice would hear no one but you: one last word, and "
            "it would repeat that. If you know which one it is missing, |wCHOOSE <word>|n.")
    return testo


FINALE_CONGEDO = T(
    "\nIl cristallo entra nell'innesto con uno scatto, e per la prima volta la voce tace per ascoltare. Leggi il "
    "cartello piano, come lo leggeva lei: \"Qui WHPL, Arkham. Fine delle trasmissioni. Buonanotte.\" Un lungo "
    "respiro. \"Buona\", dice Wanda. \"Buona. Notte.\" Lo dice di nuovo, piu' lontano, e sotto la sua se ne sentono "
    "altre: un frenatore, un'attrice, un professore, un uomo che sa di sale. Se ne vanno una alla volta, salutando. "
    "Poi la spia si spegne. Torna in |wstudio|n.",
    "\nThe crystal clicks into its socket, and for the first time the voice falls silent to listen. You read the "
    "sign slowly, the way she used to: \"This is WHPL, Arkham. End of transmission. Goodnight.\" A long breath. "
    "\"Good\", says Wanda. \"Good. Night.\" She says it again, farther away, and beneath her voice you hear others: "
    "a brakeman, an actress, a professor, a man who sounds of salt. They leave one at a time, saying goodnight. Then "
    "the lamp goes out. Go back to the |wstudio|n.")
FINALE_NOME = T(
    "\nTi avvicini al microfono e dici chi e' stato. La voce lo ripete. Lo ripete ancora, e la terza volta non e' "
    "piu' quella di Wanda: e' {chi}, e sta raccontando del tetto, del pugno chiuso, di quanto era leggera. "
    "Dall'altra parte di Arkham qualcuno, in quel momento, smette di parlare a meta' di una frase. Era la persona "
    "giusta. Ti accorgi che alla voce non importava. Torna in |wstudio|n.",
    "\nYou lean into the microphone and say who it was. The voice repeats it. It repeats it again, and the third "
    "time it is no longer Wanda's: it is {chi}, telling of the roof, of the closed fist, of how light she was. "
    "Across Arkham, at that very moment, someone stops talking in the middle of a sentence. It was the right person. "
    "You realize that the voice did not care. Go back to the |wstudio|n.")
FINALE_INNOCENTE = T(
    "\nTi avvicini al microfono e dici un nome. La voce lo ripete. Lo ripete ancora, e la terza volta non e' piu' "
    "quella di Wanda: e' {chi}, e chiede che cosa ha fatto. Lo chiede bene, con parole sue. Poi le parole finiscono. "
    "\"Qui WHPL, Arkham\", dice. \"Chi e' stato?\" Riapri il taccuino, e la seconda volta ci vedi quello che c'era "
    "gia' la prima: due delle tre prove non erano sue. Torna in |wstudio|n.",
    "\nYou lean into the microphone and say a name. The voice repeats it. It repeats it again, and the third time it "
    "is no longer Wanda's: it is {chi}, asking what he has done. He asks it well, in words of his own. Then the "
    "words run out. \"This is WHPL, Arkham\", he says. \"Who was it?\" You open your notebook again, and this time "
    "you see what was there all along: two of the three pieces of evidence were not his. Go back to the |wstudio|n.")
FINALE_SILENZIO = T(
    "\nNon dici niente. Infili le mani fra i cavi e tiri. La corrente ti sale fino ai denti, le valvole scoppiano "
    "una dopo l'altra, la spia si spegne. Nel buio la voce finisce la frase lo stesso, ma non e' piu' Wanda: e' un "
    "respiro corto, trattenuto, di chi ha paura e non vuole farlo sentire. E' il tuo. Ha imparato quello. E chi ha "
    "ucciso Wanda, stanotte, dorme. Torna in |wstudio|n.",
    "\nYou say nothing. You thrust your hands among the wires and pull. The current climbs to your teeth, the tubes "
    "burst one after another, the lamp goes out. In the dark the voice finishes its sentence all the same, but it is "
    "no longer Wanda: it is a short, held breath, the breath of someone afraid who does not want it heard. It is "
    "yours. That is what it has learned. And tonight whoever killed Wanda is asleep. Go back to the |wstudio|n.")


def _scegli(caso, personaggio, stato, parole):
    """CHOOSE <...> davanti al microfono."""
    parole = set(parole)
    nominati = [chiave for chiave, voce in SOSPETTATI.items() if {chiave, voce.en} & parole]
    if len(nominati) == 1:
        voce = SOSPETTATI[nominati[0]]
        stato.dati["preso"] = nominati[0]
        stato.salva()
        if voce is _colpevole(stato):
            finale, testo = "nome", FINALE_NOME.format(chi=voce.chi)  # non tradurre
        else:
            finale, testo = "innocente", FINALE_INNOCENTE.format(chi=voce.chi)  # non tradurre
    elif {"silenzio", "silence"} & parole:
        finale, testo = "silenzio", FINALE_SILENZIO  # non tradurre
    elif BUONANOTTE & parole and stato.ha("confessione"):
        finale, testo = "congedo", FINALE_CONGEDO  # non tradurre
    elif BUONANOTTE & parole:
        personaggio.msg(T(
            "\"Buona...\", prova la voce. \"Buona...\" Poi un fruscio, e ricomincia da capo. Era la parola giusta, "
            "ma senza il cristallo la voce sente tutta Arkham insieme, e tu sei solo un sussurro fra gli altri.",
            "\"Good...\", the voice tries. \"Good...\" Then a hiss, and it starts all over again. It was the right "
            "word, but without the crystal the voice hears all of Arkham at once, and you are only one whisper among "
            "many."))
        return
    else:
        personaggio.msg(T(
            "Lo dici. La voce lo ripete una volta, senza interesse, poi torna alla sua domanda. Non e' questo.",
            "You say it. The voice repeats it once, without interest, then goes back to its question. This is not it."))
        return
    from world.sanita import perdi_sanita

    caso.risolvi(personaggio, finale, orrore(testo))
    perdi_sanita(personaggio, SANITA_FINALE[finale])
    personaggio.db.alignment = max(-1000, min(1000, (personaggio.db.alignment or 0) + ALLINEAMENTO_FINALE[finale]))


# ---------------------------------------------------------------------
# Aiuti: dal piu' urgente
# ---------------------------------------------------------------------
def _da_sentire(personaggio):
    """I visitatori che mancano, e dove trovarli."""
    stato = Stato(personaggio, ID)
    return T(
        "Restano da sentire i visitatori di Wanda: {elenco}. |wCHIEDI <chi> WANDA|n.",
        "There are still visitors of Wanda's to hear: {elenco}. |wASK <whom> WANDA|n.").format(
            elenco=unisci("; ", [unisci(", ", [voce.chi, voce.dove]) for chiave, voce in SOSPETTATI.items()
                                 if not stato.ha(chiave)]))


AIUTI = (
    (lambda s: s.fase == RITORNO, T(
        "Lo speaker aspetta di sapere com'e' andata: |wCHIEDI SPEAKER|n, a Radio WHPL.",
        "The announcer is waiting to hear how it went: |wASK ANNOUNCER|n, at WHPL Radio.")),
    (lambda s: not s.ha("disco", "visite", "cenere", "cristallo"), T(
        "Nella cabina di Radio WHPL, in viale Peabody Nord, non hai ancora guardato tutto: il disco, il registro, il "
        "posacenere, il trasmettitore.",
        "You have not looked at everything in the control room of WHPL Radio, on North Peabody Avenue: the record, the "
        "register, the ashtray, the transmitter.")),
    (lambda s: not s.ha("antenna"), T(
        "Dalla cabina una scala sale sul tetto: |wGUARDA TELAIO|n.",
        "From the control room a ladder climbs to the roof: |wLOOK LOOP|n.")),
    (lambda s: not s.ha("quaderno"), T(
        "Wanda andava a messa a San Stanislao, in via Derby Est: |wCHIEDI WOJCIK WANDA|n.",
        "Wanda went to mass at St. Stanislaus', on East Derby Street: |wASK WOJCIK WANDA|n.")),
    (lambda s: not s.ha("striscia"), T(
        "Quello che Wanda aveva addosso e' al Centro Medico, in via West Sud: |wCHIEDI INFERMIERA WANDA|n.",
        "What Wanda had on her is at the Medical Center, on South West Street: |wASK NURSE WANDA|n.")),
    (lambda s: not s.ha(*SOSPETTATI), _da_sentire),
    (lambda s: not s.sa("imita"), T(
        "Il disco e il quaderno parlano della stessa voce.",
        "The record and the diary speak of the same voice.")),
    (lambda s: not s.sa("movente"), T(
        "Dal trasmettitore manca un pezzo, e chi veniva in visita aveva qualcosa da perdere.",
        "A piece is missing from the transmitter, and those who came to visit had something to lose.")),
    (lambda s: _prove_raccolte(s) < 2 and not s.ha("confessione"), T(
        "La cenere, l'antenna e la striscia parlano di chi ha ucciso Wanda. Confrontale con le abitudini dei "
        "quattro, nel taccuino, e |wCOLLEGA|n una prova a un nome. Ne bastano due.",
        "The ash, the aerial and the strip speak of whoever killed Wanda. Compare them with the habits of the four, "
        "in your notebook, and |wCOMBINE|n a piece of evidence with a name. Two are enough.")),
    (lambda s: not s.segnato("confessato") and not s.segnato("bruciato"), T(
        "Due prove indicano un nome solo. Prima di scegliere puoi chiedergli la confessione, |wCHIEDI <chi> "
        "CONFESSIONE|n: ma a uno solo, e se sbagli il cristallo sparisce. Oppure, in cabina: |wSCEGLI|n.",
        "Two pieces of evidence point to a single name. Before choosing you can ask him to confess, |wASK <whom> "
        "CONFESSION|n: but only one of them, and if you are wrong the crystal is gone. Or, in the control room: "
        "|wCHOOSE|n.")),
    (lambda s: s.ha("confessione"), T(
        "Hai il cristallo. La voce ripete soltanto quello che sente, e c'e' una parola che Wanda non le ha mai "
        "lasciato sentire: e' scritta anche in cabina, sopra il microfono. |wSCEGLI|n.",
        "You have the crystal. The voice only repeats what it hears, and there is one word Wanda never let it hear: "
        "it is also written in the control room, above the microphone. |wCHOOSE|n.")),
    (lambda s: True, T(
        "Il cristallo e' perduto, ma sai abbastanza. In cabina: |wSCEGLI|n.",
        "The crystal is lost, but you know enough. In the control room: |wCHOOSE|n.")),
)


def _riga_finale(testo, chi):
    """La riga del taccuino, con il nome di chi c'entra."""
    return lambda personaggio: testo.format(chi=SOSPETTATI[_dati(personaggio)[chi]].chi)


FINALI = {
    "congedo": _riga_finale(
        T("Caso risolto: {chi} ha confessato, e la frequenza ha imparato la buonanotte.",
          "Case solved: {chi} confessed, and the frequency learned to say goodnight."), "colpevole"),
    "nome": _riga_finale(
        T("Caso risolto: a uccidere Wanda e' stato {chi}. L'hai detto alla voce, e la voce se l'e' preso.",
          "Case solved: it was {chi} who killed Wanda. You told the voice, and the voice took him."), "preso"),
    "silenzio": T("Caso chiuso senza un nome. La frequenza ha imparato il tuo respiro.",
                  "Case closed without a name. The frequency has learned your breathing."),
    "innocente": _riga_finale(
        T("Caso chiuso male: la voce si e' presa {chi}, che non aveva fatto niente.",
          "Case closed badly: the voice took {chi}, who had done nothing."), "preso"),
}

CASO = Caso(
    id=ID,
    id_en="dead_frequency",  # non tradurre
    titolo=T("La frequenza morta", "The Dead Frequency"),
    deed="deed_20003",
    inizio=T("Per cominciare: |wCHIEDI SPEAKER|n, a Radio WHPL, viale Peabody Nord.",
             "To begin: |wASK ANNOUNCER|n, at WHPL Radio, North Peabody Avenue."),
    stanze=STANZE, uscite=USCITE, indizi=INDIZI, deduzioni=DEDUZIONI, dettagli=DETTAGLI,
    battute=BATTUTE, aiuti=AIUTI, finali=FINALI, scelte=_scelte, scegli=_scegli,
    prepara=_prepara, mancato=_mancato,
    xp=400, oro=200, practice=4,
)
