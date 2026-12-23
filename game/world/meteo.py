"""
Il meteo e la luce della luna (mondo vivo, 23 dicembre 2026).

DALLA FONTE
-----------
- Ogni area ha il suo clima (helps/aedit.txt: "CLIMATE <type> - sets the
  area's weather climate").
- Al chiuso il tempo non entra (immhelp_flags.txt, flag di stanza INSIDE:
  "No weather effect").
- CONTROL WEATHER cambia il tempo dell'area, non di una stanza: BETTER e'
  "clear and sunny", WORSE e' "cloudy and stormy" (helps/control_weather.txt).
- CALL LIGHTNING: chi lancia "must also be outside to cast this spell, and
  there must be bad weather in the area" (helps/call_lightning.txt).
- ACID RAIN: "The area must first be suffering from bad weather"
  (helps/acid_rain.txt).
- NOTIFY sceglie quali avvisi ricevere, meteo compreso (helps/notify.txt):
  vedi world/avvisi.py.
- I licantropi ricaricano i lumen "in moonlight (any amount will do)"
  (helps/weres.txt): vedi sotto_la_luna().

SCELTE DI DESIGN (la fonte non dice nulla)
------------------------------------------
- I tre climi, i tempi possibili e quanto sono frequenti; ogni quanto
  cambiano (da 12 a 35 minuti reali: da dieci ore a poco piu' di un giorno
  di gioco).
- Le stagioni sono quelle vere (calendario del server), non quelle
  dell'orologio di gioco: li' un anno passa in una settimana, e la neve
  durerebbe due giorni. A Natale ad Arkham nevica. Le Dreamlands non hanno
  stagioni.
- Fondali marini, sommergibile, nave madre dei Mi-Go, Yuggoth e la
  biblioteca della Grande Razza non hanno un cielo: nessun meteo.
- Il tempo non toglie punti ferita, non rallenta e non acceca: conta solo
  per gli incantesimi e per i licantropi.

Lo stato sta in ServerConfig (chiave "meteo"), cosi' sopravvive ai
riavvii: {area: {"tempo": chiave, "fino_a": istante, "evocato": bool}}.
"""

import datetime
import random
import time

from world.colori import AMBIENTE, RESET
from world.lingua import T

CHIAVE_SERVERCONFIG = "meteo"

ARKHAM, CAIRO, DREAMLANDS = "arkham", "cairo", "dreamlands"

NOMI_AREE = {
    ARKHAM: T("Arkham", "Arkham"),
    CAIRO: T("Il Cairo", "Cairo"),
    DREAMLANDS: T("Dreamlands", "Dreamlands"),
}

# Quanto dura un tempo prima di cambiare, in secondi reali
DURATA_MINIMA, DURATA_MASSIMA = 12 * 60, 35 * 60
# Quanto regge un tempo cambiato con Controllo del Tempo
DURATA_EVOCATO = 20 * 60

NOMI = {
    "sereno": T("sereno", "clear"),
    "nuvoloso": T("nuvoloso", "cloudy"),
    "nebbia": T("nebbia", "fog"),
    "foschia": T("foschia", "haze"),
    "pioggia": T("pioggia", "rain"),
    "temporale": T("temporale", "thunderstorm"),
    "neve": T("neve", "snow"),
    "sabbia": T("tempesta di sabbia", "sandstorm"),
}

# Il "bad weather" della fonte
MALTEMPO = ("pioggia", "temporale", "neve", "sabbia")

INVERNO, PRIMAVERA, ESTATE, AUTUNNO = "inverno", "primavera", "estate", "autunno"

# area -> stagione -> {tempo: peso}; None = tutto l'anno
CLIMI = {
    ARKHAM: {
        INVERNO: {"sereno": 2, "nuvoloso": 3, "nebbia": 2, "neve": 4, "pioggia": 1},
        PRIMAVERA: {"sereno": 3, "nuvoloso": 3, "nebbia": 2, "pioggia": 3, "temporale": 1},
        ESTATE: {"sereno": 5, "nuvoloso": 2, "nebbia": 1, "pioggia": 1, "temporale": 3},
        AUTUNNO: {"sereno": 2, "nuvoloso": 3, "nebbia": 4, "pioggia": 3, "temporale": 1},
    },
    CAIRO: {
        INVERNO: {"sereno": 6, "foschia": 3, "pioggia": 1, "sabbia": 1},
        PRIMAVERA: {"sereno": 5, "foschia": 2, "sabbia": 4},
        ESTATE: {"sereno": 7, "foschia": 3, "sabbia": 1},
        AUTUNNO: {"sereno": 6, "foschia": 3, "sabbia": 2},
    },
    DREAMLANDS: {
        None: {"sereno": 4, "nuvoloso": 2, "nebbia": 3, "pioggia": 2, "temporale": 1},
    },
}

# ---------------------------------------------------------------------
# Dove: le stanze all'aperto e l'area a cui appartengono
# ---------------------------------------------------------------------

# Intere categorie di tag all'aperto
CATEGORIE_APERTE = {
    "arkham_street": ARKHAM,
    "dreamlands_overworld": DREAMLANDS,
}

# (tag, categoria) -> area, per le stanze all'aperto di aree miste
STANZE_APERTE = {
    **{(f"building_{c}", "arkham_building"): ARKHAM
       for c in ("municipal_park", "assyrian_gardens", "olde_towne_cemetery", "passenger_docks")},
    ("submarine_waters", "submarine_room"): ARKHAM,   # il mare davanti ai moli
    ("caso_tetto_radio", "start_room"): ARKHAM,       # world/indagini/frequenza.py
    ("caso_fossa", "start_room"): ARKHAM,             # world/indagini/necrologio.py
    **{(f"cairo_{c}", "cairo_room"): CAIRO
       for c in ("bazaar", "docks", "city_gates", "pyramids", "sphinx", "administrative_area",
                 "british_citadel", "residential_ne", "residential_se", "slums", "causeway",
                 "great_mosque", "shop_farmers_stall")},
    **{(f"street_{c}", "ulthar_room"): DREAMLANDS
       for c in ("hatheg_way", "barzai_street", "xarnes_street", "atal_way", "calico_cross")},
    **{(f"zv_{c}", "zoogvillage_room"): DREAMLANDS
       for c in ("north_gate", "in_the_pond", "cozy_pond", "tree_of_souls", "in_the_fungus", "goryth")},
    ("ulthar_temple_recall", "start_room"): DREAMLANDS,   # il cortile con la fontana
    ("zoog_village_respawn", "start_room"): DREAMLANDS,   # la radura
    ("zoog_village_morgue", "start_room"): DREAMLANDS,    # la cima del ceppo
}

# Categorie di stanze anche al chiuso che stanno sotto un clima
CATEGORIE_AREA = {
    "arkham_street": ARKHAM, "arkham_building": ARKHAM, "cairo_room": CAIRO,
    "dreamlands_overworld": DREAMLANDS, "ulthar_room": DREAMLANDS, "zoogvillage_room": DREAMLANDS,
}
# Stanze di partenza al chiuso, dall'inizio del tag
PREFISSI_AREA = {
    "arkham_miskatonic_": ARKHAM, "ulthar_temple_": DREAMLANDS,
    "dylath_": DREAMLANDS, "zoog_village_": DREAMLANDS,
}
# In alto mare non e' ne' Il Cairo ne' Arkham
SENZA_CIELO = {("cairo_high_seas", "cairo_room")}


def _tag(stanza):
    if not stanza or not hasattr(stanza, "tags"):
        return []
    return [(t.db_key, t.db_category) for t in stanza.tags.all(return_objs=True)]


def area_aperta(stanza):
    """L'area climatica di una stanza all'aperto, o None se la stanza e'
    al chiuso o in un luogo senza cielo."""
    for tag in _tag(stanza):
        area = STANZE_APERTE.get(tag) or CATEGORIE_APERTE.get(tag[1])
        if area:
            return area
    return None


def area_di(stanza):
    """L'area climatica di una stanza, anche al chiuso; None dove un cielo
    non c'e'."""
    aperta = area_aperta(stanza)
    if aperta:
        return aperta
    for chiave, categoria in _tag(stanza):
        if (chiave, categoria) in SENZA_CIELO:
            return None
        if categoria in CATEGORIE_AREA:
            return CATEGORIE_AREA[categoria]
        if categoria == "start_room":
            for prefisso, area in PREFISSI_AREA.items():
                if (chiave or "").startswith(prefisso):
                    return area
    return None


# ---------------------------------------------------------------------
# Lo stato
# ---------------------------------------------------------------------

def stagione(giorno=None):
    """La stagione meteorologica del calendario vero."""
    mese = (giorno or datetime.date.today()).month
    return {12: INVERNO, 1: INVERNO, 2: INVERNO, 3: PRIMAVERA, 4: PRIMAVERA, 5: PRIMAVERA,
            6: ESTATE, 7: ESTATE, 8: ESTATE}.get(mese, AUTUNNO)


def clima(area, giorno=None):
    """{tempo: peso} dell'area nella stagione del giorno dato."""
    climi = CLIMI[area]
    return climi.get(None) or climi[stagione(giorno)]


def _leggi():
    from evennia.server.models import ServerConfig

    return dict(ServerConfig.objects.conf(CHIAVE_SERVERCONFIG, default=None) or {})


def _scrivi(stato):
    from evennia.server.models import ServerConfig

    ServerConfig.objects.conf(CHIAVE_SERVERCONFIG, stato)


def _estrai(area, escluso=None):
    pesi = {t: p for t, p in clima(area).items() if t != escluso}
    return random.choices(list(pesi), weights=list(pesi.values()))[0]


def tempo(area):
    """Il tempo che fa adesso nell'area (una chiave di NOMI). Finche' lo
    script non e' mai partito e' sereno."""
    voce = _leggi().get(area) or {}
    chiave = voce.get("tempo")
    return chiave if chiave in NOMI else "sereno"


def evocato(area):
    """Vero se il tempo dell'area l'ha cambiato un incantesimo."""
    return bool((_leggi().get(area) or {}).get("evocato"))


def maltempo(area):
    return area is not None and tempo(area) in MALTEMPO


def imposta(area, chiave, secondi=None, magia=False, annuncia=True):
    """Cambia il tempo dell'area e lo dice a chi e' all'aperto. Ritorna
    vero se e' cambiato davvero."""
    stato = _leggi()
    prima = (stato.get(area) or {}).get("tempo")
    if secondi is None:
        secondi = random.randint(DURATA_MINIMA, DURATA_MASSIMA)
    stato[area] = {"tempo": chiave, "fino_a": time.time() + secondi, "evocato": bool(magia)}
    _scrivi(stato)
    if prima == chiave:
        return False
    if annuncia:
        _annuncia(area, chiave)
    return True


def _annuncia(area, chiave):
    from typeclasses.scripts import personaggi_in_gioco
    from world.avvisi import vuole

    testo = AMBIENTE + CAMBI[area][chiave] + RESET
    for personaggio in personaggi_in_gioco():
        if area_aperta(personaggio.location) == area and vuole(personaggio, "meteo"):
            personaggio.msg(testo)


def tick_meteo():
    """Dal MeteoScript: cambia il tempo delle aree in cui e' ora."""
    stato = _leggi()
    adesso = time.time()
    for area in CLIMI:
        voce = stato.get(area)
        if not voce or voce.get("tempo") not in NOMI:
            imposta(area, _estrai(area), annuncia=False)
        elif adesso >= voce.get("fino_a", 0):
            imposta(area, _estrai(area, escluso=voce["tempo"]))


def migliora(area):
    """CONTROL WEATHER BETTER: "clear and sunny"."""
    return imposta(area, "sereno", DURATA_EVOCATO, magia=True)


def peggiora(area):
    """CONTROL WEATHER WORSE: "cloudy and stormy"; al Cairo e' sabbia."""
    return imposta(area, "sabbia" if area == CAIRO else "temporale", DURATA_EVOCATO, magia=True)


# ---------------------------------------------------------------------
# La luna
# ---------------------------------------------------------------------

def e_notte(ora=None):
    """Di notte, all'ora di gioco: dalle 20 alle 6, come per i lumen."""
    from world.tempo import ora_di_gioco

    ora = ora_di_gioco() if ora is None else ora
    return ora >= 20 or ora < 6


def _cielo_aperto(chiave):
    return chiave in ("sereno", "nuvoloso", "foschia")


def sotto_la_luna(stanza):
    """Vero se nella stanza arriva luce di luna: all'aperto, di notte, con
    una luna che non sia nuova e senza maltempo. Le nuvole e la nebbia ne
    lasciano passare abbastanza (helps/weres.txt: "any amount will do")."""
    from world.sottorazze import FASI_LUNARI, fase_lunare

    area = area_aperta(stanza)
    if area is None or not e_notte() or maltempo(area):
        return False
    return fase_lunare().per("it") != FASI_LUNARI[0].per("it")


# ---------------------------------------------------------------------
# I testi
# ---------------------------------------------------------------------

# area -> tempo -> (di giorno, di notte): la riga nella descrizione
SCENE = {
    ARKHAM: {
        "sereno": (
            T("Il cielo sopra Arkham e' limpido, di un azzurro freddo.",
              "The sky above Arkham is clear, a cold blue."),
            T("Il cielo e' limpido, con piu' stelle di quante ne ricordassi.",
              "The sky is clear, with more stars than you remember.")),
        "nuvoloso": (
            T("Nuvole basse premono sui tetti a mansarda.", "Low clouds press down on the gambrel roofs."),
            T("Le nuvole passano in fretta sopra i tetti, come se avessero un appuntamento.",
              "The clouds hurry over the rooftops as if they were expected somewhere.")),
        "nebbia": (
            T("La nebbia sale dal Miskatonic e si mangia le case un piano alla volta.",
              "Fog rises from the Miskatonic and eats the houses one floor at a time."),
            T("La nebbia ha inghiottito i lampioni: restano aloni gialli, appesi a niente.",
              "The fog has swallowed the streetlamps: only yellow halos are left, hanging from nothing.")),
        "pioggia": (
            T("Piove, una pioggia sottile e ostinata che sa di fiume.",
              "It is raining, a thin, stubborn rain that smells of the river."),
            T("Piove al buio, e le grondaie parlano fra loro.",
              "It is raining in the dark, and the gutters are talking to one another.")),
        "temporale": (
            T("Un temporale batte la citta': a ogni tuono tremano i vetri.",
              "A thunderstorm batters the town: the windows rattle at every clap."),
            T("I lampi accendono i tetti per un istante, e ogni volta le ombre sono in un altro posto.",
              "Lightning lights the rooftops for an instant, and each time the shadows are somewhere else.")),
        "neve": (
            T("Nevica. I rumori della citta' arrivano da lontano, come da sotto una coperta.",
              "It is snowing. The noises of the town come from far away, as if from under a blanket."),
            T("La neve cade fitta nella luce dei lampioni e copre in fretta ogni impronta.",
              "Snow falls thick in the lamplight and quickly covers every footprint.")),
    },
    CAIRO: {
        "sereno": (
            T("Il sole picchia da un cielo senza una nuvola.", "The sun beats down from a cloudless sky."),
            T("La notte del deserto e' fredda e nitida, piena di stelle.",
              "The desert night is cold and sharp, and full of stars.")),
        "foschia": (
            T("Una foschia dorata confonde la citta' con il deserto.",
              "A golden haze blurs the city into the desert."),
            T("Una foschia tiepida sale dal Nilo e spegne le stelle piu' basse.",
              "A warm haze rises from the Nile and puts out the lowest stars.")),
        "pioggia": (
            T("Piove: poche gocce pesanti, che la polvere beve all'istante. La gente si ferma a guardare.",
              "It is raining: a few heavy drops, drunk at once by the dust. People stop to stare."),
            T("Una pioggia rara tamburella sulle tende, e qualcuno ringrazia ad alta voce.",
              "A rare rain drums on the awnings, and someone gives thanks out loud.")),
        "sabbia": (
            T("Il vento del deserto alza un muro di sabbia: si cammina a occhi socchiusi.",
              "The desert wind raises a wall of sand: people walk with their eyes half shut."),
            T("La sabbia corre nel buio e fischia fra le pietre, quasi parlando.",
              "Sand races through the dark and whistles between the stones, almost speaking.")),
    },
    DREAMLANDS: {
        "sereno": (
            T("Il cielo ha un colore che da sveglio non sapresti nominare.",
              "The sky is a color you could not name when awake."),
            T("Le stelle sono troppo vicine, e qualcuna si sposta quando non la guardi.",
              "The stars are too close, and some of them move when you are not looking.")),
        "nuvoloso": (
            T("Nuvole color perla passano lente e prendono la forma di quello a cui pensi.",
              "Pearl-colored clouds drift by and take the shape of whatever you are thinking."),
            T("Nuvole scure navigano controvento, in fila, come una flotta.",
              "Dark clouds sail against the wind, in line, like a fleet.")),
        "nebbia": (
            T("Una nebbia chiara cancella la strada appena ci sei passato.",
              "A pale mist erases the road as soon as you have walked it."),
            T("La nebbia brilla appena, e dentro si muovono lanterne che nessuno porta.",
              "The mist glows faintly, and lanterns that no one carries move inside it.")),
        "pioggia": (
            T("Cade una pioggia tiepida che non bagna, e profuma di libri vecchi.",
              "A warm rain falls that leaves you dry, and smells of old books."),
            T("Piove piano, e ogni goccia fa una nota diversa.",
              "It rains softly, and every drop sounds a different note.")),
        "temporale": (
            T("Fulmini viola salgono dalla terra al cielo, senza un suono.",
              "Violet lightning climbs from the ground to the sky without a sound."),
            T("Il tuono arriva prima del lampo, e sembra pronunciare un nome.",
              "The thunder comes before the lightning, and seems to be saying a name.")),
    },
}

# area -> tempo -> l'avviso quando cambia
CAMBI = {
    ARKHAM: {
        "sereno": T("Il cielo si apre sopra Arkham.", "The sky opens up above Arkham."),
        "nuvoloso": T("Le nuvole si chiudono sopra i tetti di Arkham.",
                      "Clouds close in over the rooftops of Arkham."),
        "nebbia": T("Dal fiume sale la nebbia, senza fretta.", "Fog comes up from the river, in no hurry."),
        "pioggia": T("Comincia a piovere.", "It begins to rain."),
        "temporale": T("Il cielo si fa nero, e un tuono rotola lungo la valle del Miskatonic.",
                       "The sky turns black, and thunder rolls down the Miskatonic valley."),
        "neve": T("Comincia a nevicare.", "It begins to snow."),
    },
    CAIRO: {
        "sereno": T("Il vento cala e il cielo del Cairo torna pulito.",
                    "The wind drops and the sky over Cairo is clean again."),
        "foschia": T("Una foschia calda scende sulla citta'.", "A hot haze settles on the city."),
        "pioggia": T("Una goccia, poi un'altra: al Cairo piove.", "One drop, then another: it is raining in Cairo."),
        "sabbia": T("L'orizzonte si alza e avanza: arriva la sabbia.",
                    "The horizon rises and advances: the sand is coming."),
    },
    DREAMLANDS: {
        "sereno": T("Il cielo delle Dreamlands si schiarisce, come chi si ricorda qualcosa.",
                    "The sky of the Dreamlands clears, like someone remembering something."),
        "nuvoloso": T("Nuvole color perla arrivano da dove non c'e' vento.",
                      "Pearl-colored clouds arrive from where there is no wind."),
        "nebbia": T("Una nebbia chiara si alza fra i sentieri.", "A pale mist rises among the paths."),
        "pioggia": T("Comincia a cadere una pioggia tiepida.", "A warm rain begins to fall."),
        "temporale": T("L'aria sa di metallo, e i primi fulmini viola salgono dalla terra.",
                       "The air tastes of metal, and the first violet lightning climbs from the ground."),
    },
}

# Una per ogni voce di world.sottorazze.FASI_LUNARI, nello stesso ordine
FRASI_LUNA = (
    T("La luna non c'e'.", "There is no moon."),
    T("Una falce di luna sottile sta sospesa a occidente.", "A thin crescent moon hangs in the west."),
    T("Mezza luna taglia il cielo in due.", "A half moon cuts the sky in two."),
    T("La luna e' quasi piena.", "The moon is almost full."),
    T("La luna e' piena, e illumina piu' di quanto dovrebbe.",
      "The moon is full, and lights up more than it should."),
    T("La luna ha appena cominciato a calare.", "The moon has just begun to wane."),
    T("Mezza luna, gia' vecchia, sale tardi.", "A half moon, already old, rises late."),
    T("Resta solo un'unghia di luna.", "Only a fingernail of moon is left."),
)


def frase_luna():
    """La luna di adesso, a parole."""
    from world.sottorazze import FASI_LUNARI, fase_lunare

    fase = fase_lunare().per("it")
    return next(frase for f, frase in zip(FASI_LUNARI, FRASI_LUNA) if f.per("it") == fase)


def scena(stanza):
    """La riga di meteo di una stanza all'aperto (un T), con la luna se si
    vede; None al chiuso."""
    area = area_aperta(stanza)
    if area is None:
        return None
    chiave = tempo(area)
    notte = e_notte()
    # un tempo che il clima dell'area non ha (config scritta a mano)
    giorno_notte = SCENE[area].get(chiave) or SCENE[area]["sereno"]
    testo = giorno_notte[1 if notte else 0]
    if notte and _cielo_aperto(chiave):
        testo = testo + " " + frase_luna()
    return testo


def avvia_meteo():
    """Avvia lo script globale del meteo, se non c'e' gia' (idempotente,
    come world/repop.py:avvia_repop)."""
    from evennia.scripts.models import ScriptDB
    from evennia.utils import create

    esistente = ScriptDB.objects.filter(db_key="meteo")
    if esistente:
        return esistente[0]
    script = create.create_script("typeclasses.scripts.MeteoScript")
    tick_meteo()
    return script
