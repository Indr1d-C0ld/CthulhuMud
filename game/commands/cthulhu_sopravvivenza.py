"""
Comandi di sopravvivenza (Fase G, prima tornata): eat/mangia,
drink/bevi, feed/nutri - sintassi confermata verbatim dal sito
originale (helps/eat.txt): "DRINK <object> / EAT <object> /
FEED <character> <object>".

FEED richiede che il bersaglio abbia attivato la ricezione forzata
(db.accetta_feed): la fonte dice solo "assuming that character has
that option toggled" senza descrivere l'opzione - qui e' un semplice
interruttore personale (comando FEEDME/ACCETTAFEED), scelta di design
esplicita.

Fase K, diciassettesima tornata: mangia()/bevi() (world/sopravvivenza.py)
ora rifiutano se il bersaglio e' in combattimento, confermato dalla
fonte ("You can eat and drink while debating and casting spells, but
not during combat") - CmdFeed controlla davvero (ok, messaggio) invece
di ignorarli (bug preesistente: mostrava sempre "Nutri X con Y" anche
quando mangia()/bevi() rifiutavano, senza consumare l'oggetto).
"""

from evennia.commands.default.muxcommand import MuxCommand

from world.lingua import N, T
from world.sopravvivenza import mangia, bevi

NON_HAI = T("Non hai '{oggetto}'.", "You don't have '{oggetto}'.")


class CmdEat(MuxCommand):
    """
    mangia qualcosa

    Uso:
      eat <oggetto>
      mangia <oggetto>
    """

    help_en = """
    eat something

    Usage:
      eat <item>
      mangia <item>
    """

    key = "eat"
    aliases = ["mangia"]
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        if not self.args:
            caller.msg(T("Mangiare cosa?", "Eat what?"))
            return
        oggetto = caller.search(self.args, location=caller, quiet=True)
        oggetto = oggetto[0] if oggetto else None
        if not oggetto:
            caller.msg(NON_HAI.format(oggetto=self.args))
            return
        ok, messaggio = mangia(caller, oggetto)
        caller.msg(messaggio)


class CmdDrink(MuxCommand):
    """
    bevi qualcosa

    Uso:
      drink <oggetto>
      bevi <oggetto>
    """

    help_en = """
    drink something

    Usage:
      drink <item>
      bevi <item>
    """

    key = "drink"
    aliases = ["bevi"]
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        if not self.args:
            caller.msg(T("Bere cosa?", "Drink what?"))
            return
        oggetto = caller.search(self.args, location=caller, quiet=True)
        oggetto = oggetto[0] if oggetto else None
        if not oggetto:
            caller.msg(NON_HAI.format(oggetto=self.args))
            return
        ok, messaggio = bevi(caller, oggetto)
        caller.msg(messaggio)


class CmdFeed(MuxCommand):
    """
    nutri forzatamente un altro personaggio

    Uso:
      feed <personaggio> <oggetto>
      nutri <personaggio> <oggetto>

    Funziona solo se il bersaglio ha attivato la ricezione forzata con
    FEEDME/ACCETTAFEED.
    """

    help_en = """
    force-feed another character

    Usage:
      feed <character> <item>
      nutri <character> <item>

    Only works if the target has allowed force-feeding with
    FEEDME/ACCETTAFEED.
    """

    key = "feed"
    aliases = ["nutri"]
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        parti = self.args.split(None, 1) if self.args else []
        if len(parti) != 2:
            caller.msg(T("Uso: feed <personaggio> <oggetto>", "Usage: feed <character> <item>"))
            return
        nome_bersaglio, nome_oggetto = parti

        bersaglio = caller.search(nome_bersaglio, quiet=True)
        bersaglio = bersaglio[0] if bersaglio else None
        if not bersaglio:
            caller.msg(T("Non vedi '{nome}' qui.", "You don't see '{nome}' here.").format(nome=nome_bersaglio))
            return
        if not bersaglio.db.accetta_feed:
            caller.msg(T("{bersaglio} non accetta di essere nutrito/a a forza.",
                         "{bersaglio} does not accept being force-fed.").format(bersaglio=N(bersaglio)))
            return

        oggetto = caller.search(nome_oggetto, location=caller, quiet=True)
        oggetto = oggetto[0] if oggetto else None
        if not oggetto:
            caller.msg(NON_HAI.format(oggetto=nome_oggetto))
            return

        nome_oggetto = N(oggetto)  # prima che mangia()/bevi() lo consumino
        if oggetto.db.cibo:
            ok, messaggio = mangia(bersaglio, oggetto)
        elif oggetto.db.bevanda:
            ok, messaggio = bevi(bersaglio, oggetto)
        else:
            caller.msg(T("{oggetto} non e' ne' cibo ne' bevanda.",
                         "{oggetto} is neither food nor drink.").format(oggetto=nome_oggetto))
            return

        if not ok:
            # Fase K, diciassettesima tornata: ok/messaggio da mangia()/bevi()
            # venivano ignorati - un feed su un bersaglio in combattimento (o
            # su qualunque altro rifiuto futuro) mostrava comunque "Nutri X
            # con Y" come se fosse riuscito, senza consumare davvero
            # l'oggetto: bug scoperto verificando la coerenza con la fonte
            # (helps/eat.txt, "not during combat").
            caller.msg(messaggio)
            return

        caller.msg(T("Nutri {bersaglio} con {oggetto}.", "You feed {bersaglio} with {oggetto}.").format(
            bersaglio=N(bersaglio), oggetto=nome_oggetto))
        bersaglio.msg(T("{chi} ti nutre con {oggetto}.", "{chi} feeds you with {oggetto}.").format(
            chi=N(caller), oggetto=nome_oggetto))


class CmdFeedMe(MuxCommand):
    """
    accetta o rifiuta di essere nutrito a forza da altri

    Uso:
      feedme
      accettafeed
    """

    help_en = """
    allow or refuse being force-fed by others

    Usage:
      feedme
      accettafeed
    """

    key = "feedme"
    aliases = ["accettafeed"]
    locks = "cmd:all()"
    arg_regex = r"$"

    def func(self):
        caller = self.caller
        caller.db.accetta_feed = not caller.db.accetta_feed
        if caller.db.accetta_feed:
            caller.msg(T("Ora accetti di essere nutrito/a a forza da altri.",
                         "You now accept being force-fed by others."))
        else:
            caller.msg(T("Non accetti piu' di essere nutrito/a a forza da altri.",
                         "You no longer accept being force-fed by others."))
