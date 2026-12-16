"""
Comandi di recupero sanity (Fase G, sesta tornata): therapy/terapia,
psychology/psicologia. Vedi world/sanita.py per la logica e le
citazioni della fonte originale.
"""

from evennia.commands.default.muxcommand import MuxCommand

from world.lingua import N, T, unisci
from world.sanita import (
    terapia_disponibile, TRATTAMENTI_THERAPY, TRATTAMENTI_INGLESE, esegui_therapy, esegui_psychology,
)


class CmdTherapy(MuxCommand):
    """
    recupera sanity da un terapeuta, a pagamento

    Uso:
      therapy
      therapy <trattamento>
      terapia
      terapia <trattamento>

    Senza argomenti, mostra i trattamenti disponibili e il costo. Il
    risultato non e' garantito: il terapeuta non rimborsa se fallisce.
    """

    help_en = """
    recover sanity from a therapist, for a fee

    Usage:
      therapy
      therapy <treatment>
      terapia
      terapia <treatment>

    Without arguments, shows the available treatments and their cost. The
    result is not guaranteed: the therapist gives no refund if it fails.
    """

    key = "therapy"
    aliases = ["terapia"]
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        terapeuti = terapia_disponibile(caller.location)
        if not terapeuti:
            caller.msg(T("Non c'e' nessun terapeuta qui.", "There is no therapist here."))
            return
        terapeuta = terapeuti[0]

        if not self.args:
            righe = [T("|w{terapeuta} offre:|n", "|w{terapeuta} offers:|n").format(terapeuta=N(terapeuta))]
            for tid, (nome, costo, recupero_max) in TRATTAMENTI_THERAPY.items():
                righe.append(T("  {tid:<12s} {nome:<30s} {costo} oro (fino a {massimo} sanity)",
                               "  {tid:<12s} {nome:<30s} {costo} gold (up to {massimo} sanity)").format(
                    tid=T(tid, TRATTAMENTI_INGLESE[tid]), nome=nome, costo=costo, massimo=recupero_max))
            caller.msg(unisci("\n", righe))
            return

        ok, messaggio = esegui_therapy(caller, terapeuta, self.args.strip().lower())
        caller.msg(messaggio)


class CmdPsychology(MuxCommand):
    """
    aiuta un altro personaggio a recuperare sanity (skill Psicologia)

    Uso:
      psychology <personaggio>
      psicologia <personaggio>

    Costa 300 movimento e puo' ritorcersi contro chi la usa.
    """

    help_en = """
    help another character recover sanity (Psychology skill)

    Usage:
      psychology <character>
      psicologia <character>

    Costs 300 movement and can backfire on whoever uses it.
    """

    key = "psychology"
    aliases = ["psicologia"]
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        if not self.args:
            caller.msg(T("Uso: psychology <personaggio>", "Usage: psychology <character>"))
            return
        bersaglio = caller.search(self.args, quiet=True)
        bersaglio = bersaglio[0] if bersaglio else None
        if not bersaglio:
            caller.msg(T("Non vedi '{nome}' qui.", "You don't see '{nome}' here.").format(nome=self.args))
            return
        ok, messaggio = esegui_psychology(caller, bersaglio)
        caller.msg(messaggio)
