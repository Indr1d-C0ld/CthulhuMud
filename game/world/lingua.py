"""
Le due lingue del gioco: italiano e inglese.

COME FUNZIONA, IN BREVE
-----------------------
Ogni testo che un giocatore puo' leggere si scrive in tutte e due le
lingue, una accanto all'altra:

    from world.lingua import T

    caller.msg(T("Non hai abbastanza oro.", "You don't have enough gold."))
    caller.msg(T("Hai {n} monete.", "You have {n} coins.").format(n=n))

T() restituisce un Testo: una stringa che sa ancora com'e' nell'altra
lingua. La scelta della versione giusta avviene il piu' tardi possibile:

- quando il Testo arriva alla sessione di un giocatore (ServerSession.
  data_out, in server/conf/serversession.py), che lo mostra nella lingua
  di quel giocatore;
- nei messaggi alla stanza (ObjectParent.msg_contents), destinatario per
  destinatario: "X attacca Y" esce in italiano per chi gioca in italiano
  e in inglese per chi gioca in inglese.

Finche' resta un Testo, quindi, non importa CHI riceve il messaggio: il
giocatore che ha dato il comando, il bersaglio, la stanza, un canale.

LA LINGUA ATTIVA
----------------
Il Testo e' anche una str vera e propria. La LINGUA ATTIVA e' la lingua
di chi ha mandato il comando in esecuzione: ServerSession.data_in
(server/conf/serversession.py) la imposta per ogni ingresso dal client
(testo, GMCP, client web) e la ripristina alla fine; l'accesso
(Account.at_post_login) fa lo stesso. Seguono la lingua attiva:
str(testo), format/f-string, i metodi che restituiscono una stringa
(.upper(), .strip(), .replace()...: il risultato resta un Testo), lo
slicing (testo[:12], anche dentro utils.crop), len(), `in`, l'iterazione,
gli ordinamenti (<, sorted) e split/startswith/find e simili. Cosi' anche
il codice che compone i testi "a mano" (join, EvTable, .upper()...)
produce la lingua di chi ha dato il comando, che nella grande
maggioranza dei casi e' anche chi legge.

NON seguono la lingua attiva, e restano nella lingua in cui il Testo e'
nato: l'uguaglianza e l'hash (testo == "...", chiave di dizionario), e
tutto cio' che legge la stringa "dal C" senza passare dai metodi: le
espressioni regolari (re.sub, strip_ansi, il parser dei colori di
ANSIString), json. Per questi casi si passa prima da str(testo).
(Audit del 15 dicembre 2026, LIN-7 e LIN-14.)

I messaggi di Evennia stesso (tradotti con gettext) sono Testo bilingui
(gettext_evennia_bilingue) e seguono chi li riceve, come i nostri; quelli
che Evennia traduce una volta sola al caricamento (costanti di modulo e
di classe, argomenti predefiniti) si rifanno bilingui all'avvio
(costanti_evennia_bilingui). La lingua attiva fa anche da lingua di
Django, per il resto.

Fuori da un comando (tick, script, ritardi) la lingua attiva e'
l'italiano: li' conta che il messaggio arrivi come Testo, oppure che si
componga dentro `con_lingua(lingua_di(destinatario))`.

COSA NON FARE
-------------
- Non salvare un Testo negli attributi (obj.db.x = T(...), ne' dentro
  una lista o un dizionario salvati: append, d[k] = ...). Il database di
  Evennia non lo sa serializzare: _proteggi_salvataggi lo riduce
  all'italiano (si perde l'inglese, non il dato), anche dentro le
  collezioni gia' salvate. Per i dati del mondo ci sono gli attributi
  gemelli in inglese (nome_en, desc_en), vedi imposta_inglese().
- Non costruire T() con f-string: T(f"Hai {n} monete", ...) fissa il
  testo prima della traduzione. Si scrive T("Hai {n} monete.", "You
  have {n} coins.").format(n=n).
- "\\n".join([...]) con un separatore normale restituisce una str piatta
  (nella lingua attiva). Se il risultato va a un destinatario diverso da
  chi ha dato il comando, usare unisci("\\n", [...]).

Vedi TRADUZIONE.md nella radice del repository per le regole complete.
"""

import threading
from collections import OrderedDict, defaultdict, deque
from contextlib import contextmanager

LINGUE = ("it", "en")
LINGUA_PREDEFINITA = "it"
NOMI_LINGUE = {"it": "Italiano", "en": "English"}

_stato = {"attiva": LINGUA_PREDEFINITA}


# ------------------------------------------------------------------ lingua


def normalizza(lingua):
    """'en', 'EN', 'english', 'inglese' -> 'en'; tutto il resto -> 'it'
    se riconosciuto come italiano, altrimenti None."""
    if not lingua:
        return None
    s = str(lingua).strip().lower()
    if s in ("en", "eng", "english", "inglese", "ingl"):
        return "en"
    if s in ("it", "ita", "italiano", "italian"):
        return "it"
    return None


_FILO_PRINCIPALE = threading.get_ident()


def lingua_attiva():
    """La lingua attiva. Nel filo principale del server (il reactor, dove
    girano comandi, tick e script) e' quella impostata per il comando in
    corso. Le pagine del sito girano invece in fili a parte, con la
    lingua della richiesta attivata da Django: li' vale quella."""
    if threading.get_ident() != _FILO_PRINCIPALE:
        try:
            from django.utils import translation

            return normalizza(translation.get_language()) or LINGUA_PREDEFINITA
        except Exception:
            return LINGUA_PREDEFINITA
    return _stato["attiva"]


def imposta_lingua_attiva(lingua):
    """Imposta la lingua attiva del gioco e quella di Django (i testi di
    Evennia tradotti con gettext). Fuori dal filo principale tocca solo
    Django, che e' per filo."""
    lingua = lingua if lingua in LINGUE else LINGUA_PREDEFINITA
    if threading.get_ident() == _FILO_PRINCIPALE:
        _stato["attiva"] = lingua
    try:
        from django.utils import translation

        translation.activate(lingua)
    except Exception:  # Django non ancora pronto (import precoci)
        pass
    return lingua


@contextmanager
def con_lingua(lingua):
    """Esegue un blocco con una lingua attiva diversa, poi la ripristina.

        with con_lingua(lingua_di(bersaglio)):
            bersaglio.msg(tabella_composta_a_mano())
    """
    prima = lingua_attiva()
    imposta_lingua_attiva(lingua)
    try:
        yield
    finally:
        imposta_lingua_attiva(prima)


def lingua_di(entita):
    """La lingua in cui legge un'entita' del gioco.

    - account: la sua preferenza (db.lingua);
    - sessione: quella del suo account, o prima del login quella scelta
      nella schermata di connessione (ndb.lingua);
    - personaggio: quella dell'account che lo sta giocando; se nessuno lo
      gioca, quella dell'ultimo account (db.lingua_giocatore);
    - tutto il resto (NPC, stanze, oggetti): l'italiano.
    """
    if entita is None:
        return LINGUA_PREDEFINITA
    if isinstance(entita, str):
        return normalizza(entita) or LINGUA_PREDEFINITA
    try:
        # sessioni: hanno sessid e (forse) un account
        if hasattr(entita, "sessid") and hasattr(entita, "logged_in"):
            account = getattr(entita, "account", None)
            if account is not None:
                return account.attributes.get("lingua", default=None) or LINGUA_PREDEFINITA
            return getattr(entita.ndb, "lingua", None) or LINGUA_PREDEFINITA
        # account
        from evennia.accounts.accounts import DefaultAccount

        if isinstance(entita, DefaultAccount):
            return entita.attributes.get("lingua", default=None) or LINGUA_PREDEFINITA
        # oggetti: personaggi giocati
        account = getattr(entita, "account", None)
        if account is not None:
            return account.attributes.get("lingua", default=None) or LINGUA_PREDEFINITA
        attributi = getattr(entita, "attributes", None)
        if attributi is not None:
            return attributi.get("lingua_giocatore", default=None) or LINGUA_PREDEFINITA
    except Exception:
        pass
    return LINGUA_PREDEFINITA


def imposta_lingua_account(account, lingua):
    """Salva la preferenza sull'account e la ricorda anche sui suoi
    personaggi (per i messaggi che arrivano quando non sono giocati)."""
    lingua = normalizza(lingua) or LINGUA_PREDEFINITA
    account.attributes.add("lingua", lingua)
    try:
        for personaggio in account.characters.all():
            personaggio.attributes.add("lingua_giocatore", lingua)
    except Exception:
        pass
    for sessione in account.sessions.all():
        sessione.ndb.lingua = lingua
    return lingua


# ------------------------------------------------------------------- Testo


def rendi(valore, lingua=None):
    """Il valore nella lingua data (default: quella attiva). Lascia
    stare tutto cio' che non e' un Testo; scende dentro tuple, liste e
    dizionari."""
    if lingua is None:
        lingua = lingua_attiva()
    if isinstance(valore, Testo):
        return valore.per(lingua)
    if isinstance(valore, tuple):
        return tuple(rendi(v, lingua) for v in valore)
    if isinstance(valore, list):
        return [rendi(v, lingua) for v in valore]
    if isinstance(valore, dict):
        return {k: rendi(v, lingua) for k, v in valore.items()}
    return valore


_SAVER = None


def _tipi_saver():
    """La classe base delle collezioni gia' salvate di Evennia
    (_SaverList, _SaverDict, _SaverSet, _SaverDeque...), importata una
    volta sola."""
    global _SAVER
    if _SAVER is None:
        try:
            from evennia.utils.dbserialize import _SaverMutable

            _SAVER = _SaverMutable
        except Exception:  # Evennia non ancora caricato
            return ()
    return _SAVER


def contiene_testo(valore):
    """Vero se il valore e' un Testo o ne contiene uno (anche come chiave
    di dizionario), scendendo in tuple, liste, insiemi, deque, dizionari
    e nelle collezioni gia' salvate di Evennia (_SaverList...).

    Audit del 15 dicembre 2026 (LIN-3): riconosceva solo tuple, list e
    dict esatti. Modificando un attributo gia' salvato (db.lista.append(T),
    db.diz[k] = T) il serializzatore riceve un _SaverList/_SaverDict, e il
    Testo arrivava intatto a dbserialize, che lo smontava lettera per
    lettera."""
    if isinstance(valore, Testo):
        return True
    if isinstance(valore, str):
        return False
    if isinstance(valore, (tuple, list, set, frozenset, deque)):
        return any(contiene_testo(v) for v in valore)
    if isinstance(valore, dict):
        return any(contiene_testo(k) or contiene_testo(v) for k, v in valore.items())
    saver = _tipi_saver()
    if saver and isinstance(valore, saver):
        if hasattr(valore, "items"):
            return any(contiene_testo(k) or contiene_testo(v) for k, v in valore.items())
        return any(contiene_testo(v) for v in valore)
    return False


class Testo(str):
    """Una stringa in due lingue. Si crea con T(italiano, inglese)."""

    @classmethod
    def _da(cls, funzione, it=None, en=None):
        lingua = lingua_attiva()
        obj = str.__new__(cls, funzione(lingua))
        obj._f = funzione
        obj._l = lingua  # la lingua in cui e' nato: quella del valore "piatto"
        obj.it = it
        obj.en = en
        return obj

    def _attiva(self):
        """Il testo nella lingua attiva, come str normale (senza ricalcolo
        se e' la lingua in cui il Testo e' nato)."""
        lingua = lingua_attiva()
        if lingua == getattr(self, "_l", None):
            return str.__str__(self)
        return self.per(lingua)

    def __new__(cls, it="", en=None):
        it = "" if it is None else str(it)
        en = None if en is None else str(en)

        def f(lingua):
            return en if (lingua == "en" and en is not None) else it

        return cls._da(f, it, en)

    # -- resa
    def per(self, lingua):
        """Il testo nella lingua data, come str normale."""
        return str.__str__(self._f(lingua))

    def __str__(self):
        return self.per(lingua_attiva())

    def __format__(self, spec):
        return format(self.per(lingua_attiva()), spec)

    def __repr__(self):
        return f"T({self.per('it')!r}, {self.per('en')!r})"

    def __reduce__(self):
        # Se finisce comunque in un pickle (non dovrebbe), resta bilingue.
        return (_ricostruisci, (self.per("it"), self.per("en")))

    def __getnewargs__(self):
        return (self.per("it"), self.per("en"))

    # -- composizione: tutto resta bilingue
    def format(self, *args, **kwargs):
        sorgente = self

        def f(lingua):
            return sorgente.per(lingua).format(*rendi(args, lingua), **rendi(kwargs, lingua))

        return Testo._da(f)

    def format_map(self, mappa):
        # non format(**mappa): una chiave "self" (at_say) collide col parametro
        sorgente = self
        return Testo._da(lambda l: sorgente.per(l).format_map(rendi(dict(mappa), l)))

    def __add__(self, altro):
        if not isinstance(altro, str):
            return NotImplemented
        sorgente = self
        return Testo._da(lambda l: sorgente.per(l) + rendi(altro, l))

    def __radd__(self, altro):
        if not isinstance(altro, str):
            return NotImplemented
        sorgente = self
        return Testo._da(lambda l: rendi(altro, l) + sorgente.per(l))

    def __mod__(self, valori):
        sorgente = self
        return Testo._da(lambda l: sorgente.per(l) % rendi(valori, l))

    def __rmod__(self, formato):
        sorgente = self
        return Testo._da(lambda l: rendi(formato, l) % sorgente.per(l))

    def __mul__(self, n):
        sorgente = self
        return Testo._da(lambda l: sorgente.per(l) * n)

    __rmul__ = __mul__

    def join(self, elementi):
        elementi = list(elementi)
        sorgente = self
        return Testo._da(lambda l: sorgente.per(l).join(rendi(e, l) for e in elementi))

    # -- Audit del 15 dicembre 2026 (LIN-7): slicing, lunghezza, `in`,
    # iterazione e ordinamento usavano la lingua in cui il Testo era nato
    # (SKILLS["dreamlands"][:12] dava 'Conoscenza d' a chi gioca in
    # inglese). Ora seguono la lingua attiva; lo slicing resta bilingue.
    def __getitem__(self, chiave):
        if isinstance(chiave, slice):
            sorgente = self
            return Testo._da(lambda l: sorgente.per(l)[chiave])
        # un solo carattere: str normale, perche' l'indice potrebbe non
        # esistere nell'altra lingua (l'errore arriverebbe al momento
        # dell'invio, lontano da qui)
        return self._attiva()[chiave]

    def __len__(self):
        return len(self._attiva())

    def __contains__(self, parte):
        return rendi(parte) in self._attiva()

    def __iter__(self):
        return iter(self._attiva())

    def __lt__(self, altro):
        return self._attiva() < rendi(altro)

    def __le__(self, altro):
        return self._attiva() <= rendi(altro)

    def __gt__(self, altro):
        return self._attiva() > rendi(altro)

    def __ge__(self, altro):
        return self._attiva() >= rendi(altro)

    # l'uguaglianza e l'hash restano quelli della str (la lingua in cui il
    # Testo e' nato): un Testo fa da chiave di dizionario, e hash e
    # uguaglianza devono restare coerenti fra loro e stabili nel tempo.
    __eq__ = str.__eq__
    __ne__ = str.__ne__
    __hash__ = str.__hash__


def _metodo_attivo(nome):
    """Un metodo di str che non restituisce una stringa sola (liste,
    tuple, numeri, vero/falso): lavora sul testo nella lingua attiva."""
    def metodo(self, *args, **kwargs):
        return getattr(self._attiva(), nome)(*rendi(args), **rendi(kwargs))

    metodo.__name__ = nome
    return metodo


for _nome in (
    "split", "rsplit", "splitlines", "partition", "rpartition", "startswith", "endswith",
    "find", "rfind", "index", "rindex", "count", "encode", "isalpha", "isdigit", "isnumeric",
    "isalnum", "isspace", "isupper", "islower", "istitle",
):
    setattr(Testo, _nome, _metodo_attivo(_nome))
del _nome


def _metodo_bilingue(nome):
    def metodo(self, *args, **kwargs):
        sorgente = self
        return Testo._da(lambda l: getattr(sorgente.per(l), nome)(*rendi(args, l), **rendi(kwargs, l)))

    metodo.__name__ = nome
    return metodo


for _nome in (
    "capitalize", "upper", "lower", "title", "swapcase", "strip", "lstrip", "rstrip",
    "replace", "ljust", "rjust", "center", "zfill", "expandtabs", "removeprefix",
    "removesuffix", "casefold",
):
    setattr(Testo, _nome, _metodo_bilingue(_nome))
del _nome


def _ricostruisci(it, en):
    return Testo(it, en)


def T(it, en=None):
    """Un testo per il giocatore, in italiano e in inglese.

        T("Non vedi nulla.", "You see nothing.")
        T("{nome} ti saluta.", "{nome} greets you.").format(nome=nome)

    Senza inglese (en=None) resta italiano anche per chi gioca in
    inglese: va usato solo per i testi che NON vanno tradotti (nomi
    propri, codici). Il controllo di TRADUZIONE.md lo segnala."""
    return Testo(it, en)


def TN(n, it_uno, it_molti, en_uno, en_molti):
    """Un testo con un numero, al singolare o al plurale secondo n:

        TN(xp, "Guadagni {n} punto esperienza.", "Guadagni {n} punti esperienza.",
           "You gain {n} experience point.", "You gain {n} experience points.").format(n=xp)

    Audit del 15 dicembre 2026 (LIN-11c): «You gain 1 experience points».
    Il controllo di TRADUZIONE.md lo tratta come T()."""
    if n == 1 or n == -1:
        return Testo(it_uno, en_uno)
    return Testo(it_molti, en_molti)


def unisci(separatore, elementi):
    """Come separatore.join(elementi), ma resta bilingue anche se il
    separatore e' una str normale."""
    elementi = list(elementi)
    return Testo._da(lambda l: rendi(separatore, l).join(rendi(e, l) for e in elementi))


def con_maiuscola(testo):
    """Lo stesso testo con l'iniziale maiuscola, nelle due lingue."""
    return Testo._da(lambda l: rendi(testo, l)[:1].upper() + rendi(testo, l)[1:])


def scegli(lingua, it, en):
    """Per i casi in cui serve scegliere un valore (non solo un testo)
    secondo la lingua: scegli(lingua_di(caller), dati_it, dati_en)."""
    return en if lingua == "en" else it


def nel_testo(valore, lingua):
    """Rende un messaggio in uscita (str, Testo o tupla (testo, opzioni))
    nella lingua data. Usato da ServerSession.data_out."""
    if isinstance(valore, Testo):
        return valore.per(lingua)
    if isinstance(valore, (tuple, list)) and contiene_testo(valore):
        return type(valore)(rendi(v, lingua) for v in valore)
    return valore


# ------------------------------------------------------ dati del mondo


def imposta_inglese(obj, nome=None, desc=None, alias=(), sostituisci_alias=True):
    """Da' a un oggetto del mondo (stanza, uscita, oggetto, NPC) il suo
    nome e la sua descrizione in inglese, accanto a quelli italiani.

    - nome  -> db.nome_en, mostrato a chi gioca in inglese;
    - desc  -> db.desc_en;
    - il nome inglese (in minuscolo) e gli `alias` diventano alias
      dell'oggetto, cosi' chi gioca in inglese lo trova scrivendo
      "get sword". Gli alias inglesi messi qui sono ricordati in
      db.alias_en: richiamandola di nuovo si sostituiscono, senza
      accumularsi.

    E' idempotente: i costruttori del mondo la chiamano sia quando
    creano un oggetto sia quando lo ritrovano gia' esistente."""
    if nome is not None:
        obj.db.nome_en = str(nome)
    if desc is not None:
        obj.db.desc_en = str(desc)
    nuovi = []
    if nome:
        nuovi.append(str(nome).strip().lower())
    nuovi.extend(str(a).strip().lower() for a in alias if a)
    # niente doppioni, niente alias uguale alla chiave italiana
    chiave = (obj.key or "").lower()
    nuovi = [a for i, a in enumerate(nuovi) if a and a != chiave and a not in nuovi[:i]]
    vecchi = list(obj.db.alias_en or [])
    if sostituisci_alias:
        for a in vecchi:
            if a not in nuovi:
                obj.aliases.remove(a)
    esistenti = set(obj.aliases.all())
    for a in nuovi:
        if a not in esistenti:
            obj.aliases.add(a)
    obj.db.alias_en = nuovi if sostituisci_alias else sorted(set(vecchi) | set(nuovi))
    return obj


def imposta_bilingue(obj, attributo, testo):
    """Salva un testo bilingue in un attributo e nel suo gemello inglese:
    imposta_bilingue(stanza, "desc", T("...", "...")) scrive db.desc e
    db.desc_en. Con una str normale scrive solo l'italiano."""
    if isinstance(testo, Testo):
        obj.attributes.add(attributo, testo.per("it"))
        obj.attributes.add(f"{attributo}_en", testo.per("en"))
    else:
        obj.attributes.add(attributo, testo)
    return obj


def attributo_T(obj, attributo="desc"):
    """Un attributo testuale e il suo gemello inglese, come Testo
    bilingue: va bene in un messaggio a chiunque."""
    it = obj.attributes.get(attributo, default=None)
    if it is None:
        return None
    en = obj.attributes.get(f"{attributo}_en", default=None)
    return Testo(it, en)


def N(obj):
    """Il nome di un oggetto del mondo come Testo bilingue (key e
    db.nome_en): da usare nei messaggi al posto di obj.key quando il
    destinatario puo' essere chiunque. Per chi guarda c'e' anche
    obj.get_display_name(looker), che tiene conto di maschere e simili."""
    if obj is None:
        return ""
    chiave = getattr(obj, "key", None) or str(obj)
    try:
        nome_en = obj.attributes.get("nome_en", default=None)
    except Exception:
        nome_en = None
    return Testo(chiave, nome_en or chiave)


def nome_per(obj, lingua):
    """Il nome di un oggetto del mondo nella lingua data."""
    if lingua == "en":
        nome_en = obj.attributes.get("nome_en", default=None)
        if nome_en:
            return nome_en
    return obj.key


def desc_per(obj, lingua, attributo="desc"):
    """Un attributo testuale (desc, o un altro con il suo gemello
    <attributo>_en) nella lingua data."""
    if lingua == "en":
        valore_en = obj.attributes.get(f"{attributo}_en", default=None)
        if valore_en:
            return valore_en
    return obj.attributes.get(attributo, default=None)


# Le uscite che sono direzioni: il nome inglese e gli alias si danno da
# soli (vedi typeclasses/exits.py e allinea_uscite()).
DIREZIONI = {
    "nord": ("north", ("n",)),
    "sud": ("south", ("s",)),
    "est": ("east", ("e",)),
    "ovest": ("west", ("w",)),
    "nordest": ("northeast", ("ne",)),
    "nordovest": ("northwest", ("nw",)),
    "sudest": ("southeast", ("se",)),
    "sudovest": ("southwest", ("sw",)),
    "su": ("up", ("u",)),
    "giu": ("down", ("d",)),
    "fuori": ("out", ()),
    "dentro": ("in", ()),
}


def _e_direzione(uscita):
    return (getattr(uscita, "key", "") or "").strip().lower() in DIREZIONI


def verso(uscita):
    """Il nome di un'uscita dopo un verbo di movimento: in italiano il
    nome (la frase ha gia' "verso"), in inglese "north" per le direzioni
    e "toward the hall" per le altre uscite.

        T("{chi} fugge verso {uscita}!", "{chi} flees {uscita}!").format(chi=..., uscita=verso(u))

    Audit del 15 dicembre 2026 (LIN-11d): «flees entrance hall!»."""
    nome_en = nome_per(uscita, "en")
    return Testo(uscita.key, nome_en if _e_direzione(uscita) else f"toward {nome_en}")  # non tradurre: e' l'inglese


def porta(uscita, maiuscola=False):
    """La porta di un'uscita, da usare al posto di "the {porta} door": in
    italiano il nome dell'uscita, in inglese "the north door" per le
    direzioni e "the door to the hall" per le altre (maiuscola=True a
    inizio frase). Audit del 15 dicembre 2026 (LIN-11d)."""
    nome_en = nome_per(uscita, "en")
    if _e_direzione(uscita):
        en = f"the {nome_en} door"  # non tradurre: e' l'inglese
    else:
        en = f"the door to {nome_en}"  # non tradurre: e' l'inglese
    it = uscita.key or ""
    if maiuscola:
        en = en[0].upper() + en[1:]
        it = it[:1].upper() + it[1:]
    return Testo(it, en)


def allinea_uscite():
    """Da' nome e alias inglesi a tutte le uscite-direzione del mondo.
    Idempotente. La chiama COSTRUISCIMONDO."""
    from evennia.utils.search import search_object_by_tag  # noqa: F401
    from evennia.objects.models import ObjectDB

    contate = 0
    for uscita in ObjectDB.objects.filter(db_destination__isnull=False):
        voce = DIREZIONI.get((uscita.db_key or "").strip().lower())
        if not voce:
            continue
        nome_en, alias = voce
        if uscita.attributes.get("nome_en", default=None) and uscita.attributes.get("nome_en") != nome_en:
            continue  # nome inglese messo a mano: si rispetta
        imposta_inglese(uscita, nome=nome_en, alias=alias)
        contate += 1
    return contate


# ------------------------------------------------- aiuto dei comandi


def installa():
    """Agganci a Evennia che non passano dai typeclass del gioco.
    Chiamata da server/conf/at_server_startstop.at_server_init.

    - Command.get_help: a chi gioca in inglese mostra l'attributo di
      classe `help_en` del comando (l'aiuto inglese, scritto accanto alla
      docstring italiana), se c'e'.
    """
    from evennia.commands.command import Command

    if getattr(Command.get_help, "_bilingue", False):
        return
    originale = Command.get_help

    def get_help(self, caller, cmdset):
        if lingua_di(caller) == "en":
            aiuto_en = getattr(self, "help_en", None)
            if aiuto_en:
                return aiuto_en
        return originale(self, caller, cmdset)

    get_help._bilingue = True
    Command.get_help = get_help

    AGGANCI["to_pickle"] = _proteggi_salvataggi()
    _rendi_nel_gestore_sessioni()
    AGGANCI["costanti"] = costanti_evennia_bilingui()
    AGGANCI["moduli_gettext"] = gettext_evennia_bilingue()
    precarica_moduli()
    controlla_agganci()


# Audit del 15 dicembre 2026 (AGG-9): gli agganci a Evennia fallivano in
# silenzio (except muti), e dopo un aggiornamento il gioco sarebbe partito
# con i testi nella lingua sbagliata o con i T() salvati smontati, senza
# un errore. Ora si contano, e se sono meno di quelli della 6.1.0 il log lo
# dice. I minimi sono i valori misurati con Evennia 6.1.0.
AGGANCI = {}
# Audit del 15 dicembre 2026 (LIN-2): "costanti" conta ora anche le
# costanti di classe e gli argomenti predefiniti (7 in piu' con la 6.1.0).
MINIMI_AGGANCI = {"to_pickle": 3, "costanti": 37, "moduli_gettext": 15}


def controlla_agganci():
    """Ritorna l'elenco degli agganci sotto il minimo (e li scrive nel log)."""
    mancanti = [f"{nome}: {AGGANCI.get(nome, 0)} invece di almeno {minimo}"  # non tradurre
                for nome, minimo in MINIMI_AGGANCI.items() if AGGANCI.get(nome, 0) < minimo]
    if mancanti:
        from evennia.utils import logger

        logger.log_err("lingua: agganci a Evennia mancanti, i testi possono uscire nella lingua "  # non tradurre
                       "sbagliata: " + "; ".join(mancanti))
    return mancanti


def _gettext_bilingue(msgid):
    """Come il gettext di Evennia, ma restituisce un Testo: la traduzione
    italiana del catalogo e l'originale inglese."""
    from django.utils import translation

    with translation.override("it"):
        italiano = translation.gettext(msgid)
    return Testo(italiano, msgid)


def gettext_evennia_bilingue():
    """I messaggi di Evennia (annunci di movimento, SAY, GET/DROP/GIVE,
    menu, canali...) si traducono con gettext nella lingua di chi ha dato
    il comando, e cosi' arrivavano anche a tutti gli altri: "Ellery is
    leaving ..." a chi gioca in italiano. Nei moduli di gioco di Evennia
    (non nel sito, non nel portal) la funzione `_` diventa bilingue: ogni
    messaggio resta un Testo e ciascuno lo legge nella sua lingua."""
    import sys

    from django.utils.translation import gettext

    n = 0
    for nome, modulo in list(sys.modules.items()):
        if not nome.startswith("evennia.") or modulo is None:
            continue
        if nome.startswith(("evennia.web", "evennia.server.portal")) or ".tests" in nome:
            continue
        if getattr(modulo, "_", None) is gettext:
            modulo._ = _gettext_bilingue
        if getattr(modulo, "_", None) is _gettext_bilingue:
            n += 1
    return n


# Moduli di Evennia con messaggi tradotti al caricamento del modulo
# (`_NOME = _("...")`): restano nella lingua dell'avvio, l'italiano, per
# tutti. Si rifanno qui bilingui.
# Audit del 15 dicembre 2026 (LIN-2): anche le costanti di CLASSE
# (default_description di oggetti, personaggi, stanze e uscite: «Questo e'
# un personaggio.» a chi gioca in inglese; Throttle.error_msg) e gli
# argomenti PREDEFINITI tradotti alla definizione della funzione (il motivo
# dello scollegamento per doppia sessione). Da qui i tre moduli in fondo.
MODULI_EVENNIA_COSTANTI = (
    "evennia.utils.evmenu",
    "evennia.utils.eveditor",
    "evennia.commands.cmdhandler",
    "evennia.commands.cmdsethandler",
    "evennia.prototypes.prototypes",
    "evennia.objects.objects",
    "evennia.server.throttle",
    "evennia.server.sessionhandler",
)


def _msgid(nodo):
    """Il testo inglese di una chiamata `_("...")` nel sorgente, o None."""
    import ast

    if not (isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name)
            and nodo.func.id == "_" and len(nodo.args) == 1):
        return None
    try:
        msgid = ast.literal_eval(nodo.args[0])
    except Exception:
        return None
    return msgid if isinstance(msgid, str) else None


def _predefiniti_bilingui(funzione, nodo_funzione):
    """Rifa' bilingui gli argomenti predefiniti `x=_("...")` di una
    funzione (o metodo). Ritorna quanti ne ha cambiati."""
    if funzione is None or not getattr(funzione, "__defaults__", None):
        return 0
    predefiniti = list(funzione.__defaults__)
    cambiati = 0
    for i, nodo in enumerate(nodo_funzione.args.defaults):
        msgid = _msgid(nodo)
        if msgid is not None and i < len(predefiniti):
            predefiniti[i] = _gettext_bilingue(msgid)
            cambiati += 1
    if cambiati:
        funzione.__defaults__ = tuple(predefiniti)
    return cambiati


def costanti_evennia_bilingui():
    """Rende bilingui i messaggi che Evennia traduce una volta sola, al
    caricamento del modulo, come "Choose an option or try 'help'." di
    EvMenu: con l'italiano attivo all'avvio uscivano in italiano anche a
    chi gioca in inglese. Per ogni costante `NOME = _("testo inglese")`
    di quei moduli, di modulo o di classe, e per ogni argomento
    predefinito `x=_("...")`, si mette al suo posto T(traduzione
    italiana, testo inglese), letta dal sorgente del modulo."""
    import ast
    import importlib
    import inspect

    n = 0
    for nome_modulo in MODULI_EVENNIA_COSTANTI:
        try:
            modulo = importlib.import_module(nome_modulo)
            albero = ast.parse(inspect.getsource(modulo))
        except Exception:
            from evennia.utils import logger

            logger.log_trace(f"lingua: modulo di Evennia {nome_modulo} non leggibile")  # non tradurre
            continue
        for nodo in albero.body:
            if isinstance(nodo, ast.FunctionDef):
                n += _predefiniti_bilingui(getattr(modulo, nodo.name, None), nodo)
                continue
            if isinstance(nodo, ast.ClassDef):
                classe = getattr(modulo, nodo.name, None)
                if classe is None:
                    continue
                for membro in nodo.body:
                    if isinstance(membro, ast.FunctionDef):
                        n += _predefiniti_bilingui(classe.__dict__.get(membro.name), membro)
                    elif (isinstance(membro, ast.Assign) and len(membro.targets) == 1
                          and isinstance(membro.targets[0], ast.Name)):
                        msgid = _msgid(membro.value)
                        if msgid is not None:
                            setattr(classe, membro.targets[0].id, _gettext_bilingue(msgid))
                            n += 1
                continue
            if not (isinstance(nodo, ast.Assign) and len(nodo.targets) == 1
                    and isinstance(nodo.targets[0], ast.Name)):
                continue
            msgid = _msgid(nodo.value)
            if msgid is None:
                continue
            setattr(modulo, nodo.targets[0].id, _gettext_bilingue(msgid))
            n += 1
    return n


def precarica_moduli():
    """Importa subito, in italiano, tutti i moduli del gioco.

    Un T() creato al caricamento di un modulo (i dizionari di razze,
    abilita', incantesimi, stanze...) vale come la sua stringa ITALIANA
    nei confronti e come chiave di dizionario: e' la lingua attiva al
    momento della creazione. Molti moduli pero' si importano "pigri",
    dentro una funzione, al primo uso: se quel primo uso fosse il comando
    di chi gioca in inglese, i dati nascerebbero inglesi e i confronti
    con l'italiano smetterebbero di funzionare. Importarli tutti
    all'avvio, con l'italiano attivo, toglie il rischio alla radice."""
    import importlib
    import pkgutil

    with con_lingua(LINGUA_PREDEFINITA):
        for nome_pacchetto in ("world", "commands", "typeclasses"):
            try:
                pacchetto = importlib.import_module(nome_pacchetto)
            except Exception:
                continue
            for info in pkgutil.iter_modules(pacchetto.__path__):
                try:
                    importlib.import_module(f"{nome_pacchetto}.{info.name}")
                except Exception:
                    from evennia.utils import logger

                    logger.log_trace(f"lingua: import di {nome_pacchetto}.{info.name} fallito")  # non tradurre


def _rendi_nel_gestore_sessioni():
    """Gli annunci a tutti (announce_all: "... Server restarted." dopo un
    reload, gli avvisi di sistema) passano dal gestore delle sessioni e non
    dalla ServerSession: senza questo aggancio un Testo usciva nella lingua
    attiva, l'italiano, anche a chi gioca in inglese."""
    from evennia.server.sessionhandler import ServerSessionHandler

    if getattr(ServerSessionHandler.data_out, "_bilingue", False):
        return
    originale = ServerSessionHandler.data_out

    def data_out(self, session, **kwargs):
        if session is not None and any(contiene_testo(v) for v in kwargs.values()):
            lingua = lingua_di(session)
            kwargs = {k: nel_testo(v, lingua) for k, v in kwargs.items()}
        return originale(self, session, **kwargs)

    data_out._bilingue = True
    ServerSessionHandler.data_out = data_out

    # Audit del 15 dicembre 2026 (LIN-2): il motivo di uno scollegamento
    # ("Logged in from elsewhere...", il tempo d'inattivita') va al Portal
    # senza passare da data_out. Un Testo arrivava li' intero, e il Portal
    # lo mostrava in italiano a tutti: si sceglie qui la lingua della
    # sessione che si chiude.
    disconnetti_originale = ServerSessionHandler.disconnect

    def disconnect(self, session, reason="", sync_portal=True):
        if isinstance(reason, Testo):
            reason = reason.per(lingua_di(session))
        return disconnetti_originale(self, session, reason=reason, sync_portal=sync_portal)

    disconnect._bilingue = True
    ServerSessionHandler.disconnect = disconnect


def _appiattisci(valore):
    """Sostituisce ogni Testo con la sua versione italiana (str normale),
    scendendo in tuple, liste, insiemi, deque e dizionari, comprese le
    collezioni gia' salvate di Evennia (_SaverList, _SaverDict...), che
    diventano i tipi di base corrispondenti: e' quello che il
    serializzatore di Evennia farebbe comunque (audit del 15 dicembre
    2026, LIN-3)."""
    if isinstance(valore, Testo):
        return str.__str__(valore.per("it"))
    if isinstance(valore, str) or not contiene_testo(valore):
        return valore
    nome = type(valore).__name__
    if isinstance(valore, tuple):
        return tuple(_appiattisci(v) for v in valore)
    if isinstance(valore, frozenset):
        return frozenset(_appiattisci(v) for v in valore)
    if isinstance(valore, (set,)) or nome == "_SaverSet":
        return {_appiattisci(v) for v in valore}
    if isinstance(valore, deque) or nome == "_SaverDeque":
        return deque((_appiattisci(v) for v in valore), maxlen=getattr(valore, "maxlen", None))
    if hasattr(valore, "items"):
        coppie = [(_appiattisci(k), _appiattisci(v)) for k, v in valore.items()]
        if isinstance(valore, defaultdict) or nome == "_SaverDefaultDict":
            fabbrica = getattr(valore, "default_factory", None)
            if fabbrica is None:
                fabbrica = getattr(getattr(valore, "_data", None), "default_factory", None)
            return defaultdict(fabbrica, coppie)
        if isinstance(valore, OrderedDict) or nome == "_SaverOrderedDict":
            return OrderedDict(coppie)
        return dict(coppie)
    return [_appiattisci(v) for v in valore]


def _proteggi_salvataggi():
    """Un Testo finito per sbaglio in un attributo (obj.db.x = T(...))
    il serializzatore di Evennia lo smonterebbe lettera per lettera, in
    silenzio: e' una str, quindi "iterabile". Prima di salvare lo si
    riduce alla sua versione italiana: si perde l'inglese, non il dato.
    La regola resta: nel database i testi bilingui stanno in due
    attributi gemelli (imposta_bilingue, imposta_inglese)."""
    import evennia.utils.dbserialize as dbserialize

    if getattr(dbserialize.to_pickle, "_bilingue", False):
        return AGGANCI.get("to_pickle", 0)
    originale = dbserialize.to_pickle

    def to_pickle(data):
        return originale(_appiattisci(data) if contiene_testo(data) else data)

    to_pickle._bilingue = True
    dbserialize.to_pickle = to_pickle
    n = 1
    for modulo in ("evennia.typeclasses.attributes", "evennia.server.models"):
        try:
            import importlib

            m = importlib.import_module(modulo)
            if getattr(m, "to_pickle", None) is originale:
                m.to_pickle = to_pickle
            if getattr(m, "to_pickle", None) is to_pickle:
                n += 1
        except Exception:
            from evennia.utils import logger

            logger.log_trace(f"lingua: to_pickle di {modulo} non protetto")  # non tradurre
    return n


def aiuto_di(comando, lingua):
    """Il testo d'aiuto di un comando (classe o istanza) nella lingua
    data: help_en per l'inglese se c'e', altrimenti la docstring."""
    if lingua == "en":
        aiuto_en = getattr(comando, "help_en", None)
        if aiuto_en:
            return aiuto_en
    return getattr(comando, "__doc__", None) or ""
