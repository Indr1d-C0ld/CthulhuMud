"""
TIME/HOURS (Fase K, quindicesima tornata): vedi world/tempo.py per le
note sulla fonte e sulle scelte di design (orologio di gioco nativo
di Evennia, orari dei negozi dal catalogo Arkham).

WEATHER e NOTIFY (mondo vivo, 23 dicembre 2026): vedi world/meteo.py e
world/avvisi.py.
"""

import datetime

from evennia import Command
from evennia.commands.default.muxcommand import MuxCommand
from evennia.utils import gametime

from world.economia import trova_mercante
from world.tempo import FUSO, adesso_locale, descrivi_orari, ora_di_gioco
from world.lingua import T, unisci


class CmdTime(Command):
    """
    mostra l'ora di gioco

    Uso:
      time

    Mostra l'ora corrente di gioco, il momento dell'ultimo avvio del
    MUD e l'ora reale locale del server.
    """

    help_en = """
    show the game time

    Usage:
      time

    Shows the current game time, when the MUD was last started and the
    real local time of the server.
    """

    key = "time"
    locks = "cmd:all()"
    help_category = "CthulhuMud"
    arg_regex = r"$"

    def func(self):
        ora = ora_di_gioco()
        avvio = datetime.datetime.fromtimestamp(gametime.server_epoch(), FUSO)
        adesso_reale = adesso_locale()
        self.caller.msg(T(
            "L'ora di gioco e' le {ora:02d}:00.\n"
            "Il MUD e' in esecuzione dal {avvio:%d/%m/%Y %H:%M}.\n"
            "L'ora locale del server e' le {adesso:%H:%M} del {adesso:%d/%m/%Y} (ora italiana).",
            "The game time is {ora:02d}:00.\n"
            "The MUD has been running since {avvio:%m/%d/%Y %H:%M}.\n"
            "The server's local time is {adesso:%H:%M} on {adesso:%m/%d/%Y} (Italian time).",
        ).format(ora=ora, avvio=avvio, adesso=adesso_reale))


class CmdHours(MuxCommand):
    """
    mostra gli orari di apertura di un negozio

    Uso:
      hours
      orari

    Se nella stanza e' presente un mercante, mostra a che ora apre e
    chiude il negozio (e se e' aperto in questo momento).
    """

    help_en = """
    show a shop's opening hours

    Usage:
      hours
      orari

    If there is a merchant in the room, shows when the shop opens and
    closes (and whether it is open right now).
    """

    key = "hours"
    aliases = ["orari"]
    locks = "cmd:all()"
    arg_regex = r"$"

    def func(self):
        caller = self.caller
        mercante = trova_mercante(caller.location) if caller.location else None
        if not mercante:
            caller.msg(T("Non c'e' nessun mercante qui.", "There is no merchant here."))
            return
        caller.msg(descrivi_orari(caller.location))


class CmdWeather(Command):
    """
    guarda che tempo fa

    Uso:
      weather
      meteo

    All'aperto mostra il tempo e, di notte, la luna. Ogni area ha il suo
    clima: Arkham, Il Cairo e le Dreamlands. Il maltempo (pioggia,
    temporale, neve, sabbia) serve a Richiamo del Fulmine e a Pioggia
    Acida; la luce della luna ricarica i lumen dei Licantropi.

    NOTIFY METEO spegne e riaccende gli avvisi quando il tempo cambia.
    """

    help_en = """
    look at the weather

    Usage:
      weather
      meteo

    Outdoors it shows the weather and, at night, the moon. Each area has
    its own climate: Arkham, Cairo and the Dreamlands. Bad weather (rain,
    thunderstorms, snow, sand) is what Call Lightning and Acid Rain need;
    moonlight gives Werewolves their lumens back.

    NOTIFY WEATHER turns the messages about changing weather off and on.
    """

    key = "weather"
    locks = "cmd:all()"
    help_category = "CthulhuMud"
    arg_regex = r"$"

    def func(self):
        from world import meteo

        caller = self.caller
        riga = meteo.scena(caller.location)
        if riga is not None:
            caller.msg(riga)
        elif meteo.area_di(caller.location):
            caller.msg(T("Da qui non vedi il cielo: esci all'aperto.",
                         "You cannot see the sky from here: go outdoors."))
        else:
            caller.msg(T("In questo luogo non c'e' un cielo da guardare.",
                         "There is no sky to look at in this place."))


class CmdNotify(Command):
    """
    sceglie quali avvisi ricevere

    Uso:
      notify
      notify <avviso>
      notify all
      notify none

    Senza argomenti elenca gli avvisi e dice quali sono accesi. Con il nome
    di un avviso lo spegne o lo riaccende. ALL (o TUTTI) li accende tutti,
    NONE (o NESSUNO) li spegne tutti.

    Avvisi: METEO (il tempo che cambia), GIORNALE (il numero nuovo
    dell'Osservatore di Arkham), INVASIONI (quelle del sabato sera).
    """

    help_en = """
    choose which notices you receive

    Usage:
      notify
      notify <event>
      notify all
      notify none

    Without arguments it lists the notices and shows which are on. With the
    name of a notice it turns it off or back on. ALL turns them all on,
    NONE turns them all off.

    Notices: WEATHER (changes in the weather), NEWSPAPER (a new issue of
    the Arkham Observer), INVASIONS (those of Saturday night).
    """

    key = "notify"
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        from world import avvisi

        caller = self.caller
        parola = self.args.strip().lower()
        if parola in ("all", "tutti", "tutto"):  # non tradurre: parole accettate
            avvisi.imposta(caller, avvisi.AVVISI, True)
        elif parola in ("none", "nessuno", "niente"):  # non tradurre: parole accettate
            avvisi.imposta(caller, avvisi.AVVISI, False)
        elif parola:
            avviso = avvisi.trova(parola)
            if avviso is None:
                caller.msg(T("Non c'e' un avviso con quel nome. Scrivi |wNOTIFY|n per l'elenco.",
                             "There is no notice by that name. Type |wNOTIFY|n for the list."))
                return
            avvisi.imposta(caller, [avviso], not avvisi.vuole(caller, avviso))
        righe = [T("Avvisi:", "Notices:")]
        for chiave, (nome, _parole, descrizione) in avvisi.AVVISI.items():
            stato = T("acceso", "on") if avvisi.vuole(caller, chiave) else T("spento", "off")
            righe.append(T("  |w{nome}|n ({stato}): {descrizione}", "  |w{nome}|n ({stato}): {descrizione}").format(
                nome=nome, stato=stato, descrizione=descrizione))
        caller.msg(unisci("\n", righe))
