"""
Le allucinazioni (mondo vivo, seconda tornata, 23 dicembre 2026).

DALLA FONTE
-----------
- "As your character's sanity erodes, they will begin to act strangely"
  (helps/sanity.txt): fin qui valeva solo in combattimento, vedi
  world/sanita.py:azione_erratica_possibile.
- Il flag HALLUCINATING, "The character is hallucinating (annoying!)"
  (immhelp_flags.txt), e l'incantesimo HALLUCINATE, che "severely
  confuses the mind of the target character, using arcane magic to bring
  figments of their imagination to life" (helps/hallucinate.txt).

SCELTE DI DESIGN (la fonte non dice nulla)
------------------------------------------
Sotto SOGLIA_ERRATICO di sanita' (30), ogni tanto, il personaggio sente e
vede cose che non ci sono; sotto SOGLIA_GRAVE (10) piu' spesso. Le vede
solo lui: nella stanza nessun altro riceve niente. Quattro tipi:

- suoni, secondo il luogo;
- voci di nessuno;
- sguardi: un PNG presente sembra sbagliato, per un istante;
- presenze: qualcuno compare fra i presenti di LOOK, e resta finche' non
  lo si guarda, non lo si tocca, non si esce o non passa un paio di minuti.

CHE COSA NON FANNO MAI
----------------------
- Non toccano niente che serva a giocare: uscite, barre, mappa e pacchetti
  GMCP dicono sempre il vero, e nessun testo nomina direzioni, punti
  ferita, oro o oggetti.
- Non mettono parole in bocca a un giocatore o a un personaggio del mondo:
  le voci non sono di nessuno. E dove un'indagine ha qualcosa da scoprire
  tacciono, per non somigliare a un indizio.
- Non tolgono niente: ne' punti, ne' oggetti, ne' turni.
- Non arrivano in combattimento, nel sonno, nei menu o mentre la mente e'
  altrove.

La prima volta il gioco spiega che cosa succede e come si cura; poi no.
Tutto sta in ndb: un reload riporta alla ragione.
"""

import random
import time

from world.colori import AMBIENTE, RESET
from world.lingua import N, T, lingua_di
from world.posizione import DORMENDO

# Probabilita' (percentuale) a ogni giro dello script, cioe' ogni minuto
PROBABILITA_ALLUCINAZIONE = 20
PROBABILITA_ALLUCINAZIONE_GRAVE = 45

# Quanto resta una presenza, in secondi: la toglie il primo giro dopo
DURATA_PRESENZA = 75

# Quante delle ultime allucinazioni non si ripetono
MEMORIA = 12

# tipo -> peso, secondo la gravita'
PESI_LIEVI = {"suono": 5, "voce": 3, "sguardo": 2, "presenza": 2}
PESI_GRAVI = {"suono": 3, "voce": 3, "sguardo": 3, "presenza": 4}


# ---------------------------------------------------------------------
# I testi
# ---------------------------------------------------------------------

SUONI = (
    T("Qualcosa gratta dentro il muro, piano, con metodo.",
      "Something scratches inside the wall, softly, methodically."),
    T("Un telefono squilla tre volte. Qui non c'e' nessun telefono.",
      "A telephone rings three times. There is no telephone here."),
    T("Senti masticare, vicino. Poi smette, come chi si accorge di essere ascoltato.",
      "You hear chewing, close by. Then it stops, like someone who realizes they are being listened to."),
    T("Il tuo cuore perde un colpo. Un altro cuore, da qualche parte, lo recupera.",
      "Your heart skips a beat. Another heart, somewhere, makes up for it."),
    T("Un orologio ticchetta all'indietro.", "A clock is ticking backwards."),
    T("Qualcuno respira allo stesso tuo ritmo. Trattieni il fiato: lui no.",
      "Someone is breathing in time with you. You hold your breath: they do not."),
    T("Un cane abbaia, lontano, e a meta' del latrato comincia a ridere.",
      "A dog barks, far away, and halfway through the bark it begins to laugh."),
    T("Una nota bassa sale dal pavimento. La senti nei denti, non nelle orecchie.",
      "A low note rises from the ground. You feel it in your teeth, not in your ears."),
    T("Passi alle tue spalle. Ti fermi: uno in piu'.",
      "Footsteps behind you. You stop: one more."),
    T("Una pagina si gira, proprio accanto al tuo orecchio.",
      "A page turns, right next to your ear."),
)

# I suoni dei luoghi: le aree di world/meteo.py all'aperto, "chiuso" per
# tutto il resto
SUONI_DEI_LUOGHI = {
    "arkham": (
        T("Tutte le campane di Arkham suonano insieme, senza rumore.",
          "All the bells of Arkham ring at once, without a sound."),
        T("Dietro una finestra buia qualcuno accorda un violino che non ha corde.",
          "Behind a dark window someone is tuning a violin that has no strings."),
        T("Il fiume, da qui, non si dovrebbe sentire. Sta contando.",
          "You should not be able to hear the river from here. It is counting."),
        T("I lampioni ronzano una ninna nanna che conoscevi.",
          "The streetlamps hum a lullaby you used to know."),
    ),
    "cairo": (
        T("Sotto la sabbia qualcuno bussa, con educazione.",
          "Someone is knocking under the sand, politely."),
        T("Il vento legge ad alta voce un elenco di nomi. Il tuo e' il prossimo.",
          "The wind is reading a list of names aloud. Yours is next."),
        T("Un flauto suona da dentro una pietra.", "A flute is playing from inside a stone."),
    ),
    "dreamlands": (
        T("Senti il tuo respiro di chi dorme, lontanissimo, da qualche parte sopra le nuvole.",
          "You hear your own sleeping breath, very far away, somewhere above the clouds."),
        T("Una sveglia suona nel mondo di sopra. Nessuno la spegne.",
          "An alarm clock is ringing in the world above. No one turns it off."),
        T("L'erba, al tuo passaggio, sussurra le cose che hai pensato ieri.",
          "As you pass, the grass whispers the things you thought yesterday."),
    ),
    "chiuso": (
        T("Al piano di sopra qualcuno trascina una sedia. Ma c'e', un piano di sopra?",
          "Upstairs someone drags a chair. But is there an upstairs?"),
        T("Le pareti si avvicinano di un dito. Forse due.",
          "The walls come closer by an inch. Perhaps two."),
        T("Qualcuno, dall'altra parte della parete, ripete ogni rumore che fai.",
          "Someone on the other side of the wall repeats every noise you make."),
        T("Dell'acqua gocciola, da qualche parte. Ogni goccia cade verso l'alto.",
          "Water is dripping somewhere. Every drop falls upward."),
    ),
}

# Di nessuno: mai attribuite a chi e' nella stanza
VOCI = (
    T("Una voce, vicinissima: \"{nome}\". Ti volti. Nessuno.",
      "A voice, very close: \"{nome}\". You turn around. No one."),
    T("\"Non adesso\", dice qualcuno dentro la tua testa. Non parlava con te.",
      "\"Not now\", says someone inside your head. They were not talking to you."),
    T("Per un attimo capisci tutto. Poi capisci di aver capito male.",
      "For a moment you understand everything. Then you understand you were wrong."),
    T("Una voce di bambino conta fino a sette, e si ferma a sei.",
      "A child's voice counts to seven, and stops at six."),
    T("\"{nome} crede ancora di vegliare?\" \"Lascia che lo creda.\"",
      "\"Does {nome} still believe this is waking?\" \"Let them.\""),
    T("Qualcuno ti ringrazia, commosso, per una cosa che non hai ancora fatto.",
      "Someone thanks you, moved, for something you have not done yet."),
    T("Ti torna in mente la voce di tua madre. Usa parole che non esistono.",
      "Your mother's voice comes back to you. It uses words that do not exist."),
    T("\"Quasi\", sospira qualcuno.", "\"Almost\", someone sighs."),
    T("Un coro mormora sotto i tuoi piedi, e sbaglia apposta sempre la stessa nota.",
      "A choir murmurs beneath your feet, always getting the same note wrong on purpose."),
    T("Senti raccontare la tua vita, in fretta, da qualcuno che l'ha letta.",
      "You hear your life being told, in a hurry, by someone who has read it."),
)

SGUARDI = (
    T("Per un istante {chi} ha gli occhi di qualcun altro.",
      "For an instant {chi} has someone else's eyes."),
    T("L'ombra di {chi} si muove con un attimo di ritardo.",
      "The shadow of {chi} moves a moment too late."),
    T("Guardi {chi} e non trovi piu' la faccia. Poi torna, un po' spostata.",
      "You look at {chi} and can no longer find the face. Then it comes back, slightly out of place."),
    T("Conti le dita di {chi}. Conti di nuovo. Meglio non contare.",
      "You count the fingers of {chi}. You count again. Better not to count."),
    T("Giureresti che {chi}, un momento fa, fosse un ritratto appeso.",
      "You could swear that a moment ago {chi} was a portrait hanging on a wall."),
    T("Dalla bocca chiusa di {chi} esce un filo di fumo nero. Poi niente.",
      "A thread of black smoke comes from the closed mouth of {chi}. Then nothing."),
    T("Tutto si ferma, tranne {chi}, che ti guarda e aspetta. Poi tutto riprende.",
      "Everything stops except {chi}, who looks at you and waits. Then everything starts again."),
)

# chiave -> come compare fra i presenti, che cosa succede
PRESENZE = {
    "bambina": {
        "nome": T("una bambina bagnata", "a dripping wet little girl"),
        "alias": ("bambina", "bagnata", "girl", "little girl"),  # non tradurre: parole
        "arriva": T("Una bambina bagnata fradicia e' qui, e ti fissa. Non l'hai vista arrivare.",
                    "A dripping wet little girl is here, staring at you. You did not see her arrive."),
        "guarda": T("Ti chini per guardarla meglio. A terra non c'e' nemmeno una goccia d'acqua. Non c'e' nemmeno lei.",
                    "You bend down for a better look. There is not a drop of water on the ground. There is no girl either."),
        "svanisce": T("Dove c'era la bambina bagnata non c'e' nessuno. Il pavimento e' asciutto.",
                      "Where the wet little girl was, there is no one. The ground is dry."),
    },
    "uomo_senza_volto": {
        "nome": T("un uomo col cappello", "a man in a hat"),
        "alias": ("uomo", "cappello", "man", "hat"),  # non tradurre: parole
        "arriva": T("Un uomo col cappello sta in piedi un po' troppo vicino. Tiene la testa bassa.",
                    "A man in a hat is standing a little too close. He keeps his head down."),
        "guarda": T("L'uomo solleva il cappello per salutare. Sotto non c'e' niente. Poi non c'e' piu' neanche il cappello.",
                    "The man lifts his hat in greeting. There is nothing beneath it. Then there is no hat either."),
        "svanisce": T("L'uomo col cappello non e' piu' qui. Forse si e' stancato di aspettarti.",
                      "The man in the hat is no longer here. Perhaps he grew tired of waiting for you."),
    },
    "te": {
        "nome": T("una figura con i tuoi vestiti", "a figure wearing your clothes"),
        "alias": ("figura", "vestiti", "figure", "clothes"),  # non tradurre: parole
        "arriva": T("C'e' qualcuno, di spalle. Ha i tuoi vestiti.",
                    "Someone is here, facing away. They are wearing your clothes."),
        "guarda": T("La figura si volta. Per un momento sei tu a essere di spalle. Poi sei di nuovo l'unica persona "
                    "coi tuoi vestiti.",
                    "The figure turns around. For a moment you are the one facing away. Then you are once more the only "
                    "person wearing your clothes."),
        "svanisce": T("La figura con i tuoi vestiti non c'e' piu'. Controlli: li hai addosso tu.",
                      "The figure wearing your clothes is gone. You check: you are the one wearing them."),
    },
    "medico": {
        "nome": T("un medico in camice", "a doctor in a white coat"),
        "alias": ("medico", "camice", "doctor", "coat"),  # non tradurre: parole
        "arriva": T("Un medico in camice prende appunti e scuote la testa.",
                    "A doctor in a white coat is taking notes and shaking his head."),
        "guarda": T("\"Reagisce\", scrive il medico, e chiude il taccuino. Con il taccuino si chiude anche lui.",
                    "\"Responsive\", writes the doctor, and closes his notebook. He closes along with it."),
        "svanisce": T("Il medico in camice se n'e' andato. Resta un odore di etere, poi neanche quello.",
                      "The doctor in the white coat has left. A smell of ether lingers, then not even that."),
    },
    "sedia": {
        "nome": T("una vecchia sulla sua sedia", "an old woman in her chair"),
        "alias": ("vecchia", "sedia", "old woman", "woman", "chair"),  # non tradurre: parole
        "arriva": T("Una vecchia lavora a maglia sulla sua sedia, come se fosse qui da sempre.",
                    "An old woman is knitting in her chair, as if she had always been here."),
        "guarda": T("La vecchia alza il lavoro perche' tu lo veda. Sono nomi. Sfila un punto, e si disfa tutta.",
                    "The old woman holds up her work for you to see. It is names. She slips a stitch, and all of her "
                    "unravels."),
        "svanisce": T("La vecchia e la sedia non ci sono piu'. Ti resta fra le dita un filo di lana, e poi neanche quello.",
                      "The old woman and the chair are gone. A strand of wool stays between your fingers, and then not "
                      "even that."),
    },
    "cane": {
        "nome": T("un cane nero seduto", "a black dog, sitting"),
        "alias": ("cane", "nero", "dog", "black dog"),  # non tradurre: parole
        "arriva": T("Un cane nero e' seduto qui. Ti guarda come si guarda chi e' in ritardo.",
                    "A black dog is sitting here. It looks at you the way one looks at someone who is late."),
        "guarda": T("Il cane inclina la testa e apre la bocca per parlare. Ci ripensa, e smette di esserci.",
                    "The dog tilts its head and opens its mouth to speak. It thinks better of it, and stops being there."),
        "svanisce": T("Il cane nero non c'e' piu'. Nessuno l'ha visto andare via, nemmeno tu.",
                      "The black dog is gone. No one saw it leave, not even you."),
    },
    "folla": {
        "nome": T("molta gente in silenzio", "a great many silent people"),
        "alias": ("gente", "folla", "people", "crowd"),  # non tradurre: parole
        "arriva": T("All'improvviso il posto e' pieno di gente che non dice niente. Guardano tutti te.",
                    "Suddenly the place is full of people who say nothing. They are all looking at you."),
        "guarda": T("Cerchi un volto fra tanti. E' sempre lo stesso volto. Batti le palpebre, e il posto e' vuoto.",
                    "You look for one face among the many. It is always the same face. You blink, and the place is empty."),
        "svanisce": T("La folla silenziosa non c'e' piu'. L'aria e' ancora calda.",
                      "The silent crowd is gone. The air is still warm."),
    },
}

TOCCATA = T("Le tue mani attraversano l'aria. {chi}: non c'era. Non c'e' mai stato nessuno.",
            "Your hands pass through empty air. {chi}: not there. No one ever was.")

SPIEGAZIONE = T(
    "|x(La tua sanita' e' scesa a {sanita}: sotto {soglia} la mente inganna, e vedi e senti cose che non ci sono. "
    "Non ti tolgono nulla, ma le uscite, la mappa e le barre sono le sole cose certe. Si cura con |wTERAPIA|x, da un "
    "terapeuta nelle stanze di partenza, o con la Psicologia di un altro personaggio. |wAIUTO SANITA|x.)|n",
    "|x(Your sanity has dropped to {sanita}: below {soglia} the mind plays tricks, and you see and hear things that "
    "are not there. They take nothing from you, but only the exits, the map and the bars are certain. It is cured with "
    "|wTHERAPY|x, from a therapist in the starting rooms, or with another character's Psychology. |wHELP SANITY|x.)|n")


# ---------------------------------------------------------------------
# Chi e quando
# ---------------------------------------------------------------------

def gravita(personaggio):
    """0 = nessuna allucinazione, 1 = ogni tanto, 2 = spesso."""
    from world import sanita

    if (personaggio.db.stati or {}).get("allucinato"):
        return 2   # l'incantesimo Allucina, a qualunque sanita'
    valore = personaggio.db.sanity
    if valore is None:
        return 0
    if valore <= sanita.SOGLIA_GRAVE:
        return 2
    return 1 if valore <= sanita.SOGLIA_ERRATICO else 0


def _in_un_indagine(personaggio):
    """Una stanza che esiste solo per un caso, o un luogo in cui un caso
    aperto del personaggio ha qualcosa da guardare o da chiedere."""
    from world.indagini import casi_in_corso
    from world.indagini.motore import luogo_di

    stanza = personaggio.location
    if stanza.db.indagine or stanza.db.caso_harlow:
        return True
    luogo = luogo_di(personaggio)
    return luogo is not None and any(luogo in c.dettagli or luogo in c.battute for c in casi_in_corso(personaggio))


def puo_allucinare(personaggio):
    """Vero se e' un momento in cui un'allucinazione non disturba il gioco:
    vedi la nota in cima al file."""
    stanza = personaggio.location
    if stanza is None or not personaggio.vivo or not personaggio.db.active_profession:
        return False
    if personaggio.db.combat_target or personaggio.db.mente_altrove is not None:
        return False
    if (personaggio.db.stati or {}).get("addormentato") or personaggio.db.posizione == DORMENDO:
        return False
    if personaggio.ndb._evmenu or personaggio.ndb._evmore:
        return False
    return not _in_un_indagine(personaggio)


def tick_allucinazioni():
    """Dall'AllucinazioniScript, una volta al minuto."""
    from typeclasses.scripts import personaggi_in_gioco

    for personaggio in personaggi_in_gioco():
        if personaggio.ndb.allucinazione and _scade(personaggio):
            continue
        grado = gravita(personaggio)
        if not grado:
            continue
        rischio = PROBABILITA_ALLUCINAZIONE_GRAVE if grado == 2 else PROBABILITA_ALLUCINAZIONE
        if random.randint(1, 100) <= rischio and puo_allucinare(personaggio):
            provoca(personaggio, grado)


# ---------------------------------------------------------------------
# Le allucinazioni
# ---------------------------------------------------------------------

def _scegli(personaggio, tipo, quante):
    """Un indice che non sia fra gli ultimi usciti a questo personaggio."""
    recenti = list(personaggio.ndb.allucinazioni_recenti or [])
    possibili = [i for i in range(quante) if (tipo, i) not in recenti] or list(range(quante))
    indice = random.choice(possibili)
    personaggio.ndb.allucinazioni_recenti = (recenti + [(tipo, indice)])[-MEMORIA:]
    return indice


def _suono(personaggio):
    from world.meteo import area_aperta

    luogo = area_aperta(personaggio.location) or "chiuso"
    testi = SUONI + SUONI_DEI_LUOGHI[luogo]
    # l'indice dei suoni di un luogo dipende dal luogo: si ricorda quale
    indice = _scegli(personaggio, "suono", len(testi)) if luogo == "chiuso" else _scegli(
        personaggio, "suono-" + luogo, len(testi))
    return testi[indice]


def _voce(personaggio):
    return VOCI[_scegli(personaggio, "voce", len(VOCI))].format(nome=personaggio.key)


def _sguardo(personaggio):
    """Un PNG che il personaggio vede davvero; None se non c'e'. Mai un
    giocatore, mai chi ha una parte in un'indagine o in una missione."""
    from typeclasses.npcs import NPC

    presenti = [
        o for o in personaggio.location.contents
        if isinstance(o, NPC) and o.vivo and not o.db.indagine and not o.db.caso_di
        and not o.db.bersaglio_missione_di and not o.sessions.count() and o.access(personaggio, "view", default=True)
    ]
    if not presenti:
        return None
    return SGUARDI[_scegli(personaggio, "sguardo", len(SGUARDI))].format(chi=N(random.choice(presenti)))


def _presenza(personaggio):
    chiavi = list(PRESENZE)
    chiave = chiavi[_scegli(personaggio, "presenza", len(chiavi))]
    personaggio.ndb.allucinazione = {
        "chiave": chiave, "stanza": personaggio.location.id, "fino_a": time.time() + DURATA_PRESENZA}
    return PRESENZE[chiave]["arriva"]


_TIPI = {"suono": _suono, "voce": _voce, "sguardo": _sguardo, "presenza": _presenza}


def provoca(personaggio, grado=None, tipo=None):
    """Un'allucinazione adesso. Ritorna il tipo, o None se non c'e' una
    stanza. La chiama il giro dello script e l'incantesimo Allucina."""
    from world.illuminazione import si_vede

    if personaggio.location is None:
        return None
    if tipo is None:
        pesi = dict(PESI_GRAVI if (grado or gravita(personaggio)) == 2 else PESI_LIEVI)
        # al buio si sente soltanto; e una presenza alla volta basta
        if not si_vede(personaggio) or (personaggio.db.stati or {}).get("cieco"):
            pesi.pop("sguardo"), pesi.pop("presenza")
        elif presenza_di(personaggio):
            pesi.pop("presenza")
        tipo = random.choices(list(pesi), weights=list(pesi.values()))[0]
    testo = _TIPI[tipo](personaggio)
    if testo is None:   # nessuno da guardare
        tipo, testo = "suono", _suono(personaggio)
    # lo stesso colore delle frasi d'ambiente vere: distinguerle non e' facile
    personaggio.msg(AMBIENTE + testo + RESET)
    _spiega(personaggio)
    return tipo


def _spiega(personaggio):
    """La prima volta in assoluto, e solo se la causa e' la sanita'."""
    from world import sanita

    valore = personaggio.db.sanity
    if personaggio.db.allucinazioni_spiegate or valore is None or valore > sanita.SOGLIA_ERRATICO:
        return
    personaggio.db.allucinazioni_spiegate = True
    personaggio.msg(SPIEGAZIONE.format(sanita=valore, soglia=sanita.SOGLIA_ERRATICO))


# ---------------------------------------------------------------------
# Le presenze
# ---------------------------------------------------------------------

def presenza_di(osservatore, stanza=None):
    """La voce di PRESENZE che <osservatore> vede nella stanza (la sua, se
    non detta), o None."""
    ndb = getattr(osservatore, "ndb", None)
    dati = getattr(ndb, "allucinazione", None) if ndb is not None else None
    if not dati:
        return None
    stanza = stanza or osservatore.location
    if stanza is None or stanza.id != dati["stanza"]:
        return None
    return PRESENZE.get(dati["chiave"])


def _scade(personaggio):
    """Toglie una presenza lasciata indietro o rimasta abbastanza. Vero se
    l'ha appena fatta svanire davanti agli occhi di chi la vedeva."""
    presenza = presenza_di(personaggio)
    if presenza is None:
        personaggio.ndb.allucinazione = None
        return False
    if time.time() < personaggio.ndb.allucinazione["fino_a"]:
        return True   # e' ancora qui: per ora basta lei
    personaggio.ndb.allucinazione = None
    if not personaggio.db.combat_target:
        personaggio.msg(AMBIENTE + presenza["svanisce"] + RESET)
    return True


def _nominata(personaggio, parola):
    """La presenza, se <parola> la indica, in una delle due lingue."""
    presenza = presenza_di(personaggio)
    parola = parola.strip().lower() if isinstance(parola, str) else ""
    if presenza is None or len(parola) < 2:
        return None
    nomi = {presenza["nome"].per("it"), presenza["nome"].per("en"), *presenza["alias"]}
    return presenza if any(nome == parola or nome.startswith(parola) for nome in nomi) else None


def guardata(personaggio, parola):
    """LOOK <presenza>: a guardarla bene non c'e'. Vero se ha risposto."""
    presenza = _nominata(personaggio, parola)
    if presenza is None:
        return False
    personaggio.ndb.allucinazione = None
    personaggio.msg(AMBIENTE + presenza["guarda"] + RESET)
    return True


def toccata(personaggio, parola):
    """Qualunque altro comando su una presenza (KILL, ASK, GIVE...)."""
    presenza = _nominata(personaggio, parola)
    if presenza is None:
        return False
    personaggio.ndb.allucinazione = None
    nome = presenza["nome"].per(lingua_di(personaggio))
    personaggio.msg(AMBIENTE + TOCCATA.format(chi=nome[0].upper() + nome[1:]) + RESET)
    return True


def avvia_allucinazioni():
    """Avvia lo script globale, se non c'e' gia' (idempotente, come
    world/repop.py:avvia_repop)."""
    from evennia.scripts.models import ScriptDB
    from evennia.utils import create

    esistente = ScriptDB.objects.filter(db_key="allucinazioni")
    if esistente:
        return esistente[0]
    return create.create_script("typeclasses.scripts.AllucinazioniScript")
