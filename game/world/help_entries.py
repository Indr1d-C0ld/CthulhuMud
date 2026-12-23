"""
File-based help entries. These complements command-based help and help entries
added in the database using the `sethelp` command in-game.

Control where Evennia reads these entries with `settings.FILE_HELP_ENTRY_MODULES`,
which is a list of python-paths to modules to read.

A module like this should hold a global `HELP_ENTRY_DICTS` list, containing
dicts that each represent a help entry. If no `HELP_ENTRY_DICTS` variable is
given, all top-level variables that are dicts in the module are read as help
entries.

Each dict is on the form
::

    {'key': <str>,
     'text': <str>}``     # the actual help text. Can contain # subtopic sections
     'category': <str>,   # optional, otherwise settings.DEFAULT_HELP_CATEGORY
     'aliases': <list>,   # optional
     'locks': <str>       # optional, 'view' controls seeing in help index, 'read'
                          #           if the entry can be read. If 'view' is unset,
                          #           'read' is used for the index. If unset, everyone
                          #           can read/view the entry.
     'text_en': <str>     # CthulhuMud: the English text, for English players

"""

from world.lingua import T

_EVENNIA = T(
    """
            Evennia e' il motore/framework MU* scritto in Python su cui e' costruito
            questo porting di CthulhuMud. Maggiori informazioni su https://www.evennia.com.

            # subtopics

            ## Installazione

            Le istruzioni di installazione si trovano su https://www.evennia.com.

            ## Comunita'

            Ci sono diversi modi per ottenere aiuto e comunicare con altri sviluppatori
            del motore Evennia (in inglese, essendo il progetto upstream internazionale)!

            ### Discussions

            Il forum Discussions si trova su https://github.com/evennia/evennia/discussions.

            ### Discord

            C'e' anche un canale Discord per chattare - connettiti tramite questo
            link: https://discord.gg/AJJpcRUhtF

        """,
    """
            Evennia is the Python MU* engine/framework this port of
            CthulhuMud is built on. More information at https://www.evennia.com.

            # subtopics

            ## Installation

            Installation instructions are at https://www.evennia.com.

            ## Community

            There are several ways to get help and talk with other developers
            of the Evennia engine!

            ### Discussions

            The Discussions forum is at https://github.com/evennia/evennia/discussions.

            ### Discord

            There is also a Discord channel for chatting - connect through this
            link: https://discord.gg/AJJpcRUhtF

        """,
)

# Mostrata da HELP senza argomenti a chi comincia (commands/cthulhu_help.py)
# e come voce «newbie».
PRIMI_PASSI = T("""
|wPrimi passi|n

  |wGUARDA|n              dove sei; |wGUARDA <cosa>|n per un dettaglio della stanza
  |wATRIO|n, |wNORD|n...       per muoverti scrivi il nome dell'uscita
  |wCHIEDI <chi>|n        parla con un personaggio; |wCHIEDI <chi> <argomento>|n
  |wTACCUINO|n            gli indizi e il prossimo passo dell'indagine
  |wINVENTARIO|n          che cosa porti; |wPRENDI|n e |wLASCIA|n gli oggetti
  |wSCHEDA|n              chi sei e come stai
  |wVALUTA <chi>|n        quanto e' forte, prima di |wATTACCA <chi>|n; |wFUGGI|n per scappare
  |wGOSSIP <testo>|n      parla con chi e' collegato, dovunque sia

Alla Miskatonic University di Arkham il Dr. Armitage cerca aiuto: |wCHIEDI
ARMITAGE|n. Fino al livello 3 i mostri non ti attaccano per primi.

|wHELP <comando>|n spiega un comando, |wCOMANDI|n li elenca per tipo, |wHELP ALL|n
mostra tutto l'indice. I nomi inglesi dei comandi valgono sempre.
""", """
|wFirst steps|n

  |wLOOK|n                where you are; |wLOOK <thing>|n for a detail of the room
  |wENTRANCE HALL|n, |wNORTH|n... to move, type the name of the exit
  |wASK <who>|n           talk with a character; |wASK <who> <topic>|n
  |wNOTEBOOK|n            your clues and the next step of the investigation;
                      later on, |wCOMBINE|n links two clues
  |wINVENTORY|n           what you carry; |wGET|n and |wDROP|n objects
  |wSCORE|n               who you are and how you are doing
  |wCONSIDER <who>|n      how strong they are, before you |wKILL <who>|n; |wFLEE|n to escape
  |wGOSSIP <text>|n       talk with everyone online, wherever they are

At Miskatonic University in Arkham, Dr. Armitage is looking for help: |wASK
ARMITAGE|n. Until level 3, monsters do not attack you first.

|wHELP <command>|n explains a command, |wCOMMANDS|n lists them by kind, |wHELP ALL|n
shows the whole index.
""")

# La promette la prima allucinazione (world/allucinazioni.py). La fonte ha
# la stessa voce: helps/sanity.txt.
_SANITA = T("""
|wLa sanita' mentale|n

E' la quarta barra, e sta nella |wSCHEDA|n: di solito va da 0 a 100.

|wSi perde|n affrontando gli orrori peggiori e allenando l'Intelligenza.
|wSi recupera|n salendo di livello, allenando la Saggezza, con la |wTERAPIA|n (a
pagamento, da un terapeuta nelle stanze di partenza) e con la |wPSICOLOGIA|n
di un altro personaggio.

|wSotto 30|n la mente comincia a cedere, e sotto 10 molto di piu':
  - in combattimento puoi fare cose che non hai deciso: piangere, scappare,
    colpire a caso, rifiutarti di fuggire;
  - fuori dal combattimento senti e vedi cose che non ci sono. Le vedi solo
    tu e non ti tolgono nulla. Una presenza sparisce se la |wGUARDI|n.

Le uscite, la mappa e le barre dicono sempre il vero.
""", """
|wSanity|n

It is the fourth bar, and it is in your |wSCORE|n: it usually runs from 0 to 100.

|wYou lose it|n by facing the worst horrors and by training Intelligence.
|wYou regain it|n by gaining levels, by training Wisdom, with |wTHERAPY|n (for a fee,
from a therapist in the starting rooms) and with another character's
|wPSYCHOLOGY|n.

|wBelow 30|n the mind begins to give way, and below 10 far more so:
  - in combat you may do things you did not decide: cry, run away, strike at
    random, refuse to flee;
  - out of combat you hear and see things that are not there. Only you can
    see them and they take nothing from you. A presence vanishes if you
    |wLOOK|n at it.

The exits, the map and the bars always tell the truth.
""")

HELP_ENTRY_DICTS = [
    {
        "key": "newbie",
        "aliases": ["primi passi", "first steps", "inizio", "start", "tutorial"],  # non tradurre
        "category": "Generale",
        "text": PRIMI_PASSI.per("it"),
        "text_en": PRIMI_PASSI.per("en"),
    },
    {
        "key": "sanity",
        "aliases": ["sanita", "sanita'", "sanità", "follia", "madness", "allucinazioni", "hallucinations"],  # non tradurre
        "category": "Generale",
        "text": _SANITA.per("it"),
        "text_en": _SANITA.per("en"),
    },
    {
        "key": "evennia",
        "aliases": ["ev"],
        "category": "Generale",
        "locks": "read:perm(Developer)",
        "text": _EVENNIA.per("it"),
        # Le due lingue (world/lingua.py): il testo inglese di una voce
        # sta in "text_en", accanto a "text". Evennia ignora la chiave;
        # la legge il comando HELP (commands/cthulhu_help.py) per chi
        # gioca in inglese.
        "text_en": _EVENNIA.per("en"),
    },
]


def testo_inglese(chiave):
    """Il testo inglese ("text_en") della voce d'aiuto su file con
    questa chiave, o None se non ce l'ha."""
    chiave = (chiave or "").lower().strip()
    for voce in HELP_ENTRY_DICTS:
        if str(voce.get("key", "")).lower().strip() == chiave:
            return voce.get("text_en")
    return None
