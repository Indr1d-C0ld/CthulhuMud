"""
Armadietti (Fase F, decima tornata): come confermato dal sito originale,
un armadietto economico serve a tenere un set di scorta al sicuro (in
particolare equipaggiamento, nel caso quello indossato vada perso alla
morte - vedi world/combat.py).

Semplificazione dichiarata rispetto all'originale: la' gli armadietti
erano oggetti fisici in luoghi specifici del mondo, con una chiave da
comprare. Qui l'armadietto e' invece personale e disponibile ovunque
(un "deposito" astratto, come la banca per l'oro): niente
posizionamento fisico ne' oggetto-chiave, per restare nello scopo di
questa tornata.
Gli oggetti depositati vengono spostati fuori dal mondo di gioco
(location=None) e tracciati in Character.db.locker.
"""

from evennia.commands.default.muxcommand import MuxCommand

from world.lingua import N, T

CAPACITA_ARMADIETTO = 20


class CmdLocker(MuxCommand):
    """
    gestisci il tuo armadietto personale

    Uso:
      locker
      locker store <oggetto>
      locker retrieve <oggetto>
      armadietto
      armadietto deposita <oggetto>
      armadietto preleva <oggetto>

    Un armadietto economico (disponibile ovunque tu sia) per tenere al
    sicuro un set di scorta: capacita' massima 20 oggetti.
    """

    help_en = """
    manage your personal locker

    Usage:
      locker
      locker store <item>
      locker retrieve <item>
      armadietto
      armadietto deposita <item>
      armadietto preleva <item>

    A cheap locker (available wherever you are) to keep a spare set of
    gear safe: it holds at most 20 items.
    """

    key = "locker"
    aliases = ["armadietto"]
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        # Analisi del 13 dicembre 2026: se un oggetto conservato veniva
        # cancellato (dallo staff, da una pulizia), nella lista restava
        # None e l'elenco del contenuto si schiantava su o.key. Stesso
        # difetto gia' corretto per i seguaci in world/seguaci.py.
        contenuto = [o for o in (caller.db.locker or []) if o is not None and getattr(o, "pk", None)]
        if len(contenuto) != len(caller.db.locker or []):
            caller.db.locker = contenuto

        if not self.args:
            if not contenuto:
                caller.msg(T("Il tuo armadietto e' vuoto.", "Your locker is empty."))
            else:
                righe = [T("|wNel tuo armadietto ({n}/{massimo}):|n", "|wIn your locker ({n}/{massimo}):|n").format(
                    n=len(contenuto), massimo=CAPACITA_ARMADIETTO)]
                righe += [f"  {N(o)}" for o in contenuto]
                caller.msg("\n".join(righe))
            return

        parti = self.args.split(None, 1)
        sottocomando = parti[0].lower()
        resto = parti[1] if len(parti) > 1 else ""

        if sottocomando in ("store", "deposita") and resto:
            self._deposita(caller, resto, contenuto)
        elif sottocomando in ("retrieve", "preleva") and resto:
            self._preleva(caller, resto, contenuto)
        else:
            caller.msg(T("Uso: locker store <oggetto> | locker retrieve <oggetto>",
                         "Usage: locker store <item> | locker retrieve <item>"))

    def _deposita(self, caller, oggetto_spec, contenuto):
        if len(contenuto) >= CAPACITA_ARMADIETTO:
            caller.msg(T("Il tuo armadietto e' pieno (massimo {massimo} oggetti).",
                         "Your locker is full (at most {massimo} items).").format(massimo=CAPACITA_ARMADIETTO))
            return
        oggetto = caller.search(oggetto_spec, location=caller, quiet=True)
        oggetto = oggetto[0] if oggetto else None
        if not oggetto:
            caller.msg(T("Non hai '{oggetto}'.", "You don't have '{oggetto}'.").format(oggetto=oggetto_spec))
            return
        if oggetto.db.indossato:
            caller.msg(T("Devi prima togliere {oggetto}.", "You must first remove {oggetto}.").format(
                oggetto=N(oggetto)))
            return

        oggetto.move_to(None, quiet=True, to_none=True)
        contenuto.append(oggetto)
        caller.db.locker = contenuto
        caller.msg(T("Depositi {oggetto} nell'armadietto.", "You store {oggetto} in your locker.").format(
            oggetto=N(oggetto)))

    def _preleva(self, caller, oggetto_spec, contenuto):
        oggetto = caller.search(oggetto_spec, location=None, candidates=contenuto, quiet=True)
        oggetto = oggetto[0] if oggetto else None
        if not oggetto:
            caller.msg(T("Non hai '{oggetto}' nell'armadietto.",
                         "You don't have '{oggetto}' in your locker.").format(oggetto=oggetto_spec))
            return

        contenuto.remove(oggetto)
        caller.db.locker = contenuto
        oggetto.move_to(caller, quiet=True, move_type="get")
        caller.msg(T("Prelevi {oggetto} dall'armadietto.", "You take {oggetto} out of your locker.").format(
            oggetto=N(oggetto)))
