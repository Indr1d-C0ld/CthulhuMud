"""
NPC (versione minima per M2/M3).

Non e' ancora il sistema completo di building/mobprogs descritto in
Architettura Balthasar (§02, §06) - qui serve solo un NPC abbastanza
funzionale da poter insegnare/far praticare skill ai giocatori (M2) e
da poter combattere in modo elementare (M3). Verra' esteso quando
affronteremo il motore reattivo NPC.
"""

from evennia.objects.objects import DefaultCharacter

from .objects import ObjectParent
from .living import LivingMixin
from world.colori import orrore
from world.lingua import T, TN


class NPC(LivingMixin, ObjectParent, DefaultCharacter):
    """NPC di base: puo' insegnare skill, far praticare e/o combattere."""

    def at_object_creation(self):
        super().at_object_creation()
        self.at_living_creation()
        self.db.skills_insegnabili = []   # lista di skill_id che questo NPC puo' insegnare
        self.db.is_practice_trainer = False
        self.db.livello = 1
        self.db.alignment = 0    # -1000..1000, come Character.db.alignment (vedi world/esperienza.py)
        self.db.non_morto = False   # world/sottorazze.py: LICH DOMINATE richiede un NPC non-morto
        self.db.ostile = False   # se True, contrattacca automaticamente se attaccato
        self.db.yithian_originale = None   # world/yithian.py: chi possiede questo corpo via MINDTRANSFER
        self.db.protetto = False   # world/pk.py: KILL rifiutato, serve MURDER (rende criminale chi lo usa)
        self.locks.add("puppet:false()")  # mai puppettabile da un account (salvo MINDTRANSFER attivo)

    def at_post_puppet(self, **kwargs):
        """Come quello di Evennia (DefaultCharacter.at_post_puppet), ma con
        il nome del PNG nelle due lingue.

        Audit del 15 dicembre 2026 (LIN-6): chi possedeva un PNG
        (MINDTRANSFER, Possessione) e giocava in inglese leggeva «You become
        un manichino da allenamento.»: Evennia usa la chiave, cioe' il nome
        italiano."""
        from world.lingua import N, _gettext_bilingue

        self.msg(_gettext_bilingue("\nYou become |c{name}|n.\n").format(name=N(self)))  # non tradurre: msgid di Evennia, gia' bilingue
        self.msg((self.at_look(self.location), {"type": "look"}), options=None)

        def annuncio(obj, from_obj):
            obj.msg(_gettext_bilingue("{name} has entered the game.").format(  # non tradurre: msgid di Evennia
                name=self.get_display_name(obj)), from_obj=from_obj)

        if self.location is not None:
            self.location.for_contents(annuncio, exclude=[self], from_obj=self)

    # Gli stessi valori di at_object_creation qui sopra, per completare gli
    # NPC creati prima che esistessero (vedi LivingMixin.completa_default_mancanti).
    DEFAULT_VIVENTI = {
        **LivingMixin.DEFAULT_VIVENTI,
        "skills_insegnabili": list, "is_practice_trainer": False, "livello": 1,
        "alignment": 0, "non_morto": False, "ostile": False,
        "yithian_originale": None, "protetto": False,
    }

    # Gli attributi di RUOLO che rendono un NPC intoccabile, ciascuno
    # impostato dal proprio script di popolamento: istruttori, mercanti,
    # terapeuti (world/popola_terapeuti.py), albergatori
    # (world/popola_alberghi.py) e l'impiegato dell'Ufficio Taglie
    # (world/rooms_bounty_office.py).
    RUOLI_INTOCCABILI = ("is_practice_trainer", "negozio", "terapeuta",
                         "albergatore", "impiegato_taglie")

    @property
    def intoccabile(self):
        """Vero per chi offre un servizio ai giocatori - istruttori,
        mercanti, terapeuti, albergatori, l'impiegato dell'Ufficio Taglie:
        nessun giocatore puo' fargli del male, ne' impadronirsene (scelta
        di design del porting, decisa dopo l'audit totale e poi estesa
        dai soli istruttori e mercanti a tutti i servizi).

        Il motivo: il gioco dipende da loro. Morto un mercante sparisce la
        sua bottega; morto il Dr. Armitage la stanza di partenza resta
        senza l'unico istruttore di incantesimi; morto un terapeuta non si
        cura piu' la sanita' in quella citta'. E niente li riportava in
        vita, se non COSTRUISCIMONDO lanciato a mano dallo staff.

        E' ricavato dal RUOLO (RUOLI_INTOCCABILI qui sopra), non da un flag
        da ricordarsi di impostare: un mercante aggiunto domani e' protetto
        da solo. db.intoccabile resta come interruttore esplicito, per
        estendere la protezione a un NPC qualunque senza toccare il
        codice. Lo staff conserva SLAY, che non passa di qui."""
        if self.db.intoccabile:
            return True
        return any(self.attributes.get(ruolo) for ruolo in self.RUOLI_INTOCCABILI)

    @property
    def mente_custodita(self):
        """Vero per chi non si puo' possedere (MINDTRANSFER, Possessione): le
        guardie protette e gli invasori del sabato (world/invasione.py), che
        spariscono da soli e porterebbero via la mente di chi li abita."""
        return bool(self.db.protetto or self.db.invasore)

    def get_display_name(self, looker, **kwargs):
        """helps/bounty.txt: "the subject of your search will have the
        [TARGET] flag next to its name" - mostrato solo a chi ha
        ricevuto la missione di caccia su questo NPC, non a chiunque
        (per non rivelare a estranei i dettagli della missione altrui)."""
        nome = super().get_display_name(looker, **kwargs)
        if self.db.bersaglio_missione_di and getattr(looker, "key", None) == self.db.bersaglio_missione_di:
            return f"{nome} |r[TARGET]|n"  # non tradurre (flag della fonte)
        return nome

    def get_display_desc(self, looker, **kwargs):
        """I personaggi delle indagini (world/indagini/) cambiano aspetto
        secondo come e' andata la storia di chi li guarda."""
        if self.db.indagine:
            from world import indagini
            from world.lingua import lingua_di

            testo = indagini.aspetto(self, looker)
            if testo:
                return testo.per(lingua_di(looker))
        return super().get_display_desc(looker, **kwargs)

    def at_post_unpuppet(self, account=None, session=None, **kwargs):
        """Un PNG lasciato da chi lo controllava (RETURN dopo MINDTRANSFER
        o Possessione, SWITCH dello staff) resta dov'e'.

        Audit del 15 dicembre 2026 (MAG-7): NPC eredita da DefaultCharacter,
        che toglie dal mondo (location None) chi resta senza sessioni, come
        un giocatore che esce. Un MINDTRANSFER seguito da RETURN faceva
        sparire per sempre qualunque PNG, guardie protette comprese."""
        return

    def at_death(self, uccisore):
        """Comportamento minimo alla morte: assegna XP a chi ha ucciso
        (se e' un personaggio giocante, vedi world/esperienza.py -
        divisa a meta' se chi uccide sta possedendo questo corpo via
        MINDTRANSFER, vedi world/yithian.py), lascia un cadavere e
        sparisce. Il ripopolamento non e' gestito qui: e' un sistema
        periodico a parte, per zona (vedi world/repop.py, Fase H, seconda
        tornata). Se QUESTO corpo era posseduto da uno Yithiano,
        la mente torna automaticamente al corpo originale, con una
        perdita di XP dimezzata rispetto al normale. Se questo NPC era
        il bersaglio di una missione di caccia (world/pk.py), segnala
        il completamento a chi l'ha ricevuta."""
        if self.db.caso_di:
            # La creatura personale dell'indagine guidata: niente cadavere ne'
            # esperienza (world/caso_harlow.py)
            from world.caso_harlow import cosa_sconfitta
            cosa_sconfitta(self, uccisore)
            return
        if self.db.invasore:
            from world.invasione import invasore_sconfitto
            invasore_sconfitto(self, uccisore)
        if self.db.bersaglio_missione_di:
            from evennia.utils import search
            richiedenti = search.search_object(self.db.bersaglio_missione_di, exact=True)
            for richiedente in richiedenti:
                missione = richiedente.db.missione
                if missione and missione.get("tipo") == "caccia" and missione.get("bersaglio_dbref") == self.dbref:
                    missione["bersaglio_ucciso"] = True
                    richiedente.db.missione = missione
                    richiedente.msg(T(
                        "|gIl fuggitivo ricercato e' morto: torna all'Ufficio Taglie e usa "
                        "MISSION COMPLETE.|n",
                        "|gThe wanted fugitive is dead: return to the Bounty Office and use "
                        "MISSION COMPLETE.|n",
                    ))

        # Audit del 15 dicembre 2026 (MAG-3): uccidere un evocato (proprio o
        # altrui) dava esperienza: si evocava e si uccideva in ciclo. Un
        # evocato non vale esperienza, ne' allineamento, ne' l'impresa.
        evocato = any(getattr(self.db, attr, None) is not None
                      for attr in ("evocato_da", "guardiano_elder", "scatenato_da"))
        if uccisore is not None and hasattr(uccisore, "db") and uccisore.db.active_profession and not evocato:
            from world.esperienza import xp_da_uccisione, guadagna_xp, sposta_allineamento
            try:  # regia: registro degli eventi (non deve mai rompere il gioco)
                from world.regia import eventi; eventi.uccisione(uccisore, self)
            except Exception:
                pass

            if self.db.bestiario_chiave or self.db.invasore:
                # world/quest.py: contatore per l'impresa deed_9061
                # ("Si e' dimostrato/a valoroso/a in combattimento") -
                # solo i mostri veri del bestiario contano, non gli NPC
                # di ambientazione/negozianti.
                uccisore.db.mostri_uccisi = (uccisore.db.mostri_uccisi or 0) + 1

            xp = xp_da_uccisione(uccisore, self)
            sposta_allineamento(uccisore, self)
            yithiano_uccisore = uccisore.db.yithian_originale
            if yithiano_uccisore:
                xp = xp // 2
                # Audit del 15 dicembre 2026 (LIN-11c): singolare e plurale
                uccisore.msg(TN(
                    xp,
                    "Guadagni {xp} punto esperienza (l'altra meta' va al tuo corpo Yithiano).",
                    "Guadagni {xp} punti esperienza (l'altra meta' va al tuo corpo Yithiano).",
                    "You gain {xp} experience point (the other half goes to your Yithian body).",
                    "You gain {xp} experience points (the other half goes to your Yithian body).",
                ).format(xp=xp))
                for messaggio in guadagna_xp(uccisore, xp):
                    uccisore.msg(messaggio)
                yithiano_uccisore.msg(TN(xp, "Il tuo corpo Yithiano guadagna {xp} punto esperienza.",
                                         "Il tuo corpo Yithiano guadagna {xp} punti esperienza.",
                                         "Your Yithian body gains {xp} experience point.",
                                         "Your Yithian body gains {xp} experience points.").format(xp=xp))
                for messaggio in guadagna_xp(yithiano_uccisore, xp):
                    yithiano_uccisore.msg(messaggio)
            else:
                # Fase K, tredicesima tornata: "share the experience from
                # killing" (helps/follow.txt) - se uccisore e' in un
                # gruppo, l'XP si divide tra i membri presenti invece di
                # andare tutta a lui solo.
                from world.gruppo import condividi_xp_gruppo
                for membro, quota in condividi_xp_gruppo(uccisore, xp, vittima=self).items():
                    if not membro.db.active_profession:
                        continue
                    if membro is uccisore:
                        membro.msg(TN(quota, "Guadagni {quota} punto esperienza.",
                                      "Guadagni {quota} punti esperienza.",
                                      "You gain {quota} experience point.",
                                      "You gain {quota} experience points.").format(quota=quota))
                    else:
                        membro.msg(TN(quota, "Guadagni {quota} punto esperienza dal gruppo.",
                                      "Guadagni {quota} punti esperienza dal gruppo.",
                                      "You gain {quota} experience point from the group.",
                                      "You gain {quota} experience points from the group.").format(quota=quota))
                    for messaggio in guadagna_xp(membro, quota):
                        membro.msg(messaggio)

        # il corpo va catturato PRIMA di un eventuale swap di puppet:
        # DefaultCharacter.at_post_unpuppet() azzera self.location non
        # appena la sessione smette di controllare questo NPC (lo tratta
        # come un personaggio che va OOC), quindi dopo il RETURN
        # automatico self.location sarebbe None.
        luogo_morte = self.location

        if self.db.yithian_originale:
            from world.esperienza import perdi_xp_morte
            from world.yithian import PENALITA_XP_MORTE_YITHIAN

            yithiano = self.db.yithian_originale
            sessioni = self.sessions.get()
            if sessioni and self.account:
                self.account.puppet_object(sessioni[0], yithiano)
            self.locks.add("puppet:false()")
            self.db.yithian_originale = None
            yithiano.db.mente_altrove = None
            messaggio_xp = perdi_xp_morte(yithiano, moltiplicatore=PENALITA_XP_MORTE_YITHIAN)
            yithiano.msg(orrore(T("Il corpo che possedevi muore! La tua mente torna di scatto al tuo corpo Yithiano.",
                                  "The body you possessed dies! Your mind snaps back to your Yithian body.")))
            if messaggio_xp:
                yithiano.msg(messaggio_xp)

        from world.combat import crea_cadavere
        # Audit del 15 dicembre 2026 (CMB-26): senza contenuto_da, cio' che
        # il PNG portava (dato con GIVE, o l'arma ripresa da terra) tornava
        # alla propria `home` (il Limbo) quando il PNG veniva cancellato.
        cadavere = crea_cadavere(self, contenuto_da=self, location=luogo_morte)
        if luogo_morte:
            luogo_morte.msg_contents(T("{chi} si accascia senza vita.", "{chi} collapses, lifeless."),
                                     mapping={"chi": self}, exclude=[])
        # Audit del 15 dicembre 2026 (ECO-17): i mostri lasciano oro. Con
        # AUTOSAC il cadavere sparisce subito: l'oro va allora dritto a chi
        # ha ucciso, come con AUTOGOLD.
        if not evocato:
            from world.mostri import lascia_oro_mostro
            autosac = uccisore is not None and getattr(getattr(uccisore, "db", None), "autosac", False)
            lascia_oro_mostro(self, uccisore, None if autosac else cadavere)
        # Fase K, ventisettesima tornata: AUTOSAC (helps/autokill.txt,
        # gia' tracciato come toggle in world/pk.py ma dichiarato inerte
        # finche' non esisteva un vero sistema WORSHIP a cui agganciarlo).
        if uccisore is not None and getattr(uccisore, "db", None) and uccisore.db.autosac:
            from world.worship import sacrifica_automatico_cadavere
            sacrifica_automatico_cadavere(uccisore, cadavere)
        self.delete()
