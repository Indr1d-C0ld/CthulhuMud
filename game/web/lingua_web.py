"""
Il sito in due lingue: italiano (predefinito) e inglese.

COME SI SCEGLIE LA LINGUA DEL SITO
----------------------------------
LinguaMiddleware decide la lingua di ogni richiesta, in quest'ordine:

1. `?lang=en` / `?lang=it` nell'indirizzo (comodo per i collegamenti
   da fuori: README, landing page, annunci). La scelta viene ricordata;
2. il cookie `cthulhumud_lingua`, che ricorda la scelta fatta con il
   selettore Italiano/English in alto a destra (vista cambia_lingua);
3. per chi ha fatto l'accesso al sito, la preferenza del suo account
   di gioco (account.db.lingua, la stessa del comando LANGUAGE);
4. l'italiano.

L'intestazione Accept-Language del browser NON conta, di proposito: il
sito e' italiano finche' il visitatore non sceglie l'inglese.

La lingua scelta attiva anche Django (translation.override): i testi
di Django e di Evennia tradotti con gettext (form, errori, date,
"timesince", amministrazione) seguono la stessa scelta.

NEI TEMPLATE
------------
Questo modulo e' una libreria di template "builtin" (vedi TEMPLATES in
server/conf/settings.py): non serve {% load %}.

    {% T "Personaggi" "Characters" %}      testo breve, italiano e inglese
    {% if en %}...{% else %}...{% endif %} blocchi lunghi o con markup
    {{ lingua }}                           "it" o "en"
    {{ testo|traduci_evennia }}            i testi fissi in inglese di
                                           Evennia (titoli, messaggi, etichette
                                           dei form), in italiano per chi
                                           legge in italiano
    {{ oggetto|nome_l }} {{ oggetto|desc_l }}  nome e descrizione di un
                                           oggetto del gioco nella lingua del
                                           sito (db.nome_en, db.desc_en)
    {{ categoria|categoria_aiuto }}        il nome di una categoria d'aiuto

Il tag T e' pensato per testo scritto a mano nel template: non va usato
con valori che vengono da fuori (non viene sottoposto all'escape HTML).

IL CLIENT WEB
-------------
Vedi web/webclient/views.py e web/static/webclient/js/plugins/
cthulhu_lingua.js: il client si apre nella lingua del sito.
"""

import os
import re

from django import template
from django.conf import settings
from django.http import HttpResponseRedirect
from django.utils import translation
from django.utils.cache import patch_vary_headers
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.safestring import mark_safe

from world.lingua import T

LINGUE_SITO = ("it", "en")
PREDEFINITA = "it"
NOMI_LINGUE_SITO = (("it", "Italiano"), ("en", "English"))

# Il cookie vale un anno; il nome e' del gioco, per non confondersi con
# altre applicazioni Django servite dallo stesso dominio.
NOME_COOKIE = getattr(settings, "LANGUAGE_COOKIE_NAME", "cthulhumud_lingua")
DURATA_COOKIE = getattr(settings, "LANGUAGE_COOKIE_AGE", None) or 365 * 24 * 3600

# Il motto del gioco: l'italiano e' GAME_SLOGAN delle impostazioni.
SLOGAN = T(
    getattr(settings, "GAME_SLOGAN", "Il gioco di ruolo online basato sui Miti di Cthulhu"),
    "The online role-playing game based on the Cthulhu Mythos",
)

# Per i motori di ricerca e le anteprime dei link (base.html). Sotto i 160
# caratteri, altrimenti i motori la tagliano.
DESCRIZIONE = T(
    "MUD gratuito nel mondo di Lovecraft, in italiano e in inglese: indaga ad Arkham e nelle Dreamlands, "
    "dal browser o via telnet, senza installare nulla.",
    "A free MUD set in Lovecraft's world, in English and Italian: investigate Arkham and the Dreamlands "
    "from your browser or by telnet, nothing to install.",
)

# I PDF del Codex, in game/web/static/website/codex/.
CODEX_IT = "website/codex/codex_cthulhumud.pdf"
CODEX_EN = "website/codex/codex_cthulhumud_en.pdf"

# Arkham, il nostro client per PC (Mudlet) e Android: e' quello consigliato
# in home, nel client web, nel README e nel Codex. Gli indirizzi stanno solo
# qui. "scarica" porta sempre all'ultima versione pubblicata, senza numero;
# i manuali sono le sezioni della guida illustrata del repository (in
# italiano, con i comandi nelle due lingue).
_ARKHAM = "https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet"  # non tradurre
ARKHAM = {
    "repo": _ARKHAM,
    "scarica": f"{_ARKHAM}/releases/latest",  # non tradurre
    "versioni": f"{_ARKHAM}/releases",  # non tradurre
    "guida": f"{_ARKHAM}#readme",  # non tradurre
    "guida_windows": f"{_ARKHAM}#pc--windows-x64-portatile",  # non tradurre
    "guida_linux": f"{_ARKHAM}#pc--avvio-su-linux",  # non tradurre
    "guida_mudlet": f"{_ARKHAM}#usare-un-altro-mudlet",  # non tradurre
    "guida_android": f"{_ARKHAM}#android",  # non tradurre
    "guida_mappa": f"{_ARKHAM}#pc--mappa-e-movimento",  # non tradurre
    "guida_comandi": f"{_ARKHAM}#comandi-locali",  # non tradurre
}


def valida(codice):
    """'en', 'EN', 'en-us', 'english' -> 'en'; 'it', 'italiano' -> 'it';
    tutto il resto -> None."""
    c = (codice or "").strip().lower()
    if c in ("english", "inglese"):
        return "en"
    if c in ("italiano", "italian"):
        return "it"
    c = c[:2]
    return c if c in LINGUE_SITO else None


def lingua_attuale():
    """La lingua del sito per la richiesta in corso (quella attivata da
    LinguaMiddleware)."""
    return valida(translation.get_language()) or PREDEFINITA


def scegli_lingua(request):
    """La lingua di una richiesta e se e' una scelta esplicita
    del visitatore: (lingua, scelta, da_ricordare).

    - scelta: True se viene da ?lang= o dal cookie (cioe' dal visitatore),
      False se e' la preferenza dell'account o il valore predefinito;
    - da_ricordare: True se va scritta nel cookie (?lang=)."""
    da_indirizzo = valida(request.GET.get("lang"))
    if da_indirizzo:
        return da_indirizzo, True, True
    da_cookie = valida(request.COOKIES.get(NOME_COOKIE))
    if da_cookie:
        return da_cookie, True, False
    utente = getattr(request, "user", None)
    if utente is not None and getattr(utente, "is_authenticated", False):
        try:
            da_account = valida(utente.attributes.get("lingua", default=None))
        except Exception:
            da_account = None
        if da_account:
            return da_account, False, False
    return PREDEFINITA, False, False


def ricorda_lingua(request, response, lingua):
    """Scrive il cookie della lingua nella risposta."""
    response.set_cookie(
        NOME_COOKIE,
        lingua,
        max_age=DURATA_COOKIE,
        path=getattr(settings, "LANGUAGE_COOKIE_PATH", "/") or "/",
        samesite="Lax",
        secure=request.is_secure(),
    )
    return response


class LinguaMiddleware:
    """Sceglie la lingua di ogni richiesta (vedi la nota in cima al
    modulo) e la attiva per Django solo durante la richiesta.

    Va dopo AuthenticationMiddleware, perche' legge la preferenza
    dell'account di chi ha fatto l'accesso.

    Nota: in Evennia il sito gira in thread separati da quello del gioco,
    e l'attivazione di Django vale per il solo thread della richiesta.
    La lingua del gioco (world.lingua, la "lingua attiva" dei comandi) qui
    non si tocca."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        lingua, scelta, da_ricordare = scegli_lingua(request)
        request.LANGUAGE_CODE = lingua
        request.lingua_scelta = scelta
        with translation.override(lingua):
            response = self.get_response(request)
        if da_ricordare:
            ricorda_lingua(request, response, lingua)
        if "Content-Language" not in response:
            response["Content-Language"] = lingua
        patch_vary_headers(response, ("Cookie",))
        return response


def cambia_lingua(request, codice):
    """Il selettore Italiano/English: ricorda la lingua scelta e torna
    alla pagina da cui si veniva (?next=...), o alla homepage.

    Volutamente una semplice GET (un collegamento): la lingua e' una
    preferenza di visualizzazione, non un dato dell'account. Non cambia
    la lingua di gioco dell'account: quella si sceglie in gioco con
    LANGUAGE (vedi pero' adotta_lingua_se_manca)."""
    from django.urls import reverse

    lingua = valida(codice) or PREDEFINITA
    destinazione = request.GET.get("next") or ""
    if not url_has_allowed_host_and_scheme(
        url=destinazione,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        destinazione = reverse("index")
    else:
        # un ?lang= rimasto nell'indirizzo di provenienza riporterebbe
        # subito alla lingua di prima
        from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

        parti = urlsplit(destinazione)
        query = [(k, v) for k, v in parse_qsl(parti.query, keep_blank_values=True) if k != "lang"]
        destinazione = urlunsplit(parti._replace(query=urlencode(query)))
    response = HttpResponseRedirect(destinazione)
    return ricorda_lingua(request, response, lingua)


def adotta_lingua_se_manca(account, request):
    """Un account che non ha mai scelto la lingua di gioco adotta quella
    che il suo giocatore ha scelto sul sito (registrandosi o aprendo il
    client web dal sito in inglese). E' la stessa regola della schermata
    d'ingresso del gioco: al primo accesso la lingua scelta diventa la
    preferenza dell'account. Chi ha gia' una preferenza la tiene.

    Conta solo una scelta esplicita (selettore, ?lang=): il semplice
    italiano predefinito non diventa una preferenza, cosi' chi non ha mai
    scelto continua a ricevere in gioco il promemoria bilingue."""
    if account is None or not getattr(request, "lingua_scelta", False):
        return None
    try:
        if account.attributes.get("lingua", default=None):
            return None
        from world.lingua import imposta_lingua_account

        return imposta_lingua_account(account, lingua_attuale())
    except Exception:
        from evennia.utils import logger

        logger.log_trace("lingua_web: preferenza di lingua non salvata")  # non tradurre
        return None


# ------------------------------------------------------------ contesto


def _statico_esiste(percorso):
    try:
        from django.contrib.staticfiles import finders

        return bool(finders.find(percorso))
    except Exception:
        return os.path.exists(os.path.join(settings.STATIC_ROOT or "", percorso))


def contesto(request):
    """Context processor: la lingua del sito e cio' che ne dipende."""
    from django.templatetags.static import static

    lingua = lingua_attuale()
    en = lingua == "en"
    codex_en_pronto = _statico_esiste(CODEX_EN)
    if en and codex_en_pronto:
        url_codex = static(CODEX_EN)
    else:
        url_codex = static(CODEX_IT)
    return {
        "lingua": lingua,
        "en": en,
        "lingue_sito": NOMI_LINGUE_SITO,
        "url_codex": url_codex,
        "url_codex_it": static(CODEX_IT),
        # il Codex inglese lo producono gli incarichi codex-*: finche'
        # manca, chi legge in inglese riceve l'italiano e un avviso
        "codex_en_pronto": codex_en_pronto,
        "arkham": ARKHAM,
        "slogan": SLOGAN.per(lingua),
        "descrizione_sito": DESCRIZIONE.per(lingua),
        "origine_sito": f"{request.scheme}://{request.get_host()}",
    }


# ------------------------------------------------- libreria di template

register = template.Library()


@register.simple_tag(name="T")
def tag_T(italiano, inglese):
    """{% T "italiano" "english" %}: il testo nella lingua del sito."""
    return mark_safe(inglese if lingua_attuale() == "en" else italiano)


@register.simple_tag(name="ultima_ora")
def tag_ultima_ora():
    """{% ultima_ora as apertura %}: il titolo d'apertura del giornale di
    oggi, per la home (web/website/views/osservatore.py)."""
    from web.website.views.osservatore import ultima_ora

    return ultima_ora()


# I testi che Evennia scrive in inglese, senza passarli da gettext, e che
# il sito mostra: titoli delle pagine, messaggi dopo un'azione,
# etichette dei form. Per chi legge in inglese restano come sono; per chi
# legge in italiano si cerca l'inglese qui e si mostra l'italiano.
# Un "{0}" nell'inglese sta per qualunque testo (un nome, un titolo).
TESTI_EVENNIA = [
    T("Nome", "Name"),
    T("Descrizione", "Desc"),
    T("Descrizione", "Description"),
    T("Email", "Email"),
    T("Una breve descrizione del personaggio.", "A brief description of your character."),
    T("Un indirizzo email valido. Facoltativo: serve per reimpostare la password.",
      "A valid email address. Optional; used for password resets."),
    T("Non è stato possibile creare il personaggio.", "Your character could not be created."),
    T("Home", "Front Page"),
    T("Indice dei Personaggi", "Character List"),
    T("Gestisci Personaggi", "Manage Characters"),
    T("Crea Personaggio", "Create Character"),
    T("Modifica Personaggio", "Update Character"),
    T("Elimina Personaggio", "Delete Character"),
    T("Scheda del Personaggio", "Character Detail"),
    T("Canali", "Channels"),
    T("Indice dei Canali", "Channel Index"),
    T("Aiuto", "Help"),
    T("Indice dell'Aiuto", "Help Index"),
    T("Voce non trovata.", "Failed to find entry."),
    T("Nessuna descrizione.", "No description provided."),
    T("Ora sei '{0}'!", "You become '{0}'!"),
    T("Non puoi diventare '{0}'.", "You cannot become '{0}'."),
    T("Il personaggio '{0}' è stato creato!", "Your character '{0}' was created!"),
    T("'{0}' aggiornato per {1}.", "Successfully updated '{0}' for {1}."),
    T("L'account '{0}' è stato creato!", "Your account '{0}' was successfully created!"),
    T("{0}: aiuto", "{0} detail"),
]


def _modello(inglese):
    """L'inglese di una voce come espressione regolare: i {0}, {1}...
    diventano gruppi che catturano qualunque testo."""
    parti = re.split(r"(\{\d\})", inglese)
    return re.compile(
        "^" + "".join("(.*)" if re.fullmatch(r"\{\d\}", p) else re.escape(p) for p in parti) + "$",
        re.S,
    )


_ESATTI = {t.per("en"): t.per("it") for t in TESTI_EVENNIA if "{" not in t.per("en")}
_MODELLI = [(_modello(t.per("en")), t.per("it")) for t in TESTI_EVENNIA if "{" in t.per("en")]


@register.filter(name="traduci_evennia")
def traduci_evennia(testo):
    """Un testo fisso di Evennia, in italiano per chi legge in italiano."""
    if testo is None or lingua_attuale() == "en":
        return testo
    s = str(testo)
    if s in _ESATTI:
        return _ESATTI[s]
    for modello, italiano in _MODELLI:
        trovato = modello.match(s)
        if trovato:
            return italiano.format(*trovato.groups())
    return testo


@register.filter(name="conta")
def conta(valore):
    """I conteggi della homepage di Evennia: quando sono zero, la vista
    passa le parole inglesi "none", "no", "no one" invece di 0. Qui
    tornano numeri, cosi' il template li scrive in tutte e due le lingue."""
    if isinstance(valore, str) and valore.strip().lower() in ("none", "no", "no one"):  # non tradurre
        return 0
    return valore


@register.filter(name="nome_l")
def nome_l(oggetto):
    """Il nome di un oggetto del gioco nella lingua del sito."""
    try:
        from world.lingua import nome_per

        return nome_per(oggetto, lingua_attuale())
    except Exception:
        return getattr(oggetto, "key", oggetto)


@register.filter(name="desc_l")
def desc_l(oggetto, attributo="desc"):
    """Un attributo testuale (desc, o altro con il gemello <attr>_en) di
    un oggetto del gioco, nella lingua del sito."""
    try:
        from world.lingua import desc_per

        return desc_per(oggetto, lingua_attuale(), attributo) or ""
    except Exception:
        return ""


# Le categorie d'aiuto dei comandi (help_category), che nel gioco sono in
# italiano. Le chiavi sono la forma "slug" che il sito usa per
# raggruppare.
# Audit del 15 dicembre 2026 (DOC-17): mancavano le categorie di Evennia
# (admin, building, comms, system), che uscivano in inglese nella pagina
# italiana e due volte nell'indice, accanto a quelle italiane. Ora ci sono,
# e categoria_canonica() riunisce le coppie sotto la chiave italiana
# (vedi AiutoIndiceView in web/website/views/bilingue.py).
CATEGORIE_AIUTO = {
    "generale": T("Generale", "General"),
    "general": T("Generale", "General"),
    "comunicazioni": T("Comunicazioni", "Communication"),
    "comms": T("Comunicazioni", "Communication"),
    "costruzione": T("Costruzione", "Building"),
    "building": T("Costruzione", "Building"),
    "amministrazione": T("Amministrazione", "Admin"),
    "admin": T("Amministrazione", "Admin"),
    "sistema": T("Sistema", "System"),
    "system": T("Sistema", "System"),
    "staff": T("Staff", "Staff"),
    "cthulhumud": T("CthulhuMud", "CthulhuMud"),
}

# La chiave italiana di ogni categoria di Evennia: una categoria sola per
# coppia, nell'indice del sito come in gioco (CATEGORIE_IT di
# commands/cthulhu_help.py).
CATEGORIE_CANONICHE = {
    "general": "generale",
    "comms": "comunicazioni",
    "building": "costruzione",
    "admin": "amministrazione",
    "system": "sistema",
}


def _slug_categoria(categoria):
    return re.sub(r"[^a-z0-9]+", "-", str(categoria or "").lower()).strip("-")


def categoria_canonica(categoria):
    """Lo slug della categoria, con quelle di Evennia ricondotte alla
    corrispondente italiana (general -> generale)."""
    chiave = _slug_categoria(categoria)
    return CATEGORIE_CANONICHE.get(chiave, chiave)


@register.filter(name="categoria_aiuto")
def categoria_aiuto(categoria):
    """Il nome leggibile di una categoria d'aiuto nella lingua del sito."""
    voce = CATEGORIE_AIUTO.get(_slug_categoria(categoria))
    if not voce:
        return str(categoria or "").title()
    return voce.per(lingua_attuale())
