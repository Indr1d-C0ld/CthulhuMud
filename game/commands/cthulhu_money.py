"""
Comando MONEY/WORTH (Fase K, ventisettesima tornata). Vedi
world/valute.py per la logica e le citazioni della fonte originale.
"""

from evennia.commands.default.muxcommand import MuxCommand

from world.lingua import T
from world.valute import NOMI_VALUTE, saldo


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): il fatto che
# SCORE mostri solo la valuta della zona e' confermato dalla fonte
# originale (helps/money.txt).
class CmdMoney(MuxCommand):
    """
    mostra tutto il denaro che possiedi, in ogni valuta

    Uso:
      money
      worth

    La scheda personaggio (SCORE) mostra solo la valuta di default della
    zona in cui ti trovi - usa questo comando per vedere il totale
    completo.
    """

    help_en = """
    show all the money you own, in every currency

    Usage:
      money
      worth

    The character sheet (SCORE) only shows the default currency of the
    area you are in - use this command to see your full total.
    """

    key = "money"
    aliases = ["worth"]
    locks = "cmd:all()"
    arg_regex = r"$"

    def func(self):
        caller = self.caller
        righe = [T("Il tuo denaro:", "Your money:")]
        for valuta_id, nome in NOMI_VALUTE.items():
            righe.append(f"  {nome}: {saldo(caller, valuta_id)}")
        caller.msg("\n".join(righe))
