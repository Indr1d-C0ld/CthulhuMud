"""
Il motore delle indagini (22 dicembre 2026, punto 4 del piano).

Contenuto ORIGINALE del porting. Il caso Harlow (world/caso_harlow.py) e'
una lezione guidata, a tappe fisse, e resta com'e'. Qui invece un caso e'
un mucchio di indizi da trovare in qualsiasi ordine, e la soluzione la
mette insieme il giocatore:

- LOOK su un dettaglio e ASK a un personaggio danno INDIZI;
- COMBINE (COLLEGA) unisce due indizi: se il nesso c'e' nasce una
  DEDUZIONE, altrimenti la mente vacilla un poco (perdita di sanita');
- con le deduzioni giuste, nel luogo giusto, CHOOSE (SCEGLI) porta a uno
  dei finali;
- NOTEBOOK mostra indizi e deduzioni, ma non detta il prossimo passo:
  quello si chiede, con NOTEBOOK HINT (TACCUINO AIUTO).

Un caso e' un'istanza di Caso, scritta come dati in un modulo suo (vedi
world/indagini/necrologio.py) ed elencata in world/indagini/__init__.py.

STATO
-----
Sta tutto sul personaggio, in db.indagini = {id del caso: {"fase",
"indizi", "deduzioni", "segni", "provate", "finale"}}: luoghi e PNG sono di
tutti, ogni giocatore vive il suo caso. I dettagli dei casi NON sono
oggetti di scena della stanza (db.eds): li conosce solo il motore, cosi'
possono cambiare da un giocatore all'altro e il popolamento della
scenografia non li tocca.

I testi di un caso (indizi, deduzioni, dettagli, battute, aiuti, finali) sono
un T oppure una funzione(personaggio) -> T, se cambiano da un giocatore
all'altro. Quello che distingue la partita di un giocatore, come il colpevole,
lo decide Caso.prepara all'apertura e resta in stato.dati.

Un caso puo' avere personaggi suoi (Abitante), che vivono nelle sue stanze, e
un sogno (Sogno): DREAM nella stanza giusta porta di la' senza tiri, WAKE
riporta indietro. Le stanze del sogno hanno il tag che comincia con
PREFISSO_SOGNO: per il resto del gioco fanno parte delle Dreamlands.
"""

from dataclasses import dataclass, field
from typing import Callable, Optional

from evennia.utils import create, search
from evennia.utils.dbserialize import deserialize

from world.lingua import N, T, imposta_bilingue, imposta_inglese, unisci

# Come le stanze del caso Harlow: i mostri erranti si muovono solo fra le
# stanze della loro zona, e in queste non entrano.
CATEGORIA_STANZE = "start_room"
CATEGORIA_EDIFICI = "arkham_building"
CATEGORIA_ABITANTI = "caso_png"
PREFISSO_SOGNO = "caso_sogno_"  # lo conosce anche world/dreamlands.py

NON_INIZIATO, APERTO, RITORNO, CONCLUSO = range(4)

SANITA_NESSO_SBAGLIATO = 1
# Sotto questa soglia i nessi sbagliati non costano piu' nulla: un'indagine
# non deve portare alla follia chi sta solo provando a ragionare.
SANITA_MINIMA_PER_PAGARE = 30


# ---------------------------------------------------------------------
# I mattoni di un caso
# ---------------------------------------------------------------------
@dataclass
class Indizio:
    """`parole`: come si chiama in COMBINE; la prima di ogni lingua e'
    quella mostrata nel taccuino."""
    parole: tuple
    parole_en: tuple
    testo: object


@dataclass
class Deduzione:
    """Nasce unendo due indizi. `coppie`: le coppie che la fanno scattare, o
    una funzione(stato) che le da'."""
    coppie: object
    testo: object     # che cosa si capisce, sul momento
    nota: object      # come resta nel taccuino


@dataclass
class Dettaglio:
    """Qualcosa da guardare in un luogo del caso."""
    parole: tuple
    parole_en: tuple
    testo: object
    indizio: Optional[str] = None
    se: Optional[Callable] = None      # funzione(stato) -> bool
    dopo: Optional[Callable] = None    # funzione(caso, personaggio)


@dataclass
class Battuta:
    """Che cosa risponde un PNG. `parole` vuoto = quando gli si parla senza
    un argomento; `sempre` = qualunque cosa gli si chieda. Vale la prima
    battuta adatta, nell'ordine in cui sono scritte."""
    parole: tuple
    testo: object
    indizio: Optional[str] = None
    segno: Optional[str] = None
    se: Optional[Callable] = None      # funzione(stato) -> bool
    dopo: Optional[Callable] = None    # funzione(caso, personaggio, png)
    sempre: bool = False


@dataclass
class Stanza:
    nome: T
    descrizione: T


@dataclass
class Uscita:
    """`segno`: il segno che il giocatore deve avere per passare; `chiusa`:
    che cosa legge chi non ce l'ha."""
    da: str
    chiave: str
    nome_en: str
    alias_en: tuple
    a: str
    segno: Optional[str] = None
    chiusa: Optional[T] = None


@dataclass
class Abitante:
    """Un personaggio che esiste solo per un caso; nessuno gli puo' fare del
    male. La sua chiave in Caso.abitanti vale anche in Caso.battute."""
    luogo: str                         # il tag di una stanza del caso
    nome: T
    descrizione: T
    alias: tuple = ()
    alias_en: tuple = ()
    aspetto: Optional[Callable] = None  # funzione(stato) -> T o None: com'e' per chi lo guarda
    scosso: Optional[Callable] = None   # funzione(stato) -> T: che cosa succede con WAKE


@dataclass
class Sogno:
    """DREAM nella stanza `da`, a caso aperto, porta nella stanza `a`; WAKE
    riporta a `da`. I due testi sono funzioni(personaggio) -> T, o T."""
    da: str
    a: str
    discesa: object
    risveglio: object


class Stato:
    """Lo stato di un caso per un personaggio. Si legge liberamente; ogni
    modifica viene salvata subito."""

    def __init__(self, personaggio, caso_id):
        self._personaggio, self._caso_id = personaggio, caso_id
        tutti = deserialize(personaggio.db.indagini) or {}
        dati = tutti.get(caso_id) or {}
        self.fase = dati.get("fase", NON_INIZIATO)
        self.indizi = list(dati.get("indizi") or [])
        self.deduzioni = list(dati.get("deduzioni") or [])
        self.segni = list(dati.get("segni") or [])
        self.provate = [tuple(p) for p in dati.get("provate") or []]
        self.finale = dati.get("finale")
        self.dati = dict(dati.get("dati") or {})

    @property
    def aperto(self):
        return self.fase == APERTO

    def ha(self, *indizi):
        return set(indizi) <= set(self.indizi)

    def sa(self, *deduzioni):
        return set(deduzioni) <= set(self.deduzioni)

    def segnato(self, segno):
        return segno in self.segni

    def abilita(self, skill):
        return self._personaggio.skill_rating(skill)

    def salva(self):
        tutti = deserialize(self._personaggio.db.indagini) or {}
        tutti[self._caso_id] = {
            "fase": self.fase, "indizi": self.indizi, "deduzioni": self.deduzioni,
            "segni": self.segni, "provate": [list(p) for p in self.provate], "finale": self.finale,
            "dati": self.dati,
        }
        self._personaggio.db.indagini = tutti


def e_giocatore(personaggio):
    return bool(personaggio is not None and hasattr(personaggio, "is_typeclass")
                and personaggio.is_typeclass("typeclasses.characters.Character", exact=False))


def stanza_con_tag(tag):
    for categoria in (CATEGORIA_STANZE, CATEGORIA_EDIFICI):
        trovate = search.search_tag(tag, category=categoria)
        if trovate:
            return trovate[0]
    return None


def luogo_di(oggetto):
    """Il tag del luogo in cui si trova `oggetto`: una stanza di un caso o
    un edificio di Arkham. None altrove."""
    stanza = getattr(oggetto, "location", None)
    if stanza is None:
        return None
    edifici = stanza.tags.get(category=CATEGORIA_EDIFICI, return_list=True)
    return stanza.db.indagine or (edifici[0] if edifici else None)


def dice(png, personaggio, testo):
    personaggio.msg(T('{png} dice: "{testo}"', '{png} says: "{testo}"').format(png=N(png), testo=testo))


def testo_per(testo, personaggio):
    """Il testo di un caso per questo giocatore."""
    return testo(personaggio) if callable(testo) else testo


def scegli_battuta(battute, stato, parole):
    """La prima battuta adatta. Con un argomento valgono solo quelle che lo
    riconoscono; senza, solo quelle senza parole."""
    parole = set(parole)
    for battuta in battute:
        if battuta.se is not None and not battuta.se(stato):
            continue
        if battuta.sempre or ((parole & set(battuta.parole)) if parole else not battuta.parole):
            return battuta
    return None


# ---------------------------------------------------------------------
# Un caso
# ---------------------------------------------------------------------
@dataclass
class Caso:
    id: str
    id_en: str
    titolo: T
    deed: str
    inizio: T                   # QUEST LIST: come si comincia
    stanze: dict = field(default_factory=dict)      # tag -> Stanza
    uscite: tuple = ()
    indizi: dict = field(default_factory=dict)      # id -> Indizio
    deduzioni: dict = field(default_factory=dict)   # id -> Deduzione
    dettagli: dict = field(default_factory=dict)    # tag del luogo -> [Dettaglio]
    battute: dict = field(default_factory=dict)     # tag del luogo -> [Battuta]
    aiuti: tuple = ()           # ((funzione(stato) -> bool, T), ...): vale il primo
    finali: dict = field(default_factory=dict)      # id -> T, la riga del taccuino
    abitanti: dict = field(default_factory=dict)    # chiave -> Abitante
    sogno: Optional[Sogno] = None
    scelte: Optional[Callable] = None   # funzione(caso, personaggio, stato) -> T o None
    scegli: Optional[Callable] = None   # funzione(caso, personaggio, stato, parole)
    prepara: Optional[Callable] = None  # funzione(stato), all'apertura: riempie stato.dati
    # funzione(stato, indizio, indizio) -> T o None: perche' due indizi non si legano
    mancato: Optional[Callable] = None
    xp: int = 0
    oro: int = 0
    practice: int = 0

    # ---- stato ----
    def stato(self, personaggio):
        return Stato(personaggio, self.id)

    def registra(self, personaggio, che_cosa, **dati):
        """Un evento per la regia: non deve mai rompere il gioco."""
        try:
            from world.regia import eventi

            stato = self.stato(personaggio)
            eventi.registra("caso", f"{personaggio.key}: {self.titolo.per('it')}, {che_cosa}",  # non tradurre
                            personaggio=personaggio.key, caso=self.id, tappa=stato.fase,
                            finale=stato.finale, **dati)
        except Exception:
            pass

    def inizia(self, personaggio):
        stato = self.stato(personaggio)
        if stato.fase != NON_INIZIATO:
            return
        stato.fase = APERTO
        if self.prepara:
            self.prepara(stato)
        stato.salva()
        personaggio.msg(T(
            "\n|yHai iniziato un'indagine: {titolo}.|n\n"
            "  |wGUARDA|n i dettagli e |wCHIEDI|n alla gente: gli indizi vanno nel |wTACCUINO|n.\n"
            "  |wCOLLEGA <indizio> <indizio>|n quando credi che due indizi parlino della stessa cosa.\n"
            "  |wTACCUINO AIUTO|n se non sai piu' dove andare.",
            "\n|yYou have begun an investigation: {titolo}.|n\n"
            "  |wLOOK|n at details and |wASK|n people: the clues go into your |wNOTEBOOK|n.\n"
            "  |wCOMBINE <clue> <clue>|n when you think two clues speak of the same thing.\n"
            "  |wNOTEBOOK HINT|n if you no longer know where to go.").format(titolo=self.titolo))
        self.registra(personaggio, "aperto")  # non tradurre

    def aggiungi_indizio(self, personaggio, indizio):
        """True se e' nuovo."""
        stato = self.stato(personaggio)
        if not stato.aperto or indizio in stato.indizi:
            return False
        stato.indizi.append(indizio)
        stato.salva()
        voce = self.indizi[indizio]
        personaggio.msg(T("|y[Nuovo indizio: {nome}]|n", "|y[New clue: {nome}]|n").format(
            nome=T(voce.parole[0], voce.parole_en[0])))
        return True

    def segna(self, personaggio, segno):
        stato = self.stato(personaggio)
        if segno not in stato.segni:
            stato.segni.append(segno)
            stato.salva()

    # ---- ASK ----
    def battuta(self, personaggio, luogo, parole):
        return scegli_battuta(self.battute.get(luogo, ()), self.stato(personaggio), parole)

    def recita(self, personaggio, png, battuta):
        dice(png, personaggio, testo_per(battuta.testo, personaggio))
        if battuta.segno:
            self.segna(personaggio, battuta.segno)
        if battuta.dopo:
            battuta.dopo(self, personaggio, png)
        if battuta.indizio:
            self.aggiungi_indizio(personaggio, battuta.indizio)

    # ---- LOOK ----
    def guarda(self, personaggio, luogo, parola):
        """Il dettaglio guardato, o None. Chi non ha aperto il caso legge
        solo quelli senza condizioni, e non ne ricava indizi."""
        stato = self.stato(personaggio)
        for dettaglio in self.dettagli.get(luogo, ()):
            if parola not in dettaglio.parole and parola not in dettaglio.parole_en:
                continue
            if dettaglio.se is not None and not dettaglio.se(stato):
                continue
            personaggio.msg(testo_per(dettaglio.testo, personaggio))
            if stato.fase == NON_INIZIATO and dettaglio.indizio:
                personaggio.msg(T("(C'e' sotto una storia. {inizio})", "(There is a story behind this. {inizio})").format(
                    inizio=self.inizio))
            if stato.aperto:
                if dettaglio.dopo:
                    dettaglio.dopo(self, personaggio)
                if dettaglio.indizio:
                    self.aggiungi_indizio(personaggio, dettaglio.indizio)
            return True
        return False

    # ---- COMBINE ----
    def indizi_nominati(self, stato, parole):
        """Gli indizi gia' trovati che le parole nominano, senza ripetizioni."""
        nominati = []
        for parola in parole:
            for indizio in stato.indizi:
                voce = self.indizi[indizio]
                if (parola in voce.parole or parola in voce.parole_en) and indizio not in nominati:
                    nominati.append(indizio)
        return nominati

    def collega(self, personaggio, uno, due):
        stato = self.stato(personaggio)
        coppia = tuple(sorted((uno, due)))
        for chiave, deduzione in self.deduzioni.items():
            coppie = deduzione.coppie(stato) if callable(deduzione.coppie) else deduzione.coppie
            if coppia not in [tuple(sorted(c)) for c in coppie]:
                continue
            if chiave in stato.deduzioni:
                personaggio.msg(T("Lo sai gia': {nota}", "You already know: {nota}").format(
                    nota=testo_per(deduzione.nota, personaggio)))
                return True
            stato.deduzioni.append(chiave)
            stato.salva()
            personaggio.msg(testo_per(deduzione.testo, personaggio))
            personaggio.msg(T("|y[Nuova deduzione nel taccuino]|n", "|y[New deduction in your notebook]|n"))
            self.registra(personaggio, f"deduzione {chiave}", deduzione=chiave)
            return True
        if coppia in stato.provate:
            personaggio.msg(T("Ci hai gia' pensato: fra questi due non c'e' nesso.",
                              "You have thought about this already: there is no link between these two."))
            return False
        stato.provate.append(coppia)
        stato.salva()
        personaggio.msg((self.mancato(stato, uno, due) if self.mancato else None) or T(
            "Li tieni uno accanto all'altro finche' le parole perdono senso. Non c'e' nesso, "
            "o non sei in grado di vederlo.",
            "You hold them side by side until the words lose their meaning. There is no link, "
            "or you are not able to see it."))
        if (personaggio.db.sanity or 0) > SANITA_MINIMA_PER_PAGARE:
            from world.sanita import perdi_sanita

            perdi_sanita(personaggio, SANITA_NESSO_SBAGLIATO)
        return False

    # ---- finale ----
    def risolvi(self, personaggio, finale, testo):
        """La scelta e' fatta: resta da raccontarla a chi ha aperto il caso."""
        stato = self.stato(personaggio)
        if not stato.aperto:
            return
        stato.finale, stato.fase = finale, RITORNO
        stato.salva()
        personaggio.msg(testo)
        self.registra(personaggio, f"finale {finale}")

    def concludi(self, personaggio):
        from world.esperienza import guadagna_xp
        from world.imprese import assegna_impresa

        stato = self.stato(personaggio)
        if stato.fase != RITORNO:
            return
        stato.fase = CONCLUSO
        stato.salva()
        assegna_impresa(personaggio, self.deed)
        personaggio.db.gold = (personaggio.db.gold or 0) + self.oro
        personaggio.db.practices = (personaggio.db.practices or 0) + self.practice
        personaggio.msg(T(
            "\n|yCaso chiuso: {titolo}.|n Ricevi {xp} punti esperienza, {oro} monete d'oro e {practice} practice.",
            "\n|yCase closed: {titolo}.|n You receive {xp} experience points, {oro} gold pieces and {practice} "
            "practices.").format(titolo=self.titolo, xp=self.xp, oro=self.oro, practice=self.practice))
        for messaggio in guadagna_xp(personaggio, self.xp):
            personaggio.msg(messaggio)
        self.registra(personaggio, "concluso")  # non tradurre

    # ---- NOTEBOOK e QUEST ----
    def taccuino(self, personaggio):
        stato = self.stato(personaggio)
        righe = [T("|y--- Taccuino: {titolo} ---|n", "|y--- Notebook: {titolo} ---|n").format(titolo=self.titolo)]
        if stato.indizi:
            righe.append(T("Indizi:", "Clues:"))
            for indizio in stato.indizi:
                voce = self.indizi[indizio]
                righe.append(unisci("", ["  |w", T(voce.parole[0], voce.parole_en[0]), "|n - ",
                                       testo_per(voce.testo, personaggio)]))
        else:
            righe.append(T("Ancora nessun indizio.", "No clues yet."))
        if stato.deduzioni:
            righe.append(T("Deduzioni:", "Deductions:"))
            righe.extend(unisci("", ["  - ", testo_per(self.deduzioni[d].nota, personaggio)])
                         for d in stato.deduzioni)
        if stato.finale:
            righe.append(testo_per(self.finali[stato.finale], personaggio))
        elif len(stato.indizi) > 1:
            righe.append(T("(|wCOLLEGA|n unisce due indizi; |wTACCUINO AIUTO|n se sei fermo.)",
                           "(|wCOMBINE|n links two clues; |wNOTEBOOK HINT|n if you are stuck.)"))
        return unisci("\n", righe)

    def aiuto(self, personaggio):
        stato = self.stato(personaggio)
        return next((testo_per(testo, personaggio) for condizione, testo in self.aiuti if condizione(stato)), None)

    def stato_quest(self, personaggio):
        stato = self.stato(personaggio)
        if stato.fase == CONCLUSO:
            return T("completata", "completed")
        if stato.fase == NON_INIZIATO:
            return self.inizio
        return T("in corso: {n} indizi su {tutti} (TACCUINO)", "in progress: {n} clues of {tutti} (NOTEBOOK)").format(
            n=len(stato.indizi), tutti=len(self.indizi))

    # ---- il sogno ----
    def addormenta(self, personaggio):
        """DREAM nella stanza del sogno: quante volte si e' scesi resta in
        stato.dati["discese"]."""
        stato = self.stato(personaggio)
        stato.dati["discese"] = stato.dati.get("discese", 0) + 1
        stato.salva()
        personaggio.msg(testo_per(self.sogno.discesa, personaggio))
        return self.sposta(personaggio, self.sogno.a)

    def sposta(self, personaggio, tag):
        """Porta il personaggio in una stanza del caso, in piedi. False se la
        stanza non c'e'."""
        from world.posizione import IN_PIEDI

        stanza = stanza_con_tag(tag)
        if stanza is None:
            return False
        personaggio.db.posizione = IN_PIEDI
        personaggio.move_to(stanza, quiet=True, move_type="teleport")
        return True

    # ---- mondo ----
    def costruisci(self):
        """Crea, o completa, stanze e uscite. Idempotente; ritorna quante cose
        ha creato. Se manca un edificio di Arkham non fa niente."""
        luoghi = {}
        for uscita in self.uscite:
            for tag in (uscita.da, uscita.a):
                if tag not in self.stanze:
                    luoghi[tag] = stanza_con_tag(tag)
        if not all(luoghi.values()):
            return 0
        creati = 0
        for tag, voce in self.stanze.items():
            stanza = stanza_con_tag(tag)
            if stanza is None:
                stanza = create.create_object("typeclasses.rooms.Room", key=voce.nome.per("it"))
                stanza.tags.add(tag, category=CATEGORIA_STANZE)
                creati += 1
            imposta_bilingue(stanza, "desc", voce.descrizione)
            imposta_inglese(stanza, nome=voce.nome.per("en"))
            stanza.db.indagine = tag
            luoghi[tag] = stanza
        for voce in self.uscite:
            uscita = next((e for e in luoghi[voce.da].exits if e.key == voce.chiave), None)
            if uscita is None:
                uscita = create.create_object("typeclasses.exits.Exit", key=voce.chiave,
                                              location=luoghi[voce.da], destination=luoghi[voce.a])
                creati += 1
            imposta_inglese(uscita, nome=voce.nome_en, alias=voce.alias_en)
            uscita.db.indagine = self.id
        for chiave, voce in self.abitanti.items():
            trovati = search.search_tag(chiave, category=CATEGORIA_ABITANTI)
            png = trovati[0] if trovati else None
            if png is None:
                png = create.create_object("typeclasses.npcs.NPC", key=voce.nome.per("it"),
                                           location=luoghi[voce.luogo], home=luoghi[voce.luogo])
                png.tags.add(chiave, category=CATEGORIA_ABITANTI)
                creati += 1
            elif png.location != luoghi[voce.luogo]:
                png.move_to(luoghi[voce.luogo], quiet=True, move_type="teleport")
            png.db.indagine = chiave
            png.db.intoccabile = True
            png.aliases.add(list(voce.alias))
            imposta_bilingue(png, "desc", voce.descrizione)
            imposta_inglese(png, nome=voce.nome.per("en"), alias=voce.alias_en)
        return creati

    def uscita_permessa(self, uscita, personaggio):
        voce = next((v for v in self.uscite if v.segno and v.chiave == uscita.key
                     and stanza_con_tag(v.da) == uscita.location), None)
        if voce is None:
            return True
        if not e_giocatore(personaggio):
            return False
        if self.stato(personaggio).segnato(voce.segno) or personaggio.locks.check_lockstring(
                personaggio, "perm(Builder)"):
            return True
        personaggio.msg(voce.chiusa)
        return False
