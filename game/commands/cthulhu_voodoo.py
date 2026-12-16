"""
Voodoo: CUT + VOODOO STAB/TWIST/TEAR (Fase K, decima tornata). Confermati
verbatim dalla fonte (helps/consecrate_doll.txt, che descrive per intero
la skill Vudu'): per creare una bambola personalizzata serve tagliare i
capelli del bersaglio (CUT), poi lanciare CAST 'CONSECRATE DOLL' tenendo
in mano sia una bambola vuota sia i capelli. Una volta pronta, la bambola
agisce a distanza sulla vittima ovunque si trovi: STAB e' solo un
avvertimento doloroso, TWIST danneggia sia la bambola sia la vittima,
TEAR distrugge la bambola infliggendo danno grave, potenzialmente letale.
"""

import random

from world.colori import magia
from world.lingua import N, T, imposta_inglese

from evennia import Command
from evennia.utils import create

# Audit del 15 dicembre 2026 (MAG-9): costo in mana e attesa fra un uso e
# l'altro della stessa bambola. Scelte di design: la fonte non da' cifre.
COSTO_MANA = {"twist": 5, "tear": 15}
ATTESA_BAMBOLA = 10  # secondi


class CmdCut(Command):
    """
    taglia una ciocca di capelli a qualcuno

    Uso:
      cut <bersaglio>

    Serve per l'incantesimo Consacra Bambola (skill Vudu').
    """

    help_en = """
    cut a lock of hair from someone

    Usage:
      cut <target>

    Needed for the Consecrate Doll spell (Voodoo skill).
    """

    key = "cut"
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        caller = self.caller
        if not self.args.strip():
            caller.msg(T("Uso: cut <bersaglio>", "Usage: cut <target>"))
            return
        bersaglio = caller.search(self.args.strip())
        if not bersaglio:
            return
        if bersaglio is caller:
            caller.msg(T("Non serve tagliare i tuoi stessi capelli.", "There's no need to cut your own hair."))
            return
        # NPC di servizio (NPC.intoccabile): la bambola che se ne ricaverebbe servirebbe
        # solo a far loro del male a distanza
        from world.pk import aggredisci, e_intoccabile, messaggio_intoccabile
        if e_intoccabile(bersaglio):
            caller.msg(messaggio_intoccabile(bersaglio))
            return
        # Audit del 15 dicembre 2026 (MAG-9): CUT non chiedeva la skill e
        # non consultava le regole PK. Tagliare i capelli a qualcuno per
        # farne una bambola e' un'aggressione: vale la regola di KILL (un
        # newbie no), e serve conoscere il Vudu'.
        if "voodoo" not in (caller.db.skills or {}):
            caller.msg(T("Non conosci il Vudu': quei capelli non ti servirebbero a nulla.",
                         "You don't know Voodoo: that hair would be of no use to you."))
            return
        if not aggredisci(caller, bersaglio):
            return
        nome_capelli = T("una ciocca di capelli di {nome}", "a lock of {nome}'s hair").format(nome=N(bersaglio))
        capelli = create.create_object(
            "typeclasses.objects.Object", key=nome_capelli.per("it"), location=caller,
        )
        imposta_inglese(capelli, nome=nome_capelli.per("en"), alias=("hair", "lock of hair"))  # non tradurre
        capelli.db.capelli_di = bersaglio
        caller.location.msg_contents(
            T("{attore} taglia una ciocca di capelli a {bersaglio}.", "{attore} cuts a lock of hair from {bersaglio}."),
            mapping={"attore": caller, "bersaglio": bersaglio})


class CmdVoodoo(Command):
    """
    manipola una bambola voodoo personalizzata

    Uso:
      voodoo stab <bambola>
      voodoo twist <bambola>
      voodoo tear <bambola>

    STAB e' solo un avvertimento doloroso. TWIST infligge danno sia alla
    bambola sia alla vittima. TEAR distrugge la bambola infliggendo dolore
    e danno gravissimi, potenzialmente letali, ovunque si trovi la vittima.
    """

    help_en = """
    manipulate a personalized voodoo doll

    Usage:
      voodoo stab <doll>
      voodoo twist <doll>
      voodoo tear <doll>

    STAB is only a painful warning. TWIST deals damage both to the
    doll and to the victim. TEAR destroys the doll, inflicting
    excruciating pain and very heavy, potentially lethal damage,
    wherever the victim may be.
    """

    key = "voodoo"
    locks = "cmd:all()"
    help_category = "CthulhuMud"

    def func(self):
        parti = self.args.split(None, 1)
        if len(parti) != 2:
            self.msg(T("Uso: voodoo stab/twist/tear <bambola>", "Usage: voodoo stab/twist/tear <doll>"))
            return
        azione, resto = parti[0].lower(), parti[1]
        if azione not in ("stab", "twist", "tear"):
            self.msg(T("Uso: voodoo stab/twist/tear <bambola>", "Usage: voodoo stab/twist/tear <doll>"))
            return
        caller = self.caller
        bambola = caller.search(resto)
        if not bambola:
            return
        vittima = bambola.db.bambola_di
        if not vittima or not vittima.pk:
            caller.msg(T("{bambola} non e' una bambola voodoo personalizzata.",
                         "{bambola} is not a personalized voodoo doll.").format(bambola=N(bambola)))
            return

        # Audit del 15 dicembre 2026 (MAG-9): chiunque avesse (o ricevesse
        # con GIVE) una bambola la usava senza skill, senza costo e senza
        # attesa, anche contro chi non era collegato. Ora la usa solo chi
        # conosce il Vudu' e l'ha consacrata (le bambole nate prima non
        # hanno il consacratore: valgono per chi le tiene), TWIST e TEAR
        # costano mana e la bambola ha bisogno di tempo fra un uso e l'altro.
        if "voodoo" not in (caller.db.skills or {}):
            caller.msg(T("Non conosci il Vudu': la bambola resta un pupazzo di stoffa.",
                         "You don't know Voodoo: the doll stays a rag puppet."))
            return
        creata_da = bambola.db.creata_da
        if creata_da is not None and creata_da is not caller:
            caller.msg(T("{bambola} risponde solo a chi l'ha consacrata.",
                         "{bambola} answers only to whoever consecrated it.").format(bambola=N(bambola)))
            return
        if azione in ("twist", "tear"):
            # Analisi del 13 dicembre 2026: TWIST e TEAR fanno danno vero,
            # anche letale e a qualunque distanza, ma non consultavano le
            # regole sulle uccisioni fra giocatori: con una bambola si
            # poteva uccidere un newbie ovunque si trovasse.
            from world.pk import puo_aggredire
            ok, messaggio = puo_aggredire(caller, vittima)
            if not ok:
                caller.msg(messaggio)
                return
            import time
            adesso = time.time()
            if (bambola.db.prossimo_uso or 0) > adesso:
                caller.msg(T("{bambola} non ha ancora raccolto abbastanza energia: aspetta un poco.",
                             "{bambola} hasn't gathered enough energy yet: wait a little.").format(bambola=N(bambola)))
                return
            costo = COSTO_MANA[azione]
            if (caller.db.mana or 0) < costo:
                caller.msg(T("Ti servono {n} punti di mana.", "You need {n} mana points.").format(n=costo))
                return
            caller.db.mana = (caller.db.mana or 0) - costo
            bambola.db.prossimo_uso = adesso + ATTESA_BAMBOLA

        if azione == "stab":
            vittima.msg(magia(T("Senti improvvisamente una fitta di dolore, come se qualcuno ti stesse pensando male.",
                                "You suddenly feel a stab of pain, as if someone were thinking ill of you.")))
            caller.msg(T("Pungi {bambola}: solo un avvertimento, per ora.",
                         "You prick {bambola}: just a warning, for now.").format(bambola=N(bambola)))
        elif azione == "twist":
            danno_bambola = random.randint(5, 10)
            bambola.db.integrita = max(0, (bambola.db.integrita if bambola.db.integrita is not None else 100) - danno_bambola)
            danno = random.randint(8, 16)
            vittima.msg(magia(T("Un dolore lancinante ti attraversa il corpo, infliggendoti {danno} danni!",
                                "A searing pain wracks your body, inflicting {danno} damage on you!").format(danno=danno)))
            morto = vittima.subisci_danno(danno, fisico=False)
            caller.msg(T("Torci {bambola}: {vittima} soffre a distanza.",
                         "You twist {bambola}: {vittima} suffers from afar.").format(bambola=N(bambola), vittima=N(vittima)))
            if morto:
                from world.combat import gestisci_morte
                gestisci_morte(vittima, caller)
            if bambola.db.integrita <= 0:
                nome_bambola = N(bambola)
                bambola.delete()
                caller.msg(T("{bambola} si sgretola, consumata.", "{bambola} crumbles, worn out.").format(bambola=nome_bambola))
        elif azione == "tear":
            danno = random.randint(30, 55)
            vittima.msg(magia(T("Un dolore devastante ti squarcia il corpo intero!",
                                "A devastating pain rips through your whole body!")))
            morto = vittima.subisci_danno(danno, fisico=False)
            caller.location.msg_contents(T("{attore} strappa {bambola} in due!", "{attore} tears {bambola} in two!"),
                                         mapping={"attore": caller, "bambola": bambola})
            bambola.delete()
            if morto:
                from world.combat import gestisci_morte
                gestisci_morte(vittima, caller)
