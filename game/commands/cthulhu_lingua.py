"""
La scelta della lingua: italiano o inglese (world/lingua.py).

- Prima del login, nella schermata di connessione: LANGUAGE ENGLISH (o
  LINGUA ITALIANO) vale per la sessione, e diventa la preferenza
  dell'account che si crea (CREATE) o con cui si entra (CONNECT).
  Chi non sceglie nulla tiene la preferenza che ha gia'.
  (Audit del 15 dicembre 2026, LIN-8 e LIN-14: prima diceva "al primo
  login", ma la scelta vale a ogni accesso, e CREATE la perdeva.)
- Dopo il login, dentro e fuori dal personaggio: LANGUAGE / LINGUA
  mostra e cambia la preferenza dell'account, che vale da subito e per
  tutti i suoi personaggi.
"""

from evennia.commands.default.muxcommand import MuxCommand

from world.lingua import (
    NOMI_LINGUE,
    T,
    imposta_lingua_account,
    imposta_lingua_attiva,
    lingua_di,
    normalizza,
)


def _schermata_scelta(lingua):
    return T(
        "Lingua attuale: |w{attuale}|n.\n"
        "  |wLINGUA ITALIANO|n - gioca in italiano\n"
        "  |wLANGUAGE ENGLISH|n - play in English",
        "Current language: |w{attuale}|n.\n"
        "  |wLANGUAGE ENGLISH|n - play in English\n"
        "  |wLINGUA ITALIANO|n - gioca in italiano",
    ).format(attuale=NOMI_LINGUE[lingua])


class CmdLanguage(MuxCommand):
    """
    scegli la lingua del gioco

    Uso:
      lingua
      lingua italiano
      lingua inglese

    Senza argomento mostra la lingua in uso. CthulhuMUD si gioca in
    italiano o in inglese: la scelta vale per il tuo account, da subito
    e per tutti i tuoi personaggi. I comandi si possono sempre scrivere
    in tutte e due le lingue.
    """

    help_en = """
    choose the game's language

    Usage:
      language
      language english
      language italian

    Without an argument it shows the language in use. CthulhuMUD can be
    played in Italian or in English: the choice applies to your account,
    right away and for all your characters. Commands can always be typed
    in either language.
    """

    key = "language"
    aliases = ["lingua"]
    locks = "cmd:all()"
    help_category = "General"
    account_caller = True

    def func(self):
        account = self.account
        attuale = lingua_di(account)
        if not self.args:
            self.msg(_schermata_scelta(attuale))
            return
        nuova = normalizza(self.args)
        if not nuova:
            self.msg(T(
                "Lingua sconosciuta. Scegli |wLINGUA ITALIANO|n o |wLANGUAGE ENGLISH|n.",
                "Unknown language. Choose |wLANGUAGE ENGLISH|n or |wLINGUA ITALIANO|n.",
            ))
            return
        imposta_lingua_account(account, nuova)
        imposta_lingua_attiva(nuova)
        self.msg(T(
            "D'ora in poi giochi in |witaliano|n.",
            "From now on you play in |wEnglish|n.",
        ))


class CmdUnconnectedLanguage(MuxCommand):
    """
    scegli la lingua prima di entrare

    Uso (alla schermata di login):
      lingua italiano
      language english

    La scelta vale per questa connessione e diventa la lingua del tuo
    account, sia che tu lo crei (CREATE) sia che tu entri con uno gia'
    esistente (CONNECT). Se non scegli nulla, l'account tiene la lingua
    che ha gia'. Si cambia quando vuoi con LINGUA.
    """

    help_en = """
    choose the language before logging in

    Usage (at the login screen):
      language english
      lingua italiano

    The choice applies to this connection and becomes your account's
    language, whether you create it (CREATE) or log in to an existing
    one (CONNECT). If you choose nothing, the account keeps the language
    it already has. You can change it at any time with LANGUAGE.
    """

    key = "language"
    aliases = ["lingua", "english", "italiano", "inglese", "italian"]
    locks = "cmd:all()"
    arg_regex = r"\s.*?|$"

    def func(self):
        session = self.caller
        scelta = normalizza(self.args) or normalizza(self.cmdstring)
        if self.cmdstring.lower() in ("language", "lingua") and not self.args:
            self.msg(_schermata_scelta(lingua_di(session)))
            return
        if not scelta:
            self.msg(T(
                "Lingua sconosciuta. Scrivi |wLINGUA ITALIANO|n o |wLANGUAGE ENGLISH|n.",
                "Unknown language. Type |wLANGUAGE ENGLISH|n or |wLINGUA ITALIANO|n.",
            ))
            return
        session.ndb.lingua = scelta
        imposta_lingua_attiva(scelta)
        from server.conf.connection_screens import schermata_connessione

        self.msg(schermata_connessione(scelta))
