"""
INVASION e INVADE: l'invasione del sabato sera (mondo vivo, 23 dicembre
2026). Vedi world/invasione.py.
"""

from evennia import Command
from evennia.commands.default.muxcommand import MuxCommand

from commands.cthulhu_staff import staff_evento
from world.lingua import T, unisci


class CmdInvasion(Command):
    """
    dice dove si combatte, o quando sara' la prossima invasione

    Uso:
      invasion

    Ogni sabato sera alle nove, ora italiana, qualcosa invade un'area del
    mondo: ogni settimana un'area diversa fra Arkham, Il Cairo e le
    Dreamlands. L'Osservatore di Arkham lo annuncia dal giorno prima.

    Arriva a ondate, e con l'ultima un capo. Quante creature sono, e
    quanto sono forti, dipende da chi si trova nell'area: si puo'
    affrontare anche da soli. Restano all'aperto, quindi negozi ed edifici
    sono sicuri, e finche' dura i mostri del posto non attaccano per primi.

    Durante l'invasione questo comando dice dove sono le creature rimaste
    e quanto manca alla fine. Chi ne ha sconfitta almeno una ed e' in
    gioco alla fine riceve esperienza, oro, Fama e un po' di sanita'. Se il
    tempo scade se ne vanno, e nessuno perde nulla.

    NOTIFY INVASIONI spegne e riaccende gli avvisi.
    """

    help_en = """
    tells where the fighting is, or when the next invasion will be

    Usage:
      invasion

    Every Saturday night at nine, Italian time, something invades one area
    of the world: a different one each week among Arkham, Cairo and the
    Dreamlands. The Arkham Observer announces it from the day before.

    It comes in waves, and the last one brings a leader. How many creatures
    there are, and how strong, depends on who is in the area: it can be
    faced alone. They stay outdoors, so shops and buildings are safe, and
    while it lasts the local monsters do not attack first.

    During an invasion this command tells where the remaining creatures are
    and how long is left. Those who have defeated at least one and are in
    the game at the end receive experience, gold, Fame and a little sanity.
    If time runs out they leave, and no one loses anything.

    NOTIFY INVASIONS turns the notices off and on.
    """

    key = "invasion"
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        from world import invasione

        self.caller.msg(invasione.riassunto(self.caller))


class CmdInvade(MuxCommand):
    """
    comincia o ferma un'invasione

    Uso:
      invade
      invade <tema>
      invade stop

    Da solo elenca i temi e dice com'e' la situazione. Con il nome di un
    tema fa cominciare subito quell'invasione, nella sua area; STOP la
    ferma, senza premi. Le creature si misurano su chi c'e' nell'area.

    Quella del sabato comincia da sola: giorno e forza si regolano dal
    pannello di regia.
    """

    help_en = """
    start or stop an invasion

    Usage:
      invade
      invade <theme>
      invade stop

    Without arguments it lists the themes and tells how things stand. With
    the name of a theme it starts that invasion at once, in its own area;
    STOP ends it, without rewards. The creatures are measured on whoever is
    in the area.

    The Saturday one starts on its own: its time and strength are set from
    the control panel.
    """

    key = "invade"
    locks = "cmd:perm(Admin)"
    help_category = "Staff"

    def func(self):
        from world import invasione
        from world.invasione_testi import TEMI

        caller, parola = self.caller, self.args.strip().lower()
        if parola in ("stop", "ferma", "basta"):  # non tradurre: parole accettate
            if invasione.finisci(da_staff=True):
                staff_evento(self, "INVADE STOP")  # non tradurre
                caller.msg(T("Invasione fermata.", "Invasion stopped."))
            else:
                caller.msg(T("Nessuna invasione in corso.", "No invasion under way."))
            return
        if not parola:
            righe = [invasione.riassunto(), "", T("Temi:", "Themes:")]
            for chiave, tema in TEMI.items():
                righe.append(T("  |w{chiave}|n: {nome} ({zona})", "  |w{chiave}|n: {nome} ({zona})").format(
                    chiave=chiave, nome=tema["nome"], zona=invasione.NOMI_ZONE[tema["zona"]]))
            caller.msg(unisci("\n", righe))
            return
        if parola not in TEMI:
            caller.msg(T("Non c'e' un tema con quel nome. Scrivi |wINVADE|n per l'elenco.",
                         "There is no theme by that name. Type |wINVADE|n for the list."))
            return
        if invasione.stato():
            caller.msg(T("Un'invasione e' gia' in corso: |wINVADE STOP|n per fermarla.",
                         "An invasion is already under way: |wINVADE STOP|n to end it."))
            return
        if invasione.comincia(parola, da_staff=True) is None:
            caller.msg(T("Non e' possibile: manca lo script o l'area. Serve COSTRUISCIMONDO.",
                         "It cannot start: the script or the area is missing. Run COSTRUISCIMONDO."))
            return
        staff_evento(self, f"INVADE {parola}")  # non tradurre
        caller.msg(invasione.riassunto())
