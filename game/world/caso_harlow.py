"""
Il caso Harlow: l'indagine guidata di chi comincia (22 dicembre 2026).

Contenuto ORIGINALE del porting, non della fonte: nasce dalla prova fatta
con gli occhi di un nuovo giocatore, che entrava nella sala comune della
Miskatonic senza che nessuno gli dicesse che cosa fare. In un quarto
d'ora insegna giocando i comandi di base (LOOK sui dettagli, muoversi,
ASK, la luce, SAY, KILL), e mostra di che cosa parla il gioco.

La storia: Thomas Harlow, studente, e' sparito da tre notti. Il Dr.
Armitage chiede di cercarlo. Le tappe:

    0 non iniziato
    1 frugare la stanza di Harlow (tre indizi)
    2 chiedere a Ezra Pym, il custode, nell'atrio
    3 scendere nelle cantine e scegliere l'arco giusto
    4 affrontare la cosa che fischia, o dirne il nome
    5 tornare da Armitage
    6 concluso

Due finali: "forza" (la cosa e' uccisa, ma Harlow continua a fischiare)
e "nome" (la cosa e' scacciata, ma il nome resta in testa a chi l'ha
detto). Il nome si ricompone da due meta': la pagina nella stanza e il
graffito nelle gallerie.

STATO
-----
Tutto sta sul personaggio, in db.caso_harlow = {"tappa", "indizi",
"finale"}: luoghi e PNG sono condivisi, ogni giocatore vive il suo caso.
Solo la creatura e' personale: ce n'e' una per giocatore (db.caso_di),
nasce quando entra nella camera e sparisce quando ne esce.

AGGANCI
-------
- typeclasses/characters.py: arrivo nella camera, dopo che la stanza e'
  stata descritta, accoglienza al primo ingresso e rientro;
- typeclasses/rooms.py: uscita dalla camera (db.caso_harlow);
- typeclasses/exits.py: la porta delle cantine e i tre archi;
- typeclasses/npcs.py: la morte della creatura;
- commands/cthulhu.py: LOOK sui dettagli e SAY con il nome;
- commands/cthulhu_indagine.py: ASK e NOTEBOOK; QUEST lo elenca.
"""

from evennia.utils import create, delay, search

from world.colori import orrore, pericolo
from world.lingua import N, T, imposta_bilingue, imposta_inglese, unisci

# I luoghi usano la categoria delle stanze di partenza: il client li mette
# fra i "Luoghi di partenza" e i mostri erranti di Arkham, che si muovono
# solo fra le stanze della loro zona, non ci entrano.
CATEGORIA = "start_room"
TAG_PNG = "start_npc"

QUEST_ID = "caso_harlow"
DEED = "deed_20001"

NON_INIZIATO, STANZA, CUSTODE, CANTINE, CAMERA, RITORNO, CONCLUSO = range(7)

INDIZI_STANZA = ("pagina", "torcia", "muro")
NOME_DELLA_COSA = "ghorath"  # non tradurre

XP_PREMIO = 100          # quanto basta per il primo livello
ORO_PREMIO = 60         # l'oro e' la moneta che i negozi accettano (world/valute.py)
PRACTICE_PREMIO = 2
SECONDI_PRIMA_DELL_ATTACCO = 45
HP_CREATURA = 14
SANITA_ARRIVO = 3
SANITA_NOME = 4
SANITA_ARCO = 1


# ---------------------------------------------------------------------
# Luoghi
# ---------------------------------------------------------------------
STANZE = {
    "caso_dormitorio": (
        T("Dormitorio - La stanza di Harlow", "Dormitory - Harlow's Room"),
        T("Una stanza stretta sotto il tetto, abbandonata di fretta. La scrivania "
          "e' coperta di carte, con un cassetto rimasto socchiuso. Il letto non sta "
          "dove dovrebbe: qualcuno l'ha trascinato via dal muro. Dalla finestra "
          "si vede il cortile, e nient'altro che spieghi l'odore di pietra umida.",
          "A narrow room under the roof, abandoned in a hurry. The desk is covered "
          "with papers, its drawer left ajar. The bed is not where it should be: "
          "someone has dragged it away from the wall. The window shows the "
          "courtyard, and nothing that would explain the smell of damp stone."),
    ),
    "caso_cantine": (
        T("Cantine della Miskatonic", "Miskatonic Cellars"),
        T("Casse di libri mai catalogati, stufe spente, un secolo di polvere. "
          "Nella polvere c'e' una fila di impronte che va verso il fondo, dove il "
          "mattone lascia il posto a una pietra molto piu' vecchia "
          "dell'universita'. Le impronte vanno in una direzione sola.",
          "Crates of books never catalogued, cold stoves, a century of dust. In "
          "the dust a line of footprints leads to the far end, where the brick "
          "gives way to stone much older than the university. The footprints go "
          "one way only."),
    ),
    "caso_gallerie": (
        T("Gallerie sotto la Miskatonic", "Tunnels Beneath Miskatonic"),
        T("Il corridoio finisce davanti a tre archi di pietra, ognuno con un segno "
          "sulla chiave di volta: una mezzaluna, una spirale, una stella. Da "
          "qualche parte, oltre, qualcuno fischia una melodia che non finisce mai. "
          "Il muro accanto agli archi e' coperto di graffi.",
          "The corridor ends before three stone arches, each with a sign on its "
          "keystone: a crescent, a spiral, a star. Somewhere beyond, someone is "
          "whistling a tune that never ends. The wall beside the arches is covered "
          "in scratches."),
    ),
    "caso_camera": (
        T("La camera murata", "The Walled Chamber"),
        T("Una stanza senza porte, chiusa da un secolo e riaperta a mani nude. Nel "
          "pavimento e' inciso un cerchio, consumato come da un passo che gira "
          "sempre nello stesso verso. L'aria trema appena, come dopo una nota "
          "tenuta troppo a lungo.",
          "A room without doors, sealed for a century and opened again with bare "
          "hands. A circle is carved into the floor, worn down as if by footsteps "
          "always turning the same way. The air trembles faintly, as it does after "
          "a note held too long."),
    ),
}
STANZE_BUIE = ("caso_cantine", "caso_gallerie")

# (da, chiave italiana, nome inglese, alias inglesi, a). "ingresso" e'
# l'atrio della Miskatonic, che esiste gia'.
USCITE = (
    ("ingresso", "dormitorio", "dormitory", ("dorm",), "caso_dormitorio"),  # non tradurre: chiavi
    ("caso_dormitorio", "atrio", "entrance hall", ("entrance",), "ingresso"),  # non tradurre: chiavi
    ("ingresso", "cantine", "cellars", ("cellar",), "caso_cantine"),  # non tradurre: chiavi
    ("caso_cantine", "atrio", "entrance hall", ("entrance",), "ingresso"),  # non tradurre: chiavi
    ("caso_cantine", "gallerie", "tunnels", ("tunnel",), "caso_gallerie"),  # non tradurre: chiavi
    ("caso_gallerie", "indietro", "back", (), "caso_cantine"),  # non tradurre: chiavi
    ("caso_gallerie", "mezzaluna", "crescent", (), "caso_cantine"),  # non tradurre: chiavi
    ("caso_gallerie", "spirale", "spiral", (), "caso_camera"),  # non tradurre: chiavi
    ("caso_gallerie", "stella", "star", (), "caso_cantine"),  # non tradurre: chiavi
    ("caso_camera", "gallerie", "tunnels", ("tunnel",), "caso_gallerie"),  # non tradurre: chiavi
)
ARCHI_SBAGLIATI = ("mezzaluna", "stella")

# Dettagli da guardare: tag della stanza -> [(parole it, parole en, testo, indizio)]
DETTAGLI = {
    "caso_dormitorio": [
        (["scrivania", "carte"], ["desk", "papers"],
         T("Appunti di storia medievale, sempre piu' disordinati, finche' le righe "
           "diventano pentagrammi. In cima a tutto, una |wpagina|n strappata. "
           "Il |wcassetto|n e' socchiuso.",
           "Notes on medieval history, more and more disordered, until the lines "
           "turn into musical staves. On top of everything, a torn |wpage|n. The "
           "|wdrawer|n is ajar."), None),
        (["pagina", "foglio", "pagina strappata"], ["page", "torn page", "sheet"],  # non tradurre
         T("\"Tre archi. Non la luna, che mente due volte al mese. Non la stella, "
           "che ha cinque bocche. Io seguo la linea che non si chiude mai.\" In fondo, "
           "meta' di una parola, il resto strappato via: |wGHO-|n",
           "\"Three arches. Not the moon, which lies twice a month. Not the star, "
           "which has five mouths. I follow the line that never closes.\" At the "
           "bottom, half a word, the rest torn away: |wGHO-|n"), "pagina"),
        (["cassetto"], ["drawer"],
         T("La sagoma nella polvere dice che qui c'erano due torce elettriche. "
           "Una manca.",
           "The shape in the dust says there were two electric torches here. One "
           "is missing."), "torcia"),
        (["letto"], ["bed"],
         T("Le gambe hanno rigato il pavimento. Harlow l'ha spostato per arrivare "
           "al |wmuro|n.",
           "Its legs have scored the floor. Harlow moved it to get at the "
           "|wwall|n."), None),
        (["muro", "parete", "foro", "bicchiere"], ["wall", "hole", "glass"],
         T("All'altezza di un orecchio l'intonaco e' stato scavato fino alla pietra. "
           "Per terra c'e' un bicchiere, di quelli che si appoggiano al muro per "
           "ascoltare. Harlow non origliava i vicini: da questa parte non ce ne sono.",
           "At ear height the plaster has been dug away down to the stone. On the "
           "floor lies a glass, the kind you press against a wall to listen. Harlow "
           "was not eavesdropping on the neighbors: there are none on this side."), "muro"),
        (["finestra", "cortile"], ["window", "courtyard"],
         T("Il cortile, tre piani piu' sotto. La finestra e' chiusa dall'interno: "
           "non e' uscito di qui.",
           "The courtyard, three floors down. The window is locked from the inside: "
           "he did not leave this way."), None),
    ],
    "caso_cantine": [
        (["impronte", "polvere"], ["footprints", "dust"],
         T("Una persona sola, scalza. Il passo e' regolare come quello di chi balla.",
           "One person, barefoot. The stride is as regular as a dancer's."), None),
        (["casse", "libri"], ["crates", "books"],
         T("Lasciti e donazioni che nessuno ha avuto il coraggio di aprire, ne' di "
           "buttare.",
           "Bequests and donations that no one had the courage to open, or to throw "
           "away."), None),
    ],
    "caso_gallerie": [
        (["graffi", "graffito", "muro", "scritta"], ["scratches", "scratch", "wall", "writing"],
         T("Non sono graffi: e' una scritta, incisa con un'unghia. \"Chi fischia ha "
           "un nome, e ne ha paura. Digliele tutte e due, le meta'.\" E sotto: |w-RATH|n",
           "They are not scratches: it is writing, carved with a fingernail. \"What "
           "whistles has a name, and fears it. Say both halves to its face.\" And "
           "below: |w-RATH|n"), "graffito"),
        (["archi", "arco", "segni"], ["arches", "arch", "signs"],
         T("Una |wmezzaluna|n, una |wspirale|n, una |wstella|n. L'eco confonde: il "
           "fischio sembra venire da tutti e tre. Harlow pero' sapeva quale scegliere.",
           "A |wcrescent|n, a |wspiral|n, a |wstar|n. The echo is confusing: the "
           "whistling seems to come from all three. But Harlow knew which one to "
           "choose."), None),
    ],
    "caso_camera": [
        (["cerchio", "pavimento"], ["circle", "floor"],
         T("Il solco e' liscio come il bordo di un pozzo. Al centro la pietra e' "
           "tiepida.",
           "The groove is as smooth as the rim of a well. At the center the stone "
           "is warm."), None),
    ],
}

NOMI_INDIZI = {
    "pagina": T("La pagina di Harlow: \"Non la luna. Non la stella. La linea che non si "
                "chiude mai.\" E meta' di una parola: GHO-",
                "Harlow's page: \"Not the moon. Not the star. The line that never "
                "closes.\" And half a word: GHO-"),
    "torcia": T("Mancava una torcia elettrica: dov'e' andato era buio.",
                "An electric torch was missing: wherever he went, it was dark."),
    "muro": T("Harlow ascoltava qualcosa dentro il muro, con un bicchiere.",
              "Harlow was listening to something inside the wall, with a glass."),
    "custode": T("Pym l'ha visto scendere nelle cantine, scalzo, fischiettando.",
                 "Pym saw him go down to the cellars, barefoot, whistling."),
    "graffito": T("Il graffito: chi fischia ha un nome e ne ha paura. L'altra meta': -RATH",
                  "The writing on the wall: what whistles has a name and fears it. The "
                  "other half: -RATH"),
}

OBIETTIVI = {
    STANZA: T("Fruga la stanza di Harlow: dalla sala comune |wATRIO|n, poi |wDORMITORIO|n. "
              "Con |wGUARDA|n vedi la stanza, con |wGUARDA SCRIVANIA|n un dettaglio.",
              "Search Harlow's room: from the common room |wENTRANCE HALL|n, then "
              "|wDORMITORY|n. |wLOOK|n shows the room, |wLOOK DESK|n shows a detail."),
    CUSTODE: T("Qualcuno deve averlo visto uscire. Nell'atrio c'e' il custode: |wCHIEDI PYM|n.",
               "Someone must have seen him leave. The night porter is in the entrance "
               "hall: |wASK PYM|n."),
    CANTINE: T("Hai la chiave delle cantine. Dall'atrio: |wCANTINE|n, poi |wGALLERIE|n. "
               "Porta la torcia.",
               "You have the key to the cellars. From the entrance hall: |wCELLARS|n, then "
               "|wTUNNELS|n. Bring the torch."),
    CAMERA: T("Harlow e' nella camera murata, e non e' solo. |wATTACCA COSA|n, oppure "
              "trova il suo nome e dillo: |wDICI <nome>|n.",
              "Harlow is in the walled chamber, and he is not alone. |wKILL THING|n, or "
              "find its name and speak it: |wSAY <name>|n."),
    RITORNO: T("Harlow e' vivo. Torna dal Dr. Armitage (|wGALLERIE|n, |wINDIETRO|n, |wATRIO|n, "
               "|wSALA COMUNE|n) e raccontagli tutto: |wCHIEDI ARMITAGE|n.",
               "Harlow is alive. Go back to Dr. Armitage (|wTUNNELS|n, |wBACK|n, |wENTRANCE "
               "HALL|n, |wCOMMON ROOM|n) and tell him everything: |wASK ARMITAGE|n."),
}

NOME_PYM = T("Ezra Pym, il custode", "Ezra Pym, the night porter")
DESC_PYM = T(
    "Un uomo curvo con un mazzo di chiavi alla cintura e i batuffoli di cotone "
    "nelle orecchie. Se gli si chiede perche' li porta, cambia discorso.",
    "A stooped man with a ring of keys on his belt and wads of cotton in his ears. "
    "Ask him why he wears them, and he changes the subject.")

NOME_COSA = T("qualcosa che fischia", "something that whistles")
DESC_COSA = T(
    "Non ha una forma: ha una nota. L'aria le si piega intorno come vetro caldo, e "
    "dove si piega si intravedono denti, o canne d'organo.",
    "It has no shape: it has a note. The air bends around it like hot glass, and "
    "where it bends you glimpse teeth, or organ pipes.")

NOME_TORCIA = T("una torcia elettrica", "an electric torch")
DESC_TORCIA = T(
    "Una torcia elettrica pesante, con le iniziali T.H. graffiate sul fondo. "
    "Finche' la porti con te, resta accesa.",
    "A heavy electric torch, with the initials T.H. scratched on its base. As long "
    "as you carry it, it stays lit.")


# ---------------------------------------------------------------------
# Costruzione (COSTRUISCIMONDO), idempotente
# ---------------------------------------------------------------------
def _con_tag(tag, categoria=CATEGORIA):
    trovati = search.search_tag(tag, category=categoria)
    return trovati[0] if trovati else None


def _ingresso():
    from evennia.objects.models import ObjectDB
    from world.rooms_newbie import ANCORE_MONDO

    return ObjectDB.objects.filter(
        db_key=ANCORE_MONDO["arkham_miskatonic"]["ancora"],
        db_typeclass_path="typeclasses.rooms.Room").first()


def crea_caso_harlow():
    """Crea, o completa, i luoghi e il testimone del caso. Idempotente.
    Ritorna quante cose ha creato."""
    from world.scenografia import aggiungi_ed

    ingresso = _ingresso()
    if ingresso is None:
        return 0
    creati = 0
    luoghi = {"ingresso": ingresso}
    for tag, (nome, descrizione) in STANZE.items():
        stanza = _con_tag(tag)
        if stanza is None:
            stanza = create.create_object("typeclasses.rooms.Room", key=nome.per("it"))
            stanza.tags.add(tag, category=CATEGORIA)
            creati += 1
        imposta_bilingue(stanza, "desc", descrizione)
        imposta_inglese(stanza, nome=nome.per("en"))
        stanza.db.caso_harlow = tag
        if tag in STANZE_BUIE:
            stanza.db.buio_permanente = True
        for parole, parole_en, testo, _indizio in DETTAGLI.get(tag, ()):
            aggiungi_ed(stanza, parole, testo, parole_en=parole_en)
        luoghi[tag] = stanza

    for da, chiave, nome_en, alias, a in USCITE:
        uscita = next((e for e in luoghi[da].exits if e.key == chiave), None)
        if uscita is None:
            uscita = create.create_object("typeclasses.exits.Exit", key=chiave,
                                          location=luoghi[da], destination=luoghi[a])
            creati += 1
        imposta_inglese(uscita, nome=nome_en, alias=alias)
        uscita.db.caso_harlow = chiave

    pym = _con_tag("pym", TAG_PNG)
    if pym is None:
        pym = create.create_object("typeclasses.npcs.NPC", key=NOME_PYM.per("it"), location=ingresso)
        pym.tags.add("pym", category=TAG_PNG)
        creati += 1
    imposta_bilingue(pym, "desc", DESC_PYM)
    imposta_inglese(pym, nome=NOME_PYM.per("en"), alias=("pym", "ezra", "porter"))  # non tradurre
    pym.db.intoccabile = True

    # Creature rimaste da un arresto del server
    for creatura in search.search_tag("cosa_che_fischia", category=TAG_PNG):
        creatura.delete()
    return creati


# ---------------------------------------------------------------------
# Stato
# ---------------------------------------------------------------------
def _e_giocatore(personaggio):
    return bool(personaggio is not None and hasattr(personaggio, "is_typeclass")
                and personaggio.is_typeclass("typeclasses.characters.Character", exact=False))


def stato(personaggio):
    """Una copia dello stato del caso, sempre completa."""
    dati = dict(personaggio.db.caso_harlow or {})
    return {"tappa": dati.get("tappa", NON_INIZIATO), "indizi": list(dati.get("indizi") or []),
            "finale": dati.get("finale")}


def tappa(personaggio):
    return stato(personaggio)["tappa"]


def _salva(personaggio, dati):
    personaggio.db.caso_harlow = dati


def _avanza(personaggio, nuova):
    dati = stato(personaggio)
    if dati["tappa"] >= nuova:
        return
    dati["tappa"] = nuova
    _salva(personaggio, dati)
    try:  # regia: quanti arrivano a ogni tappa (non deve mai rompere il gioco)
        from world.regia import eventi

        eventi.registra("caso", f"{personaggio.key}: caso Harlow, tappa {nuova} di {CONCLUSO}",  # non tradurre
                        personaggio=personaggio.key, tappa=nuova, finale=dati["finale"])
    except Exception:
        pass


def _obiettivo(personaggio):
    testo = OBIETTIVI.get(tappa(personaggio))
    if testo is not None:
        personaggio.msg(T("|yTaccuino|n: ", "|yNotebook|n: ") + testo)


def _aggiungi_indizio(personaggio, indizio):
    """True se e' nuovo."""
    dati = stato(personaggio)
    if indizio in dati["indizi"]:
        return False
    dati["indizi"].append(indizio)
    _salva(personaggio, dati)
    personaggio.msg(T("|y[Nuovo indizio nel taccuino]|n", "|y[New clue in your notebook]|n"))
    return True


def conosce_il_nome(personaggio):
    return {"pagina", "graffito"} <= set(stato(personaggio)["indizi"])


# ---------------------------------------------------------------------
# Accoglienza
# ---------------------------------------------------------------------
def accogli(personaggio):
    """Al primo ingresso in gioco dice da dove cominciare; a chi rientra
    nella camera restituisce la sua creatura."""
    if not _e_giocatore(personaggio):
        return
    if tappa(personaggio) == CAMERA and _luogo(personaggio) == "caso_camera":
        arriva_nella_camera(personaggio)
    if personaggio.db.accolto or not personaggio.db.active_profession:
        return
    personaggio.db.accolto = True
    if personaggio.livello_personaggio() > 0 or (personaggio.db.xp or 0) > 0:
        return
    armitage = _con_tag("armitage", TAG_PNG)
    if armitage is not None and armitage.location == personaggio.location:
        personaggio.msg(T(
            "\nIl Dr. Armitage alza gli occhi da un libro, ti vede e ti fa cenno di "
            "avvicinarti: ha l'aria di chi non dorme da giorni.\n"
            "  |wCHIEDI ARMITAGE|n  per sapere che cosa vuole\n"
            "  |wGUARDA|n           per guardarti intorno\n"
            "  |wAIUTO|n            per i primi passi",
            "\nDr. Armitage looks up from a book, sees you and beckons you over: he "
            "looks as if he has not slept for days.\n"
            "  |wASK ARMITAGE|n  to find out what he wants\n"
            "  |wLOOK|n          to look around\n"
            "  |wHELP|n          for your first steps"))
    else:
        personaggio.msg(T(
            "\nPer cominciare: |wGUARDA|n per guardarti intorno, il nome di un'uscita per "
            "muoverti, |wAIUTO|n per i primi passi.",
            "\nTo begin: |wLOOK|n to look around, the name of an exit to move, "
            "|wHELP|n for your first steps."))


# ---------------------------------------------------------------------
# Dialoghi
# ---------------------------------------------------------------------
def _dice(png, personaggio, testo):
    personaggio.msg(T('{png} dice: "{testo}"', '{png} says: "{testo}"').format(png=N(png), testo=testo))


def _torcia_di(personaggio):
    return next((o for o in personaggio.contents if o.db.caso_harlow == "torcia"), None)


def _dai_torcia(personaggio):
    """Una torcia a chi non ce l'ha. True se l'ha data."""
    if _torcia_di(personaggio):
        return False
    torcia = create.create_object("typeclasses.objects.OggettoLuce", key=NOME_TORCIA.per("it"),
                                  location=personaggio)
    imposta_bilingue(torcia, "desc", DESC_TORCIA)
    imposta_inglese(torcia, nome=NOME_TORCIA.per("en"), alias=("torch",))  # non tradurre
    torcia.aliases.add("torcia")
    torcia.db.caso_harlow = "torcia"
    torcia.db.valore = 0
    return True


ARGOMENTI_ARMITAGE = (
    (("harlow", "thomas", "studente", "student", "caso", "case"), T(
        "Thomas e' uno studente brillante. Troppo. Un mese fa ha cominciato a chiedere "
        "libri che non dovrebbe nemmeno sapere che esistono.",
        "Thomas is a brilliant student. Too brilliant. A month ago he began asking for "
        "books he should not even know exist.")),
    (("libro", "libri", "book", "books", "necronomicon"), T(
        "Non gliel'ho dato. Ma chi cerca abbastanza a lungo finisce per essere trovato.",
        "I did not give it to him. But those who search long enough end up being found.")),
    (("fischio", "fischiare", "melodia", "whistling", "whistle", "tune"), T(
        "Lo sento anch'io, certe notti. Viene da sotto. Non fischiettatelo mai: e' cosi' "
        "che impara la strada.",
        "I hear it too, some nights. It comes from below. Never whistle it back: that is "
        "how it learns the way.")),
)

ARGOMENTI_PYM = (
    (("torcia", "luce", "buio", "torch", "light", "dark"), None),       # gestito a parte
    (("cantine", "cantina", "chiave", "chiavi", "cellar", "cellars", "key", "keys"), None),
    (("harlow", "thomas", "ragazzo", "studente", "student", "boy"), None),
    (("fischio", "fischiare", "melodia", "cotone", "orecchie", "whistling", "whistle", "tune",
      "cotton", "ears"), T(
        "Quale fischio? Io non sento niente. E' per questo che porto il cotone.",
        "What whistling? I hear nothing. That is what the cotton is for.")),
)


def _tema(parole, argomenti):
    for chiavi, risposta in argomenti:
        if any(p in chiavi for p in parole):
            return chiavi[0], risposta
    return None, None


def parla_con(personaggio, png, parole):
    """ASK con un PNG del caso. `parole`: le parole dell'argomento, in
    minuscolo (vuoto = "che cosa vuoi dirmi?"). Ritorna False se il PNG non
    c'entra con il caso."""
    if not _e_giocatore(personaggio):
        return False
    if png.tags.has("armitage", category=TAG_PNG):
        _armitage(personaggio, png, parole)
        return True
    if png.tags.has("pym", category=TAG_PNG):
        _pym(personaggio, png, parole)
        return True
    return False


def _armitage(personaggio, png, parole):
    attuale = tappa(personaggio)
    if attuale == RITORNO:
        _concludi(personaggio, png)
        return
    if attuale == NON_INIZIATO:
        _dice(png, personaggio, T(
            "Grazie al cielo. Uno dei miei studenti, Thomas Harlow, non si vede da tre "
            "notti. La polizia dice che sara' ubriaco da qualche parte. Io ho trovato la "
            "sua tessera della biblioteca infilata sotto la mia porta, con scritto sopra: "
            "'adesso la sento anche da sveglio'. Cominciate dalla sua stanza, nel "
            "dormitorio. E se sentite fischiare, non rispondete.",
            "Thank heavens. One of my students, Thomas Harlow, has not been seen for three "
            "nights. The police say he must be drunk somewhere. I found his library card "
            "slipped under my door, and on it he had written: 'now I can hear it even when "
            "I am awake'. Start with his room, in the dormitory. And if you hear "
            "whistling, do not answer."))
        personaggio.msg(T(
            "\n|yHai iniziato un'indagine: Il caso Harlow.|n |wTACCUINO|n mostra in ogni "
            "momento gli indizi e il prossimo passo.",
            "\n|yYou have begun an investigation: The Harlow Case.|n |wNOTEBOOK|n shows your "
            "clues and the next step at any time."))
        _avanza(personaggio, STANZA)
        _obiettivo(personaggio)
        return
    _, risposta = _tema(parole, ARGOMENTI_ARMITAGE)
    if risposta is not None:
        _dice(png, personaggio, risposta)
        return
    if attuale == CONCLUSO:
        _dice(png, personaggio, T(
            "Thomas dorme. Voi dovreste fare lo stesso, finche' ci riuscite.",
            "Thomas is asleep. You should do the same, while you still can."))
        return
    _dice(png, personaggio, T(
        "Trovatelo, vi prego. Posso dirvi di Harlow, dei libri, del fischio.",
        "Find him, please. I can tell you about Harlow, the books, the whistling."))
    _obiettivo(personaggio)


def _pym(personaggio, png, parole):
    attuale = tappa(personaggio)
    argomento, risposta = _tema(parole, ARGOMENTI_PYM)
    if risposta is not None:
        _dice(png, personaggio, risposta)
        return
    if attuale in (NON_INIZIATO, STANZA):
        _dice(png, personaggio, T(
            "Se e' per il giovane Harlow, io non so niente. La sua stanza e' nel "
            "dormitorio. Guardate la', e poi forse mi tornera' la memoria.",
            "If it's about young Harlow, I know nothing. His room is in the dormitory. "
            "Have a look there, and then perhaps my memory will come back."))
        return
    if argomento == "torcia":
        if attuale < CONCLUSO and _dai_torcia(personaggio):
            _dice(png, personaggio, T("Prendete questa. Era sua anche questa.",
                                      "Take this one. This was his, too."))
            personaggio.msg(T("Ezra Pym ti da' una torcia elettrica.",
                              "Ezra Pym gives you an electric torch."))
        else:
            _dice(png, personaggio, T("Tenetela accesa, la' sotto.", "Keep it lit, down there."))
        return
    if attuale == CUSTODE:
        if argomento == "cantine":
            _dice(png, personaggio, T(
                "Le ho richiuse a chiave dietro di lui. Che Dio mi perdoni, ho pensato che "
                "fosse meglio cosi'. Ecco la chiave. Io non scendo.",
                "I locked them behind him. God forgive me, I thought it was for the best. "
                "Here is the key. I am not going down."))
            personaggio.msg(T("Ezra Pym ti da' la chiave delle cantine.",
                              "Ezra Pym gives you the key to the cellars."))
            _avanza(personaggio, CANTINE)
            _obiettivo(personaggio)
            return
        _dice(png, personaggio, T(
            "Va bene. L'ho visto, tre notti fa. Scalzo, con una torcia, che fischiettava. "
            "E' sceso nelle |wcantine|n e non e' piu' risalito.",
            "All right. I saw him, three nights ago. Barefoot, with a torch, whistling. He "
            "went down to the |wcellars|n and never came back up."))
        _aggiungi_indizio(personaggio, "custode")
        personaggio.msg(T("(Si puo' chiedere di qualcosa in particolare: |wCHIEDI PYM CANTINE|n.)",
                          "(You can ask about something in particular: |wASK PYM CELLARS|n.)"))
        return
    if attuale in (CANTINE, CAMERA):
        _dice(png, personaggio, T(
            "La porta e' aperta. Se vi serve una |wtorcia|n, chiedete. Se vi serve coraggio, "
            "non ne ho.",
            "The door is open. If you need a |wtorch|n, ask. If you need courage, I have "
            "none."))
        return
    _dice(png, personaggio, T(
        "L'avete riportato su. Allora forse stanotte mi tolgo il cotone. Forse.",
        "You brought him back up. Then perhaps tonight I will take the cotton out. Perhaps."))


# ---------------------------------------------------------------------
# Agganci di LOOK, uscite, stanze e SAY
# ---------------------------------------------------------------------
def _luogo(personaggio):
    stanza = getattr(personaggio, "location", None)
    return stanza.db.caso_harlow if stanza is not None else None


def puo_vedere_dettagli(personaggio):
    """Nei luoghi del caso, al buio, i dettagli non si vedono."""
    from world.illuminazione import si_vede

    return not _luogo(personaggio) or si_vede(personaggio)


def dettaglio_guardato(personaggio, parola):
    """Dopo un LOOK riuscito su un dettaglio: registra l'indizio."""
    luogo = _luogo(personaggio)
    if not luogo or not _e_giocatore(personaggio):
        return
    parola = parola.strip().lower()
    indizio = next((i for it, en, _t, i in DETTAGLI.get(luogo, ()) if parola in it or parola in en), None)
    if not indizio:
        return
    attuale = tappa(personaggio)
    if attuale == NON_INIZIATO:
        personaggio.msg(T("(Il Dr. Armitage, in sala comune, forse sa di chi e' questa stanza: "
                          "|wCHIEDI ARMITAGE|n.)",
                          "(Dr. Armitage, in the common room, may know whose room this is: "
                          "|wASK ARMITAGE|n.)"))
        return
    if attuale == CONCLUSO:
        return
    if indizio == "torcia" and _dai_torcia(personaggio):
        personaggio.msg(T("Prendi l'altra. (|wINVENTARIO|n mostra che cosa porti con te.)",
                          "You take the other one. (|wINVENTORY|n shows what you are carrying.)"))
    if not _aggiungi_indizio(personaggio, indizio):
        return
    if attuale == STANZA:
        trovati = set(stato(personaggio)["indizi"])
        mancano = [i for i in INDIZI_STANZA if i not in trovati]
        if mancano:
            personaggio.msg(T("Qui c'e' ancora qualcosa da guardare.", "There is still something to look at here."))
        else:
            personaggio.msg(T(
                "Il quadro e' chiaro: Harlow sentiva qualcosa sotto l'universita', ed e' "
                "andato a cercarlo al buio.",
                "The picture is clear: Harlow could hear something beneath the university, "
                "and went looking for it in the dark."))
            _avanza(personaggio, CUSTODE)
            _obiettivo(personaggio)
    elif indizio == "graffito" and conosce_il_nome(personaggio):
        personaggio.msg(T("Due meta' di una parola sola. Meglio non dirla ad alta voce. Non ancora.",
                          "Two halves of a single word. Better not say it aloud. Not yet."))


def uscita_permessa(uscita, personaggio):
    """Prima di attraversare un'uscita del caso. Ritorna False per fermare
    il passo (il messaggio e' gia' stato mandato)."""
    chiave = uscita.db.caso_harlow
    if chiave == "cantine":
        if not _e_giocatore(personaggio):
            return False
        if tappa(personaggio) < CANTINE and not personaggio.locks.check_lockstring(personaggio, "perm(Builder)"):
            personaggio.msg(T(
                "La porta delle cantine e' chiusa a chiave. Le chiavi le ha Ezra Pym, il custode.",
                "The cellar door is locked. Ezra Pym, the night porter, has the keys."))
            return False
        return True
    if chiave in ARCHI_SBAGLIATI or chiave == "spirale":
        from world.illuminazione import si_vede

        if not si_vede(personaggio):
            personaggio.msg(T(
                "Al buio gli archi sono tutti uguali. Serve una luce (Pym, nell'atrio, ha una "
                "torcia: |wCHIEDI PYM TORCIA|n).",
                "In the dark the arches are all alike. You need a light (Pym, in the entrance "
                "hall, has a torch: |wASK PYM TORCH|n)."))
            return False
    if chiave in ARCHI_SBAGLIATI and _e_giocatore(personaggio):
        personaggio.msg(orrore(T(
            "Cammini a lungo, sempre dritto. Il fischio ti passa accanto, ride, e ti ritrovi "
            "da dove eri partito. Non era questo l'arco.",
            "You walk for a long time, always straight ahead. The whistling passes you by, "
            "laughs, and you find yourself back where you started. This was not the arch.")))
        from world.sanita import perdi_sanita

        if tappa(personaggio) in (CANTINE, CAMERA):
            perdi_sanita(personaggio, SANITA_ARCO)
    return True


def _creatura_di(personaggio, stanza):
    return next((o for o in stanza.contents if o.db.caso_di == personaggio), None)


def arriva_nella_camera(personaggio):
    """L'incontro, per chi e' alla tappa giusta."""
    if not _e_giocatore(personaggio) or tappa(personaggio) not in (CANTINE, CAMERA):
        return
    stanza = personaggio.location
    if stanza is None or _creatura_di(personaggio, stanza):
        return
    prima_volta = tappa(personaggio) == CANTINE
    _avanza(personaggio, CAMERA)
    creatura = create.create_object("typeclasses.npcs.NPC", key=NOME_COSA.per("it"), location=stanza)
    creatura.tags.add("cosa_che_fischia", category=TAG_PNG)
    imposta_bilingue(creatura, "desc", DESC_COSA)
    imposta_inglese(creatura, nome=NOME_COSA.per("en"), alias=("thing", "something"))  # non tradurre
    for alias in ("cosa", "qualcosa"):
        creatura.aliases.add(alias)
    creatura.db.caso_di = personaggio
    creatura.db.hp_max = creatura.db.hp = HP_CREATURA
    creatura.db.forza = 1
    creatura.db.livello = 1
    creatura.db.ostile = True
    creatura.db.sentinella = True
    creatura.db.orrore = 2
    creatura.db.tipo_orrore = "sconosciuto"  # non tradurre
    personaggio.msg(orrore(T(
        "\nHarlow e' in ginocchio sul bordo del cerchio, gli occhi aperti e vuoti, e fischia "
        "senza mai riprendere fiato. Sopra di lui l'aria si piega: qualcosa usa quel suono "
        "come una scala, e sta scendendo.",
        "\nHarlow is kneeling at the edge of the circle, his eyes open and empty, whistling "
        "without ever drawing breath. Above him the air bends: something is using that sound "
        "as a ladder, and it is coming down.")))
    if prima_volta:
        from world.sanita import perdi_sanita

        perdi_sanita(personaggio, SANITA_ARRIVO)
    if conosce_il_nome(personaggio):
        personaggio.msg(T(
            "Puoi affrontarla (|wATTACCA COSA|n). Oppure hai due meta' di un nome, e qualcuno "
            "che ne ha paura: |wDICI <nome>|n.",
            "You can fight it (|wKILL THING|n). Or you have two halves of a name, and "
            "something that fears it: |wSAY <name>|n."))
    else:
        personaggio.msg(T(
            "Puoi affrontarla (|wATTACCA COSA|n), o tornare nelle |wGALLERIE|n: forse Harlow ha "
            "lasciato detto come fermarla.",
            "You can fight it (|wKILL THING|n), or go back to the |wTUNNELS|n: perhaps Harlow "
            "left word of how to stop it."))
    delay(SECONDI_PRIMA_DELL_ATTACCO, _la_cosa_attacca, creatura, personaggio)


def _la_cosa_attacca(creatura, personaggio):
    """La cosa finisce di scendere: attacca chi e' rimasto a guardare."""
    if not getattr(creatura, "pk", None) or not getattr(personaggio, "pk", None):
        return
    from world.pk import e_scollegato

    if (creatura.location is None or creatura.location != personaggio.location
            or creatura.db.combat_target or not personaggio.vivo or e_scollegato(personaggio, creatura)):
        return
    personaggio.msg(pericolo(T("La cosa tocca terra. Il fischio diventa un urlo, ed e' rivolto a te!",
                               "The thing touches the ground. The whistling becomes a scream, and it is aimed at you!")))
    creatura.avvia_combattimento(personaggio)


def lascia_la_camera(personaggio, stanza):
    """Chi esce dalla camera lascia svanire la sua creatura."""
    creatura = _creatura_di(personaggio, stanza)
    if creatura is None:
        return
    creatura.ferma_combattimento()
    creatura.delete()


def _salva_harlow(personaggio, finale, testo):
    dati = stato(personaggio)
    if dati["tappa"] != CAMERA:
        return
    dati["finale"] = finale
    _salva(personaggio, dati)
    personaggio.msg(testo)
    _avanza(personaggio, RITORNO)
    _obiettivo(personaggio)


def cosa_sconfitta(creatura, uccisore=None):
    """Morte della creatura (typeclasses/npcs.py): vale per il giocatore a
    cui appartiene, chiunque abbia dato l'ultimo colpo. Niente cadavere ne'
    esperienza: il premio lo da' Armitage."""
    personaggio = creatura.db.caso_di
    creatura.delete()
    if personaggio is None or not getattr(personaggio, "pk", None):
        return
    _salva_harlow(personaggio, "forza", T(
        "\nLa cosa si sfilaccia come fumo controvento. Harlow cade in avanti, respira, ti "
        "guarda, ti riconosce come essere umano. Poi, pianissimo, senza accorgersene, "
        "ricomincia a fischiare.",
        "\nThe thing frays like smoke against the wind. Harlow falls forward, breathes, looks "
        "at you, recognizes you as a human being. Then, very softly, without noticing, he "
        "begins to whistle again."))


def parola_detta(personaggio, testo):
    """SAY nella camera murata: il nome scaccia la cosa."""
    if _luogo(personaggio) != "caso_camera" or not _e_giocatore(personaggio):
        return
    lettere = "".join(c for c in (testo or "").lower() if c.isalpha())
    if NOME_DELLA_COSA not in lettere or tappa(personaggio) != CAMERA:
        return
    creatura = _creatura_di(personaggio, personaggio.location)
    if creatura is not None:
        creatura.ferma_combattimento()
        creatura.delete()
    personaggio.ferma_combattimento()
    from world.sanita import perdi_sanita

    _salva_harlow(personaggio, "nome", T(
        "\nLa nota si spezza. La cosa si volta verso di te, e per la prima volta e' lei ad avere "
        "paura: risale nel proprio suono come acqua in uno scarico. Harlow tace, respira, "
        "piange. E tu ti accorgi che quel nome non riesci piu' a dimenticarlo.",
        "\nThe note breaks. The thing turns toward you, and for the first time it is the one "
        "that is afraid: it drains back up into its own sound like water down a pipe. Harlow "
        "falls silent, breathes, weeps. And you realize that you can no longer forget that "
        "name."))
    perdi_sanita(personaggio, SANITA_NOME)


# ---------------------------------------------------------------------
# Conclusione
# ---------------------------------------------------------------------
FINALI = {
    "forza": T(
        "L'avete riportato indietro. Ma l'infermiera dice che fischia nel sonno, e che "
        "stanotte, da sotto il pavimento, qualcosa gli ha risposto. Avete vinto una "
        "battaglia. Mi chiedo se qui ne esista un'altra specie.",
        "You brought him back. But the nurse says he whistles in his sleep, and that tonight, "
        "from beneath the floor, something answered him. You have won a battle. I wonder "
        "whether there is any other kind of victory here."),
    "nome": T(
        "Harlow non ricorda niente, ed e' una grazia. Voi invece ricordate. Quel nome adesso "
        "e' vostro: non scrivetelo, non ditelo dormendo. Io porto il mio da trent'anni.",
        "Harlow remembers nothing, and that is a mercy. But you remember. That name is yours "
        "now: do not write it down, do not say it in your sleep. I have been carrying mine "
        "for thirty years."),
}


def _concludi(personaggio, png):
    from world.esperienza import guadagna_xp
    from world.imprese import assegna_impresa

    _dice(png, personaggio, FINALI.get(stato(personaggio)["finale"], FINALI["forza"]))
    _avanza(personaggio, CONCLUSO)
    assegna_impresa(personaggio, DEED)
    personaggio.db.gold = (personaggio.db.gold or 0) + ORO_PREMIO
    personaggio.db.practices = (personaggio.db.practices or 0) + PRACTICE_PREMIO
    personaggio.msg(T(
        "\n|yIl caso Harlow e' chiuso.|n Ricevi {xp} punti esperienza, {oro} monete d'oro e "
        "{practice} practice. (|wDENARO|n dice quanto hai, |wIMPRESE|n che cosa hai compiuto.)",
        "\n|yThe Harlow Case is closed.|n You receive {xp} experience points, {oro} gold "
        "pieces and {practice} practices. (|wMONEY|n shows what you have, |wDEED|n what you accomplished.)",
    ).format(xp=XP_PREMIO, oro=ORO_PREMIO, practice=PRACTICE_PREMIO))
    for messaggio in guadagna_xp(personaggio, XP_PREMIO):
        personaggio.msg(messaggio)
    personaggio.msg(PROSSIMI_PASSI)


PROSSIMI_PASSI = T(
    "\nE adesso?\n"
    "  |wIMPARA ARMITAGE OCCULT|n  Armitage insegna l'Occulto: a 20 punti si apre una quest, il Risveglio\n"
    "  |wSCHEDA|n e |wABILITA|n        che cosa sai fare; |wESERCITATI|n per migliorare\n"
    "  |wTHERAPY|n                 il dottor Wilmarth, in sala comune, cura la mente scossa\n"
    "  |wATRIO|n, poi |wFUORI|n        Arkham. I mostri delle strade sono piu' forti di te: "
    "|wVALUTA|n prima di attaccare\n"
    "  |wCHIEDI GIORNALISTA|n      un altro caso ti aspetta all'Osservatore di Arkham, in via College Est\n"
    "  |wINCARICHI LIST|n          tutte le quest",
    "\nWhat now?\n"
    "  |wLEARN ARMITAGE OCCULT|n   Armitage teaches the Occult: at 20 points a quest opens, the Awakening\n"
    "  |wSCORE|n and |wSKILLS|n        what you can do; |wPRACTICE|n to improve\n"
    "  |wTHERAPY|n                 Dr. Wilmarth, in the common room, treats a shaken mind\n"
    "  |wENTRANCE HALL|n, |wOUT|n      Arkham. The monsters in the streets are stronger than you: "
    "|wCONSIDER|n before you attack\n"
    "  |wASK REPORTER|n            another case is waiting at the Arkham Observer, on East College Street\n"
    "  |wQUEST LIST|n              all the quests")


# ---------------------------------------------------------------------
# Taccuino e QUEST
# ---------------------------------------------------------------------
TITOLO = T("Il caso Harlow", "The Harlow Case")


def taccuino(personaggio):
    """Il testo di NOTEBOOK."""
    dati = stato(personaggio)
    if dati["tappa"] == NON_INIZIATO:
        return T("Il taccuino e' vuoto. Il Dr. Armitage, nella sala comune della Miskatonic "
                 "University di Arkham, cerca qualcuno che faccia domande: |wCHIEDI ARMITAGE|n.",
                 "Your notebook is empty. Dr. Armitage, in the common room of Miskatonic "
                 "University in Arkham, is looking for someone who asks questions: "
                 "|wASK ARMITAGE|n.")
    righe = [T("|y--- Taccuino: {titolo} ---|n", "|y--- Notebook: {titolo} ---|n").format(titolo=TITOLO)]
    if dati["indizi"]:
        righe.append(T("Indizi:", "Clues:"))
        righe.extend(unisci("", ["  - ", NOMI_INDIZI[i]]) for i in dati["indizi"] if i in NOMI_INDIZI)
    if dati["tappa"] == CONCLUSO:
        righe.append(T("Caso chiuso: hai affrontato la cosa a mani nude.",
                       "Case closed: you fought the thing with your bare hands.")
                     if dati["finale"] == "forza" else
                     T("Caso chiuso: hai scacciato la cosa con il suo nome.",
                       "Case closed: you drove the thing away with its own name."))
    else:
        righe.append(unisci("", [T("Prossimo passo: ", "Next step: "), OBIETTIVI[dati["tappa"]]]))
    return unisci("\n", righe)


def stato_quest(personaggio):
    """La riga di QUEST LIST."""
    attuale = tappa(personaggio)
    if attuale == CONCLUSO:
        return T("completata", "completed")
    if attuale == NON_INIZIATO:
        return T("puoi iniziarla: CHIEDI ARMITAGE, alla Miskatonic University di Arkham",
                 "you can start it: ASK ARMITAGE, at Miskatonic University in Arkham")
    return T("in corso: tappa {n} di {tutte} (TACCUINO)", "in progress: stage {n} of {tutte} (NOTEBOOK)").format(
        n=attuale, tutte=RITORNO)
