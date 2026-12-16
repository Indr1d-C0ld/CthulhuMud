# -*- coding: utf-8 -*-
"""
Connection screen

This is the text to show the user when they first connect to the game (before
they log in).

To change the login screen in this module, do one of the following:

- Define a function `connection_screen()`, taking no arguments. This will be
  called first and must return the full string to act as the connection screen.
  This can be used to produce more dynamic screens.
- Alternatively, define a string variable in the outermost scope of this module
  with the connection string that should be displayed. If more than one such
  variable is given, Evennia will pick one of them at random.

The commands available to the user when the connection screen is shown
are defined in evennia.default_cmds.UnloggedinCmdSet. The parsing and display
of the screen is done by the unlogged-in "look" command.

"""

from django.conf import settings

from evennia import utils

from world.lingua import T

_ITALIANO = """
|b==============================================================|n
 Benvenuto in |g{nome}|n, versione {versione}!

 Se hai gia' un account, connettiti digitando:
      |wconnect <nomeutente> <password>|n
 Se devi creare un account, digita (senza le <>):
      |wcreate <nomeutente> <password>|n

 Se il tuo nomeutente contiene spazi, racchiudilo tra virgolette.
 Digita |whelp|n per maggiori informazioni. |wlook|n mostra di nuovo questa schermata.
 |wLANGUAGE ENGLISH|n: play in English.
|b==============================================================|n"""  # non tradurre: gia' scritta nelle due lingue

_INGLESE = """
|b==============================================================|n
 Welcome to |g{nome}|n, version {versione}!

 If you already have an account, connect by typing:
      |wconnect <username> <password>|n
 To create an account, type (without the <>):
      |wcreate <username> <password>|n

 If your username contains spaces, put it in double quotes.
 Type |whelp|n for more information. |wlook|n shows this screen again.
 |wLINGUA ITALIANO|n: gioca in italiano.
|b==============================================================|n"""  # non tradurre: gia' scritta nelle due lingue

# Chi si collega per la prima volta non ha ancora scelto: la schermata
# parla tutte e due le lingue.
_BILINGUE = """
|b==============================================================|n
 Benvenuto in |g{nome}|n! / Welcome to |g{nome}|n!  (v. {versione})

 |wLINGUA ITALIANO|n   - gioca in italiano
 |wLANGUAGE ENGLISH|n  - play in English

 Account esistente / Existing account:
      |wconnect <nome/name> <password>|n
 Nuovo account / New account:
      |wcreate <nome/name> <password>|n

 |whelp|n: aiuto / help.  |wlook|n: questa schermata / this screen.
|b==============================================================|n"""  # non tradurre: gia' scritta nelle due lingue


def schermata_connessione(lingua=None):
    """La schermata d'ingresso: in una lingua se la sessione l'ha gia'
    scelta, altrimenti in tutte e due."""
    dati = {"nome": settings.SERVERNAME, "versione": utils.get_evennia_version("short")}
    if lingua == "en":
        return _INGLESE.format(**dati)
    if lingua == "it":
        return _ITALIANO.format(**dati)
    return _BILINGUE.format(**dati)


def connection_screen():
    """Usata da Evennia quando non sa a chi la mostra."""
    return schermata_connessione(None)
