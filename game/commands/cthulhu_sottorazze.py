"""
Comandi delle sottorazze permanenti (Fase G, ottava tornata): LICH,
VAMPIRE, WERE, LINEAGE, e il comando di staff SUBRACE per concederle (
vedi world/sottorazze.py per la logica e le citazioni della fonte
originale - in particolare il perche' non esiste un modo per un
giocatore di diventare una sottorazza da solo).
"""

import random

from evennia.commands.default.muxcommand import MuxCommand
from world.colori import orrore, pericolo
from world.lingua import N, T, imposta_bilingue, unisci

PROBABILITA_FUGA_GROWL = 40  # non specificato dalla fonte
# Audit del 15 dicembre 2026 (CMB-12, CMB-33): GROWL, MESMERIZE e MAJESTY
# erano gratuiti e ripetibili all'infinito. Costi minimi (scelta di design,
# la fonte non da' cifre):
COSTO_LUMEN_GROWL = 5        # lumen per ogni WERE GROWL
COSTO_SANGUE_MESMERIZE = 5   # sangue per ogni VAMPIRE MESMERIZE
SANGUE_MINIMO_MAESTA = 5     # sangue minimo da spendere in VAMPIRE MAJESTY

from world.sottorazze import (
    NOMI_SOTTORAZZA, diventa_sottorazza, induce, moltiplicatore_generazione,
    spendi_pool, applica_buff_temporaneo, fase_lunare, luna_piena, lineage_di,
    guadagna_pool, vittima_vulnerabile_a_drenaggio, probabilita_dominate,
    were_puo_trasformarsi_a_volonta, tenta_bite, accetta_induzione,
)

# Audit del 15 dicembre 2026 (CMB-4): "lich enhance 0", "were regen 0" e
# simili davano il potenziamento senza spendere nulla.
SPESA_MINIMA = T("Devi spendere almeno 1.", "You must spend at least 1.")


def _quantita(testo):
    """La quantita' scritta dal giocatore, o None. Audit del 15 dicembre
    2026 (CMB-17): `isdigit()` vale anche per «²», che poi `int()` rifiuta
    con un traceback; world/numeri.py accetta solo le cifre 0-9."""
    from world.numeri import intero
    return intero(testo or "", massimo=10 ** 6)


def _azzera_se_senza_script(personaggio, campo):
    """Un flag rimasto vero senza il suo script di scadenza (dati salvati
    prima della correzione CMB-25) non deve diventare il "valore di prima"
    da ripristinare, o resterebbe vero per sempre."""
    if not [s for s in personaggio.scripts.get(f"buff_{campo}") if s.is_active]:
        setattr(personaggio.db, campo, 0)


def _spaventabile(presente, caller):
    """Un PNG che GROWL e MAJESTY possono spaventare. Audit del 15 dicembre
    2026 (CMB-12): GROWL cacciava via istruttori e mercanti intoccabili, che
    poi non tornavano piu' al loro posto. Ora solo creature ostili, non
    intoccabili, non di guardia (sentinella) e piu' deboli di chi ringhia."""
    from world.esperienza import livello_effettivo
    from world.pk import e_intoccabile
    return (
        presente is not caller
        and presente.is_typeclass("typeclasses.npcs.NPC", exact=False)
        and getattr(presente, "vivo", False)
        and not e_intoccabile(presente)
        and not presente.db.sentinella
        and presente.db.ostile
        and livello_effettivo(presente) < livello_effettivo(caller)
    )


class CmdSubrace(MuxCommand):
    """
    (staff) concede una sottorazza permanente a un personaggio

    Uso:
      subrace <personaggio> <lich/vampire/were>

    Nessuna pagina della fonte originale descrive un rituale o una
    quest per diventare la PRIMA volta membro di una sottorazza: qui e'
    un'azione riservata allo staff (i giocatori poi si espandono da
    soli con LICH BESTOW / VAMPIRE EMBRACE / WERE BITE).
    """

    help_en = """
    (staff) grant a permanent subrace to a character

    Usage:
      subrace <character> <lich/vampire/were>

    No page of the original source describes a ritual or a quest for
    becoming a member of a subrace for the FIRST time: here it is an
    action reserved to the staff (players then spread on their own
    with LICH BESTOW / VAMPIRE EMBRACE / WERE BITE).
    """

    key = "subrace"
    locks = "cmd:perm(Builder)"

    def func(self):
        caller = self.caller
        parti = self.args.split(None, 1) if self.args else []
        if len(parti) != 2 or parti[1].lower() not in NOMI_SOTTORAZZA:
            caller.msg(T("Uso: subrace <personaggio> <lich||vampire||were>",
                         "Usage: subrace <character> <lich||vampire||were>"))
            return
        bersaglio = caller.search(parti[0])
        if not bersaglio:
            return
        ok, messaggio = diventa_sottorazza(bersaglio, parti[1].lower())
        caller.msg(messaggio)
        if ok:
            bersaglio.msg(
                orrore(
                    T("Sei diventato/a {sottorazza}: un cambiamento "
                      "permanente, senza ritorno.",
                      "You have become a {sottorazza}: a permanent "
                      "change, with no way back.").format(sottorazza=NOMI_SOTTORAZZA[parti[1].lower()])
                )
            )


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): portata
# dell'elenco confermata dalla fonte originale (helps/lineage.txt).
class CmdLineage(MuxCommand):
    """
    mostra razza, sottorazza, generazione e ascendenza di tutti i connessi

    Uso:
      lineage

    Mostra TUTTI i personaggi attualmente connessi, non solo chi e'
    nella tua stanza. Chi ha attivato PRIVACY non compare nell'elenco di
    nessun altro.
    """

    help_en = """
    show the race, subrace, generation and ancestry of everyone connected

    Usage:
      lineage

    It shows ALL the characters currently connected, not only those in
    your room. Whoever has turned on PRIVACY does not appear in anyone
    else's list.
    """

    key = "lineage"
    locks = "cmd:all()"
    arg_regex = r"$"

    def func(self):
        caller = self.caller
        from evennia.objects.models import ObjectDB
        personaggi = [
            o for o in ObjectDB.objects.filter(db_typeclass_path="typeclasses.characters.Character")
            if o.sessions.count() > 0 and not o.db.privacy_lineage
        ]
        if not personaggi:
            caller.msg(T("Non c'e' nessuno da mostrare al momento.", "There is no one to show right now."))
            return
        righe = [T("|wLignaggio dei personaggi connessi:|n", "|wLineage of the connected characters:|n")]
        righe += ["  " + lineage_di(p) for p in personaggi]
        caller.msg("\n".join(righe))


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): comando
# confermato dalla fonte originale (helps/lineage.txt).
class CmdPrivacy(MuxCommand):
    """
    alterna se compari nell'elenco di LINEAGE altrui

    Uso:
      privacy

    Se non vuoi che razza, sottorazza, generazione e ascendenza siano
    mostrate agli altri con LINEAGE, usa PRIVACY per nasconderle; usalo
    di nuovo per tornare visibile.
    """

    help_en = """
    toggle whether you appear in other people's LINEAGE list

    Usage:
      privacy

    If you don't want your race, subrace, generation and ancestry shown
    to others through LINEAGE, use PRIVACY to hide them; use it again to
    become visible.
    """

    key = "privacy"
    locks = "cmd:all()"
    arg_regex = r"$"

    def func(self):
        caller = self.caller
        caller.db.privacy_lineage = not caller.db.privacy_lineage
        stato = T("attiva", "on") if caller.db.privacy_lineage else T("disattivata", "off")
        comparirai = (T("non comparirai", "you won't appear") if caller.db.privacy_lineage
                      else T("comparirai", "you will appear"))
        caller.msg(T("Privacy ora {stato}: {comparirai} in LINEAGE.",
                     "Privacy now {stato}: {comparirai} in LINEAGE.").format(stato=stato, comparirai=comparirai))


class CmdLich(MuxCommand):
    """
    comandi del Lich

    Uso:
      lich
      lich touch <vittima>
      lich dominate <npc>
      lich empower <quantita>
      lich strike <vittima> <quantita>
      lich enhance <quantita>
      lich bestow <vittima>
      lich accept

    BESTOW offre il tuo lignaggio a un altro Lich presente, solo se lo
    avvicina alla 1a generazione: diventa effettivo quando lui/lei lo
    accetta con LICH ACCEPT (entro due minuti).
    """

    help_en = """
    Lich commands

    Usage:
      lich
      lich touch <victim>
      lich dominate <npc>
      lich empower <amount>
      lich strike <victim> <amount>
      lich enhance <amount>
      lich bestow <victim>
      lich accept

    BESTOW offers your lineage to another Lich in the room, only if it
    brings them closer to the 1st generation: it takes effect when they
    accept it with LICH ACCEPT (within two minutes).
    """

    key = "lich"
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        if caller.db.sottorazza != "lich":
            caller.msg(T("Non sei un Lich.", "You are not a Lich."))
            return
        parti = self.args.split(None, 1) if self.args else []
        if not parti:
            caller.msg(
                T("Sei un Lich di generazione {generazione}. "
                  "Potere: {pool}.\n"
                  "Uso: lich touch/dominate/empower/strike/enhance/bestow ...",
                  "You are a Lich of generation {generazione}. "
                  "Power: {pool}.\n"
                  "Usage: lich touch/dominate/empower/strike/enhance/bestow ...").format(
                    generazione=caller.db.generazione, pool=caller.db.pool_sottorazza or 0)
            )
            return
        sotto, resto = parti[0].lower(), (parti[1] if len(parti) > 1 else "")

        if sotto == "touch":
            self._touch(caller, resto)
        elif sotto == "dominate":
            self._dominate(caller, resto)
        elif sotto == "empower":
            self._empower(caller, resto)
        elif sotto == "strike":
            self._strike(caller, resto)
        elif sotto == "enhance":
            self._enhance(caller, resto)
        elif sotto == "bestow":
            self._bestow(caller, resto)
        elif sotto in ("accept", "accetta"):
            caller.msg(accetta_induzione(caller, "lich")[1])
        else:
            caller.msg(T("Sottocomando sconosciuto.", "Unknown subcommand."))

    def _touch(self, caller, nome):
        vittima = caller.search(nome, quiet=True)
        vittima = vittima[0] if vittima else None
        if not vittima:
            caller.msg(T("Non vedi '{nome}' qui.", "You don't see '{nome}' here.").format(nome=nome))
            return
        # Audit del 15 dicembre 2026 (CMB-3): drenare il mana di chi dorme
        # e' un'aggressione, e non consultava le regole PK (un newbie
        # addormentato si poteva svuotare).
        from world.pk import aggredisci
        if not aggredisci(caller, vittima):
            return
        if vittima.db.sottorazza in ("lich", "vampire"):
            caller.msg(T("{vittima} e' gia' non-morto/a: non ha mana da offrirti in questo modo.",
                         "{vittima} is already undead: it has no mana to offer you this way.").format(vittima=N(vittima)))
            return
        if not vittima_vulnerabile_a_drenaggio(vittima):
            caller.msg(T("{vittima} e' sveglio/a: puoi drenare mana solo da una vittima addormentata.",
                         "{vittima} is awake: you can only drain mana from a sleeping victim.").format(vittima=N(vittima)))
            return
        mana = vittima.db.mana or 0
        if mana <= 0:
            caller.msg(T("{vittima} non ha mana da offrire.", "{vittima} has no mana to offer.").format(vittima=N(vittima)))
            return
        drenato = min(mana, int(10 * moltiplicatore_generazione(caller)))
        vittima.db.mana = mana - drenato
        guadagno = guadagna_pool(caller, drenato)
        caller.msg(T("Drenati {drenato} mana da {vittima} (potere ora {pool}, +{guadagno}).",
                     "You drain {drenato} mana from {vittima} (power now {pool}, +{guadagno}).").format(
            drenato=drenato, vittima=N(vittima), pool=caller.db.pool_sottorazza, guadagno=guadagno))

    def _dominate(self, caller, nome):
        npc = caller.search(nome, quiet=True)
        npc = npc[0] if npc else None
        if not npc or not npc.is_typeclass("typeclasses.npcs.NPC", exact=False):
            caller.msg(T("Bersaglio non valido.", "Invalid target."))
            return
        from world.pk import e_intoccabile, messaggio_intoccabile
        if e_intoccabile(npc):
            caller.msg(messaggio_intoccabile(npc))
            return
        if not npc.db.non_morto:
            caller.msg(T("{npc} non e' un non-morto.", "{npc} is not undead.").format(npc=N(npc)))
            return
        if npc.db.ostile:
            caller.msg(T("{npc} e' troppo ostile per essere dominato.",
                         "{npc} is too hostile to be dominated.").format(npc=N(npc)))
            return
        percentuale = probabilita_dominate(caller, npc)
        if random.randint(1, 100) > percentuale:
            caller.msg(T("{npc} resiste alla tua volonta' di dominarlo.",
                         "{npc} resists your will to dominate it.").format(npc=N(npc)))
            return
        npc.db.dominato_da = caller.key
        caller.msg(T("{npc} si inchina alla tua volonta'.", "{npc} bows to your will.").format(npc=N(npc)))

    def _empower(self, caller, testo):
        if _quantita(testo) is None:
            caller.msg(T("Uso: lich empower <quantita>", "Usage: lich empower <amount>"))
            return
        quantita = _quantita(testo)
        if quantita <= 0:
            caller.msg(SPESA_MINIMA)
            return
        if not spendi_pool(caller, quantita):
            caller.msg(T("Non hai abbastanza potere.", "You don't have enough power."))
            return
        durata = 20 + quantita
        bonus = max(1, int(quantita * moltiplicatore_generazione(caller) // 2))
        # helps/lich.txt: "empowers all of your spells" - agganciato
        # davvero alla percentuale di successo del lancio (vedi
        # world/magic.py:_completa_lancio) e al divieto di usare armi
        # (vedi typeclasses/living.py:calcola_hit_chance).
        applica_buff_temporaneo(
            caller, "bonus_incantesimi", bonus, durata,
            messaggio_scadenza=T("Il potere che avvolgeva i tuoi incantesimi svanisce.",
                                 "The power that wrapped your spells fades away."),
        )
        applica_buff_temporaneo(caller, "lich_empower_no_armi", 1, durata)
        caller.msg(
            T("I tuoi incantesimi si potenziano per {durata} secondi "
              "(non puoi impugnare armi finche' l'effetto e' attivo).",
              "Your spells are empowered for {durata} seconds "
              "(you can't wield weapons while the effect lasts).").format(durata=durata)
        )

    def _strike(self, caller, resto):
        parti = resto.rsplit(None, 1)
        if len(parti) != 2 or _quantita(parti[1]) is None:
            caller.msg(T("Uso: lich strike <vittima> <quantita>", "Usage: lich strike <victim> <amount>"))
            return
        vittima = caller.search(parti[0], quiet=True)
        vittima = vittima[0] if vittima else None
        if not vittima:
            caller.msg(T("Non vedi '{nome}' qui.", "You don't see '{nome}' here.").format(nome=parti[0]))
            return
        # Analisi del 13 dicembre 2026: la ricerca trova anche oggetti,
        # uscite e il Lich stesso. Su un bersaglio non vivente
        # subisci_danno() non esiste e il comando si schiantava DOPO aver
        # gia' speso il potere; e nessuna regola PK veniva consultata.
        if vittima is caller or not hasattr(vittima, "subisci_danno"):
            caller.msg(T("Puoi scagliare il tuo potere solo contro un'altra creatura vivente.",
                         "You can only hurl your power at another living creature."))
            return
        from world.pk import puo_aggredire
        ok, messaggio = puo_aggredire(caller, vittima)
        if not ok:
            caller.msg(messaggio)
            return
        quantita = _quantita(parti[1])
        if quantita <= 0:
            caller.msg(T("Uso: lich strike <vittima> <quantita>", "Usage: lich strike <victim> <amount>"))
            return
        if not spendi_pool(caller, quantita):
            caller.msg(T("Non hai abbastanza potere.", "You don't have enough power."))
            return
        danno = int(quantita * moltiplicatore_generazione(caller))
        caller.location.msg_contents(
            pericolo(T("{attore} scaglia potere grezzo contro {vittima} per {danno} danni!",
                       "{attore} hurls raw power at {vittima} for {danno} damage!")),
            mapping={"attore": caller, "vittima": vittima, "danno": danno},
        )
        morto = vittima.subisci_danno(danno)
        if morto:
            from world.combat import gestisci_morte
            gestisci_morte(vittima, caller)

    def _enhance(self, caller, testo):
        if _quantita(testo) is None:
            caller.msg(T("Uso: lich enhance <quantita>", "Usage: lich enhance <amount>"))
            return
        quantita = _quantita(testo)
        if quantita <= 0:
            caller.msg(SPESA_MINIMA)
            return
        if not spendi_pool(caller, quantita):
            caller.msg(T("Non hai abbastanza potere.", "You don't have enough power."))
            return
        durata = 20 + quantita
        bonus = max(1, int(quantita * moltiplicatore_generazione(caller) // 3))
        # helps/lich.txt: "enhances your intelligence and wisdom" -
        # distinto da EMPOWER, che invece potenzia gli incantesimi
        # stessi: qui si usano mod_temp_int/mod_temp_wis, gia' letti
        # da Character.valore_attributo() per altri incantesimi.
        applica_buff_temporaneo(caller, "mod_temp_int", bonus, durata,
                                 messaggio_scadenza=T("La tua mente torna alla sua acutezza normale.",
                                                      "Your mind returns to its normal sharpness."))
        applica_buff_temporaneo(caller, "mod_temp_wis", bonus, durata)
        caller.msg(T("La tua mente si acuisce per {durata} secondi (+{bonus} INT, +{bonus} WIS).",
                     "Your mind sharpens for {durata} seconds (+{bonus} INT, +{bonus} WIS).").format(
            durata=durata, bonus=bonus))

    def _bestow(self, caller, nome):
        vittima = caller.search(nome, quiet=True)
        vittima = vittima[0] if vittima else None
        if not vittima:
            caller.msg(T("Non vedi '{nome}' qui.", "You don't see '{nome}' here.").format(nome=nome))
            return
        ok, messaggio = induce(caller, vittima, "lich")
        caller.msg(messaggio)


class CmdVampire(MuxCommand):
    """
    comandi del Vampiro

    Uso:
      vampire
      vampire suck <vittima>
      vampire fangs
      vampire mesmerize <npc> <comando>
      vampire enhance <sangue>
      vampire majesty <sangue>
      vampire mistform <sangue>
      vampire embrace <vittima>
      vampire accept

    EMBRACE offre il tuo lignaggio a un altro Vampiro presente, solo se
    lo avvicina alla 1a generazione: diventa effettivo quando lui/lei lo
    accetta con VAMPIRE ACCEPT (entro due minuti). MESMERIZE, MAJESTY e
    MISTFORM costano sangue; MESMERIZE e MAJESTY non valgono su chi e'
    intoccabile.
    """

    help_en = """
    Vampire commands

    Usage:
      vampire
      vampire suck <victim>
      vampire fangs
      vampire mesmerize <npc> <command>
      vampire enhance <blood>
      vampire majesty <blood>
      vampire mistform <blood>
      vampire embrace <victim>
      vampire accept

    EMBRACE offers your lineage to another Vampire in the room, only if
    it brings them closer to the 1st generation: it takes effect when
    they accept it with VAMPIRE ACCEPT (within two minutes). MESMERIZE,
    MAJESTY and MISTFORM cost blood; MESMERIZE and MAJESTY do not work on
    untouchable characters.
    """

    key = "vampire"
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        if caller.db.sottorazza != "vampire":
            caller.msg(T("Non sei un Vampiro.", "You are not a Vampire."))
            return
        parti = self.args.split(None, 1) if self.args else []
        if not parti:
            caller.msg(
                T("Sei un Vampiro di generazione {generazione}. "
                  "Sangue: {pool}.\n"
                  "Uso: vampire suck/fangs/mesmerize/enhance/majesty/mistform/embrace ...",
                  "You are a Vampire of generation {generazione}. "
                  "Blood: {pool}.\n"
                  "Usage: vampire suck/fangs/mesmerize/enhance/majesty/mistform/embrace ...").format(
                    generazione=caller.db.generazione, pool=caller.db.pool_sottorazza or 0)
            )
            return
        sotto, resto = parti[0].lower(), (parti[1] if len(parti) > 1 else "")

        if sotto == "suck":
            self._suck(caller, resto)
        elif sotto == "fangs":
            self._fangs(caller)
        elif sotto == "mesmerize":
            self._mesmerize(caller, resto)
        elif sotto == "enhance":
            self._enhance(caller, resto)
        elif sotto == "majesty":
            self._majesty(caller, resto)
        elif sotto == "mistform":
            self._mistform(caller, resto)
        elif sotto == "embrace":
            self._embrace(caller, resto)
        elif sotto in ("accept", "accetta"):
            caller.msg(accetta_induzione(caller, "vampire")[1])
        else:
            caller.msg(T("Sottocomando sconosciuto.", "Unknown subcommand."))

    def _suck(self, caller, nome):
        vittima = caller.search(nome, quiet=True)
        vittima = vittima[0] if vittima else None
        if not vittima:
            caller.msg(T("Non vedi '{nome}' qui.", "You don't see '{nome}' here.").format(nome=nome))
            return
        if vittima is caller or not hasattr(vittima, "subisci_danno"):
            caller.msg(T("Puoi succhiare sangue solo da un'altra creatura vivente.",
                         "You can only suck blood from another living creature."))
            return
        # Analisi del 13 dicembre 2026: il morso fa danno vero, ma non
        # consultava le regole sulle uccisioni fra giocatori.
        from world.pk import puo_aggredire
        ok, messaggio = puo_aggredire(caller, vittima)
        if not ok:
            caller.msg(messaggio)
            return
        if not vittima_vulnerabile_a_drenaggio(vittima):
            caller.msg(T("{vittima} e' sveglio/a: puoi succhiare sangue solo da una vittima addormentata.",
                         "{vittima} is awake: you can only suck blood from a sleeping victim.").format(vittima=N(vittima)))
            return
        divario = max(0, (vittima.livello_per_equip() if hasattr(vittima, "livello_per_equip") else 1)
                      - caller.livello_per_equip())
        prelievo = 10 + divario
        danno = max(1, prelievo // 5)
        morto = vittima.subisci_danno(danno)
        guadagno = guadagna_pool(caller, prelievo)
        caller.location.msg_contents(
            pericolo(T("{attore} affonda i denti in {vittima}.", "{attore} sinks their teeth into {vittima}.")),
            mapping={"attore": caller, "vittima": vittima})
        caller.msg(T("Sangue ora: {pool} (+{guadagno}).", "Blood now: {pool} (+{guadagno}).").format(
            pool=caller.db.pool_sottorazza, guadagno=guadagno))
        # Analisi del 13 dicembre 2026: il morso poteva portare la vittima
        # a 0 HP senza che la sua morte venisse mai gestita.
        if morto:
            from world.combat import gestisci_morte
            gestisci_morte(vittima, caller)

    def _fangs(self, caller):
        caller.db.zanne_visibili = not caller.db.zanne_visibili
        if caller.db.zanne_visibili:
            caller.location.msg_contents(orrore(T("{attore} scopre due zanne affilate.", "{attore} bares two sharp fangs.")),
                                         mapping={"attore": caller})
        else:
            caller.location.msg_contents(orrore(T("{attore} nasconde le zanne.", "{attore} hides their fangs.")),
                                         mapping={"attore": caller})

    def _mesmerize(self, caller, resto):
        parti = resto.split(None, 1)
        if len(parti) != 2:
            caller.msg(T("Uso: vampire mesmerize <npc> <comando>", "Usage: vampire mesmerize <npc> <command>"))
            return
        bersaglio = caller.search(parti[0], quiet=True)
        bersaglio = bersaglio[0] if bersaglio else None
        # per sicurezza, solo su NPC (mai su altri giocatori) e solo
        # comandi non distruttivi - scelta di design piu' prudente
        # della fonte, che teoricamente lo permetteva anche tra vampiri
        if not bersaglio or not bersaglio.is_typeclass("typeclasses.npcs.NPC", exact=False):
            caller.msg(T("Puoi ammaliare solo un NPC (per sicurezza, mai un altro giocatore).",
                         "You can only mesmerize an NPC (for safety, never another player)."))
            return
        # Audit del 15 dicembre 2026 (CMB-33): gratis, su chiunque (anche
        # istruttori e mercanti), con codici colore e senza che la stanza
        # sapesse chi faceva parlare il PNG.
        from world.pk import e_intoccabile
        if e_intoccabile(bersaglio):
            caller.msg(T("La volonta' di {npc} non si piega al tuo sguardo.",
                         "{npc}'s will does not bend to your gaze.").format(npc=N(bersaglio)))
            return
        from evennia.utils.ansi import strip_ansi
        comando = strip_ansi(parti[1]).replace("|", "")
        comando_sicuro = (comando.split() or [""])[0].lower()
        if comando_sicuro not in ("say", "pose", "look", "dire", "posa", "guarda"):
            caller.msg(T("Puoi far fare all'NPC solo azioni innocue (say/pose/look).",
                         "You can only make the NPC do harmless things (say/pose/look)."))
            return
        if not spendi_pool(caller, COSTO_SANGUE_MESMERIZE):
            caller.msg(T("Ti serve almeno {costo} di sangue.", "You need at least {costo} blood.").format(
                costo=COSTO_SANGUE_MESMERIZE))
            return
        caller.location.msg_contents(
            orrore(T("{attore} fissa {npc} negli occhi, e lo sguardo di {npc} si svuota.",
                     "{attore} stares into {npc}'s eyes, and {npc}'s gaze goes blank.")),
            mapping={"attore": caller, "npc": bersaglio})
        bersaglio.execute_cmd(comando)
        caller.msg(T("Ammalii {npc}.", "You mesmerize {npc}.").format(npc=N(bersaglio)))

    def _enhance(self, caller, testo):
        if _quantita(testo) is None:
            caller.msg(T("Uso: vampire enhance <sangue>", "Usage: vampire enhance <blood>"))
            return
        quantita = _quantita(testo)
        if quantita <= 0:
            caller.msg(SPESA_MINIMA)
            return
        if not spendi_pool(caller, quantita):
            caller.msg(T("Non hai abbastanza sangue.", "You don't have enough blood."))
            return
        durata = 20 + quantita
        bonus = int(quantita * moltiplicatore_generazione(caller) // 5)
        applica_buff_temporaneo(caller, "bonus_colpire", bonus, durata,
                                messaggio_scadenza=T("Il vigore del sangue ti abbandona.",
                                                     "The vigor of the blood leaves you."))
        caller.msg(T("Forza e saggezza crescono in te per {durata} secondi.",
                     "Strength and wisdom swell within you for {durata} seconds.").format(durata=durata))

    def _majesty(self, caller, testo):
        if _quantita(testo) is None:
            caller.msg(T("Uso: vampire majesty <sangue>", "Usage: vampire majesty <blood>"))
            return
        quantita = _quantita(testo)
        if quantita < SANGUE_MINIMO_MAESTA:
            # Audit del 15 dicembre 2026 (CMB-33)
            caller.msg(T("Devi spendere almeno {n} di sangue.", "You must spend at least {n} blood.").format(
                n=SANGUE_MINIMO_MAESTA))
            return
        if not spendi_pool(caller, quantita):
            caller.msg(T("Non hai abbastanza sangue.", "You don't have enough blood."))
            return
        durata = 15 + quantita
        # helps/vampires.txt: "granting protection and frightening some
        # creatures away" - "protezione" e' letta davvero da
        # world/equipment.py:classe_armatura_totale (prima un campo
        # mai controllato da nessuno).
        applica_buff_temporaneo(caller, "classe_armatura_maesta", quantita // 3, durata,
                                messaggio_scadenza=T("L'aura maestosa attorno a te svanisce.",
                                                     "The majestic aura around you fades."))
        caller.location.msg_contents(
            orrore(T("{attore} si avvolge in un'aura maestosa e terribile.",
                     "{attore} is wreathed in a majestic and terrible aura.")),
            mapping={"attore": caller},
        )
        spaventati = []
        for presente in list(caller.location.contents):
            if _spaventabile(presente, caller):
                if presente.db.combat_target is caller:
                    presente.ferma_combattimento()
                spaventati.append(presente)
        if spaventati:
            caller.location.msg_contents(
                orrore(T("{spaventati} indietreggia/no, terrorizzato/i.", "{spaventati} shrink back in terror.").format(
                    spaventati=unisci(", ", [N(p) for p in spaventati])))
            )

    def _mistform(self, caller, testo):
        if _quantita(testo) is None:
            caller.msg(T("Uso: vampire mistform <sangue>", "Usage: vampire mistform <blood>"))
            return
        quantita = _quantita(testo)
        if quantita <= 0:
            caller.msg(SPESA_MINIMA)
            return
        if not spendi_pool(caller, quantita):
            caller.msg(T("Non hai abbastanza sangue.", "You don't have enough blood."))
            return
        durata = 10 + quantita * 2
        caller.location.msg_contents(orrore(T("{attore} si dissolve in una nube di nebbia rossastra.",
                                              "{attore} dissolves into a cloud of reddish mist.")),
                                     mapping={"attore": caller})
        # Audit del 15 dicembre 2026 (CMB-25): uno script nuovo a ogni uso,
        # senza togliere il precedente: il primo a scadere toglieva la forma
        # di nebbia a meta' del rinnovo. applica_buff_temporaneo tiene un
        # solo script per campo e ne fa ripartire la durata.
        _azzera_se_senza_script(caller, "forma_nebbia")
        applica_buff_temporaneo(caller, "forma_nebbia", 1, durata,
                                messaggio_scadenza=T("Riprendi forma corporea.",
                                                     "You take on corporeal form again."))

    def _embrace(self, caller, nome):
        vittima = caller.search(nome, quiet=True)
        vittima = vittima[0] if vittima else None
        if not vittima:
            caller.msg(T("Non vedi '{nome}' qui.", "You don't see '{nome}' here.").format(nome=nome))
            return
        ok, messaggio = induce(caller, vittima, "vampire")
        caller.msg(messaggio)


class CmdWere(MuxCommand):
    """
    comandi del Licantropo

    Uso:
      were
      were change
      were rage <lumen>
      were growl
      were desc <breve|lunga|descrizione> <testo>
      were bite <vittima>
      were fury <lumen>
      were heal [lumen]
      were regen <lumen>
      were sense
      were accept

    BITE offre il tuo lignaggio a un altro Licantropo presente, solo se
    lo avvicina alla 1a generazione: diventa effettivo quando lui/lei lo
    accetta con WERE ACCEPT (entro due minuti). GROWL costa lumen e fa
    fuggire solo le creature ostili piu' deboli, dentro la loro zona.

    I lumen si ricaricano da soli alla luce della luna: in forma animale,
    di notte, all'aperto, senza maltempo e con una luna che non sia nuova
    (METEO dice com'e' il cielo).

    WERE ACCEPT vale anche per chi non e' ancora Licantropo: accetta il
    morso offerto con l'incantesimo Morso di Lupo (entro due minuti), e
    da quel momento lo si e' per sempre.
    """

    help_en = """
    Werewolf commands

    Usage:
      were
      were change
      were rage <lumen>
      were growl
      were desc <short|long|desc> <text>
      were bite <victim>
      were fury <lumen>
      were heal [lumen]
      were regen <lumen>
      were sense
      were accept

    BITE offers your lineage to another Werewolf in the room, only if it
    brings them closer to the 1st generation: it takes effect when they
    accept it with WERE ACCEPT (within two minutes). GROWL costs lumen
    and only scares away weaker hostile creatures, within their own zone.

    Lumens come back on their own in moonlight: in animal form, at night,
    outdoors, without bad weather and when the moon is not new (WEATHER
    tells you what the sky is like).

    WERE ACCEPT also works for someone who is not a Werewolf yet: it
    accepts the bite offered with the Wolfbite spell (within two
    minutes), and from then on you are one for good.
    """

    key = "were"
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        parti = self.args.split(None, 1) if self.args else []
        # Audit del 15 dicembre 2026 (MAG-12): WERE ACCEPT serve anche a chi
        # non e' ancora Licantropo, per accettare il Morso di Lupo.
        if parti and parti[0].lower() in ("accept", "accetta") and caller.db.sottorazza is None:
            caller.msg(accetta_induzione(caller, "were")[1])
            return
        if caller.db.sottorazza != "were":
            caller.msg(T("Non sei un Licantropo.", "You are not a Werewolf."))
            return
        if not parti:
            forma = T("animale", "animal") if caller.db.in_forma_animale else T("umana", "human")
            caller.msg(
                T("Sei un Licantropo di generazione {generazione}, forma {forma}. "
                  "Lumen: {pool}.\n"
                  "Uso: were change/rage/growl/desc/bite/fury/heal/regen/sense ...",
                  "You are a Werewolf of generation {generazione}, in {forma} form. "
                  "Lumen: {pool}.\n"
                  "Usage: were change/rage/growl/desc/bite/fury/heal/regen/sense ...").format(
                    generazione=caller.db.generazione, forma=forma, pool=caller.db.pool_sottorazza or 0)
            )
            return
        sotto, resto = parti[0].lower(), (parti[1] if len(parti) > 1 else "")

        if sotto == "change":
            self._change(caller)
        elif sotto == "rage":
            self._rage(caller, resto)
        elif sotto == "growl":
            self._growl(caller)
        elif sotto == "desc":
            self._desc(caller, resto)
        elif sotto == "bite":
            self._bite(caller, resto)
        elif sotto == "fury":
            self._fury(caller, resto)
        elif sotto == "heal":
            self._heal(caller, resto)
        elif sotto == "regen":
            self._regen(caller, resto)
        elif sotto == "sense":
            self._sense(caller)
        elif sotto in ("accept", "accetta"):
            caller.msg(accetta_induzione(caller, "were")[1])
        else:
            caller.msg(T("Sottocomando sconosciuto.", "Unknown subcommand."))

    def _change(self, caller):
        if caller.db.in_forma_animale:
            if luna_piena() or caller.db.in_rabbia:
                caller.msg(T("Qualcosa in te rifiuta di tornare umano finche' questo dura.",
                             "Something inside you refuses to turn human again while this lasts."))
                return
            caller.db.in_forma_animale = False
            if caller.db.maschera:
                caller.db.maschera = None
            caller.attributes.remove("maschera_en")
            caller.location.msg_contents(orrore(T("{attore} torna alla propria forma umana.",
                                                  "{attore} returns to human form.")),
                                         mapping={"attore": N(caller)})
        else:
            if not were_puo_trasformarsi_a_volonta(caller) and not luna_piena():
                # helps/weres.txt: "more experienced and powerful weres
                # can perform this change at will" - implica che gli
                # altri debbano aspettare la luna piena.
                caller.msg(T(
                    "Non sei ancora abbastanza esperto/a per trasformarti a volonta': "
                    "solo la luna piena potra' costringerti a cambiare.",
                    "You are not yet experienced enough to change at will: "
                    "only the full moon can force the change upon you.",
                ))
                return
            caller.db.in_forma_animale = True
            descrizioni = caller.db.were_desc or {}
            # la maschera in due attributi gemelli (maschera, maschera_en):
            # quella scritta dal giocatore vale per tutte e due le lingue
            breve = descrizioni.get("breve")
            imposta_bilingue(caller, "maschera", T(breve, breve) if breve else
                             T("una bestia selvaggia", "a savage beast"))
            caller.location.msg_contents(orrore(T("{attore} si trasforma in una bestia selvaggia!",
                                                  "{attore} transforms into a savage beast!")),
                                         mapping={"attore": N(caller)})

    def _rage(self, caller, testo):
        if not caller.db.in_forma_animale:
            caller.msg(T("Devi essere in forma animale.", "You must be in animal form."))
            return
        # Audit del 15 dicembre 2026 (CMB-4): senza numero la furia era
        # gratis, e rinnovandola si sommava all'infinito. Ora costa almeno 1.
        if (_quantita(testo) or 0) <= 0:
            caller.msg(T("Uso: were rage <lumen> (almeno 1)", "Usage: were rage <lumen> (at least 1)"))
            return
        quantita = _quantita(testo)
        if not spendi_pool(caller, quantita):
            caller.msg(T("Non hai abbastanza lumen.", "You don't have enough lumen."))
            return
        durata = 15 + quantita
        # helps/were.txt: "This increase is applied to your DR and HR"
        # (Damage Roll e Hit Roll) - prima solo l'HR (bonus_colpire) era
        # davvero applicato.
        applica_buff_temporaneo(caller, "bonus_colpire", 10 + quantita // 2, durata,
                                messaggio_scadenza=T("La furia dentro di te si placa.",
                                                     "The fury inside you subsides."))
        applica_buff_temporaneo(caller, "bonus_danno_temp", 5 + quantita // 3, durata)
        # Audit del 15 dicembre 2026 (CMB-25): vedi _mistform.
        _azzera_se_senza_script(caller, "in_rabbia")
        applica_buff_temporaneo(caller, "in_rabbia", 1, durata)
        caller.location.msg_contents(orrore(T("{attore} entra in una furia frenetica!",
                                              "{attore} flies into a frenzied rage!")),
                                     mapping={"attore": caller})

    def _growl(self, caller):
        if not caller.db.in_forma_animale:
            caller.msg(T("Devi essere in forma animale per ringhiare in modo credibile.",
                         "You must be in animal form to growl convincingly."))
            return
        # Audit del 15 dicembre 2026 (CMB-12): un costo in lumen
        if not spendi_pool(caller, COSTO_LUMEN_GROWL):
            caller.msg(T("Ti servono {costo} lumen per ringhiare cosi'.",
                         "You need {costo} lumen to growl like that.").format(costo=COSTO_LUMEN_GROWL))
            return
        caller.location.msg_contents(orrore(T("{attore} ringhia minacciosamente!", "{attore} growls menacingly!")),
                                     mapping={"attore": caller})
        # helps/were.txt: "Anyone nearby who hears your growling may
        # panic and run away in fear." Nessuna probabilita' esatta dalla
        # fonte: qui solo gli NPC piu' deboli del licantropo rischiano
        # di fuggire, coerente con lo stesso criterio di "creature piu'
        # deboli" gia' usato per VAMPIRE MAJESTY.
        from world.mostri_movimento import destinazione_nella_zona, zona_vincolante
        for presente in list(caller.location.contents):
            if _spaventabile(presente, caller) and random.randint(1, 100) <= PROBABILITA_FUGA_GROWL:
                if presente.db.combat_target is caller:
                    presente.ferma_combattimento()
                # Audit del 15 dicembre 2026 (CMB-12): fugge solo dentro la
                # propria zona (un PNG senza zona resta dov'e', terrorizzato)
                uscite = [
                    e for e in (presente.location.exits or [])
                    if not e.db.chiusa and zona_vincolante(presente)
                    and destinazione_nella_zona(presente, e.destination)
                ]
                if uscite:
                    presente.location.msg_contents(orrore(T("{npc} fugge terrorizzato/a!", "{npc} flees in terror!")),
                                                   mapping={"npc": presente})
                    presente.move_to(random.choice(uscite).destination, quiet=True)

    def _desc(self, caller, resto):
        parti = resto.split(None, 1)
        mappa = {"breve": "breve", "lunga": "lunga", "descrizione": "descrizione",
                 "short": "breve", "long": "lunga", "desc": "descrizione"}
        if len(parti) != 2 or parti[0].lower() not in mappa:
            caller.msg(T("Uso: were desc <breve/lunga/descrizione> <testo>",
                         "Usage: were desc <short/long/desc> <text>"))
            return
        descrizioni = caller.db.were_desc or {}
        descrizioni[mappa[parti[0].lower()]] = parti[1]
        caller.db.were_desc = descrizioni
        caller.msg(T("Descrizione '{tipo}' della forma animale aggiornata.",
                     "Animal form description '{tipo}' updated.").format(tipo=parti[0]))

    def _bite(self, caller, nome):
        vittima = caller.search(nome, quiet=True)
        vittima = vittima[0] if vittima else None
        if not vittima:
            caller.msg(T("Non vedi '{nome}' qui.", "You don't see '{nome}' here.").format(nome=nome))
            return
        ok, messaggio = induce(caller, vittima, "were")
        caller.msg(messaggio)

    def _fury(self, caller, testo):
        if _quantita(testo) is None:
            caller.msg(T("Uso: were fury <lumen>", "Usage: were fury <lumen>"))
            return
        quantita = _quantita(testo)
        if quantita <= 0:
            caller.msg(SPESA_MINIMA)
            return
        if not spendi_pool(caller, quantita):
            caller.msg(T("Non hai abbastanza lumen.", "You don't have enough lumen."))
            return
        durata = 15 + quantita
        # helps/were.txt: "boosted an amount appropriate to your
        # generation and lumen pool expenditure" - prima solo il lumen
        # speso contava, la generazione mai.
        bonus = int((5 + quantita // 3) * moltiplicatore_generazione(caller))
        applica_buff_temporaneo(caller, "bonus_colpire", bonus, durata,
                                messaggio_scadenza=T("Il vigore della furia si esaurisce.",
                                                     "The vigor of your fury runs out."))
        caller.msg(T("Le tue capacita' di combattimento si acuiscono per {durata} secondi.",
                     "Your combat abilities sharpen for {durata} seconds.").format(durata=durata))

    def _heal(self, caller, testo):
        base = max(1, caller.livello_per_equip() // 3)
        if not testo.strip():
            caller.msg(T("Il costo base per una guarigione completa e' {base} lumen.",
                         "The base cost for a full healing is {base} lumen.").format(base=base))
            return
        if _quantita(testo) is None:
            caller.msg(T("Uso: were heal [lumen]", "Usage: were heal [lumen]"))
            return
        quantita_richiesta = _quantita(testo)
        # helps/were.txt: "Any amount over the base is not spent" - bug
        # reale corretto: prima si spendeva SEMPRE quantita_richiesta
        # per intero, anche oltre base, pur limitando solo la percentuale
        # di guarigione risultante.
        quantita_da_spendere = min(quantita_richiesta, base)
        if not spendi_pool(caller, quantita_da_spendere):
            caller.msg(T("Non hai abbastanza lumen.", "You don't have enough lumen."))
            return
        percentuale = min(1.0, quantita_da_spendere / base) if base else 1.0
        recupero = int((caller.db.hp_max or 0) * 0.2 * percentuale)
        caller.db.hp = min(caller.db.hp_max, (caller.db.hp or 0) + recupero)
        caller.msg(T("Recuperi {recupero} HP (spesi {spesi} lumen).",
                     "You recover {recupero} HP ({spesi} lumen spent).").format(
            recupero=recupero, spesi=quantita_da_spendere))

    def _regen(self, caller, testo):
        if _quantita(testo) is None:
            caller.msg(T("Uso: were regen <lumen>", "Usage: were regen <lumen>"))
            return
        quantita = _quantita(testo)
        if quantita <= 0:
            caller.msg(SPESA_MINIMA)
            return
        if not spendi_pool(caller, quantita):
            caller.msg(T("Non hai abbastanza lumen.", "You don't have enough lumen."))
            return
        # helps/were.txt: "grants you a regeneration affect similar to
        # the regeneration spell" - prima impostava solo un flag
        # (rigenerazione_attiva) mai controllato da nessuna parte:
        # riusa lo stesso meccanismo REALE gia' funzionante
        # dell'incantesimo Rigenerazione (world/magic.py:_effetto_regeneration)
        # invece di duplicarne uno inerte.
        from world.effetti import applica_cura_periodica
        numero_tick = max(1, (10 + quantita * 2) // 10)
        applica_cura_periodica(caller, 5, 10, 10, numero_tick,
                                messaggio_tick=T("Ti senti rigenerare ({danno} HP).",
                                                 "You feel yourself regenerating ({danno} HP)."))
        caller.msg(T("Una rigenerazione attiva ti scorre addosso per {secondi} secondi.",
                     "An active regeneration flows through you for {secondi} seconds.").format(secondi=numero_tick * 10))

    def _sense(self, caller):
        caller.msg(T("La luna e' attualmente: {fase}.", "The moon is currently: {fase}.").format(fase=fase_lunare()))


# Nota per lo sviluppo (audit del 15 dicembre 2026, LIN-12): regole
# confermate dalla fonte originale (helps/bite.txt).
class CmdBite(MuxCommand):
    """
    attacca un bersaglio con le zanne (Vampiro)

    Uso:
      bite <bersaglio>

    Comando di combattimento disponibile solo a chi ha le zanne fuori
    (VAMPIRE FANGS), basato sulla skill Corpo a Corpo indipendentemente
    da qualunque arma impugnata.
    """

    help_en = """
    attack a target with your fangs (Vampire)

    Usage:
      bite <target>

    A combat command available only to those whose fangs are out
    (VAMPIRE FANGS), based on the Hand to Hand skill regardless of any
    weapon wielded.
    """

    key = "bite"
    locks = "cmd:all()"

    def func(self):
        caller = self.caller
        if not self.args:
            caller.msg(T("Uso: bite <bersaglio>", "Usage: bite <target>"))
            return
        vittima = caller.search(self.args.strip(), quiet=True)
        vittima = vittima[0] if vittima else None
        if not vittima:
            caller.msg(T("Non vedi '{nome}' qui.", "You don't see '{nome}' here.").format(nome=self.args.strip()))
            return
        ok, messaggio = tenta_bite(caller, vittima)
        if messaggio:
            caller.msg(messaggio)
