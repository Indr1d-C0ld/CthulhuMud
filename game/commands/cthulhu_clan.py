"""
Comando CLAN (Fase G, settima tornata; completato nella ventiseiesima
tornata). Appartenenza e ruoli nelle Societies/Clan. Vedi
world/societies.py per la logica, le citazioni della fonte, e la nota
su cosa e' stato deliberatamente lasciato fuori scope (l'intera suite
di governance/economia di clan, e la fondazione/potenziamento
self-service, infedele alla fonte).
"""

from evennia.commands.default.muxcommand import MuxCommand

from world.lingua import T, unisci

from world.societies import (
    SOCIETA, nome_societa, NOMI_RANGO, SCALA_RANGHI,
    RANGO_INVITATO, RANGO_MEMBRO, RANGO_CONSIGLIO, RANGO_LEADER,
    ha_rango, rango_in, societa_di, unisciti, lascia, leader_reale, membri_di,
)


_SCONOSCIUTO = T("sconosciuto", "unknown")
_INATTIVO = T("attualmente inattivo", "currently inactive")


def _nomi_societa(dati):
    """Il nome di una societa' in minuscolo, in tutte le lingue che ha
    (world/societies.py puo' darlo come str o come T bilingue)."""
    nome = dati["nome"]
    if hasattr(nome, "per"):
        return sorted({nome.per("it").lower(), nome.per("en").lower()})
    return [str(nome).lower()]


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): l'appartenenza
# a piu' societa' insieme e' confermata dalla fonte originale; la
# fondazione di un clan e i suoi potenziamenti (nell'originale approvati
# dallo staff Immortal) sono descritti in world/societies.py.
class CmdClan(MuxCommand):
    """
    gestisci l'appartenenza e il ruolo nelle societa'/clan

    Uso:
      clan
      clan list
      clan info <societa>
      clan members <societa>
      clan research <personaggio>
      clan tell <societa> <messaggio>
      clan invite <personaggio> <societa>    (richiede rango consiglio+)
      clan join <societa>                    (accetta un invito)
      clan promote <personaggio> <societa>   (richiede rango leader)
      clan demote <personaggio> <societa>    (richiede rango leader)
      clan expel <personaggio> <societa>     (richiede rango leader)
      clan handover <personaggio> <societa>  (il leader passa la guida)
      clan leave <societa>                   (anche: rifiuta un invito)

    Un invito diventa appartenenza solo quando l'invitato lo accetta con
    CLAN JOIN. Il leader promuove fino a membro del consiglio; la guida
    si passa con CLAN HANDOVER (il vecchio leader diventa membro del
    consiglio). Non si degrada ne' si espelle chi ha un rango pari o
    superiore al proprio, e il leader non puo' lasciare la societa'
    finche' ci sono altri membri: prima passa la guida.

    Un personaggio puo' appartenere a piu' societa' contemporaneamente.
    Fondare un nuovo clan o acquistarne i potenziamenti non e' un comando
    in gioco: richiede l'approvazione dello staff Immortal.
    """

    help_en = """
    manage membership and rank in societies/clans

    Usage:
      clan
      clan list
      clan info <society>
      clan members <society>
      clan research <character>
      clan tell <society> <message>
      clan invite <character> <society>    (needs council rank or higher)
      clan join <society>                  (accept an invitation)
      clan promote <character> <society>   (needs leader rank)
      clan demote <character> <society>    (needs leader rank)
      clan expel <character> <society>     (needs leader rank)
      clan handover <character> <society>  (the leader hands over)
      clan leave <society>                 (also: decline an invitation)

    An invitation becomes membership only when the invited character
    accepts it with CLAN JOIN. The leader promotes up to council member;
    leadership is handed over with CLAN HANDOVER (the old leader becomes
    a council member). Nobody can demote or expel someone of equal or
    higher rank, and the leader cannot leave the society while it has
    other members: hand over leadership first.

    A character can belong to several societies at once. Founding a new
    clan or buying its upgrades is not an in-game command: it requires
    the approval of the Immortal staff.
    """

    key = "clan"
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        parti = self.args.strip().split(None, 1) if self.args else []
        sotto = parti[0].lower() if parti else ""
        resto = parti[1] if len(parti) > 1 else ""

        if not sotto:
            self._mio_stato(caller)
        elif sotto == "list":
            self._lista(caller)
        elif sotto == "info":
            self._info(caller, resto)
        elif sotto == "members":
            self._members(caller, resto)
        elif sotto == "research":
            self._research(caller, resto)
        elif sotto == "tell":
            self._tell(caller, resto)
        elif sotto == "invite":
            self._invita(caller, resto)
        elif sotto == "join":
            self._accetta(caller, resto)
        elif sotto == "handover":
            self._passa_guida(caller, resto)
        elif sotto == "promote":
            self._promuovi(caller, resto)
        elif sotto == "demote":
            self._degrada(caller, resto)
        elif sotto == "expel":
            self._espelli(caller, resto)
        elif sotto == "leave":
            self._lascia(caller, resto)
        elif sotto == "induct" and caller.check_permstring("Builder"):
            self._induct(caller, resto)
        else:
            caller.msg(T(
                "Uso: clan | clan list | clan info/members <societa> | clan research <personaggio> | "
                "clan tell <societa> <messaggio> | clan invite/promote/demote/expel/handover <personaggio> <societa> | "
                "clan join/leave <societa>",
                "Usage: clan | clan list | clan info/members <society> | clan research <character> | "
                "clan tell <society> <message> | clan invite/promote/demote/expel/handover <character> <society> | "
                "clan join/leave <society>",
            ))

    def _mio_stato(self, caller):
        ranghi = societa_di(caller)
        if not ranghi:
            caller.msg(T("Non fai parte di nessuna societa'/clan.", "You are not in any society/clan."))
            return
        righe = [T("Fai parte di:", "You belong to:")]
        for sid, rango in ranghi.items():
            righe.append(unisci("", ["  ", nome_societa(sid), " - ", NOMI_RANGO.get(rango, _SCONOSCIUTO)]))
        caller.msg(unisci("\n", righe))

    def _lista(self, caller):
        righe = [T("Societa'/clan pubblici conosciuti:", "Known public societies/clans:")]
        for sid, dati in SOCIETA.items():
            reale = leader_reale(sid)
            leader = reale.key if reale else (dati["leader"] or _INATTIVO)
            righe.append(T("  {societa} - guidato da {leader}", "  {societa} - led by {leader}").format(
                societa=dati["nome"], leader=leader))
        righe.append("")
        righe.append(T("(Esistono anche clan segreti, non elencati pubblicamente.)",
                       "(Secret clans also exist, not publicly listed.)"))
        caller.msg(unisci("\n", righe))

    def _info(self, caller, nome):
        sid = self._trova(nome)
        if not sid:
            caller.msg(T("Societa' sconosciuta.", "Unknown society."))
            return
        dati = SOCIETA[sid]
        reale = leader_reale(sid)
        leader = reale.key if reale else (dati["leader"] or _INATTIVO)
        caller.msg(T("|w{nome}|n\n\n{descrizione}\n\nGuidato da: {leader}",
                     "|w{nome}|n\n\n{descrizione}\n\nLed by: {leader}").format(
            nome=dati["nome"], descrizione=dati["descrizione"], leader=leader))

    def _members(self, caller, nome):
        sid = self._trova(nome)
        if not sid:
            caller.msg(T("Uso: clan members <societa>", "Usage: clan members <society>"))
            return
        membri = membri_di(sid)
        if not membri:
            caller.msg(T("{societa} non ha ancora membri registrati in gioco.",
                         "{societa} has no members registered in the game yet.").format(
                societa=nome_societa(sid)))
            return
        righe = [T("Membri di {societa}:", "Members of {societa}:").format(societa=nome_societa(sid))]
        for m in sorted(membri, key=lambda p: -rango_in(p, sid)):
            righe.append(unisci("", ["  ", m.key, " - ", NOMI_RANGO.get(rango_in(m, sid), "?")]))
        caller.msg(unisci("\n", righe))

    def _research(self, caller, nome):
        if not nome.strip():
            caller.msg(T("Uso: clan research <personaggio>", "Usage: clan research <character>"))
            return
        bersaglio = caller.search(nome.strip(), quiet=True, global_search=True)
        bersaglio = bersaglio[0] if bersaglio else None
        if not bersaglio:
            caller.msg(T("Non trovi '{nome}'.", "You can't find '{nome}'.").format(nome=nome.strip()))
            return
        ranghi = societa_di(bersaglio)
        if not ranghi:
            caller.msg(T("{nome} non risulta far parte di nessuna societa' pubblica conosciuta.",
                         "{nome} does not appear to belong to any known public society.").format(
                nome=bersaglio.key))
            return
        righe = [T("{nome} fa parte di:", "{nome} belongs to:").format(nome=bersaglio.key)]
        for sid, rango in ranghi.items():
            righe.append(unisci("", ["  ", nome_societa(sid), " - ", NOMI_RANGO.get(rango, _SCONOSCIUTO)]))
        caller.msg(unisci("\n", righe))

    def _tell(self, caller, resto):
        parti = resto.split(None, 1) if resto else []
        if len(parti) != 2:
            caller.msg(T("Uso: clan tell <societa> <messaggio>", "Usage: clan tell <society> <message>"))
            return
        sid = self._trova(parti[0])
        if not sid or not ha_rango(caller, sid, RANGO_MEMBRO):
            caller.msg(T("Non fai parte di quella societa'.", "You are not a member of that society."))
            return
        messaggio = parti[1]
        destinatari = [m for m in membri_di(sid) if m.sessions.count() > 0]
        # il nome della societa' arriva nella lingua di ciascun membro;
        # cio' che scrive il giocatore no
        riga = unisci("", ["|c[", nome_societa(sid), "] ", caller.key, ": ", messaggio, "|n"])
        for m in destinatari:
            m.msg(riga)
        if caller not in destinatari:
            caller.msg(riga)

    def _trova(self, nome):
        nome = nome.strip().lower()
        # Audit del 15 dicembre 2026 (ECO-8): la stringa vuota «compare»
        # in ogni nome, e CLAN LEAVE senza argomento agiva sulla prima
        # societa' dell'elenco.
        if not nome:
            return None
        if nome in SOCIETA:
            return nome
        for sid, dati in SOCIETA.items():
            for nome_soc in _nomi_societa(dati):
                if nome == nome_soc or nome in nome_soc:
                    return sid
        # ricerca piu' permissiva: tutte le parole della query compaiono
        # nell'id interno o nel nome (italiano o inglese), in qualunque ordine
        parole = nome.replace("_", " ").split()
        for sid, dati in SOCIETA.items():
            bersaglio = " ".join([sid.replace("_", " ")] + _nomi_societa(dati))
            if all(parola in bersaglio for parola in parole):
                return sid
        return None

    def _invita(self, caller, resto):
        parti = resto.rsplit(None, 1) if resto else []
        if len(parti) != 2:
            caller.msg(T("Uso: clan invite <personaggio> <societa>", "Usage: clan invite <character> <society>"))
            return
        sid = self._trova(parti[1])
        if not sid:
            caller.msg(T("Societa' sconosciuta.", "Unknown society."))
            return
        if not ha_rango(caller, sid, RANGO_CONSIGLIO):
            caller.msg(T("Solo un membro del consiglio o il leader possono invitare.",
                         "Only a council member or the leader can invite."))
            return
        bersaglio = caller.search(parti[0], quiet=True, global_search=True)
        bersaglio = bersaglio[0] if bersaglio else None
        if not bersaglio:
            caller.msg(T("Non trovi '{nome}'.", "You can't find '{nome}'.").format(nome=parti[0]))
            return
        # Analisi del 13 dicembre 2026: la ricerca accettava qualunque
        # oggetto, stanze comprese, e l'invito sovrascriveva il rango
        # attuale senza guardarlo. Un consigliere poteva cosi' riportare a
        # "invitato" il leader o un altro consigliere.
        if not bersaglio.is_typeclass("typeclasses.characters.Character", exact=False):
            caller.msg(T("Si possono invitare solo personaggi giocanti.", "Only player characters can be invited."))
            return
        inviti = dict(bersaglio.db.inviti_societa or {})
        if rango_in(bersaglio, sid) >= RANGO_INVITATO or sid in inviti:
            caller.msg(T("{nome} fa gia' parte di {societa}, o e' gia' stato/a invitato/a.",
                         "{nome} already belongs to {societa}, or has already been invited.").format(
                nome=bersaglio.key, societa=nome_societa(sid)))
            return
        # Audit del 15 dicembre 2026 (ECO-8): l'invito assegnava subito un
        # rango, senza il consenso dell'invitato. Ora resta un invito
        # (db.inviti_societa) finche' l'invitato non scrive CLAN JOIN.
        inviti[sid] = caller.key
        bersaglio.db.inviti_societa = inviti
        caller.msg(T("Inviti {nome} a {societa}.", "You invite {nome} to {societa}.").format(
            nome=bersaglio.key, societa=nome_societa(sid)))
        bersaglio.msg(T("{nome} ti invita a unirti a {societa}: accetta con CLAN JOIN, rifiuta con CLAN LEAVE.",
                        "{nome} invites you to join {societa}: accept with CLAN JOIN, decline with CLAN LEAVE.").format(
            nome=caller.key, societa=nome_societa(sid)))

    def _accetta(self, caller, nome):
        """CLAN JOIN <societa>: accetta un invito ricevuto."""
        sid = self._trova(nome)
        if not sid:
            caller.msg(T("Uso: clan join <societa>", "Usage: clan join <society>"))
            return
        inviti = dict(caller.db.inviti_societa or {})
        # un vecchio invito salvato come rango «invitato» vale come invito
        if sid not in inviti and rango_in(caller, sid) != RANGO_INVITATO:
            if rango_in(caller, sid) > RANGO_INVITATO:
                caller.msg(T("Fai gia' parte di {societa}.", "You already belong to {societa}.").format(
                    societa=nome_societa(sid)))
            else:
                caller.msg(T("Nessuno ti ha invitato/a in {societa}.", "Nobody has invited you to {societa}.").format(
                    societa=nome_societa(sid)))
            return
        inviti.pop(sid, None)
        caller.db.inviti_societa = inviti
        ok, messaggio = unisciti(caller, sid, rango=RANGO_MEMBRO)
        caller.msg(messaggio)

    def _passa_guida(self, caller, resto):
        """CLAN HANDOVER <personaggio> <societa>: il leader passa la guida
        a un altro membro e diventa membro del consiglio. Audit del 15
        dicembre 2026 (ECO-8): prima si promuoveva chiunque a leader, e un
        clan finiva con due leader (o nessuno)."""
        parti = resto.rsplit(None, 1) if resto else []
        if len(parti) != 2:
            caller.msg(T("Uso: clan handover <personaggio> <societa>", "Usage: clan handover <character> <society>"))
            return
        sid = self._trova(parti[1])
        if not sid:
            caller.msg(T("Societa' sconosciuta.", "Unknown society."))
            return
        if not ha_rango(caller, sid, RANGO_LEADER):
            caller.msg(T("Solo il leader puo' passare la guida.", "Only the leader can hand over leadership."))
            return
        bersaglio = self._membro(caller, parti[0], sid)
        if not bersaglio:
            return
        if bersaglio is caller:
            caller.msg(T("Sei gia' tu il leader.", "You are already the leader."))
            return
        if rango_in(bersaglio, sid) < RANGO_MEMBRO:
            caller.msg(T("{nome} deve prima diventare membro.", "{nome} must become a member first.").format(
                nome=bersaglio.key))
            return
        unisciti(bersaglio, sid, rango=RANGO_LEADER)
        unisciti(caller, sid, rango=RANGO_CONSIGLIO)
        caller.msg(T("Passi la guida di {societa} a {nome}: ora sei membro del consiglio.",
                     "You hand over the leadership of {societa} to {nome}: you are now a council member.").format(
            nome=bersaglio.key, societa=nome_societa(sid)))
        bersaglio.msg(T("{nome} ti passa la guida di {societa}: ora sei il leader.",
                        "{nome} hands over the leadership of {societa} to you: you are now the leader.").format(
            nome=caller.key, societa=nome_societa(sid)))

    def _membro(self, caller, nome, sid):
        """Il personaggio `nome`, se fa parte della societa'; altrimenti
        avvisa e ritorna None."""
        bersaglio = caller.search(nome, quiet=True, global_search=True)
        bersaglio = bersaglio[0] if bersaglio else None
        if not bersaglio or rango_in(bersaglio, sid) <= 0:
            caller.msg(T("Quel personaggio non fa parte di quella societa'.", "That character is not a member of that society."))
            return None
        return bersaglio

    def _sotto_di_me(self, caller, bersaglio, sid):
        """Vero se `bersaglio` ha un rango inferiore a quello di chi agisce
        (che non sia se stesso); altrimenti avvisa. Audit del 15 dicembre
        2026 (ECO-8): demote ed expel valevano anche su se stessi e su un
        altro leader."""
        if bersaglio is caller:
            caller.msg(T("Non puoi farlo su te stesso/a: per uscire usa CLAN LEAVE.",
                         "You cannot do that to yourself: to leave, use CLAN LEAVE."))
            return False
        if rango_in(bersaglio, sid) >= rango_in(caller, sid):
            caller.msg(T("{nome} ha un rango pari o superiore al tuo.", "{nome} has a rank equal to or higher than yours.").format(
                nome=bersaglio.key))
            return False
        return True

    def _promuovi(self, caller, resto):
        parti = resto.rsplit(None, 1) if resto else []
        if len(parti) != 2:
            caller.msg(T("Uso: clan promote <personaggio> <societa>", "Usage: clan promote <character> <society>"))
            return
        sid = self._trova(parti[1])
        if not sid:
            caller.msg(T("Societa' sconosciuta.", "Unknown society."))
            return
        if not ha_rango(caller, sid, RANGO_LEADER):
            caller.msg(T("Solo il leader puo' promuovere.", "Only the leader can promote."))
            return
        bersaglio = self._membro(caller, parti[0], sid)
        if not bersaglio:
            return
        rango_attuale = rango_in(bersaglio, sid)
        indice = SCALA_RANGHI.index(rango_attuale) if rango_attuale in SCALA_RANGHI else -1
        # Audit del 15 dicembre 2026 (ECO-8): la promozione arriva fino al
        # consiglio; la guida si passa con CLAN HANDOVER.
        if indice + 1 >= SCALA_RANGHI.index(RANGO_LEADER):
            caller.msg(T("{nome} e' gia' al rango piu' alto che puoi dare: per passare la guida usa CLAN HANDOVER.",
                         "{nome} already has the highest rank you can grant: to hand over leadership use CLAN HANDOVER.").format(
                nome=bersaglio.key))
            return
        nuovo_rango = SCALA_RANGHI[indice + 1]
        unisciti(bersaglio, sid, rango=nuovo_rango)
        caller.msg(T("Promuovi {nome} a {rango}.", "You promote {nome} to {rango}.").format(
            nome=bersaglio.key, rango=NOMI_RANGO[nuovo_rango]))
        bersaglio.msg(T("{nome} ti promuove a {rango} in {societa}.",
                        "{nome} promotes you to {rango} in {societa}.").format(
            nome=caller.key, rango=NOMI_RANGO[nuovo_rango], societa=nome_societa(sid)))

    def _degrada(self, caller, resto):
        parti = resto.rsplit(None, 1) if resto else []
        if len(parti) != 2:
            caller.msg(T("Uso: clan demote <personaggio> <societa>", "Usage: clan demote <character> <society>"))
            return
        sid = self._trova(parti[1])
        if not sid:
            caller.msg(T("Societa' sconosciuta.", "Unknown society."))
            return
        if not ha_rango(caller, sid, RANGO_LEADER):
            caller.msg(T("Solo il leader puo' degradare.", "Only the leader can demote."))
            return
        bersaglio = self._membro(caller, parti[0], sid)
        if not bersaglio or not self._sotto_di_me(caller, bersaglio, sid):
            return
        rango_attuale = rango_in(bersaglio, sid)
        indice = SCALA_RANGHI.index(rango_attuale) if rango_attuale in SCALA_RANGHI else 0
        if indice <= 0:
            lascia(bersaglio, sid)
            self._msg_espulsione(caller, bersaglio, sid)
            return
        nuovo_rango = SCALA_RANGHI[indice - 1]
        unisciti(bersaglio, sid, rango=nuovo_rango)
        caller.msg(T("Degradi {nome} a {rango} in {societa}.", "You demote {nome} to {rango} in {societa}.").format(
            nome=bersaglio.key, rango=NOMI_RANGO[nuovo_rango], societa=nome_societa(sid)))
        bersaglio.msg(T("{nome} ti degrada a {rango} in {societa}.",
                        "{nome} demotes you to {rango} in {societa}.").format(
            nome=caller.key, rango=NOMI_RANGO[nuovo_rango], societa=nome_societa(sid)))

    @staticmethod
    def _msg_espulsione(caller, bersaglio, sid):
        caller.msg(T("Espelli {nome} da {societa}.", "You expel {nome} from {societa}.").format(
            nome=bersaglio.key, societa=nome_societa(sid)))
        bersaglio.msg(T("{nome} ti espelle da {societa}.", "{nome} expels you from {societa}.").format(
            nome=caller.key, societa=nome_societa(sid)))

    def _espelli(self, caller, resto):
        # helps/societies.txt: SOCIETY EXPEL <character> <sid> - prima
        # esisteva solo come effetto collaterale di demote ripetuto.
        parti = resto.rsplit(None, 1) if resto else []
        if len(parti) != 2:
            caller.msg(T("Uso: clan expel <personaggio> <societa>", "Usage: clan expel <character> <society>"))
            return
        sid = self._trova(parti[1])
        if not sid:
            caller.msg(T("Societa' sconosciuta.", "Unknown society."))
            return
        if not ha_rango(caller, sid, RANGO_LEADER):
            caller.msg(T("Solo il leader puo' espellere.", "Only the leader can expel."))
            return
        bersaglio = self._membro(caller, parti[0], sid)
        if not bersaglio or not self._sotto_di_me(caller, bersaglio, sid):
            return
        lascia(bersaglio, sid)
        self._msg_espulsione(caller, bersaglio, sid)

    def _lascia(self, caller, nome):
        sid = self._trova(nome)
        if not sid:
            caller.msg(T("Uso: clan leave <societa>", "Usage: clan leave <society>"))
            return
        inviti = dict(caller.db.inviti_societa or {})
        if sid in inviti and rango_in(caller, sid) <= 0:
            inviti.pop(sid)
            caller.db.inviti_societa = inviti
            caller.msg(T("Rifiuti l'invito in {societa}.", "You decline the invitation to {societa}.").format(
                societa=nome_societa(sid)))
            return
        # Audit del 15 dicembre 2026 (ECO-8): un leader che se ne andava
        # lasciava il clan senza guida (nessuno poteva piu' promuovere ne'
        # invitare senza lo staff).
        altri = [m for m in membri_di(sid) if m is not caller]
        if (rango_in(caller, sid) >= RANGO_LEADER and altri
                and not any(rango_in(m, sid) >= RANGO_LEADER for m in altri)):
            caller.msg(T("Sei il leader: prima di lasciare {societa} passa la guida con CLAN HANDOVER.",
                         "You are the leader: before leaving {societa} hand over leadership with CLAN HANDOVER.").format(
                societa=nome_societa(sid)))
            return
        ok, messaggio = lascia(caller, sid)
        caller.msg(messaggio)

    def _induct(self, caller, resto):
        """(staff) CLAN INDUCT <personaggio> <societa> [rango] - onboarding
        in gioco del primo membro/leader di un clan gia' approvato fuori
        gioco dallo staff (helps/societies_newclans.txt): prima l'unico
        modo era chiamare unisciti() manualmente via @py."""
        parti = resto.split() if resto else []
        if len(parti) not in (2, 3):
            caller.msg(T("Uso: clan induct <personaggio> <societa> [invited||member||council||leader]",
                         "Usage: clan induct <character> <society> [invited||member||council||leader]"))
            return
        bersaglio = caller.search(parti[0], quiet=True, global_search=True)
        bersaglio = bersaglio[0] if bersaglio else None
        if not bersaglio:
            caller.msg(T("Non trovi '{nome}'.", "You can't find '{nome}'.").format(nome=parti[0]))
            return
        sid = self._trova(parti[1])
        if not sid:
            caller.msg(T("Societa' sconosciuta.", "Unknown society."))
            return
        mappa_rango = {
            "invited": RANGO_INVITATO, "invitato": RANGO_INVITATO,
            "member": RANGO_MEMBRO, "membro": RANGO_MEMBRO,
            "council": RANGO_CONSIGLIO, "consiglio": RANGO_CONSIGLIO,
            "leader": RANGO_LEADER,
        }
        rango = RANGO_MEMBRO
        if len(parti) == 3:
            rango = mappa_rango.get(parti[2].lower())
            if not rango:
                caller.msg(T("Rango sconosciuto: usa invited/member/council/leader.",
                             "Unknown rank: use invited/member/council/leader."))
                return
        unisciti(bersaglio, sid, rango=rango)
        caller.msg(T("{nome} e' ora {rango} di {societa}.", "{nome} is now {rango} of {societa}.").format(
            nome=bersaglio.key, rango=NOMI_RANGO[rango], societa=nome_societa(sid)))
        bersaglio.msg(T("|gSei stato/a accolto/a in {societa} come {rango}.|n",
                        "|gYou have been inducted into {societa} as {rango}.|n").format(
            societa=nome_societa(sid), rango=NOMI_RANGO[rango]))
