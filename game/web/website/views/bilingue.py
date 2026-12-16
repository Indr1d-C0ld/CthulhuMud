"""
Le viste del sito che servono alle due lingue (vedi web/lingua_web.py).

Sono sottoclassi minime di quelle di Evennia, montate in
web/website/urls.py sugli stessi indirizzi e con gli stessi nomi:

- RegistrazioneView: chi si registra dal sito in inglese (scelto con il
  selettore) trova l'inglese anche in gioco, al primo accesso;
- AiutoDettaglioView: la pagina di una voce d'aiuto mostra a chi legge in
  inglese il testo inglese (help_en dei comandi, "text_en" delle voci su
  file).
- CanaleDettaglioView: la pagina di un canale che non si puo' leggere
  risponde 404 invece di 500 (audit del 15 dicembre 2026, DOC-21);
- AiutoIndiceView (e la stessa AiutoDettaglioView): le categorie di
  Evennia (general, comms, building, admin, system) si uniscono alle
  corrispondenti italiane, con un nome solo per lingua (audit del 15
  dicembre 2026, DOC-17).
"""

from evennia.utils.ansi import strip_ansi
from evennia.utils.utils import inherits_from
from evennia.web.website.views.accounts import AccountCreateView
from evennia.web.website.views.channels import ChannelDetailView
from evennia.web.website.views.help import (
    HelpDetailView,
    HelpListView,
    get_help_category,
    get_help_topic,
)
from django.http import Http404

from web.lingua_web import adotta_lingua_se_manca, categoria_aiuto, categoria_canonica, lingua_attuale


class RegistrazioneView(AccountCreateView):
    """La registrazione di Evennia; in piu', il nuovo account adotta la
    lingua scelta sul sito (se scelta: l'italiano predefinito no)."""

    def form_valid(self, form):
        risposta = super().form_valid(form)
        if getattr(risposta, "status_code", None) in (301, 302):
            nome = form.cleaned_data.get("username")
            account = self.typeclass.objects.filter(username__iexact=nome).first()
            adotta_lingua_se_manca(account, self.request)
        return risposta


def testo_inglese(voce):
    """Il testo inglese di una voce d'aiuto (comando, voce su file o
    voce del database), o None se non c'e'."""
    if inherits_from(voce, "evennia.commands.command.Command"):
        return getattr(voce, "help_en", None)
    if inherits_from(voce, "evennia.help.filehelp.FileHelpEntry"):
        try:
            from world.help_entries import testo_inglese as dal_file
        except ImportError:
            return None
        return dal_file(voce.key)
    if inherits_from(voce, "evennia.help.models.HelpEntry"):
        # le voci scritte in gioco con SETHELP: se un giorno avranno un
        # testo inglese, lo si aspetta nell'attributo "entrytext_en"
        try:
            return voce.attributes.get("entrytext_en", default=None)
        except Exception:
            return None
    return None


class CategorieUnite:
    """Le voci d'aiuto con le categorie di Evennia riunite a quelle
    italiane (general -> generale...), ordinate per nome della categoria
    nella lingua del sito e poi per argomento.

    `web_help_category` e' l'attributo che i template usano per
    raggruppare e per le ancore; l'indirizzo di ogni voce usa ancora la
    categoria originale (help_category), quindi i collegamenti restano
    quelli di prima."""

    def get_queryset(self):
        voci = super().get_queryset()
        for voce in voci:
            voce.web_help_category = categoria_canonica(get_help_category(voce))
        voci.sort(key=lambda v: (str(categoria_aiuto(v.web_help_category)).lower(), get_help_topic(v)))
        return voci


class AiutoIndiceView(CategorieUnite, HelpListView):
    """L'indice dell'aiuto, con una categoria sola per coppia."""


class AiutoDettaglioView(CategorieUnite, HelpDetailView):
    """La pagina di una voce d'aiuto, nella lingua del sito."""

    def get_object(self, queryset=None):
        """Revisione della tornata 4: in Evennia 6.1.0 get_object, per una
        voce che non esiste, restituisce una risposta d'errore invece di
        sollevarlo, e get_context_data la usava come voce: errore 500 per
        ogni utente collegato, anche sui vecchi indirizzi dei comandi
        rinominati (alloggia, comandi). Ora e' un 404, come per i canali."""
        from django.http import Http404, HttpResponse

        voce = super().get_object(queryset)
        if voce is None or isinstance(voce, HttpResponse) or not hasattr(voce, "web_help_category"):
            raise Http404("voce d'aiuto inesistente")  # non tradurre
        return voce

    def get_context_data(self, **kwargs):
        contesto = super().get_context_data(**kwargs)
        voce = getattr(self, "object", None) or self.get_object()
        # le voci della stessa categoria (riunita), per il riquadro a
        # destra e per "precedente/successivo"
        stessa = [v for v in self.get_queryset() if v.web_help_category == voce.web_help_category]
        contesto["topic_list"] = stessa
        posizione = next((i for i, v in enumerate(stessa) if v is voce), None)
        if posizione is not None:
            contesto["topic_previous"] = stessa[posizione - 1] if posizione > 0 else None
            contesto["topic_next"] = stessa[posizione + 1] if posizione + 1 < len(stessa) else None
        if lingua_attuale() == "en":
            inglese = testo_inglese(voce)
            if inglese:
                contesto["entry_text"] = strip_ansi(inglese).strip()
        return contesto


class CanaleDettaglioView(ChannelDetailView):
    """La pagina di un canale.

    Audit del 15 dicembre 2026 (DOC-21): in Evennia 6.1.0 get_object fa
    `raise HttpResponseBadRequest(...)` quando il canale non esiste o non
    lo si puo' ascoltare; una risposta non e' un'eccezione, e Python
    solleva TypeError: errore 500 per /channels/hero/, /channels/immtalk/,
    /channels/mudinfo/ visti da chi non vi ha accesso. Qui si risponde 404,
    come per un canale che non c'e' (non si rivela che esiste)."""

    def get_object(self, queryset=None):
        from django.utils.text import slugify

        if queryset is None:
            queryset = self.get_queryset()
        cercato = slugify(self.kwargs.get("slug", ""))
        for canale in queryset:
            if slugify(canale.db_key) == cercato:
                return canale
        raise Http404("canale inesistente o non accessibile")  # non tradurre
