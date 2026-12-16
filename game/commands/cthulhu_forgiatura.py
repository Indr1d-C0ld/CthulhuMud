"""
Comandi di Forgiatura (Fase G, terza tornata): forge/forgia,
fix/ripara, refit/adatta. Vedi world/forgiatura.py per la logica e le
citazioni della fonte originale.
"""

from evennia.commands.default.muxcommand import MuxCommand

from world.forgiatura import forgia, ripara, refit, scegli_materiale, TIPI_FORGIABILI
from world.lingua import N, T
from world.numeri import intero
from world.munizioni import gunsmith_arma, gunsmith_munizioni, ricarica, TIPI_ARMI_DA_FUOCO, CALIBRI_VALIDI


LIVELLO_NUMERO = T("Il livello deve essere un numero.", "The level must be a number.")
NON_HAI = T("Non hai '{oggetto}'.", "You don't have '{oggetto}'.")
# un livello piu' alto di cosi' non ha senso: evita i numeri da milioni di cifre
LIVELLO_MASSIMO_SCRITTO = 10000
# le parole che introducono il materiale scelto: forge sword 5 con mithril
PAROLE_MATERIALE = ("con", "with")  # non tradurre (parole di comando)


def _separa_materiale(parti):
    """[parole del comando] -> (parole senza la parte del materiale,
    nome del materiale o None). Audit del 15 dicembre 2026 (ECO-19)."""
    for i, parola in enumerate(parti):
        if parola.lower() in PAROLE_MATERIALE and i + 1 < len(parti):
            return parti[:i], " ".join(parti[i + 1:])
    return parti, None


def _materiale(caller, nome):
    """(materiale scelto o il meno pregiato, ok, avviso). ok e' False (e
    il giocatore e' gia' avvisato) se il materiale nominato non c'e';
    l'avviso, da mostrare solo se il lavoro riesce, dice quale materiale
    ha scelto il gioco quando ce n'erano di diversi."""
    materiale, da_solo = scegli_materiale(caller, nome)
    if nome and not materiale:
        caller.msg(T("Non hai nessun materiale da forgiare chiamato '{nome}'.",
                     "You have no forging material called '{nome}'.").format(nome=nome))
        return None, False, None
    avviso = None
    if da_solo:
        avviso = T("Usi {materiale}, il materiale meno pregiato che hai (per sceglierne un altro: "
                   "aggiungi CON <materiale>).",
                   "You use {materiale}, the least valuable material you have (to pick another one: "
                   "add WITH <material>).").format(materiale=N(materiale))
    return materiale, True, avviso


class CmdForge(MuxCommand):
    """
    forgia un'arma o un pezzo d'armatura da un materiale grezzo

    Uso:
      forge <tipo> [livello] [con <materiale>]
      forgia <tipo> [livello] [con <materiale>]

    Devi tenere in mano il materiale, e trovarti in una stanza con
    un'incudine o una forgia (es. la bottega di un fabbro). Costa 200
    punti movimento. Se non specifichi il livello, viene usato il tuo.
    Se non scegli il materiale, si usa il meno pregiato che hai.
    Tipi disponibili: dagger, sword, mace, spear, whip, flail, axe,
    polearm, bow, armor, shield, helmet.
    """

    help_en = """
    forge a weapon or a piece of armor from a raw material

    Usage:
      forge <type> [level] [with <material>]
      forgia <type> [level] [with <material>]

    You must be holding the material, and be in a room with an anvil
    or a forge (e.g. a blacksmith's shop). Costs 200 movement points.
    If you don't give a level, your own is used. If you don't pick the
    material, the least valuable one you have is used.
    Available types: dagger, sword, mace, spear, whip, flail, axe,
    polearm, bow, armor, shield, helmet.
    """

    key = "forge"
    aliases = ["forgia"]
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        if not self.args:
            tipi = ", ".join(TIPI_FORGIABILI)
            caller.msg(T("Uso: forge <tipo> [livello]. Tipi: {tipi}",
                         "Usage: forge <type> [level]. Types: {tipi}").format(tipi=tipi))
            return

        parti, nome_materiale = _separa_materiale(self.args.split())
        if not parti:
            caller.msg(T("Uso: forge <tipo> [livello] [con <materiale>]",
                         "Usage: forge <type> [level] [with <material>]"))
            return
        tipo = parti[0]
        livello = None
        if len(parti) > 1:
            # Audit del 15 dicembre 2026 (ECO-15): «²» passava isdigit() e
            # mandava in errore int()
            livello = intero(parti[1], massimo=LIVELLO_MASSIMO_SCRITTO)
            if livello is None:
                caller.msg(LIVELLO_NUMERO)
                return

        materiale, ok, avviso = _materiale(caller, nome_materiale)
        if not ok:
            return
        ok, messaggio, oggetto = forgia(caller, tipo, materiale, livello)
        if ok and avviso:
            caller.msg(avviso)
        caller.msg(messaggio)


class CmdFix(MuxCommand):
    """
    ripara un pezzo di equipaggiamento danneggiato (skill Forgiatura)

    Uso:
      fix <oggetto>
      ripara <oggetto>

    Serve un'incudine o una forgia nella stanza. Costa 80 punti
    movimento, e c'e' un rischio (che scende salendo di rating in
    Forgiatura) di romperlo invece di ripararlo.
    """

    help_en = """
    repair a damaged piece of equipment (Forging skill)

    Usage:
      fix <item>
      ripara <item>

    You need an anvil or a forge in the room. Costs 80 movement
    points, and there is a risk (lower as your Forging rating rises)
    of breaking it instead of repairing it.
    """

    key = "fix"
    aliases = ["ripara"]
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        if not self.args:
            caller.msg(T("Riparare cosa?", "Fix what?"))
            return
        oggetto = caller.search(self.args, location=caller, quiet=True)
        oggetto = oggetto[0] if oggetto else None
        if not oggetto:
            caller.msg(NON_HAI.format(oggetto=self.args))
            return
        ok, messaggio = ripara(caller, oggetto)
        caller.msg(messaggio)


class CmdRefit(MuxCommand):
    """
    adatta il livello minimo di un pezzo di equipaggiamento

    Uso:
      refit <oggetto> <livello>
      adatta <oggetto> <livello>

    Serve un'incudine o una forgia nella stanza. Costa 100 punti
    movimento, con un rischio di rompere l'oggetto.
    """

    help_en = """
    adjust the minimum level of a piece of equipment

    Usage:
      refit <item> <level>
      adatta <item> <level>

    You need an anvil or a forge in the room. Costs 100 movement
    points, with a risk of breaking the item.
    """

    key = "refit"
    aliases = ["adatta"]
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        parti = self.args.rsplit(None, 1) if self.args else []
        # Audit del 15 dicembre 2026 (ECO-15): «²» passava isdigit()
        livello = intero(parti[1], massimo=LIVELLO_MASSIMO_SCRITTO) if len(parti) == 2 else None
        if livello is None:
            caller.msg(T("Uso: refit <oggetto> <livello>", "Usage: refit <item> <level>"))
            return
        oggetto = caller.search(parti[0], location=caller, quiet=True)
        oggetto = oggetto[0] if oggetto else None
        if not oggetto:
            caller.msg(NON_HAI.format(oggetto=parti[0]))
            return
        ok, messaggio = refit(caller, oggetto, livello)
        caller.msg(messaggio)


class CmdGunsmith(MuxCommand):
    """
    costruisce armi da fuoco o munizioni (skill Forgiatura + Esplosivi/Chimica)

    Uso:
      gunsmith <tipo> <calibro> [livello] [con <materiale>]
      gunsmith ammo <calibro> [con <materiale>]

    Devi tenere in mano un materiale grezzo (polvere da sparo per le
    munizioni) e trovarti presso un'incudine o una forgia. Se non scegli
    il materiale, si usa il meno pregiato che hai. Costa 200
    punti movimento per un'arma, 120 per un caricatore. Le munizioni
    richiedono anche le skill Esplosivi e Chimica.
    Tipi d'arma: handgun, gun, machinegun, submachinegun.
    Calibri: .22, .38, .45, 9mm, 12 gauge.
    """

    help_en = """
    build firearms or ammunition (Forging skill + Explosives/Chemistry)

    Usage:
      gunsmith <type> <caliber> [level] [with <material>]
      gunsmith ammo <caliber> [with <material>]

    You must be holding a raw material (gunpowder for ammunition) and
    be at an anvil or a forge. If you don't pick the material, the least
    valuable one you have is used. Costs 200 movement points for a weapon,
    120 for a clip. Ammunition also requires the Explosives and
    Chemistry skills.
    Weapon types: handgun, gun, machinegun, submachinegun.
    Calibers: .22, .38, .45, 9mm, 12 gauge.
    """

    key = "gunsmith"
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        parti, nome_materiale = _separa_materiale(self.args.split() if self.args else [])
        if not parti:
            caller.msg(T("Uso: gunsmith <tipo> <calibro> [livello] | gunsmith ammo <calibro>. "
                         "Tipi: {tipi}. Calibri: {calibri}",
                         "Usage: gunsmith <type> <caliber> [level] | gunsmith ammo <caliber>. "
                         "Types: {tipi}. Calibers: {calibri}").format(
                tipi=", ".join(TIPI_ARMI_DA_FUOCO), calibri=", ".join(CALIBRI_VALIDI)))
            return

        if parti[0].lower() == "ammo":
            if len(parti) < 2:
                caller.msg(T("Uso: gunsmith ammo <calibro>", "Usage: gunsmith ammo <caliber>"))
                return
            materiale, ok, avviso = _materiale(caller, nome_materiale)  # Audit del 15 dicembre 2026 (ECO-19)
            if not ok:
                return
            ok, messaggio, oggetto = gunsmith_munizioni(caller, parti[1], materiale)
            if ok and avviso:
                caller.msg(avviso)
            caller.msg(messaggio)
            return

        if len(parti) < 2:
            caller.msg(T("Uso: gunsmith <tipo> <calibro> [livello]",
                         "Usage: gunsmith <type> <caliber> [level]"))
            return
        tipo, calibro = parti[0], parti[1]
        livello = None
        if len(parti) > 2:
            livello = intero(parti[2], massimo=LIVELLO_MASSIMO_SCRITTO)  # Audit del 15 dicembre 2026 (ECO-15)
            if livello is None:
                caller.msg(LIVELLO_NUMERO)
                return
        materiale, ok, avviso = _materiale(caller, nome_materiale)  # Audit del 15 dicembre 2026 (ECO-19)
        if not ok:
            return
        ok, messaggio, oggetto = gunsmith_arma(caller, tipo, calibro, materiale, livello)
        if ok and avviso:
            caller.msg(avviso)
        caller.msg(messaggio)


class CmdReload(MuxCommand):
    """
    ricarica l'arma da fuoco impugnata con un caricatore compatibile

    Uso:
      reload
      ricarica

    Cerca automaticamente nel tuo inventario un caricatore dello stesso
    calibro dell'arma che impugni.
    """

    help_en = """
    reload the firearm you are wielding with a matching clip

    Usage:
      reload
      ricarica

    Automatically looks in your inventory for a clip of the same
    caliber as the weapon you are wielding.
    """

    key = "reload"
    aliases = ["ricarica"]
    locks = "cmd:all()"
    arg_regex = r"$"

    def func(self):
        ok, messaggio = ricarica(self.caller)
        self.caller.msg(messaggio)
