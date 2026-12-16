"""
Comando ED (Fase I, prima tornata): equivalente builder-facing del
comando della fonte per gestire gli "oggetti di scena" (dettagli
d'arredo esaminabili ma non raccoglibili - vedi world/scenografia.py).
Confermato dalla fonte (immhelp_roombuilding.txt): "ED ADD/CHANGE/SHOW/
EDIT/DELETE". Qui semplificato ad ADD/LIST/DELETE - nessuna delle
nostre stanze usa condizioni o deed sugli ED (ED COND/DEED/FORMAT della
fonte), quindi non sono stati implementati.
"""

from evennia import Command

from world.lingua import T, lingua_di, unisci
from world.scenografia import aggiungi_ed, elenca_eds, imposta_ed_inglese, rimuovi_ed


class CmdED(Command):
    """
    aggiunge/rimuove/elenca gli oggetti di scena della stanza corrente

    Uso:
      ed list
      ed add <parola1>,<parola2>,... = <testo>
      ed english <parola> = <word1>,<word2>,... = <english text>
      ed delete <parola>

    Riservato ai builder. Un oggetto di scena e' un dettaglio d'arredo
    esaminabile con LOOK/EXAMINE <parola> ma non un vero oggetto.
    ED ENGLISH da' parole chiave e testo inglesi a un oggetto di scena
    gia' esistente, per chi gioca in inglese.
    """

    help_en = """
    add/remove/list the scenery details of the current room

    Usage:
      ed list
      ed add <word1>,<word2>,... = <text>
      ed english <word> = <word1>,<word2>,... = <english text>
      ed delete <word>

    Builders only. A scenery detail (extra description) is a piece of
    the room you can examine with LOOK/EXAMINE <word>, but not a real
    object. ED ADD writes the Italian keywords and text; ED ENGLISH
    gives an existing detail its English keywords and text, for those
    who play in English.
    """

    key = "ed"
    locks = "cmd:perm(Builder)"

    def func(self):
        caller = self.caller
        stanza = caller.location
        if not stanza:
            caller.msg(T("Non hai una posizione.", "You have no location."))
            return

        args = self.args.strip()
        if not args or args.split()[0].lower() == "list":
            voci = elenca_eds(stanza)
            if not voci:
                caller.msg(T("Nessun oggetto di scena in questa stanza.",
                             "There are no scenery details in this room."))
                return
            inglese = lingua_di(caller) == "en"
            righe = []
            for parole, testo, parole_en, testo_en in voci:
                if inglese and testo_en:
                    testo = testo_en
                nomi = "/".join(parole)
                if parole_en:
                    nomi += " [" + "/".join(parole_en) + "]"
                righe.append("- {}: {}{}".format(nomi, testo[:60], "..." if len(testo) > 60 else ""))
            caller.msg(unisci("\n", [T("Oggetti di scena:", "Scenery details:")] + righe))
            return

        sotto, _, resto = args.partition(" ")
        sotto = sotto.lower()

        if sotto == "add":
            if "=" not in resto:
                caller.msg(T("Uso: ed add <parola1>,<parola2>,... = <testo>",
                             "Usage: ed add <word1>,<word2>,... = <text>"))
                return
            parole_str, _, testo = resto.partition("=")
            parole = [p.strip() for p in parole_str.split(",") if p.strip()]
            testo = testo.strip()
            if not parole or not testo:
                caller.msg(T("Uso: ed add <parola1>,<parola2>,... = <testo>",
                             "Usage: ed add <word1>,<word2>,... = <text>"))
                return
            aggiungi_ed(stanza, parole, testo)
            caller.msg(T("Oggetto di scena aggiunto: {parole}.",
                         "Scenery detail added: {parole}.").format(parole="/".join(parole)))
            return

        if sotto in ("english", "inglese", "en"):
            parola, _, resto_en = resto.partition("=")
            parole_str, _, testo_en = resto_en.partition("=")
            parola = parola.strip()
            parole_en = [p.strip() for p in parole_str.split(",") if p.strip()]
            testo_en = testo_en.strip()
            if not parola or not parole_en or not testo_en:
                caller.msg(T("Uso: ed english <parola> = <word1>,<word2>,... = <testo inglese>",
                             "Usage: ed english <word> = <word1>,<word2>,... = <english text>"))
                return
            if imposta_ed_inglese(stanza, parola, parole_en, testo_en):
                caller.msg(T("Oggetto di scena '{parola}': inglese impostato ({parole}).",
                             "Scenery detail '{parola}': English set ({parole}).").format(
                    parola=parola, parole="/".join(parole_en)))
            else:
                caller.msg(T("Nessun oggetto di scena con la parola '{parola}'.",
                             "No scenery detail with the word '{parola}'.").format(parola=parola))
            return

        if sotto == "delete":
            parola = resto.strip()
            if not parola:
                caller.msg(T("Uso: ed delete <parola>", "Usage: ed delete <word>"))
                return
            if rimuovi_ed(stanza, parola):
                caller.msg(T("Oggetto di scena '{parola}' rimosso.",
                             "Scenery detail '{parola}' removed.").format(parola=parola))
            else:
                caller.msg(T("Nessun oggetto di scena con la parola '{parola}'.",
                             "No scenery detail with the word '{parola}'.").format(parola=parola))
            return

        caller.msg(T("Uso: ed list | ed add <parole> = <testo> | ed english <parola> = <words> = <text> | ed delete <parola>",
                     "Usage: ed list | ed add <words> = <text> | ed english <word> = <words> = <text> | ed delete <word>"))
