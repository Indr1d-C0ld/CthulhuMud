"""
Comandi WORSHIP/SACRIFICE (Fase K, ventisettesima tornata). Vedi
world/worship.py per la logica e le citazioni della fonte originale.
"""

from evennia.commands.default.muxcommand import MuxCommand

from world.lingua import T
from world.worship import DIVINITA, nome_divinita, adora, sacrifica, info_divinita


class CmdWorship(MuxCommand):
    """
    scegli o consulta la divinita' che adori

    Uso:
      worship
      worship <divinita>
      worship info <divinita>

    Senza argomenti, elenca le divinita' disponibili e il loro
    allineamento. Con un nome, cambia la tua fede (azzera la pieta'
    accumulata con la divinita' precedente).
    """

    help_en = """
    choose or look up the god you worship

    Usage:
      worship
      worship <god>
      worship info <god>

    Without arguments, lists the gods available and their
    alignment. With a name, changes your faith (resetting the piety
    you built up with your previous god).
    """

    key = "worship"
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        args = self.args.strip() if self.args else ""

        if not args:
            righe = [T("Divinita' che si possono adorare:", "Gods you can worship:")]
            for did, dati in DIVINITA.items():
                righe.append(T("  {nome} (allineamento {allineamento:+d})", "  {nome} (alignment {allineamento:+d})").format(
                    nome=dati["nome"], allineamento=dati["allineamento"]))
            caller.msg("\n".join(righe))
            return

        parti = args.split(None, 1)
        if parti[0].lower() == "info" and len(parti) == 2:
            did = self._trova(parti[1])
            if not did:
                caller.msg(T("Divinita' sconosciuta.", "Unknown god."))
                return
            caller.msg(info_divinita(did))
            return

        did = self._trova(args)
        if not did:
            caller.msg(T("Divinita' sconosciuta. Usa WORSHIP per vedere l'elenco.", "Unknown god. Use WORSHIP to see the list."))
            return
        ok, messaggio = adora(caller, did)
        caller.msg(messaggio)

    def _trova(self, nome):
        nome = nome.strip().lower().replace(" ", "_").replace("-", "_")
        if nome in DIVINITA:
            return nome
        for did, dati in DIVINITA.items():
            if nome == dati["nome"].lower().replace("-", "_"):
                return did
        return None


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): regole
# confermate dalla fonte originale (helps/sacrifice.txt).
class CmdSacrifice(MuxCommand):
    """
    sacrifica un oggetto alla divinita' che adori

    Uso:
      sacrifice <oggetto>
      sacrifice all

    Non richiede un altare, a differenza di OFFER. Oggetti piu' preziosi
    aumentano di piu' la tua pieta' e hanno una piccola possibilita' di
    guadagnarti una ricompensa, se la tua divinita' apprezza il gesto.
    """

    help_en = """
    sacrifice an object to the god you worship

    Usage:
      sacrifice <object>
      sacrifice all

    It does not require an altar, unlike OFFER. More valuable objects
    raise your piety more and have a small chance of earning you a
    reward, if your god appreciates the gesture.
    """

    key = "sacrifice"
    aliases = ["sacrifica"]
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        if not self.args:
            caller.msg(T("Uso: sacrifice <oggetto> | sacrifice all", "Usage: sacrifice <object> | sacrifice all"))
            return

        testo = self.args.strip()
        if testo.lower() in ("all", "tutto"):
            oggetti = list(caller.contents)
            if not oggetti:
                caller.msg(T("Non hai nulla da sacrificare.", "You have nothing to sacrifice."))
                return
            for oggetto in oggetti:
                ok, messaggio = sacrifica(caller, oggetto)
                if not ok:
                    caller.msg(messaggio)
                    return
                caller.msg(messaggio)
            return

        oggetto = caller.search(testo, location=caller, quiet=True)
        oggetto = oggetto[0] if oggetto else None
        if not oggetto:
            caller.msg(T("Non hai '{testo}'.", "You don't have '{testo}'.").format(testo=testo))
            return
        ok, messaggio = sacrifica(caller, oggetto)
        caller.msg(messaggio)
