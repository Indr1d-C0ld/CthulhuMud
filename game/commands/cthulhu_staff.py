"""
Comandi staff specifici di CthulhuMUD (Fase K, ventesima tornata): vedi
world/staff.py per le note sulla fonte e sulla scelta di mappare i 6
livelli nominali della fonte (Hero/Creator/Lesser God/God/Greater God/
Implementor) sui 3 permessi Evennia piu' vicini per potere (Builder/
Admin/Developer).
"""

from evennia.commands.default.muxcommand import MuxCommand

from evennia.utils.utils import inherits_from

from world.lingua import N, T, unisci
from world.staff import restaura, ferma_tutti_i_combattimenti, avanza_personaggio


def e_vivente(obj):
    """Vero per personaggi e PNG (chi ha punti ferita e combatte)."""
    return inherits_from(obj, "typeclasses.living.LivingMixin")


def rifiuta_non_vivente(caller, bersaglio, comando):
    """Audit del 15 dicembre 2026 (ACC-11): SLAY, FREEZE, REMORT e FORCE
    accettavano stanze e uscite (`slay here`, `freeze atrio`): traceback
    a schermo e attributi assurdi. Vero (e messaggio) se il bersaglio non
    e' un personaggio o un PNG."""
    if e_vivente(bersaglio):
        return False
    caller.msg(T("{nome} non e' un personaggio ne' un PNG: {comando} non si usa su stanze, uscite e oggetti.",
                 "{nome} is neither a character nor an NPC: {comando} does not work on rooms, exits and "
                 "objects.").format(nome=N(bersaglio), comando=comando.upper()))
    return True


def staff_evento(cmd, testo, **dati):
    """Audit del 15 dicembre 2026 (REG-13): le azioni di staff fatte nel
    gioco finiscono anche nel registro degli eventi della regia (tipo
    "admin"), come quelle fatte dal pannello. Non rompe mai il comando."""
    try:
        from world.regia import eventi

        chi = getattr(getattr(cmd, "account", None), "key", None) or getattr(cmd.caller, "key", "?")
        eventi.registra("admin", f"Staff {chi}: {testo}"[:500],  # non tradurre (registro del pannello)
                        origine="gioco", staff=chi, comando=getattr(cmd, "key", None), **dati)  # non tradurre
    except Exception:
        pass


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): comando della
# fonte originale per i Creators (immhelp_commands.txt); l'oscurita' che
# HOLYLIGHT ignora e' quella di world/illuminazione.py.
class CmdHolylight(MuxCommand):
    """
    alterna HOLYLIGHT (vedi al buio e attraverso l'invisibilita')

    Uso:
      holylight

    Comodita' da staff: mentre attivo, nessuna oscurita' ne'
    invisibilita' ti nasconde piu' nulla.
    """

    help_en = """
    toggle HOLYLIGHT (see in the dark and through invisibility)

    Usage:
      holylight

    A staff convenience: while it is on, no darkness and no invisibility
    can hide anything from you.
    """
    key = "holylight"
    locks = "cmd:perm(Builder)"
    help_category = "Staff"
    arg_regex = r"$"

    def func(self):
        caller = self.caller
        caller.db.holylight = not caller.db.holylight
        stato = T("attivo", "on") if caller.db.holylight else T("disattivo", "off")
        caller.msg(T("HOLYLIGHT ora e' {stato}.", "HOLYLIGHT is now {stato}.").format(stato=stato))


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): nella fonte
# originale (helps/restore.txt) RESTORE ALL e' riservato ai soli Immortali
# di 300o livello; qui, per la stessa cautela, al permesso Developer.
class CmdRestore(MuxCommand):
    """
    ripristina HP/mana/movimento (e cura veleno/peste/cecita')

    Uso:
      restore
      restore room
      restore <personaggio>
      restore all

    Senza argomenti (o con ROOM) restaura tutti i presenti nella
    stanza; con un bersaglio, solo lui/lei; ALL restaura chiunque sia
    connesso in questo momento ed e' riservato al permesso piu' alto,
    Developer.
    """

    help_en = """
    restore HP/mana/movement (and heal poison/plague/blindness)

    Usage:
      restore
      restore room
      restore <character>
      restore all

    With no argument (or with ROOM) it restores everyone in the room;
    with a target, only that character; ALL restores everyone who is
    connected right now and is reserved to the highest permission,
    Developer.
    """
    key = "restore"
    locks = "cmd:perm(Admin)"
    help_category = "Staff"

    def func(self):
        caller = self.caller
        arg = self.args.strip()

        if arg.lower() == "all":
            if not caller.permissions.check("Developer"):
                caller.msg(T("RESTORE ALL richiede il permesso Developer.", "RESTORE ALL requires the Developer permission."))
                return
            from evennia.objects.models import ObjectDB
            ripristinati = []
            for personaggio in ObjectDB.objects.filter(db_typeclass_path="typeclasses.characters.Character"):
                if personaggio.has_account and personaggio.sessions.count():
                    restaura(personaggio)
                    ripristinati.append(N(personaggio))
            caller.msg(T("Ripristinati {n} personaggi connessi: {nomi}.",
                         "Restored {n} connected characters: {nomi}.").format(
                n=len(ripristinati), nomi=unisci(", ", ripristinati)))
            return

        if not arg or arg.lower() == "room":
            if not caller.location:
                caller.msg(T("Non sei da nessuna parte.", "You are nowhere."))
                return
            ripristinati = []
            for presente in caller.location.contents:
                if getattr(presente, "db", None) and presente.db.hp_max:
                    restaura(presente)
                    ripristinati.append(N(presente))
            caller.msg(T("Ripristinati nella stanza: {nomi}.", "Restored in the room: {nomi}.").format(
                nomi=unisci(", ", ripristinati) if ripristinati else T("nessuno", "nobody")))
            return

        bersaglio = caller.search(arg)
        if not bersaglio:
            return
        if not getattr(bersaglio, "db", None) or not bersaglio.db.hp_max:
            caller.msg(T("{nome} non ha punti ferita da ripristinare.", "{nome} has no hit points to restore.").format(
                nome=N(bersaglio)))
            return
        restaura(bersaglio)
        staff_evento(self, f"restore {bersaglio.key} (#{bersaglio.id})", bersaglio_id=bersaglio.id)  # non tradurre
        caller.msg(T("{nome} ripristinato/a completamente.", "{nome} fully restored.").format(nome=N(bersaglio)))
        bersaglio.msg(T("{nome} ti restituisce tutte le forze.", "{nome} restores you to full strength.").format(
            nome=N(caller)))


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): regola della
# fonte originale (helps/advance.txt); le scelte di design sulla discesa di
# livello sono spiegate in world/staff.py:avanza_personaggio().
class CmdAdvance(MuxCommand):
    """
    alza o abbassa il livello di un personaggio

    Uso:
      advance <personaggio> <livello>

    Agisce sulla professione attiva. Salendo assegna anche i
    train/practice/HP/mana/movimento/skill guadagnati normalmente con i
    livelli. Scendendo riporta solo il numero di livello e toglie le
    skill ancora a rating 0 concesse dai livelli tolti, ma non sottrae i
    bonus HP/mana/movimento/practice/train gia' accumulati.
    """

    help_en = """
    raise or lower a character's level

    Usage:
      advance <character> <level>

    It acts on the active profession. Going up, it also awards the
    trains/practices/HP/mana/movement/skills normally gained with
    levels. Going down, it only sets the level number back and removes
    the skills still at rating 0 granted by the levels taken away, but
    does not subtract the HP/mana/movement/practice/train bonuses
    already gained.
    """
    key = "advance"
    locks = "cmd:perm(Developer)"
    help_category = "Staff"

    def func(self):
        caller = self.caller
        parti = self.args.split() if self.args else []
        if len(parti) != 2:
            caller.msg(T("Uso: advance <personaggio> <livello>", "Usage: advance <character> <level>"))
            return
        nome, livello_testo = parti
        try:
            nuovo_livello = int(livello_testo)
        except ValueError:
            caller.msg(T("Il livello deve essere un numero.", "The level must be a number."))
            return
        if nuovo_livello < 0:
            caller.msg(T("Il livello non puo' essere negativo.", "The level cannot be negative."))
            return

        bersaglio = caller.search(nome, global_search=True)
        if not bersaglio:
            return
        ok, messaggio = avanza_personaggio(bersaglio, nuovo_livello)
        caller.msg(messaggio)
        if ok:
            staff_evento(self, f"advance {bersaglio.key} (#{bersaglio.id}) al livello {nuovo_livello}",  # non tradurre
                         bersaglio_id=bersaglio.id, livello=nuovo_livello)
            bersaglio.msg(T("{nome} altera la tua esperienza: ora sei al livello {livello}.",
                            "{nome} alters your experience: you are now level {livello}.").format(
                nome=N(caller), livello=nuovo_livello))


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): fonte
# originale helps/slay.txt.
class CmdSlay(MuxCommand):
    """
    uccidi un personaggio all'istante

    Uso:
      slay <personaggio>

    Nessun tiro, nessuna classe armatura, nessuna magia difensiva puo'
    salvare il bersaglio (un personaggio o un PNG). Usalo con cautela.
    """

    help_en = """
    kill a character instantly

    Usage:
      slay <character>

    No roll, no armor class, no defensive magic can save the target (a
    character or an NPC). Use it with care.
    """
    key = "slay"
    locks = "cmd:perm(Admin)"
    help_category = "Staff"

    def func(self):
        caller = self.caller
        if not self.args:
            caller.msg(T("Uso: slay <personaggio>", "Usage: slay <character>"))
            return
        bersaglio = caller.search(self.args.strip(), global_search=True)
        if not bersaglio or rifiuta_non_vivente(caller, bersaglio, "slay"):
            return
        if bersaglio is caller:
            caller.msg(T("Non puoi usare SLAY su te stesso/a.", "You cannot use SLAY on yourself."))
            return
        staff_evento(self, f"slay {bersaglio.key} (#{bersaglio.id})", bersaglio_id=bersaglio.id)  # non tradurre
        from world.combat import gestisci_morte
        caller.msg(T("Colpisci a morte {nome} con la sola forza di volonta'.",
                     "You strike {nome} dead by sheer force of will.").format(nome=N(bersaglio)))
        if bersaglio.location:
            bersaglio.location.msg_contents(
                T("{nome} crolla morto/a all'istante, senza una ragione visibile.",
                  "{nome} drops dead on the spot, for no visible reason.").format(nome=N(bersaglio)),
                exclude=[bersaglio],
            )
        gestisci_morte(bersaglio, caller)


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): fonte
# originale helps/freeze.txt.
class CmdFreeze(MuxCommand):
    """
    alterna il blocco comandi di un personaggio

    Uso:
      freeze <personaggio>

    Il personaggio congelato non puo' piu' inserire comandi (ma
    continua a vedere quello che succede intorno a lui/lei) finche' non
    lo/la scongeli richiamando di nuovo il comando. Vale per personaggi
    e PNG; non puoi congelare te stesso/a.
    """

    help_en = """
    toggle a character's command lock

    Usage:
      freeze <character>

    A frozen character can no longer enter commands (but still sees
    what happens around them) until you unfreeze them by using the
    command again. It works on characters and NPCs; you cannot freeze
    yourself.
    """
    key = "freeze"
    locks = "cmd:perm(Admin)"
    help_category = "Staff"

    def func(self):
        caller = self.caller
        if not self.args:
            caller.msg(T("Uso: freeze <personaggio>", "Usage: freeze <character>"))
            return
        bersaglio = caller.search(self.args.strip(), global_search=True)
        if not bersaglio or rifiuta_non_vivente(caller, bersaglio, "freeze"):
            return
        # Audit del 15 dicembre 2026 (ACC-11): congelarsi da soli bloccava
        # anche OOC e LOOK, finche' un altro dello staff non interveniva.
        if bersaglio is caller:
            caller.msg(T("Non puoi congelare te stesso/a.", "You cannot freeze yourself."))
            return
        bersaglio.db.frozen = not bersaglio.db.frozen
        staff_evento(self, f"freeze {bersaglio.key} (#{bersaglio.id}): {'congelato' if bersaglio.db.frozen else 'scongelato'}",  # non tradurre
                     bersaglio_id=bersaglio.id, congelato=bool(bersaglio.db.frozen))
        if bersaglio.db.frozen:
            caller.msg(T("{nome} e' ora congelato/a: non puo' piu' inserire comandi.",
                         "{nome} is now frozen: they can no longer enter commands.").format(nome=N(bersaglio)))
            # Audit del 15 dicembre 2026 (LIN-11f): «da un Immortale», non «da uno»
            bersaglio.msg(T("|rSei stato/a congelato/a da un Immortale: non puoi piu' agire.|n",
                            "|rYou have been frozen by an Immortal: you can no longer act.|n"))
        else:
            caller.msg(T("{nome} e' stato/a scongelato/a.", "{nome} has been unfrozen.").format(nome=N(bersaglio)))
            bersaglio.msg(T("|gPuoi di nuovo agire.|n", "|gYou can act again.|n"))


class CmdPeace(MuxCommand):
    """
    ferma tutti i combattimenti nella stanza

    Uso:
      peace
    """

    help_en = """
    stop all fighting in the room

    Usage:
      peace
    """
    key = "peace"
    locks = "cmd:perm(Builder)"
    help_category = "Staff"
    arg_regex = r"$"

    def func(self):
        caller = self.caller
        if not caller.location:
            caller.msg(T("Non sei da nessuna parte.", "You are nowhere."))
            return
        fermati = ferma_tutti_i_combattimenti(caller.location)
        if fermati:
            nomi = unisci(", ", [N(o) for o in fermati])
            caller.location.msg_contents(
                T("Una pace improvvisa scende sulla stanza: {nomi} smettono di combattere.",
                  "A sudden peace falls over the room: {nomi} stop fighting.").format(nomi=nomi),
                exclude=[])
        else:
            caller.msg(T("Nessun combattimento in corso qui.", "There is no fighting going on here."))


class CmdWizinvis(MuxCommand):
    """
    alterna WIZINVIS (invisibile a tutti i mortali, ovunque)

    Uso:
      wizinvis
    """

    help_en = """
    toggle WIZINVIS (invisible to all mortals, everywhere)

    Usage:
      wizinvis
    """
    key = "wizinvis"
    locks = "cmd:perm(Builder)"
    help_category = "Staff"
    arg_regex = r"$"

    def func(self):
        caller = self.caller
        caller.db.wizinvis = not caller.db.wizinvis
        if caller.db.wizinvis:
            caller.db.cloak = False
        stato = T("attivo", "on") if caller.db.wizinvis else T("disattivo", "off")
        caller.msg(T("WIZINVIS ora e' {stato}.", "WIZINVIS is now {stato}.").format(stato=stato))


class CmdCloak(MuxCommand):
    """
    alterna CLOAK (invisibile a chi non e' nella tua stessa stanza)

    Uso:
      cloak
    """

    help_en = """
    toggle CLOAK (invisible to anyone not in your room)

    Usage:
      cloak
    """
    key = "cloak"
    locks = "cmd:perm(Builder)"
    help_category = "Staff"
    arg_regex = r"$"

    def func(self):
        caller = self.caller
        caller.db.cloak = not caller.db.cloak
        if caller.db.cloak:
            caller.db.wizinvis = False
        stato = T("attivo", "on") if caller.db.cloak else T("disattivo", "off")
        caller.msg(T("CLOAK ora e' {stato}.", "CLOAK is now {stato}.").format(stato=stato))


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): fonte
# originale helps/wizlock.txt.
class CmdWizlock(MuxCommand):
    """
    alterna il blocco degli accessi ai soli mortali

    Uso:
      wizlock

    Impedisce a chiunque non abbia almeno il permesso Builder di
    connettersi - da usare in caso di bug gravi, mentre si sistema il
    problema.
    """

    help_en = """
    toggle locking the game to mortals

    Usage:
      wizlock

    Prevents anyone without at least the Builder permission from
    connecting - to be used in case of serious bugs, while the problem
    is being fixed.
    """
    key = "wizlock"
    locks = "cmd:perm(Admin)"
    help_category = "Staff"
    arg_regex = r"$"

    def func(self):
        from evennia.server.models import ServerConfig
        attivo = not ServerConfig.objects.conf("wizlock", default=False)
        ServerConfig.objects.conf("wizlock", attivo)
        staff_evento(self, f"WIZLOCK {'attivo' if attivo else 'disattivo'}", attivo=attivo)  # non tradurre
        stato = T("attivo", "on") if attivo else T("disattivo", "off")
        self.caller.msg(T("WIZLOCK ora e' {stato}.", "WIZLOCK is now {stato}.").format(stato=stato))


class CmdNewlock(MuxCommand):
    """
    alterna il blocco della creazione di nuovi personaggi

    Uso:
      newlock
    """

    help_en = """
    toggle locking the creation of new characters

    Usage:
      newlock
    """
    key = "newlock"
    locks = "cmd:perm(Admin)"
    help_category = "Staff"
    arg_regex = r"$"

    def func(self):
        from evennia.server.models import ServerConfig
        attivo = not ServerConfig.objects.conf("newlock", default=False)
        ServerConfig.objects.conf("newlock", attivo)
        staff_evento(self, f"NEWLOCK {'attivo' if attivo else 'disattivo'}", attivo=attivo)  # non tradurre
        stato = T("attivo", "on") if attivo else T("disattivo", "off")
        self.caller.msg(T("NEWLOCK ora e' {stato}.", "NEWLOCK is now {stato}.").format(stato=stato))


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): regola della
# fonte originale (helps/switch.txt). Stesso schema gia' usato per
# MINDTRANSFER (commands/cthulhu_yithian.py): lock "puppet" limitato al
# solo account chiamante invece di aprirlo a chiunque, cosi' da non
# lasciare l'NPC controllabile da altri per errore.
class CmdSwitch(MuxCommand):
    """
    prendi temporaneamente il controllo di un NPC

    Uso:
      switch <npc>

    Usa RETURN per tornare al tuo personaggio. Non si puo' usare SWITCH
    per entrare nel personaggio di un altro giocatore. Utile per gestire
    quest ed eventi in prima persona; nessun altro puo' prendere il
    controllo dell'NPC mentre lo usi.
    """

    help_en = """
    temporarily take control of an NPC

    Usage:
      switch <npc>

    Use RETURN to go back to your own character. SWITCH cannot be used
    to enter another player's character. Useful for running quests and
    events first-hand; nobody else can take control of the NPC while you
    are using it.
    """
    key = "switch"
    locks = "cmd:perm(Admin)"
    help_category = "Staff"

    def func(self):
        caller = self.caller
        if not self.args:
            caller.msg(T("Uso: switch <npc>", "Usage: switch <npc>"))
            return
        bersaglio = caller.search(self.args.strip(), global_search=True)
        if not bersaglio:
            return
        if bersaglio.is_typeclass("typeclasses.characters.Character", exact=False):
            caller.msg(T("Non puoi usare SWITCH su un personaggio giocante.", "You cannot use SWITCH on a player character."))
            return
        # Analisi del 13 dicembre 2026: il controllo era hasattr(bersaglio,
        # "db"), sempre vero, quindi passavano stanze, uscite e oggetti. E
        # non si guardava se il PNG fosse gia' impersonato da qualcuno (uno
        # Yithiano con MINDTRANSFER, un altro membro dello staff): il
        # puppet falliva, ma lock e switchato_da restavano scritti, e il
        # RETURN dell'altro giocatore finiva poi nel corpo dello staff.
        if not bersaglio.is_typeclass("typeclasses.npcs.NPC", exact=False):
            caller.msg(T("{nome} non e' un PNG: SWITCH si usa solo sui personaggi non giocanti.",
                         "{nome} is not an NPC: SWITCH only works on non-player characters.").format(
                nome=N(bersaglio)))
            return
        if bersaglio.sessions.count() or bersaglio.db.switchato_da or bersaglio.db.yithian_originale:
            caller.msg(T("{nome} e' gia' controllato/a da qualcun altro.",
                         "{nome} is already controlled by someone else.").format(nome=N(bersaglio)))
            return

        sessioni = caller.sessions.get()
        if not sessioni:
            caller.msg(T("Errore interno: nessuna sessione attiva.", "Internal error: no active session."))
            return
        account = caller.account

        bersaglio.db.switchato_da = caller
        staff_evento(self, f"switch nel PNG {bersaglio.key} (#{bersaglio.id})", bersaglio_id=bersaglio.id)  # non tradurre
        bersaglio.locks.add(f"puppet:id({account.id}) or perm(Developer)")  # non tradurre
        caller.msg(T("Prendi il controllo di {nome}. Usa RETURN per tornare al tuo corpo.",
                     "You take control of {nome}. Use RETURN to go back to your own body.").format(
            nome=N(bersaglio)))
        account.puppet_object(sessioni[0], bersaglio)


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): semplificazione
# dichiarata rispetto alla fonte originale (helps/incarnate.txt). In questo
# porting lo staff non ha mai avuto un'invulnerabilita' automatica da
# rimuovere (nessun controllo di questo tipo esiste nel combattimento):
# INCARNATE disattiva WIZINVIS/CLOAK e segnala lo stato invece di
# scavalcare una protezione che non esiste.
class CmdIncarnate(MuxCommand):
    """
    alterna lo stato di incarnazione (RP)

    Uso:
      incarnate

    Lo staff non ha un'invulnerabilita' automatica in combattimento:
    INCARNATE disattiva WIZINVIS/CLOAK e segnala lo stato di
    incarnazione, a fini di roleplay.
    """

    help_en = """
    toggle the incarnated state (RP)

    Usage:
      incarnate

    Staff have no automatic invulnerability in combat: INCARNATE turns
    off WIZINVIS/CLOAK and flags the incarnated state, for roleplay
    purposes.
    """
    key = "incarnate"
    locks = "cmd:perm(Admin)"
    help_category = "Staff"
    arg_regex = r"$"

    def func(self):
        caller = self.caller
        caller.db.incarnato = not caller.db.incarnato
        if caller.db.incarnato:
            caller.db.wizinvis = False
            caller.db.cloak = False
            caller.msg(T("Ti spogli della tua natura immortale: sei ora incarnato/a.",
                         "You shed your immortal nature: you are now incarnate."))
            if caller.location:
                caller.location.msg_contents(
                    T("{nome} appare all'improvviso, ora del tutto mortale.",
                      "{nome} suddenly appears, now wholly mortal.").format(nome=N(caller)),
                    exclude=[caller])
        else:
            caller.msg(T("Riprendi la tua natura immortale.", "You take up your immortal nature again."))


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): fonte
# originale helps/goto.txt.
class CmdGoto(MuxCommand):
    """
    teletrasportati istantaneamente

    Uso:
      goto <stanza o personaggio>

    Usa i messaggi personalizzati impostati con BAMFIN/BAMFOUT, se
    presenti. Li riceve solo chi ti puo' vedere: in WIZINVIS nessun
    mortale si accorge di nulla. Con un personaggio o un oggetto, porta
    nella stanza in cui si trova.
    """

    help_en = """
    teleport instantly

    Usage:
      goto <room or character>

    Uses the custom messages set with BAMFIN/BAMFOUT, if any. Only those
    who can see you get them: under WIZINVIS no mortal notices anything.
    With a character or an object, it takes you to the room it is in.
    """
    key = "goto"
    locks = "cmd:perm(Builder)"
    help_category = "Staff"

    def func(self):
        caller = self.caller
        if not self.args:
            caller.msg(T("Uso: goto <stanza o personaggio>", "Usage: goto <room or character>"))
            return
        destinazione = caller.search(self.args.strip(), global_search=True)
        if not destinazione:
            return
        # La stanza in cui si trova la destinazione, anche se e' un oggetto
        # nell'inventario di qualcuno (prima si finiva DENTRO il personaggio
        # che lo portava, o dentro un personaggio scollegato).
        posizione, passi = destinazione, 0
        while posizione.location is not None and passi < 20:
            posizione, passi = posizione.location, passi + 1
        if not inherits_from(posizione, "evennia.objects.objects.DefaultRoom"):
            caller.msg(T("{nome} non si trova in nessuna stanza.", "{nome} is not in any room.").format(
                nome=N(destinazione)))
            return
        if posizione is caller.location:
            caller.msg(T("Sei gia' li'.", "You are already there."))
            return

        messaggio_uscita = caller.db.bamfout or T(
            "{nome} scompare in una nuvola di fumo.", "{nome} vanishes in a puff of smoke.").format(nome=N(caller))
        messaggio_arrivo = caller.db.bamfin or T(
            "{nome} appare in una nuvola di fumo.", "{nome} appears in a puff of smoke.").format(nome=N(caller))

        def avvisa(stanza, testo):
            # Audit del 15 dicembre 2026 (ACC-12): lo staff in WIZINVIS si
            # tradiva con la nuvola di fumo; ora il messaggio arriva solo a
            # chi lo puo' vedere. Il testo di BAMFIN/BAMFOUT passa come
            # valore, non come formato: le graffe restano graffe.
            ciechi = [o for o in stanza.contents if o is not caller and not caller.access(o, "view")]
            stanza.msg_contents("{testo}", exclude=[caller] + ciechi, mapping={"testo": testo})  # non tradurre

        origine = caller.location
        caller.msg(T("Ti teletrasporti a {luogo}.", "You teleport to {luogo}.").format(
            luogo=N(posizione) if posizione else T("nessun luogo", "nowhere")))
        caller.move_to(posizione, quiet=True)   # mostra gia' la stanza d'arrivo
        if origine:
            avvisa(origine, messaggio_uscita)
        avvisa(posizione, messaggio_arrivo)


class CmdBamfin(MuxCommand):
    """
    imposta il tuo messaggio d'arrivo personalizzato per GOTO

    Uso:
      bamfin <testo>
      bamfin

    Senza argomenti, ripristina il messaggio di default.
    """

    help_en = """
    set your custom arrival message for GOTO

    Usage:
      bamfin <text>
      bamfin

    With no argument, restores the default message.
    """
    key = "bamfin"
    locks = "cmd:perm(Builder)"
    help_category = "Staff"

    def func(self):
        caller = self.caller
        if not self.args:
            caller.db.bamfin = None
            caller.msg(T("Messaggio d'arrivo ripristinato al default.", "Arrival message reset to the default."))
            return
        caller.db.bamfin = self.args.strip()
        caller.msg(T("Messaggio d'arrivo impostato: {testo}", "Arrival message set: {testo}").format(
            testo=caller.db.bamfin))


class CmdBamfout(MuxCommand):
    """
    imposta il tuo messaggio di partenza personalizzato per GOTO

    Uso:
      bamfout <testo>
      bamfout

    Senza argomenti, ripristina il messaggio di default.
    """

    help_en = """
    set your custom departure message for GOTO

    Usage:
      bamfout <text>
      bamfout

    With no argument, restores the default message.
    """
    key = "bamfout"
    locks = "cmd:perm(Builder)"
    help_category = "Staff"

    def func(self):
        caller = self.caller
        if not self.args:
            caller.db.bamfout = None
            caller.msg(T("Messaggio di partenza ripristinato al default.", "Departure message reset to the default."))
            return
        caller.db.bamfout = self.args.strip()
        caller.msg(T("Messaggio di partenza impostato: {testo}", "Departure message set: {testo}").format(
            testo=caller.db.bamfout))


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): nella fonte
# originale (helps/permapk.txt) il comando e' riservato all'autorita' di
# livello Implementor.
class CmdPermapk(MuxCommand):
    """
    alterna la modalita' permadeath in tutto il gioco

    Uso:
      permapk

    ATTENZIONE: con questa modalita' attiva, la morte di un GIOCATORE
    cancella per sempre il personaggio dal database. Da maneggiare con
    estrema cautela.
    """

    help_en = """
    toggle permadeath mode for the whole game

    Usage:
      permapk

    WARNING: with this mode on, the death of a PLAYER deletes the
    character from the database forever. Handle with extreme care.
    """
    key = "permapk"
    locks = "cmd:perm(Developer)"
    help_category = "Staff"
    arg_regex = r"$"

    def func(self):
        from evennia.server.models import ServerConfig
        attivo = not ServerConfig.objects.conf("permapk", default=False)
        ServerConfig.objects.conf("permapk", attivo)
        staff_evento(self, f"PERMAPK {'attivo' if attivo else 'disattivo'}", attivo=attivo)  # non tradurre
        stato = T("|rATTIVA|n", "|rON|n") if attivo else T("disattivata", "off")
        self.caller.msg(T("Modalita' PERMAPK ora {stato} in tutto il gioco.",
                          "PERMAPK mode now {stato} across the whole game.").format(stato=stato))


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): l'elenco
# ordinato delle fasi e' in world/costruisci_mondo.py, che chiama le
# funzioni di costruzione e popolamento sparse in world/.
class CmdCostruisciMondo(MuxCommand):
    """
    costruisci o completa il mondo di gioco dal codice

    Uso:
      costruiscimondo           esegue tutte le fasi di costruzione
      costruiscimondo/elenco    mostra le fasi senza eseguirle
      costruiscimondo/verifica  controlla la coerenza del mondo, senza cambiare nulla

    Esegue, nell'ordine giusto, tutte le fasi che costruiscono e
    popolano il mondo: aree, PNG, negozi, scenografia e sistemi globali
    (/elenco le mostra tutte).

    E' idempotente: su un mondo gia' costruito non crea nulla e serve
    quindi anche come verifica, perche' qualunque oggetto creato indica
    qualcosa che nel mondo manca rispetto a cio' che il codice prevede.

    Su un database vuoto ricostruisce il mondo da zero: e' questo il
    motivo per cui esiste.

    Mentre lavora il gioco resta fermo per qualche decina di secondi;
    una seconda costruzione chiesta nel frattempo viene rifiutata.

    /verifica cerca, in sola lettura: stanze senza descrizione o senza
    inglese, uscite senza destinazione o senza ritorno, PNG senza stanza,
    con punti ferita o livello non validi, voci di negozio incomplete o
    con prezzi non validi.
    """

    help_en = """
    build or complete the game world from the code

    Usage:
      costruiscimondo           runs every build phase
      costruiscimondo/elenco    lists the phases without running them
      costruiscimondo/verifica  checks the world's consistency, changing nothing

    Runs, in the right order, all the phases that build and populate
    the world: areas, NPCs, shops, scenery and global systems
    (/elenco lists them all).

    It is idempotent: on a world already built it creates nothing, so
    it also works as a check, because any object it creates points to
    something missing from the world compared to what the code expects.

    On an empty database it rebuilds the world from scratch: that is
    why it exists.

    While it works the game stands still for a few tens of seconds; a
    second build requested in the meantime is refused.

    /verifica looks, read-only, for: rooms without a description or
    without English, exits without a destination or a way back, NPCs
    without a room or with invalid hit points or level, incomplete shop
    entries or invalid prices.
    """
    key = "costruiscimondo"
    locks = "cmd:perm(Developer)"
    help_category = "Staff"
    switch_options = ("elenco", "verifica")

    def func(self):
        from world.costruisci_mondo import elenca_fasi

        if "elenco" in self.switches:
            self.caller.msg(unisci("\n", elenca_fasi()))
            return
        if "verifica" in self.switches:
            # Audit del 15 dicembre 2026 (ECO-20)
            from world.verifica_mondo import riepilogo, verifica

            self.caller.msg(unisci("\n", riepilogo(verifica())))
            return

        # Audit del 15 dicembre 2026 (REG-7): la costruzione ferma il gioco
        # per decine di secondi (gira nel reattore, come tutto il codice di
        # Evennia). L'avviso parte prima, e una seconda costruzione chiesta
        # nel frattempo (dal gioco o dalla regia) viene rifiutata.
        from evennia.utils.utils import delay

        from world.regia.azioni import COSTRUZIONE_IN_CORSO

        if COSTRUZIONE_IN_CORSO[0]:
            self.caller.msg(T("Una costruzione del mondo e' gia' in corso.", "A world build is already running."))
            return
        COSTRUZIONE_IN_CORSO[0] = True
        self.caller.msg(T("Costruzione del mondo in corso: il gioco restera' fermo per qualche decina di secondi...",
                          "Building the world: the game will stand still for a few tens of seconds..."))
        delay(0.5, self._costruisci)

    def _costruisci(self):
        from world.costruisci_mondo import costruisci_mondo, testo_fase
        from world.regia.azioni import fine_costruzione

        try:
            esito = costruisci_mondo(verboso=False)
        finally:
            fine_costruzione()
        staff_evento(self, f"COSTRUISCIMONDO: creati {esito['creati']}, fasi in errore {len(esito['errori'])}",  # non tradurre
                     creati=esito["creati"], errori=len(esito["errori"]))

        righe = [T("Oggetti: {prima} -> {dopo} (creati: {creati})",
                   "Objects: {prima} -> {dopo} (created: {creati})").format(
            prima=esito["oggetti_prima"], dopo=esito["oggetti_dopo"], creati=esito["creati"])]
        for etichetta, creati, descrizione in esito["fasi"]:
            if creati:
                righe.append(T("  |g+{creati}|n  {etichetta}  -  {descrizione}").format(  # non tradurre
                    creati=creati, etichetta=etichetta, descrizione=testo_fase(descrizione)))
        if esito.get("script_creati"):
            righe.append(T("  |gscript globali avviati|n: {script}", "  |gglobal scripts started|n: {script}").format(
                script=unisci(", ", esito["script_creati"])))
        if esito["recuperi_seconda_passata"]:
            righe.append(T("  |yATTENZIONE|n: {n} oggetti creati solo alla seconda passata: l'ordine "
                           "delle fasi in world/costruisci_mondo.py va rivisto.",
                           "  |yWARNING|n: {n} objects created only on the second pass: the order "
                           "of the phases in world/costruisci_mondo.py needs reviewing.").format(
                n=esito["recuperi_seconda_passata"]))
        if esito["errori"]:
            righe.append(T("|r{n} fasi in errore:|n", "|r{n} phases failed:|n").format(n=len(esito["errori"])))
            # (etichetta, errore), o (modulo, "import", errore) da allinea_lingua()
            for errore in esito["errori"]:
                righe.append(T("  |r{etichetta}|n: {err}").format(etichetta=errore[0], err=errore[-1]))  # non tradurre
        else:
            righe.append(T("Nessun errore.", "No errors."))
        if not esito["creati"] and not esito.get("script_creati"):
            righe.append(T("Nulla da creare: il mondo e' allineato al codice.",
                           "Nothing to create: the world matches the code."))
        self.caller.msg(unisci("\n", righe))
