"""
Comandi PK/Criminale/Taglie&Missioni (Fase G, decima tornata): MURDER,
BOUNTY, MISSION, DELIVER. Vedi world/pk.py per la logica e le citazioni
della fonte originale.
"""

from evennia.commands.default.muxcommand import MuxCommand

from world.lingua import N, T, unisci
from world.numeri import intero

from world.pk import (
    uccidi_o_murder, metti_taglia, paga_bribe, genera_missione,
    info_missione, tempo_missione, completa_missione, abort_missione,
    stato_missione, lista_mission_buy, mission_buy,
)


class CmdMurder(MuxCommand):
    """
    attacca un bersaglio anche se e' protetto (diventi un criminale)

    Uso:
      murder <bersaglio>

    Come KILL, ma funziona anche sugli NPC "protetti" (es. le forze
    dell'ordine): se il bersaglio era protetto, diventi un criminale -
    altri potranno mettere una taglia sulla tua testa.
    """

    help_en = """
    attack a target even if it is protected (you become a criminal)

    Usage:
      murder <target>

    Like KILL, but it also works on "protected" NPCs (e.g. the forces
    of law and order): if the target was protected, you become a
    criminal - others may put a bounty on your head.
    """

    key = "murder"
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        if not self.args:
            caller.msg(T("Uso: murder <bersaglio>", "Usage: murder <target>"))
            return
        bersaglio = caller.search(self.args.strip())
        if not bersaglio:
            return
        if bersaglio == caller:
            caller.msg(T("Non puoi attaccare te stesso.", "You cannot attack yourself."))
            return
        if not hasattr(bersaglio, "avvia_combattimento"):
            caller.msg(T("Non puoi attaccare questo.", "You cannot attack that."))
            return

        ok, messaggio = uccidi_o_murder(caller, bersaglio, comando_murder=True)
        if not ok:
            caller.msg(messaggio)
            return

        caller.msg(T("Attacchi senza pieta' {nome}!", "You mercilessly attack {nome}!").format(nome=N(bersaglio)))
        caller.location.msg_contents(
            T("{chi} attacca senza pieta' {bersaglio}!", "{chi} mercilessly attacks {bersaglio}!"),
            mapping={"chi": caller, "bersaglio": bersaglio}, exclude=[caller]
        )
        caller.avvia_combattimento(bersaglio)


class CmdBounty(MuxCommand):
    """
    consulta o metti una taglia, o pagane il riscatto

    Uso:
      bounty
      bounty <giocatore> <importo>
      bounty bribe

    BOUNTY da solo mostra le taglie in corso. BOUNTY BRIBE toglie la
    taglia sulla TUA testa, ma costa il doppio del suo importo.
    """

    help_en = """
    check or place a bounty, or buy off your own

    Usage:
      bounty
      bounty <player> <amount>
      bounty bribe

    BOUNTY alone shows the current bounties. BOUNTY BRIBE removes the
    bounty on YOUR head, but costs twice its amount.
    """

    key = "bounty"
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        if not self.args:
            self._lista(caller)
            return
        if self.args.strip().lower() == "bribe":
            ok, messaggio = paga_bribe(caller)
            caller.msg(messaggio)
            return

        parti = self.args.split()
        # Audit del 15 dicembre 2026 (ECO-15): isdigit() accetta «²», che
        # int() rifiuta con un traceback mostrato al giocatore.
        importo = intero(parti[1]) if len(parti) == 2 else None
        if importo is None:
            caller.msg(T("Uso: bounty <giocatore> <importo> | bounty bribe",
                         "Usage: bounty <player> <amount> | bounty bribe"))
            return
        bersaglio = caller.search(parti[0])
        if not bersaglio:
            return
        ok, messaggio = metti_taglia(caller, bersaglio, importo)
        caller.msg(messaggio)

    def _lista(self, caller):
        from evennia.objects.models import ObjectDB

        criminali = [
            p for p in ObjectDB.objects.filter(db_typeclass_path="typeclasses.characters.Character")
            if (p.db.taglia_oro or 0) > 0 and p.sessions.count() > 0
        ]
        if not criminali:
            # Audit del 15 dicembre 2026 (ECO-16): via il riferimento al file della fonte.
            caller.msg(T("Nessuna taglia in corso sui giocatori collegati.",
                         "No bounties on the players currently online."))
            return
        righe = [T("Taglie in corso:", "Current bounties:")]
        for p in criminali:
            righe.append(T("  {nome}: {oro} oro", "  {nome}: {oro} gold").format(nome=p.key, oro=p.db.taglia_oro))
        caller.msg(unisci("\n", righe))


class CmdMission(MuxCommand):
    """
    gestisce le missioni della Gilda dei Cacciatori di Taglie

    Uso:
      mission request
      mission info
      mission time
      mission complete
      mission abort
      mission points
      mission list
      mission buy <oggetto>

    Le missioni si chiedono, si completano e si pagano all'Ufficio Taglie
    di Dylath-Leen (il corriere riceve il premio alla consegna). Una
    missione abbandonata o scaduta fa aspettare qualche minuto (5, se la
    regia non lo cambia) prima della prossima.
    """

    help_en = """
    manage the missions of the Bounty Hunters' Guild

    Usage:
      mission request
      mission info
      mission time
      mission complete
      mission abort
      mission points
      mission list
      mission buy <item>

    Missions are requested, completed and spent at the Bounty Office in
    Dylath-Leen (couriers are paid on delivery). An abandoned or expired
    mission makes you wait a few minutes (5, unless the control room
    changes it) before the next one.
    """

    key = "mission"
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        args = self.args.strip() if self.args else ""
        sotto = args.split(None, 1)[0].lower() if args else ""

        if sotto == "request":
            ok, messaggio = genera_missione(caller)
            caller.msg(messaggio)
        elif sotto == "info":
            caller.msg(info_missione(caller))
        elif sotto == "time":
            caller.msg(T("{secondi} secondi.", "{secondi} seconds.").format(secondi=tempo_missione(caller)))
        elif sotto == "complete":
            ok, messaggio = completa_missione(caller)
            caller.msg(messaggio)
        elif sotto == "abort":
            ok, messaggio = abort_missione(caller)
            caller.msg(messaggio)
        elif sotto == "points":
            caller.msg(T("Punti Fama: {fama}", "Fame points: {fama}").format(fama=caller.db.fame or 0))
        elif sotto == "list":
            righe = [T("In vendita all'Ufficio Taglie:", "For sale at the Bounty Office:")]
            for chiave, nome, costo in lista_mission_buy():
                righe.append(T("  {chiave:<10s} {nome:<15s} {costo} Fama", "  {chiave:<10s} {nome:<15s} {costo} Fame").format(
                    chiave=chiave, nome=nome, costo=costo))
            caller.msg(unisci("\n", righe))
        elif sotto == "buy":
            resto = args.split(None, 1)
            if len(resto) < 2:
                caller.msg(T("Uso: mission buy <oggetto> (vedi MISSION LIST)",
                             "Usage: mission buy <item> (see MISSION LIST)"))
                return
            ok, messaggio = mission_buy(caller, resto[1].strip().lower())
            caller.msg(messaggio)
        else:
            caller.msg(T("Uso: mission request||info||time||complete||abort||points||list||buy",
                         "Usage: mission request||info||time||complete||abort||points||list||buy"))


class CmdDeliver(MuxCommand):
    """
    consegna un pacco a un destinatario (missione di corriere)

    Uso:
      deliver <npc>
    """

    help_en = """
    deliver a package to a recipient (courier mission)

    Usage:
      deliver <npc>
    """

    key = "deliver"
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        if not self.args:
            caller.msg(T("Uso: deliver <npc>", "Usage: deliver <npc>"))
            return
        missione = caller.db.missione
        if not missione or missione.get("tipo") != "corriere":
            caller.msg(T("Non hai un pacco da consegnare.", "You have no package to deliver."))
            return

        pacco = next((o for o in caller.contents if o.db.pacco_missione_di == caller.key), None)
        if not pacco:
            caller.msg(T("Non hai piu' il pacco con te.", "You no longer have the package with you."))
            return

        destinatario = caller.search(self.args, quiet=True)
        destinatario = destinatario[0] if destinatario else None
        if not destinatario or not destinatario.is_typeclass("typeclasses.npcs.NPC", exact=False):
            caller.msg(T("Non vedi quel destinatario qui.", "You don't see that recipient here."))
            return
        # il pacco va al destinatario della missione, non al primo che passa
        # (vedi world/pk.py:genera_missione)
        atteso = missione.get("destinatario_dbref")
        if atteso and destinatario.dbref != atteso:
            nome_it = missione.get("destinatario_nome")
            if nome_it:
                atteso_nome = T(nome_it, missione.get("destinatario_nome_en") or nome_it)
            else:
                atteso_nome = T("qualcun altro", "someone else")
            caller.msg(T(
                "Il pacco non e' per {nome}: va consegnato a "
                "{atteso}.",
                "The package is not for {nome}: it must be delivered to "
                "{atteso}.",
            ).format(nome=N(destinatario), atteso=atteso_nome))
            return

        pacco.delete()
        missione["pacco_consegnato"] = True
        caller.db.missione = missione
        caller.msg(T("Consegni il pacco a {nome}.", "You deliver the package to {nome}.").format(nome=N(destinatario)))
        ok, messaggio = completa_missione(caller)
        if ok:
            caller.msg(messaggio)


def _toggle(caller, campo, nome_visualizzato):
    valore = not getattr(caller.db, campo)
    setattr(caller.db, campo, valore)
    stato = T("attivo", "on") if valore else T("disattivo", "off")
    caller.msg(T("{nome} ora {stato}.", "{nome} is now {stato}.").format(nome=nome_visualizzato, stato=stato))


class CmdAutogold(MuxCommand):
    """
    alterna il prelievo automatico dell'oro dalle tue uccisioni

    Uso:
      autogold

    I mostri uccisi lasciano un po' d'oro, proporzionato al loro
    livello. Con AUTOGOLD attivo l'oro finisce subito nella tua borsa
    (e con AUTOSPLIT si divide con il gruppo presente); senza, resta nel
    cadavere come monete da raccogliere con GET ORO CADAVERE.
    """

    help_en = """
    toggle automatically taking the gold from your kills

    Usage:
      autogold

    Slain monsters leave some gold, in proportion to their level. With
    AUTOGOLD on the gold goes straight into your purse (and with
    AUTOSPLIT it is shared with the group members present); without it,
    it stays in the corpse as coins to pick up with GET GOLD CORPSE.
    """
    key = "autogold"
    locks = "cmd:all()"

    def func(self):
        _toggle(self.caller, "autogold", "Autogold")


class CmdAutoloot(MuxCommand):
    """
    alterna il prelievo automatico dell'equipaggiamento dalle tue uccisioni

    Uso:
      autoloot

    Semplificazione dichiarata: gli NPC di questo porting non mettono
    ancora il proprio equipaggiamento nel cadavere alla morte (nessun
    sistema di bottino da mostri esiste ancora, vedi anche AUTOGOLD).
    Il toggle e' tracciato e visibile in AUTOLIST, pronto per quando
    (e se) tale sistema verra' costruito.
    """

    help_en = """
    toggle automatically looting the equipment from your kills

    Usage:
      autoloot

    Declared simplification: the NPCs of this port do not yet put their
    own equipment in their corpse when they die (no monster loot system
    exists yet, see also AUTOGOLD). The toggle is tracked and shown in
    AUTOLIST, ready for when (and if) such a system is built.
    """
    key = "autoloot"
    locks = "cmd:all()"

    def func(self):
        _toggle(self.caller, "autoloot", "Autoloot")


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): semplificazione
# dichiarata rispetto alla fonte originale (helps/autokill.txt). Questo
# porting non ha mai avuto una risoluzione di combattimento "stordisci
# senza uccidere": il toggle e' solo tracciato e mostrato in AUTOLIST.
class CmdAutokill(MuxCommand):
    """
    alterna se tentare di uccidere (invece di stordire) i nemici in combattimento

    Uso:
      autokill

    Lo stato di AUTOKILL e' visibile in AUTOLIST, ma per ora non altera
    l'esito del combattimento: 0 HP resta sempre morte reale, come in
    tutto il resto del gioco.
    """

    help_en = """
    toggle whether to kill (rather than stun) enemies in combat

    Usage:
      autokill

    The state of AUTOKILL is shown in AUTOLIST, but for now it does not
    change the outcome of combat: 0 HP is always real death, as in the
    rest of the game.
    """
    key = "autokill"
    locks = "cmd:all()"

    def func(self):
        _toggle(self.caller, "autokill", "Autokill")


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): la protezione
# di default del cadavere viene dalla fonte originale (helps/death.txt).
class CmdNoloot(MuxCommand):
    """
    alterna se il tuo cadavere puo' essere saccheggiato

    Uso:
      noloot

    Il tuo cadavere e' gia' protetto di default (solo tu o il tuo
    gruppo potete frugarci dentro). NOLOOT attivo impedisce anche al
    TUO gruppo di farlo.
    """

    help_en = """
    toggle whether your corpse can be looted

    Usage:
      noloot

    Your corpse is already protected by default (only you or your
    group can search it). With NOLOOT on, not even YOUR group can.
    """
    key = "noloot"
    locks = "cmd:all()"

    def func(self):
        _toggle(self.caller, "noloot", "Noloot")


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): regole
# confermate dalla fonte originale (helps/autokill.txt, helps/sacrifice.txt).
class CmdAutosac(MuxCommand):
    """
    alterna il sacrificio automatico del cadavere delle tue uccisioni

    Uso:
      autosac

    Richiede di adorare gia' una divinita' (WORSHIP <divinita>) - i
    sacrifici automatici non aumentano la tua pieta'.
    """

    help_en = """
    toggle automatically sacrificing the corpses of your kills

    Usage:
      autosac

    You must already worship a god (WORSHIP <god>) - automatic
    sacrifices do not increase your piety.
    """
    key = "autosac"
    locks = "cmd:all()"

    def func(self):
        _toggle(self.caller, "autosac", "Autosac")


class CmdAutolist(MuxCommand):
    """
    mostra lo stato delle tue funzioni automatiche

    Uso:
      autolist
    """

    help_en = """
    show the state of your automatic functions

    Usage:
      autolist
    """
    key = "autolist"
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        campi = [
            ("autogold", "Autogold"), ("autoloot", "Autoloot"), ("autokill", "Autokill"),
            ("noloot", "Noloot"), ("autosac", "Autosac"), ("autosplit", "Autosplit"), ("autoassist", "Autoassist"),
        ]
        righe = [T("Funzioni automatiche:", "Automatic functions:")]
        for campo, nome in campi:
            stato = T("attivo", "on") if getattr(caller.db, campo) else T("disattivo", "off")
            righe.append(f"  {nome:<12s} {stato}")
        caller.msg(unisci("\n", righe))
