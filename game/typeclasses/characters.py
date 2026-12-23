"""
Characters

Characters are (by default) Objects setup to be puppeted by Accounts.
They are what you "see" in game. The Character class in this module
is setup to be the "default" character type created by the default
creation commands.

Estesa con i dati di CthulhuMUD ITA Redux: attributi, skill, razza,
professione, sanity. Vedi world/races.py, world/professions_newbie.py,
world/skills.py per i registri dati.
"""

import random

from evennia.objects.objects import DefaultCharacter

from world.lingua import N, T, desc_per, lingua_di, rendi, unisci

from .objects import ObjectParent
from .living import LivingMixin

ATTRIBUTI_BASE = ("str", "int", "wis", "dex", "con", "luck", "cha")
# Fase K, diciottesima tornata: TRAIN su Fortuna e' l'unico attributo
# escluso - confermato dalla fonte (helps/attributes.txt: "Luck cannot
# even be trained").
ATTRIBUTI_ALLENABILI = tuple(a for a in ATTRIBUTI_BASE if a != "luck")

# Valori di partenza e limiti non documentati dal sito originale (che non
# specifica formule di guadagno skill per pratica/insegnamento/dibattito,
# ne' la dotazione iniziale di "trains"/"practices"): scelte di design
# esplicite, facili da ritarare in seguito.
PRACTICES_INIZIALI = 5
TRAINS_INIZIALI = 5
# Audit del 15 dicembre 2026 (ECO-17), decisione dell'utente: un
# personaggio nuovo nasceva con 0 oro, e per le prime ore non poteva
# comprare cibo, armi ne' una stanza. Ora parte con questa dotazione.
ORO_INIZIALE = 50
CAP_PRACTICE = 75     # oltre questo valore, PRACTICE da solo non basta piu'
CAP_LEARN = 90        # LEARN da un insegnante arriva un po' piu' in alto
CAP_DEBATE = 50       # DEBATE (gratuito) e' il metodo meno efficace
COSTO_CAMBIO_PROFESSIONE = 3   # in practices, come da sito originale
# Fase K, diciottesima tornata: confermato dalla fonte che PROF CHANGE
# richiede anche "a minimum number of levels in your current
# profession" (helps/prof.txt), oltre alle 3 practice - il numero
# esatto non e' specificato, scelta di design esplicita, facile da
# ritarare (1 = non puoi cambiare professione a livello 0 appena creato).
LIVELLO_MINIMO_CAMBIO_PROFESSIONE = 1
# Fase K, diciottesima tornata: anti-minmax - confermato dalla fonte
# (guides_newbieschool.txt: "The MUD is coded to prevent any new
# character from having high scores in all attributes"). Nessuna
# soglia esatta e' data: 85 e' una scelta di design esplicita (la
# somma attesa di 7 tiri 3d6 e' 73.5 - 85 lascia margine a un tiro
# buono senza permettere che tutti e 7 gli attributi siano alti
# insieme), facile da ritarare.
SOMMA_MASSIMA_ATTRIBUTI = 85

# TRAIN su HP/mana/movimento/practice/sanity: confermato dalla fonte che
# queste opzioni esistono (helps/train.txt), ma non la quantita' esatta
# per train speso - scelta di design esplicita, facile da ritarare.
TRAIN_EXTRA = {
    "hp": (T("HP massimi", "Max HP"), "hp_max", 5),
    "mana": (T("Mana massimo", "Max mana"), "mana_max", 5),
    "move": (T("Movimento massimo", "Max movement"), "move_max", 5),
    "practice": ("Practice", "practices", 1),
    "sanity": (T("Sanity massima", "Max sanity"), "sanity_max", 5),
}


def unisci_righe(righe):
    """Le condizioni mancanti, una per riga e rientrate (bilingue)."""
    return unisci("\n  ", righe)


def tira_3d6():
    """Tiro di base per un attributo: 3d6 (media 10.5). Scelta di design non
    documentata dal sito originale - punto aperto, facile da tarare in seguito."""
    return sum(random.randint(1, 6) for _ in range(3))


class Character(LivingMixin, ObjectParent, DefaultCharacter):
    """
    The Character just re-implements some of the Object's methods and hooks
    to represent a Character entity in-game.

    See mygame/typeclasses/objects.py for a list of
    properties and methods available on all Character child classes like this.

    """

    def at_object_creation(self):
        super().at_object_creation()
        self.at_living_creation()
        # attributi grezzi (prima dei modificatori di professione), 0 se non ancora tirati
        for attr in ATTRIBUTI_BASE:
            self.attributes.add(f"stat_{attr}", 0, category="cthulhu")
        self.db.race = None
        self.db.professions = {}       # {prof_id: livelli_accumulati}
        self.db.active_profession = None
        self.db.mana = 10
        self.db.mana_max = 10
        self.db.move = 100
        self.db.move_max = 100
        self.db.sanity = 100
        self.db.sanity_max = 100
        self.db.fame = 0
        self.db.appetito = 0
        self.db.sete = 0
        self.db.gold = ORO_INIZIALE    # Audit del 15 dicembre 2026 (ECO-17)
        # Audit del 15 dicembre 2026 (ECO-17): il segno che la dotazione e'
        # gia' stata data, perche' la fase di COSTRUISCIMONDO che la da' ai
        # personaggi nati prima (world/costruisci_mondo.py:
        # dai_oro_iniziale_mancante) non la dia due volte.
        self.db.oro_iniziale_dato = True
        self.db.dollari = 0            # world/valute.py: le altre 4 valute regionali (Oro = db.gold)
        self.db.corone = 0
        self.db.rame = 0
        self.db.yuggos = 0
        self.db.divinita = None       # world/worship.py: id della divinita' adorata, o None
        self.db.pieta = 0             # world/worship.py: fedelta'/generosita' verso la divinita' attuale
        self.db.alignment = 0
        # Fase K, diciannovesima tornata: RIGHTEOUSKILL (helps/righteouskill.txt)
        # - default disattivo, come le altre opzioni AUTO* di questo porting.
        self.db.righteouskill = False
        # Fase K, ventesima tornata: vantaggi/comandi staff (world/staff.py,
        # commands/cthulhu_staff.py) - irrilevanti per un personaggio
        # mortale, ma inizializzati qui per coerenza con il resto.
        self.db.holylight = False
        self.db.frozen = False
        self.db.wizinvis = False
        self.db.cloak = False
        self.db.incarnato = False
        self.db.bamfin = None
        self.db.bamfout = None
        # Audit del 15 dicembre 2026 (ECO-9): niente piu' db.cult; la
        # condizione CULT delle professioni avanzate guarda db.divinita.
        self.db.imprese = set()        # world/imprese.py: id di "deed" completate (es. "deed_59")
        self.db.deed_dettagli = {}     # world/imprese.py: {deed_id: {"quando":..., "resa_pubblica": bool}}
        self.db.quest_progress = {}    # world/quest.py: {quest_id: numero_tappa} per le quest in corso
        self.db.societa_ranghi = {}    # world/societies.py: {societa_id: rango} - appartenenza multipla
        self.db.sottorazza = None      # world/sottorazze.py: None/"lich"/"vampire"/"were" (permanente)
        self.db.generazione = None
        self.db.pool_sottorazza = 0
        self.db.casa_sottorazza = None
        self.db.genitore_sottorazza = None
        self.db.in_forma_animale = False
        self.db.criminale = False      # world/pk.py: status da MURDER su un NPC protetto
        self.db.taglia_oro = 0         # oro promesso a chi ti uccide
        self.db.missione = None        # world/pk.py: missione attiva della Gilda Taglie
        self.db.missione_prossima_disponibile = 0
        self.db.genere = "m"           # world/socials.py: "m"/"f", per i pronomi nei messaggi in terza persona
        self.db.recall_room = None
        self.db.respawn_room = None
        self.db.morgue_room = None
        self.db.practices = PRACTICES_INIZIALI
        self.db.trains = TRAINS_INIZIALI
        self.db.train_spesi = {}   # {attr: volte gia' allenato} - vedi train_attributo
        self.db.xp = 0             # esperienza verso il prossimo livello (world/esperienza.py)

        # Fase K, tredicesima tornata: FOLLOW/GROUP (world/gruppo.py)
        self.db.seguendo = None            # il personaggio che sto seguendo (FOLLOW), None se nessuno
        self.db.seguaci_giocatori = []      # i personaggi che mi seguono
        self.db.leader_gruppo = None        # il leader del mio gruppo, None se non sono in un gruppo o se lo guido io
        self.db.membri_gruppo = []          # (solo se sono leader) gli altri membri del mio gruppo
        self.db.non_accetta_seguaci = False  # NOFOLLOW (senza argomento): rifiuta ogni nuovo FOLLOW su di me
        self.db.autoassist = False
        self.db.autosplit = False

    def tira_attributi_base(self):
        """Tira 3d6 per ognuno dei 7 attributi grezzi (prima dei modificatori
        di professione). Da chiamare una sola volta, in creazione personaggio.
        Ritira l'intero set se la somma supera SOMMA_MASSIMA_ATTRIBUTI (anti-
        minmax, confermato dalla fonte - vedi la costante)."""
        while True:
            valori = {attr: tira_3d6() for attr in ATTRIBUTI_BASE}
            if sum(valori.values()) <= SOMMA_MASSIMA_ATTRIBUTI:
                break
        for attr, valore in valori.items():
            self.attributes.add(f"stat_{attr}", valore, category="cthulhu")

    def valore_attributo(self, attr):
        """Valore finale di un attributo: base tirato + somma dei modificatori
        della professione attiva e di quelle in cui si e' guadagnato almeno
        un livello + eventuali
        modificatori temporanei da incantesimi (Forza/Indebolisci/Invecchiamento/
        Giovinezza/Fretta - Fase K, sesta tornata, vedi world/magic.py).

        Bug corretto (Fase K, nona tornata): fino a questa tornata venivano
        sommati solo i modificatori delle professioni NEWBIE - le 39
        professioni avanzate hanno il proprio campo "modificatori_attributi"
        (nome diverso da "attributi" delle newbie) mai controllato qui, quindi
        restava dato morto anche per chi aveva gia' cambiato professione."""
        base = self.attributes.get(f"stat_{attr}", default=0, category="cthulhu")
        mod = 0
        from world.professions_newbie import NEWBIE_PROFESSIONS
        from world.professions_avanzate import PROFESSIONI_AVANZATE
        # Audit del 15 dicembre 2026 (ECO-3): contavano i modificatori di
        # ogni professione mai presa, anche solo per un attimo: tre cambi
        # a raffica davano +5/+8 a ogni attributo. Contano la professione
        # attiva e quelle in cui si e' guadagnato almeno un livello.
        attiva = self.db.active_profession
        for prof_id, livello in (self.db.professions or {}).items():
            if prof_id != attiva and not livello:
                continue
            prof = NEWBIE_PROFESSIONS.get(prof_id)
            if prof:
                mod += prof["attributi"].get(attr, 0)
                continue
            prof_avanzata = PROFESSIONI_AVANZATE.get(prof_id)
            if prof_avanzata:
                mod += prof_avanzata["modificatori_attributi"].get(attr, 0)
        mod += getattr(self.db, f"mod_temp_{attr}", 0) or 0
        return base + mod

    def imposta_razza(self, race_id):
        self.db.race = race_id

    def applica_professione_newbie(self, prof_id):
        """
        Assegna la professione newbie scelta in creazione personaggio:
        - registra 0 livelli accumulati in quella professione (ledger)
        - la imposta come professione attiva
        - assegna a rating 0 tutte le skill previste al livello 0
        - imposta recall/respawn/morgue in base all'hub della professione

        Usata SOLO in creazione personaggio (non fa pulizia delle skill
        della professione precedente). Per cambiare professione a
        personaggio gia' creato vedi `cambia_professione_newbie`.
        """
        from world.professions_newbie import NEWBIE_PROFESSIONS
        from world.rooms_newbie import stanza_per_ruolo

        prof = NEWBIE_PROFESSIONS.get(prof_id)
        if not prof:
            return False

        professions = self.db.professions or {}
        professions.setdefault(prof_id, 0)
        self.db.professions = professions
        self.db.active_profession = prof_id

        skills = self.db.skills or {}
        for skill_id in prof["skill_per_livello"].get(0, []):
            skills.setdefault(skill_id, 0)
        self.db.skills = skills

        hub = prof["start_tag"]
        self.db.recall_room = stanza_per_ruolo(hub, "recall")
        self.db.respawn_room = stanza_per_ruolo(hub, "respawn")
        self.db.morgue_room = stanza_per_ruolo(hub, "morgue")
        return True

    def cambia_professione_newbie(self, prof_id):
        """
        PROF CHANGE: cambia la professione attiva a personaggio gia' creato.

        Regole (dal sito originale, sezione 5 del Dossier):
        - costa COSTO_CAMBIO_PROFESSIONE practices
        - richiede almeno LIVELLO_MINIMO_CAMBIO_PROFESSIONE livelli nella
          professione attuale (helps/prof.txt: "provided that you have 3
          practice sessions... AND you have already acquired a minimum
          number of levels in your current profession" - il numero esatto
          non e' specificato dalla fonte)
        - le skill gia' portate sopra 0 restano per sempre
        - le skill ancora a rating 0, concesse SOLO dalla professione che si
          lascia, spariscono dalla lista "practice"
        - i livelli di professione sono cumulativi: tornare a una professione
          gia' giocata in passato ne riprende il livello da dove era rimasto

        Ritorna (ok: bool, messaggio: str).
        """
        from world.professions_newbie import NEWBIE_PROFESSIONS, skill_fino_al_livello

        nuova = NEWBIE_PROFESSIONS.get(prof_id)
        if not nuova:
            return False, T("Professione sconosciuta.", "Unknown profession.")
        if (self.db.practices or 0) < COSTO_CAMBIO_PROFESSIONE:
            return False, T("Ti servono almeno {n} practice.", "You need at least {n} practice.").format(
                n=COSTO_CAMBIO_PROFESSIONE)

        vecchia_id = self.db.active_profession
        if vecchia_id == prof_id:
            return False, T("Sei gia' in quella professione.", "You are already in that profession.")
        if vecchia_id and self.livello_professione(vecchia_id) < LIVELLO_MINIMO_CAMBIO_PROFESSIONE:
            return False, T(
                "Devi raggiungere almeno il livello {n} "
                "nella tua professione attuale prima di poterla cambiare.",
                "You must reach at least level {n} "
                "in your current profession before you can change it.",
            ).format(n=LIVELLO_MINIMO_CAMBIO_PROFESSIONE)

        skills = self.db.skills or {}

        if vecchia_id:
            vecchia_livello = self.livello_professione(vecchia_id)
            skill_vecchia = skill_fino_al_livello(vecchia_id, vecchia_livello)
            nuovo_livello = self.livello_professione(prof_id)
            skill_nuova = skill_fino_al_livello(prof_id, nuovo_livello)
            for skill_id in skill_vecchia - skill_nuova:
                if skills.get(skill_id, 0) == 0:
                    skills.pop(skill_id, None)

        nuovo_livello = self.livello_professione(prof_id)
        for skill_id in nuova["skill_per_livello"].get(0, []):
            skills.setdefault(skill_id, 0)
        # se si rientra in una professione gia' giocata, ri-assegna anche le
        # skill dei livelli gia' raggiunti in passato
        for skill_id in skill_fino_al_livello(prof_id, nuovo_livello):
            skills.setdefault(skill_id, 0)
        self.db.skills = skills

        professions = self.db.professions or {}
        professions.setdefault(prof_id, 0)
        self.db.professions = professions
        self.db.active_profession = prof_id
        self.db.practices -= COSTO_CAMBIO_PROFESSIONE

        from world.professions_newbie import nome_professione
        return True, T("Ora sei {nome}.", "Your profession is now {nome}.").format(nome=nome_professione(prof_id))

    def cambia_professione_avanzata(self, prof_id):
        """Come cambia_professione_newbie, ma per le 40 professioni
        avanzate (world/professions_avanzate.py): richiede di soddisfare
        le condizioni d'accesso (livello/razza/cult/allineamento/skill/
        imprese) prima di poter cambiare. Costa comunque
        COSTO_CAMBIO_PROFESSIONE practice come le newbie."""
        from world.professions_avanzate import PROFESSIONI_AVANZATE, valuta_condizioni, nome_professione_avanzata

        if prof_id not in PROFESSIONI_AVANZATE:
            return False, T("Professione avanzata sconosciuta.", "Unknown advanced profession.")
        ok, mancanti = valuta_condizioni(self, prof_id)
        if not ok:
            return False, T("Non soddisfi le condizioni:\n  ", "You do not meet the requirements:\n  ") + unisci_righe(mancanti)
        if (self.db.practices or 0) < COSTO_CAMBIO_PROFESSIONE:
            return False, T("Ti servono almeno {n} practice.", "You need at least {n} practice.").format(
                n=COSTO_CAMBIO_PROFESSIONE)

        vecchia_id = self.db.active_profession
        if vecchia_id and self.livello_professione(vecchia_id) < LIVELLO_MINIMO_CAMBIO_PROFESSIONE:
            return False, T(
                "Devi raggiungere almeno il livello {n} "
                "nella tua professione attuale prima di poterla cambiare.",
                "You must reach at least level {n} "
                "in your current profession before you can change it.",
            ).format(n=LIVELLO_MINIMO_CAMBIO_PROFESSIONE)
        skills = self.db.skills or {}
        entry = PROFESSIONI_AVANZATE[prof_id]
        for skill_id in entry.get("skill_per_livello", {}).get(0, []):
            skills.setdefault(skill_id, 0)
        self.db.skills = skills

        professions = self.db.professions or {}
        # Audit del 15 dicembre 2026 (CMB-6, ECO-3): la nuova professione
        # nasceva con il livello di quella lasciata, e il livello del
        # personaggio (la somma) raddoppiava a ogni cambio: da 5 a 20 con
        # tre PROF CHANGE. Ora parte da 0, come per le professioni newbie.
        professions.setdefault(prof_id, 0)
        self.db.professions = professions
        self.db.active_profession = prof_id
        self.db.practices -= COSTO_CAMBIO_PROFESSIONE

        return True, T("Ora sei {nome}.", "Your profession is now {nome}.").format(nome=nome_professione_avanzata(prof_id))

    def livello_professione(self, prof_id):
        return (self.db.professions or {}).get(prof_id, 0)

    def livello_personaggio(self):
        """Il 'livello' complessivo e' la somma dei livelli accumulati in
        tutte le professioni mai giocate (multi-classing cumulativo)."""
        return sum((self.db.professions or {}).values())

    def at_post_unpuppet(self, account=None, session=None, **kwargs):
        """Mentre la mente possiede un PNG (MINDTRANSFER, Possessione) il
        corpo resta nella stanza, immobile, come dice il messaggio al
        giocatore. Audit del 15 dicembre 2026 (MAG-7): Evennia lo toglieva
        dal mondo come per un'uscita dal gioco."""
        if self.db.mente_altrove is not None:
            return
        # Audit del 15 dicembre 2026 (CMB-9, decisione del 17 dicembre):
        # chi perde la linea in combattimento resta nella stanza per il
        # tempo di grazia e continua a battersi (world/grazia.py). QUIT,
        # OOC e IC su un altro personaggio sono gia' rifiutati in
        # combattimento, quindi qui arriva solo una disconnessione.
        if not self.sessions.count() and self.location is not None:
            from world.grazia import avvia_grazia

            if avvia_grazia(self):
                return
        super().at_post_unpuppet(account=account, session=session, **kwargs)

    def at_server_shutdown(self):
        """Decisione dell'utente del 22 dicembre 2026: allo spegnimento del
        server niente tempo di grazia (world/grazia.py:IN_SPEGNIMENTO).
        Evennia chiama questo hook prima di scollegare gli account."""
        super().at_server_shutdown()
        from world.grazia import segnala_spegnimento

        segnala_spegnimento()

    def esci_dal_mondo(self):
        """L'uscita dal mondo di Evennia (DefaultCharacter.at_post_unpuppet:
        messaggio alla stanza, prelogout_location, location None), per la
        fine del tempo di grazia (world/grazia.py)."""
        super().at_post_unpuppet(account=None, session=None)

    def search(self, searchdata, *args, **kwargs):
        """Come quello di Evennia; ma se il nome e' quello di una presenza
        che vede solo questo personaggio (world/allucinazioni.py), la cerca
        prima fra le cose vere e poi risponde che li' non c'e' nessuno. Con
        quiet=True decide chi chiama (LOOK)."""
        semplice = not args and not (set(kwargs) - {"nofound_string", "multimatch_string"})
        if semplice and self.ndb.allucinazione and isinstance(searchdata, str):
            from world.allucinazioni import toccata

            if not super().search(searchdata, quiet=True) and toccata(self, searchdata):
                return None
        return super().search(searchdata, *args, **kwargs)

    def ferma_combattimento(self):
        """Audit del 15 dicembre 2026 (CMB-9): finito lo scontro, chi e' in
        tempo di grazia esce subito dal mondo (world/grazia.py)."""
        super().ferma_combattimento()
        if self.attributes.has("grazia"):
            from world.grazia import fine_combattimento

            fine_combattimento(self)

    def execute_cmd(self, raw_string, session=None, **kwargs):
        """FREEZE (Fase K, ventesima tornata, commands/cthulhu_staff.py):
        confermato dalla fonte (helps/freeze.txt) - "The game will not
        accept or process any commands issued from a frozen character,
        but the character will still be able to see things that happen
        around him/her" - qui bloccato prima ancora di interpretare il
        comando, cosi' la seconda meta' (continuare a ricevere messaggi)
        resta intatta di suo (msg() non e' toccato)."""
        if self.db.frozen:
            self.msg(T("|rSei congelato/a: non puoi inserire comandi.|n", "|rYou are frozen: you cannot enter commands.|n"))
            return
        return super().execute_cmd(raw_string, session=session, **kwargs)

    def get_display_name(self, looker=None, **kwargs):
        if self.db.maschera and looker is not self:
            # Fase K, decima tornata: Vera Vista permette di vedere
            # attraverso Maschera di Se'/Incognito/Metamorfosi.
            stati_looker = getattr(looker, "db", None) and looker.db.stati
            if stati_looker and stati_looker.get("vede_attraverso_maschere"):
                return super().get_display_name(looker, **kwargs)
            # le due lingue: db.maschera_en accanto (desc_per ripiega sull'italiano)
            return desc_per(self, lingua_di(looker), "maschera") or self.db.maschera
        return super().get_display_name(looker, **kwargs)

    def at_pre_move(self, destination, move_type="move", **kwargs):
        """Audit del 15 dicembre 2026 (CMB-15): si dormiva camminando. Chi
        dorme non attraversa le uscite (prima WAKE o STAND); chi riposa si
        rialza da solo/a per incamminarsi. Gli spostamenti che non sono un
        passo (morte, richiamo, sogno, teletrasporto) non sono toccati."""
        if move_type == "traverse":
            from world.posizione import IN_PIEDI, DORMENDO, MESSAGGIO_SONNO
            posizione = self.db.posizione or IN_PIEDI
            if posizione == DORMENDO:
                self.msg(MESSAGGIO_SONNO)
                return False
            if posizione != IN_PIEDI:
                self.db.posizione = IN_PIEDI
                self.msg(T("Ti alzi in piedi.", "You get to your feet."))
        return super().at_pre_move(destination, move_type=move_type, **kwargs)

    def at_post_move(self, source_location, move_type="move", **kwargs):
        """Fase K, nona tornata: i seguaci (TAME/RECRUIT - world/seguaci.py)
        ti seguono automaticamente da stanza a stanza. Fase K, tredicesima
        tornata: lo stesso vale per FOLLOW tra personaggi giocanti
        (world/gruppo.py) - confermato dalla fonte: "The FOLLOW command
        will force your character to tag along... following them from
        room to room"."""
        super().at_post_move(source_location, move_type=move_type, **kwargs)
        if self.db.seguaci:
            from world.seguaci import sposta_seguaci
            sposta_seguaci(self)
        if self.db.seguaci_giocatori:
            from world.gruppo import sposta_seguaci_giocatori
            # Audit del 15 dicembre 2026 (CMB-10): con la stanza di partenza,
            # per seguire solo chi cammina
            sposta_seguaci_giocatori(self, source_location)
        if self.db.incantesimo_in_corso:
            # Fase K, ventitreesima tornata: helps/spell_casting.txt,
            # "you can stop casting a spell... by leaving the room."
            from world.magic import interrompi_lancio
            interrompi_lancio(self, T("Ti allontani, interrompendo il tuo incantesimo.",
                                      "You move away, interrupting your spell."))
        from world.dreamlands import in_dreamlands
        if in_dreamlands(self.location) and not self.location.db.indagine:
            # Fase K, ventiseiesima tornata: helps/dreaming.txt (via
            # recurring_dream.txt) - RECURRING DREAM riporta "all'ultimo
            # punto in cui si sognava": aggiornato ad ogni spostamento
            # dentro le Dreamlands, non solo al primo ingresso. I sogni delle
            # indagini no: ci si entra solo a caso aperto (world/indagini/).
            self.db.ultimo_sogno = self.location

        # GMCP: dice al client dove siamo finiti, cosi' Mudlet puo'
        # disegnare la mappa (world/gmcp.py). Silenzioso per i client che
        # non lo supportano, e non puo' impedire lo spostamento.
        from world.gmcp import invia_stanza, invia_vitali
        invia_stanza(self)
        invia_vitali(self)
        if self.location is not None and self.location.db.caso_harlow == "caso_camera":
            # L'indagine guidata: la scena viene dopo la descrizione della stanza
            from world.caso_harlow import arriva_nella_camera
            arriva_nella_camera(self)

    def at_post_puppet(self, **kwargs):
        """Al login manda subito i dati GMCP: senza questo il client
        resterebbe senza mappa ne' barre fino al primo spostamento."""
        # Audit del 15 dicembre 2026 (CMB-9): chi si ricollega durante il
        # tempo di grazia riprende il personaggio dov'e', in mezzo allo
        # scontro. Niente «entra in gioco» alla stanza: non ne era uscito.
        from world.grazia import combatte, termina_grazia

        if termina_grazia(self) and combatte(self):
            from world.lingua import _gettext_bilingue

            self.account.db._last_puppet = self
            self.msg(_gettext_bilingue("\nYou become |c{name}|n.\n").format(name=self.key))  # non tradurre: msgid di Evennia, gia' bilingue
            self.msg(T("|gRiprendi il controllo: sei ancora nel mezzo del combattimento!|n",
                       "|gYou take control again: you are still in the middle of the fight!|n"))
            self.msg((self.at_look(self.location), {"type": "look"}), options=None)
            self.location.msg_contents(T("{chi} torna in se'.", "{chi} comes back to their senses."),
                                       mapping={"chi": self}, exclude=[self])
        else:
            super().at_post_puppet(**kwargs)
        # Audit del 15 dicembre 2026 (ECO-18): la data dell'ultimo ingresso,
        # per gli interessi bancari di chi non gioca da tempo (world/banca.py)
        from django.utils import timezone
        self.db.ultimo_accesso = timezone.now()
        from world.gmcp import invia_tutto
        invia_tutto(self)
        # Primo ingresso: da dove cominciare (world/caso_harlow.py)
        from world.caso_harlow import accogli
        prima_volta = not self.db.accolto
        accogli(self)
        # Il giornale del giorno, a chi non l'ha ancora letto (world/giornale.py)
        if not prima_volta:
            from world.giornale import avvisa_all_ingresso
            avvisa_all_ingresso(self)
            from world.invasione import avviso_al_rientro
            avviso_al_rientro(self)

    def costo_train_attributo(self, attr):
        """Il costo sale di 1 train ogni volta che alleni lo STESSO
        attributo (1a volta 1 train, 2a volta 2, 3a volta 3, ecc.) -
        confermato dalla fonte (helps/train.txt)."""
        spesi = self.db.train_spesi or {}
        return spesi.get(attr, 0) + 1

    def train_attributo(self, attr):
        """TRAIN <attributo>: aumenta di 1 punto un attributo grezzo. Il
        costo in train sale ogni volta (vedi costo_train_attributo). La
        Fortuna e' esclusa (vedi ATTRIBUTI_ALLENABILI)."""
        if attr not in ATTRIBUTI_BASE:
            return False, T("Attributo sconosciuto.", "Unknown attribute.")
        if attr == "luck":
            return False, T("La Fortuna non puo' essere allenata.", "Luck cannot be trained.")
        costo = self.costo_train_attributo(attr)
        if (self.db.trains or 0) < costo:
            # Audit del 15 dicembre 2026 (ECO-16): «Ti servono 1 train»
            if costo == 1:
                return False, T("Ti serve 1 train per allenare di nuovo questo attributo.",
                                "You need 1 train to train this attribute again.")
            return False, T("Ti servono {costo} train per allenare di nuovo questo attributo.",
                            "You need {costo} trains to train this attribute again.").format(costo=costo)
        self.attributes.add(
            f"stat_{attr}",
            self.attributes.get(f"stat_{attr}", default=0, category="cthulhu") + 1,
            category="cthulhu",
        )
        self.db.trains -= costo
        spesi = self.db.train_spesi or {}
        spesi[attr] = spesi.get(attr, 0) + 1
        self.db.train_spesi = spesi
        if attr in ("int", "wis"):
            # helps/sanity.txt: "Training your Intelligence decreases
            # your sanity, while training your Wisdom increases it."
            from world.sanita import sanita_da_train_attributo
            sanita_da_train_attributo(self, attr)
        return True, T(
            "Il tuo {attr} e' aumentato di 1 (costo: {costo} train). "
            "La prossima volta costera' {prossimo} train.",
            "Your {attr} has increased by 1 (cost: {costo} train). "
            "Next time it will cost {prossimo} train.",
        ).format(attr=attr.upper(), costo=costo, prossimo=costo + 1)

    def train_extra(self, tipo):
        """TRAIN HP/MANA/MOVE/PRACTICE/SANITY: opzioni confermate dalla
        fonte oltre agli attributi grezzi (helps/train.txt); qui a costo
        fisso di 1 train ciascuna (la fonte non specifica il costo esatto
        di queste, solo che esistono)."""
        info = TRAIN_EXTRA.get(tipo)
        if not info:
            return False, T("Opzione di train sconosciuta.", "Unknown train option.")
        etichetta, campo, quantita = info
        if (self.db.trains or 0) < 1:
            return False, T("Non hai trains a sufficienza.", "You don't have enough trains.")
        self.db.trains -= 1
        setattr(self.db, campo, (getattr(self.db, campo) or 0) + quantita)
        return True, T("{etichetta} aumentato di {quantita} (ora {ora}).",
                       "{etichetta} increased by {quantita} (now {ora}).").format(
            etichetta=etichetta, quantita=quantita, ora=getattr(self.db, campo))

    def pratica_skill(self, skill_id):
        """PRACTICE: da solo, senza insegnante. Richiede di conoscere gia'
        la skill (rating presente, anche a 0) e costa 1 practice."""
        skills = self.db.skills or {}
        if skill_id not in skills:
            return False, T("Non conosci questa skill: non puoi praticarla.",
                            "You don't know this skill: you cannot practice it.")
        if (self.db.practices or 0) < 1:
            return False, T("Non hai practice a sufficienza.", "You don't have enough practice.")
        if skills[skill_id] >= CAP_PRACTICE:
            return False, T("Non puoi migliorare oltre {cap}% senza un insegnante.",
                            "You cannot improve beyond {cap}% solo: you need a teacher.").format(cap=CAP_PRACTICE)
        self.db.practices -= 1
        guadagno = random.randint(1, 5)
        skills[skill_id] = min(CAP_PRACTICE, skills[skill_id] + guadagno)
        self.db.skills = skills
        from world.skills import nome_skill
        return True, T("Hai praticato {skill}: ora al {valore}%.", "You practiced {skill}: now at {valore}%.").format(
            skill=nome_skill(skill_id), valore=skills[skill_id])

    def impara_da_insegnante(self, insegnante, skill_id):
        """LEARN: da un NPC insegnante che conosca quella skill. Puo'
        introdurre skill non ancora possedute. Costa 1 practice."""
        insegnabili = insegnante.db.skills_insegnabili or []
        if skill_id not in insegnabili:
            return False, T("{nome} non conosce questa materia.", "{nome} does not know this subject.").format(
                nome=N(insegnante))
        if (self.db.practices or 0) < 1:
            return False, T("Non hai practice a sufficienza.", "You don't have enough practice.")
        skills = self.db.skills or {}
        attuale = skills.get(skill_id, 0)
        # Audit del 15 dicembre 2026 (ECO-10): ogni insegnante ha il suo
        # tetto per skill (db.tetti_insegnamento, world/insegnanti.py), di
        # base CAP_LEARN: l'armaiolo porta le armi a 85, Atal l'occultismo a 95.
        from world.insegnanti import tetto_learn
        tetto = tetto_learn(insegnante, skill_id)
        if attuale >= tetto:
            return False, T("{nome} non ha piu' nulla da insegnarti su questo.",
                            "{nome} has nothing more to teach you about this.").format(nome=N(insegnante))
        self.db.practices -= 1
        guadagno = random.randint(3, 10) if attuale == 0 else random.randint(1, 5)
        skills[skill_id] = min(tetto, attuale + guadagno)
        self.db.skills = skills
        from world.skills import nome_skill
        return True, T("{nome} ti insegna {skill}: ora al {valore}%.", "{nome} teaches you {skill}: now at {valore}%.").format(
            nome=N(insegnante), skill=nome_skill(skill_id), valore=skills[skill_id])

    COSTO_MOVIMENTO_DEBATE = 15  # drena movimento a ogni tentativo (fonte: "drain the movement
                                  # points of the participants" - quantita' non specificata)

    def dibatti_skill(self, avversario, skill_id):
        """DEBATE <avversario> <skill>: gratuito in Practice, ma drena
        movimento e richiede un minimo di rating in Dibattito (skill
        'debating'). Confermato dalla fonte (helps/debate.txt): vince chi
        ha il rating di Dibattito piu' alto; il vincitore guadagna XP e
        pratica la skill, il perdente perde un po' di XP."""
        from world.esperienza import guadagna_xp

        # Audit del 15 dicembre 2026 (ECO-6): l'avversario poteva essere se
        # stessi, la stanza o un oggetto, che valevano Dibattito 0: XP e
        # skill gratis, da soli, ovunque. Ora serve un altro essere vivente,
        # nella stessa stanza, che sappia dibattere (helps/debate.txt: "Not
        # every character or NPC is capable of debating").
        if avversario is self:
            return False, T("Non puoi dibattere con te stesso/a.", "You cannot debate with yourself.")
        if (not hasattr(avversario, "subisci_danno") or avversario.location != self.location
                or (getattr(avversario.db, "hp", 1) or 0) <= 0):
            return False, T("Puoi dibattere solo con qualcuno che e' qui con te.",
                            "You can only debate with someone who is here with you.")
        if ((avversario.db.skills or {}).get("debating", 0) or 0) <= 0:
            return False, T("{nome} non sa sostenere un dibattito.",
                            "{nome} is not capable of debating.").format(nome=N(avversario))

        skills = self.db.skills or {}
        if skill_id not in skills:
            return False, T("Non puoi dibattere di qualcosa che non conosci gia'.",
                            "You cannot debate something you don't already know.")
        if skills.get("debating", 0) <= 0:
            return False, T("Non conosci ancora l'arte del Dibattito.", "You don't know the art of Debating yet.")
        if skills[skill_id] >= CAP_DEBATE:
            return False, T("Il dibattito non ti porta oltre il {cap}%.",
                            "Debating won't take you beyond {cap}%.").format(cap=CAP_DEBATE)
        if (self.db.move or 0) < self.COSTO_MOVIMENTO_DEBATE:
            return False, T("Sei troppo stanco per dibattere: ti manca il movimento.",
                            "You are too tired to debate: you lack the movement.")

        self.db.move -= self.COSTO_MOVIMENTO_DEBATE

        rating_mio = skills.get("debating", 0)
        rating_avversario = (avversario.db.skills or {}).get("debating", 0) if hasattr(avversario, "db") else 0
        vinco = random.randint(0, 100) + rating_mio > random.randint(0, 100) + rating_avversario

        from world.skills import nome_skill
        if not vinco:
            if (self.db.xp or 0) > 0:
                self.db.xp = max(0, self.db.xp - 5)
            return False, T(
                "{nome} controbatte le tue argomentazioni su "
                "{skill}: perdi il dibattito (e un po' di esperienza).",
                "{nome} rebuts your arguments on "
                "{skill}: you lose the debate (and a little experience).",
            ).format(nome=N(avversario), skill=nome_skill(skill_id))

        guadagno = 1 if random.randint(1, 100) > rating_mio else random.randint(1, 3)
        skills[skill_id] = min(CAP_DEBATE, skills[skill_id] + guadagno)
        self.db.skills = skills
        from world.esperienza import applica_moltiplicatore
        for messaggio in guadagna_xp(self, applica_moltiplicatore(10)):
            self.msg(messaggio)
        return True, T("Convinci {nome} su {skill}: ora al {valore}%.",
                       "You win {nome} over on {skill}: now at {valore}%.").format(
            nome=N(avversario), skill=nome_skill(skill_id), valore=skills[skill_id])

    def scheda(self):
        """Rappresentazione testuale minimale della scheda personaggio (SCORE)."""
        from world.races import nome_razza
        from world.professions_newbie import nome_professione, NEWBIE_PROFESSIONS
        from world.professions_avanzate import nome_professione_avanzata, PROFESSIONI_AVANZATE

        righe = [f"|w{self.key}|n"]
        if self.db.race:
            righe.append(T("Razza: {razza}", "Race: {razza}").format(razza=nome_razza(self.db.race)))
        if self.db.active_profession:
            if self.db.active_profession in PROFESSIONI_AVANZATE:
                nome_prof = nome_professione_avanzata(self.db.active_profession)
            else:
                nome_prof = nome_professione(self.db.active_profession)
            righe.append(T(
                "Professione: {prof} "
                "(livello {livello})",
                "Profession: {prof} "
                "(level {livello})",
            ).format(prof=nome_prof, livello=self.livello_professione(self.db.active_profession)))
        righe.append(T("Livello personaggio: {livello}", "Character level: {livello}").format(
            livello=self.livello_personaggio()))
        righe.append(
            T("STR {str} INT {int} WIS {wis} DEX {dex} CON {con} FOR.{luck} CAR.{cha}",
              "STR {str} INT {int} WIS {wis} DEX {dex} CON {con} LUCK {luck} CHA {cha}").format(
                **{a: self.valore_attributo(a) for a in ATTRIBUTI_BASE}
            )
        )
        righe.append(T("HP {hp}/{hp_max}  Mana {mana}/{mana_max}  "
                       "Movimento {move}/{move_max}",
                       "HP {hp}/{hp_max}  Mana {mana}/{mana_max}  "
                       "Movement {move}/{move_max}").format(
            hp=self.db.hp, hp_max=self.db.hp_max, mana=self.db.mana, mana_max=self.db.mana_max,
            move=self.db.move, move_max=self.db.move_max))
        # Fase K, ventiduesima tornata: HITR/DAMR (helps/hitroll.txt) -
        # i bonus temporanei esistevano gia' (usati davvero dalle formule
        # in typeclasses/living.py) ma non comparivano mai su SCORE.
        righe.append(f"HITR {self.db.bonus_colpire or 0:+d}  DAMR {self.db.bonus_danno_temp or 0:+d}")  # non tradurre (uguale in inglese)
        # Fase K, ventisettesima tornata: helps/money.txt - la scheda
        # mostra solo la valuta di DEFAULT della zona attuale, non
        # sempre l'Oro (MONEY/WORTH mostra il totale di tutte e 5).
        from world.valute import valuta_locale, saldo, NOMI_VALUTE
        valuta_qui = valuta_locale(self.location)
        righe.append(T("Sanity {sanity}/{sanity_max}  Fama {fama}  "
                       "{valuta} {saldo}",
                       "Sanity {sanity}/{sanity_max}  Fame {fama}  "
                       "{valuta} {saldo}").format(
            sanity=self.db.sanity, sanity_max=self.db.sanity_max, fama=self.db.fame,
            valuta=NOMI_VALUTE[valuta_qui], saldo=saldo(self, valuta_qui)))
        # Fase K, ventiseiesima tornata: campi COUNT/MSTATUS confermati
        # dalla fonte (helps/bounty.txt) - mancavano del tutto dalla
        # scheda, nonostante mission_prossima_disponibile/db.missione
        # esistessero gia'.
        from world.pk import tempo_missione, stato_missione
        righe.append(f"COUNT {tempo_missione(self)}  MSTATUS {stato_missione(self)}")  # non tradurre (uguale in inglese)
        # Fase K, ventisettesima tornata: helps/sacrifice.txt - "The deity
        # you are currently worshiping is displayed on your Score Sheet,
        # along with your current piety."
        if self.db.divinita:
            from world.worship import nome_divinita
            righe.append(T("Divinita': {dio}  Pieta': {pieta}", "God: {dio}  Piety: {pieta}").format(
                dio=nome_divinita(self.db.divinita), pieta=self.db.pieta or 0))
        from world.sopravvivenza import stato_bisogno
        appetito = stato_bisogno(self.db.appetito or 0)
        sete = stato_bisogno(self.db.sete or 0)
        # rendi(..., "it"): il confronto e' con la chiave italiana, anche se
        # stato_bisogno restituisce un testo bilingue creato in inglese
        if rendi(appetito, "it") != "nessuno" or rendi(sete, "it") != "nessuno":
            righe.append(T("Fame: {appetito}  Sete: {sete}", "Hunger: {appetito}  Thirst: {sete}").format(
                appetito=appetito, sete=sete))
        righe.append(f"Practices {self.db.practices}  Trains {self.db.trains}")  # non tradurre (uguale in inglese)
        return unisci("\n", righe)
