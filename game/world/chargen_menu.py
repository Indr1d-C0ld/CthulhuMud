"""
Menu di creazione personaggio (EvMenu) di CthulhuMUD ITA Redux.

Basato sul contrib evennia.contrib.rpg.character_creator: `caller` qui e'
la sessione di gioco, e `caller.new_char` e' il personaggio in corso di
creazione (vedi ContribCmdCharCreate).

Flusso: benvenuto -> scelta modalita' (guidata/preimpostato/casuale) ->
  - guidata: scelta razza -> scelta professione (filtrata per razza)
  - preimpostato: scelta di uno dei 16 personaggi pronti (world/
    personaggi_preimpostati.py, Fase K diciottesima tornata - aggiunta
    dichiaratamente NUOVA, non presente nella fonte)
  - casuale: professione/attributi/nome tirati a caso, con possibilita'
    di "rigenera" (world/generazione_casuale.py, stessa tornata)
-> scelta/conferma del nome -> conferma -> fine (spawn nella stanza di
RECALL).
"""

from django.conf import settings
from evennia.utils import dedent
from evennia.objects.models import ObjectDB

from typeclasses.characters import Character
from world.races import RACES
from world.professions_newbie import NEWBIE_PROFESSIONS
from world.personaggi_preimpostati import lista_preset, applica_preset, PRESET_NOME_M, PRESET_NOME_F
from world.generazione_casuale import genera_personaggio_casuale
from world.nomi_generazione import genera_descrizione_estesa
from world.lingua import T, lingua_attiva, unisci


# Le opzioni dei menu si scelgono col numero, ma anche scrivendo il nome
# (razza, professione, genere) in italiano o in inglese: TRADUZIONE.md, 3.6.
# EvMenu mostra solo la prima chiave (il numero) e accetta tutte le altre.
TASTI_INDIETRO = (T("(Indietro)", "(Back)"), "indietro", "back", "b")


def _chiavi(numero, *nomi):
    """(numero, alias...) per un'opzione di EvMenu: il numero resta la
    chiave mostrata; ogni nome (anche T) vale nelle due lingue."""
    chiavi = [str(numero)]
    for nome in nomi:
        for valore in (nome.per("it"), nome.per("en")) if hasattr(nome, "per") else (nome,):
            valore = str(valore).strip().lower()
            if valore and valore not in chiavi:
                chiavi.append(valore)
    return tuple(chiavi)


# Chi risponde «si'» a «Diventa Apprendista» o «Tieni 'Enoch'» ha detto la
# prima opzione (prova con gli occhi di un nuovo giocatore, 22 dicembre 2026).
AFFERMATIVI = ("si", "si'", "sì", "s", "ok", "yes", "y")  # non tradurre


def _modificatori(attr):
    """La riga dei modificatori agli attributi."""
    return T(
        "STR {str}  INT {int}  WIS {wis}  DEX {dex}  CON {con}  FOR.{luck}  CAR.{cha}",
        "STR {str}  INT {int}  WIS {wis}  DEX {dex}  CON {con}  LUCK {luck}  CHA {cha}",
    ).format(**{k: attr[k] for k in ("str", "int", "wis", "dex", "con", "luck", "cha")})


def _professioni_per_razza(race_id):
    return [pid for pid, prof in NEWBIE_PROFESSIONS.items() if prof["razza"] == race_id]


#########################################################
#                     Benvenuto
#########################################################

def menunode_welcome(caller):
    caller.new_char.db.chargen_step = "menunode_welcome"
    text = dedent(T("""\
        |wBenvenuto in CthulhuMud ITA Redux|n

        Stai per creare un personaggio nel Mythos di H.P. Lovecraft: un mondo
        di orrore cosmico, culti nascosti e conoscenza proibita, ambientato
        negli anni '20.

        Potrai interrompere e riprendere la creazione in qualsiasi momento
        con il comando |wcharcreate|n.
    """, """\
        |wWelcome to CthulhuMud ITA Redux|n

        You are about to create a character in the Mythos of H.P. Lovecraft: a world
        of cosmic horror, hidden cults and forbidden knowledge, set in
        the 1920s.

        You can stop and resume character creation at any time
        with the |wcharcreate|n command.
    """))
    options = [
        {"key": _chiavi(1, T("cominciamo", "begin"), *AFFERMATIVI),
         "desc": T("Cominciamo: scelgo io razza, professione e nome",
                   "Let's begin: I choose race, profession and name"), "goto": "menunode_modalita"},
        {"key": _chiavi(2, T("gioca subito", "play now"), T("gioca", "play")),
         "desc": T("Gioca subito: un investigatore pronto, alla Miskatonic University di Arkham",
                   "Play now: a ready-made investigator, at Miskatonic University in Arkham"),
         "goto": _gioca_subito},
    ]
    return text, options


def _gioca_subito(caller, raw_string="", **kwargs):
    from world.gioca_subito import prepara

    ok, errore = prepara(caller.new_char, caller.account)
    if not ok:
        return ("menunode_scegli_nome", {"error": errore})
    return "menunode_pronto"


def menunode_pronto(caller, raw_string="", **kwargs):
    """Fine di «Gioca subito»: il personaggio e' gia' completo."""
    return _testo_fine(caller.new_char), None


#########################################################
#                  Scelta Modalita'
#########################################################

def menunode_modalita(caller, raw_string="", **kwargs):
    caller.new_char.db.chargen_step = "menunode_modalita"
    text = dedent(T("""\
        |wCome vuoi creare il tuo personaggio?|n

        - |cGuidata|n: scegli tu, passo per passo, razza e professione di partenza.
        - |cPreimpostato|n: scegli tra 16 personaggi gia' pronti, uno per ogni
          professione di partenza - un aiuto rapido per chi vuole iniziare subito.
        - |cCasuale|n: razza, professione, attributi e nome vengono tirati a
          caso per te (puoi rigenerare finche' non sei soddisfatto/a).

        In ogni caso, alla fine potrai sempre scegliere o cambiare il nome.
    """, """\
        |wHow do you want to create your character?|n

        - |cGuided|n: you choose, step by step, your race and starting profession.
        - |cPreset|n: choose among 16 ready-made characters, one for each
          starting profession - a quick start for those who want to play right away.
        - |cRandom|n: race, profession, attributes and name are rolled at
          random for you (you can reroll until you are satisfied).

        Either way, at the end you can always choose or change the name.
    """))
    guidata, preimpostato, casuale = (T("Guidata", "Guided"), T("Preimpostato", "Preset"),
                                      T("Casuale", "Random"))
    options = [
        {"key": _chiavi(1, guidata), "desc": guidata, "goto": "menunode_razza"},
        {"key": _chiavi(2, preimpostato), "desc": preimpostato, "goto": "menunode_preset_lista"},
        {"key": _chiavi(3, casuale), "desc": casuale, "goto": _avvia_casuale},
    ]
    return text, options


#########################################################
#                    Scelta Razza
#########################################################

def menunode_razza(caller, raw_string="", **kwargs):
    caller.new_char.db.chargen_step = "menunode_razza"
    text = dedent(T("""\
        |wScelta della razza|n

        Ogni razza ha una propria lore e un proprio set di professioni di
        partenza disponibili. Scegline una per vederne la descrizione.
    """, """\
        |wChoosing your race|n

        Each race has its own lore and its own set of available starting
        professions. Choose one to see its description.
    """))
    options = []
    for numero, (race_id, race) in enumerate(RACES.items(), start=1):
        options.append({
            "key": _chiavi(numero, race_id.replace("_", " "), race["nome"], race["nome_plurale"]),
            "desc": f"|c{race['nome_plurale']}|n ({race['difficolta']})",
            "goto": ("menunode_info_razza", {"race_id": race_id}),
        })
    options.append({
        "key": TASTI_INDIETRO,
        "desc": T("Torna alla scelta della modalita' di creazione",
                  "Back to choosing how to create your character"),
        "goto": "menunode_modalita",
    })
    return text, options


def menunode_info_razza(caller, raw_string="", race_id=None, **kwargs):
    if not race_id or race_id not in RACES:
        return "menunode_razza"
    race = RACES[race_id]
    text = T("|w{nome}|n\n\n{descrizione}\n\nDifficolta' di gioco: {difficolta}.",
             "|w{nome}|n\n\n{descrizione}\n\nDifficulty: {difficolta}.").format(
        nome=race["nome_plurale"], descrizione=race["descrizione"], difficolta=race["difficolta"])
    options = [
        {"key": _chiavi(1, T("scegli", "choose"), race["nome"], race["nome_plurale"], *AFFERMATIVI),
         "desc": T("Scegli {nome}", "Choose {nome}").format(nome=race["nome_plurale"]),
         "goto": (_set_razza, {"race_id": race_id})},
        {"key": TASTI_INDIETRO, "desc": T("Torna alla lista delle razze", "Back to the list of races"),
         "goto": "menunode_razza"},
    ]
    return text, options


def _set_razza(caller, raw_string, race_id=None, **kwargs):
    if not race_id:
        return "menunode_razza"
    caller.new_char.imposta_razza(race_id)
    return ("menunode_professione", {"race_id": race_id})


#########################################################
#                  Scelta Professione
#########################################################

def menunode_professione(caller, raw_string="", race_id=None, **kwargs):
    char = caller.new_char
    char.db.chargen_step = "menunode_professione"
    race_id = race_id or char.db.race
    disponibili = _professioni_per_razza(race_id)

    razza_nome = RACES[race_id]["nome_plurale"]
    text = dedent(T("""\
        |wScelta della professione ({razza})|n

        La professione scelta determina il tuo punto di partenza nel mondo,
        i tuoi modificatori agli attributi e le prime skill che potrai
        allenare. Cambiare professione piu' avanti nel gioco sara' sempre
        possibile.
    """, """\
        |wChoosing your profession ({razza})|n

        The profession you choose determines your starting point in the world,
        your attribute modifiers and the first skills you will be able
        to train. Changing profession later in the game will always be
        possible.
    """).format(razza=razza_nome))
    options = []
    for numero, prof_id in enumerate(disponibili, start=1):
        prof = NEWBIE_PROFESSIONS[prof_id]
        options.append({
            "key": _chiavi(numero, prof_id.replace("_", " "), prof["nome_m"], prof["nome_f"]),
            "desc": f"|c{prof['nome_m']}|n — {prof['luogo']}",
            "goto": ("menunode_info_professione", {"prof_id": prof_id, "race_id": race_id}),
        })
    options.append({
        "key": TASTI_INDIETRO,
        "desc": T("Torna alla scelta della razza", "Back to choosing your race"),
        "goto": "menunode_razza",
    })
    return text, options


def menunode_info_professione(caller, raw_string="", prof_id=None, race_id=None, **kwargs):
    if not prof_id or prof_id not in NEWBIE_PROFESSIONS:
        return "menunode_professione"
    prof = NEWBIE_PROFESSIONS[prof_id]
    attr = prof["attributi"]
    primario = attr["primario"].upper()
    # In inglese la professione ha un nome solo: niente "Cadet / Cadet".
    # (I nodi si compongono nella lingua di chi crea il personaggio.)
    if lingua_attiva() == "en":
        nomi = prof["nome_m"]
    else:
        nomi = unisci(" / ", [prof["nome_m"], prof["nome_f"]])
    text = dedent(T("""\
        |w{nomi}|n

        {descrizione}

        Luogo di partenza: {luogo}
        Attributo primario: {primario}
        Modificatori: {modificatori}
    """, """\
        |w{nomi}|n

        {descrizione}

        Starting location: {luogo}
        Primary attribute: {primario}
        Modifiers: {modificatori}
    """).format(nomi=nomi, descrizione=prof["descrizione"], luogo=prof["luogo"],
                primario=primario, modificatori=_modificatori(attr)))
    options = [
        {"key": _chiavi(1, T("diventa", "become"), prof["nome_m"], prof["nome_f"], *AFFERMATIVI),
         "desc": T("Diventa {nome}", "Become {nome}").format(nome=prof["nome_m"]),
         "goto": (_set_professione, {"prof_id": prof_id})},
        {"key": TASTI_INDIETRO, "desc": T("Torna alla lista delle professioni", "Back to the list of professions"),
         "goto": ("menunode_professione", {"race_id": race_id})},
    ]
    return text, options


def _set_professione(caller, raw_string, prof_id=None, **kwargs):
    char = caller.new_char
    if not prof_id:
        return "menunode_professione"
    # Difetto trovato provandolo dal vivo (13 dicembre 2026): le modalita'
    # Casuale e Preimpostato applicano gia' una professione. Tornando
    # indietro da li' alla modalita' Guidata, quella professione restava
    # e la nuova si aggiungeva: il personaggio nasceva con due professioni,
    # i modificatori di entrambe e le skill di entrambe. Stesso azzeramento
    # gia' fatto in world/generazione_casuale.py e
    # world/personaggi_preimpostati.py prima di applicare la professione.
    char.db.professions = {}
    char.db.active_profession = None
    char.db.skills = {}
    char.tira_attributi_base()
    char.applica_professione_newbie(prof_id)
    return "menunode_scegli_nome"


#########################################################
#         Personaggio Preimpostato (Fase K, 18a tornata)
#########################################################

def menunode_preset_lista(caller, raw_string="", **kwargs):
    caller.new_char.db.chargen_step = "menunode_preset_lista"
    text = dedent(T("""\
        |wPersonaggi preimpostati|n

        Un personaggio pronto per ogni professione di partenza - scegline
        uno per vederne i dettagli.
    """, """\
        |wPreset characters|n

        A ready-made character for each starting profession - choose
        one to see the details.
    """))
    options = []
    for numero, (prof_id, _nome_m, _nome_f, nome_prof, race_id, _descrizione) in enumerate(lista_preset(), start=1):
        razza_nome = RACES[race_id]["nome_plurale"]
        prof = NEWBIE_PROFESSIONS[prof_id]
        options.append({
            "key": _chiavi(numero, prof_id.replace("_", " "), prof["nome_m"], prof["nome_f"]),
            "desc": f"|c{nome_prof}|n ({razza_nome})",
            "goto": ("menunode_preset_info", {"prof_id": prof_id}),
        })
    options.append({
        "key": TASTI_INDIETRO,
        "desc": T("Torna alla scelta della modalita' di creazione",
                  "Back to choosing how to create your character"),
        "goto": "menunode_modalita",
    })
    return text, options


def menunode_preset_info(caller, raw_string="", prof_id=None, **kwargs):
    if not prof_id or prof_id not in NEWBIE_PROFESSIONS:
        return "menunode_preset_lista"
    prof = NEWBIE_PROFESSIONS[prof_id]
    razza_nome = RACES[prof["razza"]]["nome_plurale"]
    nome_m = PRESET_NOME_M.get(prof_id, prof["nome_m"])
    nome_f = PRESET_NOME_F.get(prof_id, prof["nome_f"])
    esteso_m = genera_descrizione_estesa(prof_id, nome_m)
    riga_nome = T("Nome proposto: |c{nome}|n", "Suggested name: |c{nome}|n").format(nome=esteso_m or nome_m)
    if nome_m != nome_f:
        riga_nome += T(" (o |c{nome}|n, se preferisci la versione femminile)",
                       " (or |c{nome}|n, if you prefer the female version)").format(nome=nome_f)
    text = dedent(T("""\
        |w{professione}|n ({razza})

        {descrizione}

        Luogo di partenza: {luogo}
        {riga_nome}
    """, """\
        |w{professione}|n ({razza})

        {descrizione}

        Starting location: {luogo}
        {riga_nome}
    """).format(professione=prof["nome_m"], razza=razza_nome, descrizione=prof["descrizione"],
                luogo=prof["luogo"], riga_nome=riga_nome))
    options = [
        {"key": _chiavi(1, nome_m, "m", T("maschio", "male")),
         "desc": T("Scegli {nome}", "Choose {nome}").format(nome=nome_m),
         "goto": (_set_preset, {"prof_id": prof_id, "genere": "m"})},
    ]
    if nome_m != nome_f:
        options.append({
            "key": _chiavi(2, nome_f, "f", T("femmina", "female")),
            "desc": T("Scegli {nome}", "Choose {nome}").format(nome=nome_f),
            "goto": (_set_preset, {"prof_id": prof_id, "genere": "f"}),
        })
    options.append({
        "key": TASTI_INDIETRO,
        "desc": T("Torna alla lista dei preimpostati", "Back to the list of presets"),
        "goto": "menunode_preset_lista",
    })
    return text, options


def _set_preset(caller, raw_string, prof_id=None, genere="m", **kwargs):
    char = caller.new_char
    if not prof_id:
        return "menunode_preset_lista"
    char.db.genere = genere
    nome_suggerito = applica_preset(char, prof_id, genere=genere)
    return ("menunode_nome_suggerito", {"nome_suggerito": nome_suggerito})


#########################################################
#          Personaggio Casuale (Fase K, 18a tornata)
#########################################################

def _avvia_casuale(caller, raw_string="", **kwargs):
    char = caller.new_char
    prof_id, nome, genere = genera_personaggio_casuale(char)
    return ("menunode_casuale_risultato", {"prof_id": prof_id, "nome": nome, "genere": genere})


def menunode_casuale_risultato(caller, raw_string="", prof_id=None, nome=None, genere=None, **kwargs):
    char = caller.new_char
    # Bug reale scoperto testando dal vivo via telnet (Fase K, ventunesima
    # tornata): questo nodo ha bisogno di prof_id/nome/genere per essere
    # renderizzato, ma chargen_step salva solo il NOME del nodo, non i suoi
    # argomenti - riprendere qui dopo una disconnessione (charcreate di
    # nuovo) richiamava questa funzione con prof_id=None, andando in
    # KeyError. NON impostiamo chargen_step qui: resta a "menunode_modalita"
    # (l'ultimo nodo scritto prima di arrivarci), cosi' un'eventuale ripresa
    # torna li' invece di rompersi - basta rigenerare di nuovo, costa un
    # secondo.
    # Rinforzo (audit totale): anche se chargen_step non punta piu' qui,
    # un arrivo senza argomenti deve riportare alla scelta della modalita'
    # invece di sollevare KeyError davanti a un giocatore appena arrivato.
    if prof_id not in NEWBIE_PROFESSIONS:
        return menunode_modalita(caller, raw_string, **kwargs)
    prof = NEWBIE_PROFESSIONS[prof_id]
    razza_nome = RACES[prof["razza"]]["nome_plurale"]
    attr = prof["attributi"]
    esteso = genera_descrizione_estesa(prof_id, nome)
    grezzi = {a: char.attributes.get(f"stat_{a}", category="cthulhu")
              for a in ("str", "int", "wis", "dex", "con", "luck", "cha")}
    text = dedent(T("""\
        |wPersonaggio casuale|n

        Razza: |c{razza}|n
        Professione: |c{professione}|n
        Luogo di partenza: {luogo}
        Nome proposto: |c{nome}|n

        Attributi grezzi tirati ({grezzi})
        Modificatori della professione: {modificatori}

        Non ti convince? Puoi rigenerare tutto da capo.
    """, """\
        |wRandom character|n

        Race: |c{razza}|n
        Profession: |c{professione}|n
        Starting location: {luogo}
        Suggested name: |c{nome}|n

        Raw attributes rolled ({grezzi})
        Profession modifiers: {modificatori}

        Not convinced? You can reroll everything from scratch.
    """).format(
        razza=razza_nome, professione=prof["nome_f"] if genere == "f" else prof["nome_m"],
        luogo=prof["luogo"], nome=esteso or nome,
        # una sola spazio fra gli attributi grezzi, due fra i modificatori, come prima
        grezzi=_modificatori(grezzi).replace("  ", " "), modificatori=_modificatori(attr)))
    accetta, rigenera = T("Accetta questo personaggio", "Accept this character"), T("Rigenera", "Reroll")
    options = [
        {"key": _chiavi(1, T("accetta", "accept"), *AFFERMATIVI), "desc": accetta,
         "goto": ("menunode_nome_suggerito", {"nome_suggerito": nome})},
        {"key": _chiavi(2, rigenera), "desc": rigenera, "goto": _avvia_casuale},
        {"key": TASTI_INDIETRO,
         "desc": T("Torna alla scelta della modalita' di creazione",
                   "Back to choosing how to create your character"),
         "goto": "menunode_modalita"},
    ]
    return text, options


#########################################################
#                  Scelta del Nome
#########################################################

def menunode_scegli_nome(caller, raw_string="", **kwargs):
    char = caller.new_char
    char.db.chargen_step = "menunode_scegli_nome"

    if error := kwargs.get("error"):
        prompt = T("{errore}. Inserisci un nome diverso.", "{errore}. Enter a different name.").format(errore=error)
    else:
        prompt = T("Scrivi qui il nome del tuo personaggio per verificarne la disponibilita'.",
                   "Type your character's name here to check whether it is available.")

    text = dedent(T("""\
        |wScelta del nome|n

        {prompt}
    """, """\
        |wChoosing your name|n

        {prompt}
    """).format(prompt=prompt))
    options = {"key": "_default", "goto": _check_nome}
    return text, options


def _errore_validita_nome(caller, nome):
    """None se il nome e' valido e disponibile, altrimenti un messaggio
    d'errore. Non modifica nulla - vedi _check_nome/_accetta_nome_suggerito
    per chi poi assegna davvero char.key.

    Bug reale corretto (audit globale pre-beta, scoperto collaudando la
    registrazione di un giocatore nuovo): il controllo guardava solo
    `Character.objects.filter_family()`, che NON comprende gli NPC -
    nel progetto `NPC` e `Character` sono classi sorelle, non una
    sottoclasse dell'altra. Il generatore di nomi casuali propose cosi'
    "Prescott", che e' anche il nome del gioielliere di Arkham: il
    personaggio venne creato lo stesso e da quel momento ogni ricerca
    per nome (LOOK, KILL, GIVE, e l'ingresso in gioco stesso) diventava
    ambigua fra il giocatore e l'NPC. Ora si verificano entrambe le
    famiglie, cosi' un giocatore non puo' piu' prendere il nome di un
    personaggio non giocante gia' esistente nel mondo."""
    # Audit del 15 dicembre 2026 (ACC-13): isalpha() accetta qualunque
    # alfabeto, e "Αdmin" con l'alfa greca sembrava Admin; nessuna lunghezza
    # massima (accettato un nome di 1207 lettere). Ora lettere latine,
    # accentate comprese, da 3 a 20, e niente nomi riservati.
    if not nome or not _NOME_VALIDO.fullmatch(nome):
        return T("Il nome deve avere da 3 a 20 lettere dell'alfabeto latino (accentate comprese), senza spazi",
                 "The name must have 3 to 20 letters of the Latin alphabet (accented ones included), with no spaces")
    if _scheletro(nome) in {_scheletro(r) for r in NOMI_RISERVATI}:
        return T("|w{nome}|n e' riservato", "|w{nome}|n is reserved").format(nome=nome)
    from typeclasses.npcs import NPC

    if Character.objects.filter_family(db_key__iexact=nome).exists():
        return T("|w{nome}|n non e' disponibile", "|w{nome}|n is not available").format(nome=nome)
    if NPC.objects.filter_family(db_key__iexact=nome).exists():
        return T("|w{nome}|n e' gia' il nome di un abitante di questo mondo",
                 "|w{nome}|n is already the name of an inhabitant of this world").format(nome=nome)
    return None


import re as _re

_NOME_VALIDO = _re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ]{3,20}")
NOMI_RISERVATI = (
    "admin", "administrator", "amministratore", "staff", "sistema", "system", "regia",
    "immortale", "immortal", "builder", "developer", "moderatore", "moderator",
    "gossip", "chat", "public", "pubblico", "mudinfo", "evennia", "cthulhumud",
)


def _scheletro(nome):
    """Il nome senza accenti, in minuscolo e con le lettere che si scambiano
    a vista (0/o, 1/l/i): cosi' "Ádmin" o "Adm1n" valgono come "admin"."""
    import unicodedata

    base = "".join(c for c in unicodedata.normalize("NFKD", nome.lower()) if not unicodedata.combining(c))
    return base.translate(str.maketrans("01i3", "olle"))


def _check_nome(caller, raw_string, **kwargs):
    nome = raw_string.strip()
    nome = caller.account.normalize_username(nome)

    errore = _errore_validita_nome(caller, nome)
    if errore:
        return ("menunode_scegli_nome", {"error": errore})

    caller.new_char.key = nome
    return "menunode_conferma_nome"


#########################################################
#           Nome suggerito (preset/casuale)
#########################################################

def menunode_nome_suggerito(caller, raw_string="", nome_suggerito=None, **kwargs):
    """Passo intermedio usato da preimpostato/casuale: propone un nome
    gia' pronto invece di partire da un campo vuoto, ma lascia comunque
    la possibilita' di sceglierne uno diverso (nessuna fonte da
    rispettare qui, e' un'aggiunta nuova - vedi world/nomi_generazione.py)."""
    char = caller.new_char
    # Stesso motivo di menunode_casuale_risultato: nome_suggerito non
    # sopravvivrebbe a una ripresa (chargen_step salva solo il nome del
    # nodo) - non lo impostiamo qui, resta al nodo precedente.
    text = dedent(T("""\
        |wNome proposto|n

        Ti proponiamo il nome |w{nome}|n. Vuoi tenerlo, o preferisci
        sceglierne un altro?
    """, """\
        |wSuggested name|n

        We suggest the name |w{nome}|n. Do you want to keep it, or would you
        rather choose another one?
    """).format(nome=nome_suggerito))
    options = [
        {"key": _chiavi(1, T("tieni", "keep"), *AFFERMATIVI),
         "desc": T("Tieni '{nome}'", "Keep '{nome}'").format(nome=nome_suggerito),
         "goto": (_accetta_nome_suggerito, {"nome_suggerito": nome_suggerito})},
        {"key": _chiavi(2, T("altro", "other"), "no", "n"),
         "desc": T("Scegli un altro nome", "Choose another name"), "goto": "menunode_scegli_nome"},
    ]
    return text, options


def _accetta_nome_suggerito(caller, raw_string, nome_suggerito=None, **kwargs):
    errore = _errore_validita_nome(caller, nome_suggerito)
    if errore:
        # caso raro (es. un altro giocatore ha appena preso lo stesso nome
        # generato a caso): si passa comunque alla scelta libera invece di
        # bloccare la creazione.
        return ("menunode_scegli_nome", {"error": errore})
    caller.new_char.key = nome_suggerito
    return "menunode_conferma_nome"


def menunode_conferma_nome(caller, raw_string="", **kwargs):
    char = caller.new_char
    text = T("|w{nome}|n e' disponibile! Confermi?", "|w{nome}|n is available! Confirm?").format(nome=char.key)
    options = [
        {"key": (T("Si'", "Yes"), "si'", "si", "sì", "s", "ok", "1", "yes", "y"), "goto": "menunode_fine"},  # non tradurre
        {"key": ("No", "n", "2"), "goto": "menunode_scegli_nome"},
    ]
    return text, options


#########################################################
#                        Fine
#########################################################

def concludi_creazione(char, account):
    """Il personaggio e' completo: luogo d'ingresso, canale gossip e registro
    della regia. La usano il menu e «Gioca subito» (world/gioca_subito.py)."""
    start_room = char.db.recall_room
    if start_room:
        char.location = start_room
        char.db.prelogout_location = start_room
    else:
        char.db.prelogout_location = ObjectDB.objects.get_id(settings.START_LOCATION)

    char.attributes.remove("chargen_step")

    # caller e' la SESSIONE (vedi il docstring del modulo): caller.account
    # e' gia' valido a questo punto, a differenza di char.account (il
    # personaggio non e' ancora "puppettato" da nessuno finche' il menu
    # non si chiude - vedi world/canali.py:iscrivi_a_gossip per i dettagli
    # del bug scoperto testando dal vivo).
    from world.canali import iscrivi_a_gossip
    iscrivi_a_gossip(account)
    try:  # regia: registro degli eventi (non deve mai rompere il gioco)
        from world.regia import eventi; eventi.nuovo_personaggio(char, account)
    except Exception:
        pass


def menunode_fine(caller, raw_string="", **kwargs):
    # caller.account, non char.account: vedi concludi_creazione
    concludi_creazione(caller.new_char, caller.account)
    return _testo_fine(caller.new_char), None


def _testo_fine(char):
    return dedent(T("""\
        |wBenvenuto/a, {nome}!|n

        Il tuo personaggio e' pronto:

        {scheda}

        Buon gioco - e ricorda: prima o poi morirai. Accettalo e aspettatelo.
    """, """\
        |wWelcome, {nome}!|n

        Your character is ready:

        {scheda}

        Enjoy the game - and remember: sooner or later you will die. Accept it and expect it.
    """).format(nome=char.key, scheda=char.scheda()))
