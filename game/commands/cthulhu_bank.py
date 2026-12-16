"""
Sistema bancario (Fase F, settima tornata): deposita/preleva oro in
una delle banche di Arkham. Non e' documentato da nessuna fonte
originale reperita finora (vedi nota in world/economia.py) - e' una
convenzione quasi universale nei MUD derivati da Diku, qui giustificata
anche dal fatto che la skill "Furto" (world/skills.py: "steal") esiste
gia' nel catalogo skill assegnato ad alcune professioni: l'oro in banca
e' al sicuro da eventuali furti da altri giocatori, a differenza di
quello portato addosso. Non protegge dalla morte, perche' il sito
originale conferma che non si perde MAI denaro morendo.

Il saldo in banca vive su Character.db.banca (Oro depositato),
separato da Character.db.gold (Oro portato addosso, gia' esistente).

Confermato dal sito originale ("accounts earn a little interest each
month"): vedi world/banca.py e typeclasses/scripts.py
(InteresseBancarioScript) per l'interesse periodico applicato qui sopra.
"""

from evennia.commands.default.muxcommand import MuxCommand

from world.numeri import intero
from evennia.utils import search

from world.lingua import T, unisci
from world.valute import NOMI_VALUTE, cambia_valuta, valuta_da_nome

BANCHE_TAGS = ("building_first_bank", "building_second_bank")

# Fase K, ventisettesima tornata: helps/money.txt - "You can change one
# currency to another at a bank... the exact exchange rate will vary
# from location to location." Nessun numero dalla fonte: qui un tasso
# 1:1 unico e dichiarato per ogni coppia, invece di inventare 20 tassi
# diversi senza alcun indizio su quali dovrebbero essere piu' o meno
# favorevoli.
TASSO_CAMBIO_DICHIARATO = 1.0


NON_IN_BANCA = T("Non sei in una banca.", "You are not in a bank.")
QUANTITA_POSITIVA = T("Devi indicare una quantita' positiva.", "You must give a positive amount.")


def _in_banca(stanza):
    if not stanza:
        return False
    for tag in BANCHE_TAGS:
        if stanza.tags.get(tag, category="arkham_building"):
            return True
    return False


class CmdDeposit(MuxCommand):
    """
    deposita oro in banca

    Uso:
      deposit <quantita>
      deposita <quantita>

    Deposita l'oro indicato nel tuo conto in banca. Funziona solo se
    ti trovi in una banca. L'oro depositato e' al sicuro da eventuali
    furti - la morte invece non fa mai perdere denaro, in banca o no.
    """

    help_en = """
    deposit gold in the bank

    Usage:
      deposit <amount>
      deposita <amount>

    Deposits the given amount of gold into your bank account. Only
    works if you are in a bank. Gold in the bank is safe from thieves -
    death, on the other hand, never costs you money, in the bank or not.
    """

    key = "deposit"
    aliases = ["deposita"]
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        if not _in_banca(caller.location):
            caller.msg(NON_IN_BANCA)
            return
        # Audit del 15 dicembre 2026 (ECO-15): isdigit() accettava «²»,
        # che int() rifiutava con un traceback mostrato al giocatore.
        quantita = intero(self.args or "")
        if quantita is None:
            caller.msg(T("Uso: deposit <quantita>", "Usage: deposit <amount>"))
            return

        oro = caller.db.gold or 0
        if quantita <= 0:
            caller.msg(QUANTITA_POSITIVA)
            return
        if quantita > oro:
            caller.msg(T("Non hai {quantita} oro con te (ne hai {oro}).",
                         "You don't have {quantita} gold on you (you have {oro}).").format(
                quantita=quantita, oro=oro))
            return

        caller.db.gold = oro - quantita
        caller.db.banca = (caller.db.banca or 0) + quantita
        caller.msg(
            T("Depositi {quantita} oro. Saldo in banca: {banca} oro (oro con te: {oro}).",
              "You deposit {quantita} gold. Bank balance: {banca} gold (gold on you: {oro}).").format(
                quantita=quantita, banca=caller.db.banca, oro=caller.db.gold)
        )


class CmdWithdraw(MuxCommand):
    """
    preleva oro dalla banca

    Uso:
      withdraw <quantita>
      preleva <quantita>

    Preleva l'oro indicato dal tuo conto in banca. Funziona solo se ti
    trovi in una banca.
    """

    help_en = """
    withdraw gold from the bank

    Usage:
      withdraw <amount>
      preleva <amount>

    Withdraws the given amount of gold from your bank account. Only
    works if you are in a bank.
    """

    key = "withdraw"
    aliases = ["preleva"]
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        if not _in_banca(caller.location):
            caller.msg(NON_IN_BANCA)
            return
        quantita = intero(self.args or "")  # Audit del 15 dicembre 2026 (ECO-15)
        if quantita is None:
            caller.msg(T("Uso: withdraw <quantita>", "Usage: withdraw <amount>"))
            return

        banca = caller.db.banca or 0
        if quantita <= 0:
            caller.msg(QUANTITA_POSITIVA)
            return
        if quantita > banca:
            caller.msg(T("Non hai {quantita} oro in banca (ne hai {banca}).",
                         "You don't have {quantita} gold in the bank (you have {banca}).").format(
                quantita=quantita, banca=banca))
            return

        caller.db.banca = banca - quantita
        caller.db.gold = (caller.db.gold or 0) + quantita
        caller.msg(
            T("Prelevi {quantita} oro. Oro con te: {oro} (saldo in banca: {banca}).",
              "You withdraw {quantita} gold. Gold on you: {oro} (bank balance: {banca}).").format(
                quantita=quantita, oro=caller.db.gold, banca=caller.db.banca)
        )


class CmdBalance(MuxCommand):
    """
    mostra il tuo saldo in banca e l'oro che porti con te

    Uso:
      balance
      saldo
    """

    help_en = """
    show your bank balance and the gold you carry

    Usage:
      balance
      saldo
    """

    key = "balance"
    aliases = ["saldo"]
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        caller.msg(
            T("Oro con te: {oro}\nOro in banca: {banca}",
              "Gold on you: {oro}\nGold in the bank: {banca}").format(
                oro=caller.db.gold or 0, banca=caller.db.banca or 0)
        )


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): la fonte
# originale (helps/money.txt) prevede che non tutte le banche accettino
# tutte le valute; per semplicita' qui tutte le banche gia' costruite le
# accettano tutte.
class CmdExchange(MuxCommand):
    """
    cambia una valuta in un'altra, in banca

    Uso:
      exchange <quantita> <valuta_da> <valuta_a>
      cambia <quantita> <valuta_da> <valuta_a>

    Esempio: exchange 50 dollari oro
    Funziona solo se ti trovi in una banca. Valute: dollari, oro, corone,
    rame, yuggos. Ogni banca accetta tutte le valute.
    """

    help_en = """
    exchange one currency for another, at a bank

    Usage:
      exchange <amount> <from_currency> <to_currency>
      cambia <amount> <from_currency> <to_currency>

    Example: exchange 50 dollars gold
    Only works if you are in a bank. Currencies: dollars, gold, crowns,
    copper, yuggos. Every bank accepts every currency.
    """

    key = "exchange"
    aliases = ["cambia"]
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        if not _in_banca(caller.location):
            caller.msg(NON_IN_BANCA)
            return
        parti = self.args.split() if self.args else []
        quantita = intero(parti[0]) if len(parti) == 3 else None  # Audit del 15 dicembre 2026 (ECO-15)
        if quantita is None:
            caller.msg(T("Uso: exchange <quantita> <valuta_da> <valuta_a>",
                         "Usage: exchange <amount> <from_currency> <to_currency>"))
            return
        if quantita <= 0:
            caller.msg(QUANTITA_POSITIVA)
            return
        valuta_da = valuta_da_nome(parti[1])
        valuta_a = valuta_da_nome(parti[2])
        if valuta_da not in NOMI_VALUTE or valuta_a not in NOMI_VALUTE:
            caller.msg(T("Valute disponibili: {valute}", "Available currencies: {valute}").format(
                valute=unisci(", ", NOMI_VALUTE.values())))
            return
        ok, messaggio = cambia_valuta(caller, valuta_da, valuta_a, quantita, TASSO_CAMBIO_DICHIARATO)
        caller.msg(messaggio)
