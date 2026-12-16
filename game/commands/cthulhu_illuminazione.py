"""
LIGHT/EXTINGUISH (Fase K, sedicesima tornata): vedi world/illuminazione.py
per le note sulla fonte e sulle scelte di design. Il comportamento di
default (accensione/spegnimento automatico tenendo/lasciando l'oggetto)
e' su typeclasses/objects.py:OggettoLuce - questi due comandi servono
solo a scavalcarlo manualmente (helps/light.txt: "particularly useful
if a character plans to ignite a light and leave it on the ground as a
stationary light source").
"""

from evennia.commands.default.muxcommand import MuxCommand

from world.lingua import N, T


def _cerca_oggetto_luce(caller, testo):
    """Cerca sia nell'inventario che a terra nella stanza (LIGHT/EXTINGUISH
    devono poter agire anche su un oggetto lasciato a terra come fonte
    fissa, non solo su quello che si tiene in mano). Con quiet=True
    .search() ritorna sempre una lista (vuota se nulla trovato) invece
    di messaggiare da solo gli errori - va spacchettata a mano, stesso
    schema gia' usato in commands/cthulhu_shop.py:CmdSell."""
    candidati = list(caller.contents)
    if caller.location:
        candidati += list(caller.location.contents)
    trovati = caller.search(testo, candidates=candidati, quiet=True)
    return trovati[0] if trovati else None


class CmdLight(MuxCommand):
    """
    accendi un oggetto-luce

    Uso:
      light <oggetto>
      accendi <oggetto>

    Funziona su un oggetto-luce (torcia/lanterna/candela) che tieni con
    te o che si trova a terra nella stanza - utile per lasciarne uno
    acceso a terra come fonte di luce fissa.
    """

    help_en = """
    light a light source

    Usage:
      light <object>
      accendi <object>

    Works on a light source (torch/lantern/candle) that you carry or
    that lies on the ground in the room - useful for leaving one lit on
    the ground as a fixed source of light.
    """

    key = "light"
    aliases = ["accendi"]
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        if not self.args:
            caller.msg(T("Accendere cosa?", "Light what?"))
            return
        oggetto = _cerca_oggetto_luce(caller, self.args.strip())
        if not oggetto:
            caller.msg(T("Non trovi '{cosa}'.", "You can't find '{cosa}'.").format(cosa=self.args.strip()))
            return
        if not oggetto.db.luce:
            caller.msg(T("{oggetto} non e' un oggetto che si puo' accendere.",
                         "{oggetto} is not something that can be lit.").format(oggetto=N(oggetto)))
            return
        if oggetto.db.luce_accesa:
            caller.msg(T("{oggetto} e' gia' accesa/o.", "{oggetto} is already lit.").format(oggetto=N(oggetto)))
            return
        oggetto.db.luce_accesa = True
        caller.msg(T("Accendi {oggetto}.", "You light {oggetto}.").format(oggetto=N(oggetto)))
        if caller.location:
            caller.location.msg_contents(
                T("{attore} accende {oggetto}.", "{attore} lights {oggetto}."),
                mapping={"attore": caller, "oggetto": oggetto}, exclude=caller)


class CmdExtinguish(MuxCommand):
    """
    spegni un oggetto-luce

    Uso:
      extinguish <oggetto>
      spegni <oggetto>
    """

    help_en = """
    put out a light source

    Usage:
      extinguish <object>
      spegni <object>
    """

    key = "extinguish"
    aliases = ["spegni"]
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        if not self.args:
            caller.msg(T("Spegnere cosa?", "Extinguish what?"))
            return
        oggetto = _cerca_oggetto_luce(caller, self.args.strip())
        if not oggetto:
            caller.msg(T("Non trovi '{cosa}'.", "You can't find '{cosa}'.").format(cosa=self.args.strip()))
            return
        if not oggetto.db.luce:
            caller.msg(T("{oggetto} non e' un oggetto che si puo' spegnere.",
                         "{oggetto} is not something that can be put out.").format(oggetto=N(oggetto)))
            return
        if not oggetto.db.luce_accesa:
            caller.msg(T("{oggetto} e' gia' spenta/o.", "{oggetto} is already out.").format(oggetto=N(oggetto)))
            return
        oggetto.db.luce_accesa = False
        caller.msg(T("Spegni {oggetto}.", "You put out {oggetto}.").format(oggetto=N(oggetto)))
        if caller.location:
            caller.location.msg_contents(
                T("{attore} spegne {oggetto}.", "{attore} puts out {oggetto}."),
                mapping={"attore": caller, "oggetto": oggetto}, exclude=caller)
