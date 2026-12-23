"""
L'Osservatore di Arkham sul sito (mondo vivo, 23 dicembre 2026).

    /osservatore/              l'ultimo numero
    /osservatore/2026-12-24/   un numero arretrato

I numeri li compone world/giornale.py. La pagina e' pubblica: di ogni
articolo si mostra il testo senza i nomi dei personaggi.
"""

import datetime
import re

from django.http import Http404
from django.utils.html import escape
from django.utils.safestring import mark_safe
from django.views.generic import TemplateView

from web.lingua_web import lingua_attuale
from world.lingua import T

DESCRIZIONE = T(
    "L'Osservatore di Arkham, il quotidiano del MUD lovecraftiano CthulhuMud: cronaca, cacce, indagini chiuse, "
    "tempo e luna piena. Un numero al giorno.",
    "The Arkham Observer, the daily paper of the Lovecraftian MUD CthulhuMud: town news, hunts, closed "
    "investigations, weather and full moons. One issue a day.",
)

# Nel gioco gli accenti sono apostrofi (i terminali piu' vecchi); sul sito
# si rimettono. Queste parole l'apostrofo ce l'hanno davvero.
_APOSTROFI_VERI = {"po", "mo", "di", "da", "fa", "va", "sta", "be", "to", "ca"}
_ACUTE = re.compile(r"(?:ch|tr|^n|^s|vicer)e$", re.IGNORECASE)
_PAROLA = re.compile(r"\b([A-Za-z]*[aeiouAEIOU])'(?![A-Za-z])")
_GRAVI = str.maketrans("aeiouAEIOU", "àèìòùÀÈÌÒÙ")


def accenti(testo):
    """"citta'" -> "città", "perche'" -> "perché", "E'" -> "È"."""
    def cambia(trovato):
        parola = trovato.group(1)
        if parola.lower() in _APOSTROFI_VERI:
            return trovato.group(0)
        if _ACUTE.search(parola):
            return parola[:-1] + ("é" if parola[-1].islower() else "É")
        return parola[:-1] + parola[-1].translate(_GRAVI)

    return _PAROLA.sub(cambia, testo)


def per_il_sito(testo, lingua):
    """Un testo del giornale come HTML: accenti veri, e i comandi in
    grassetto al posto dei colori del gioco."""
    if lingua == "it":
        testo = accenti(testo)
    html = str(escape(testo)).replace("|w", "<strong>").replace("|n", "</strong>")
    return mark_safe(re.sub(r"\|[a-zA-Z0-9]{1,3}", "", html))


def _testo(valore, lingua):
    return per_il_sito(valore.per(lingua), lingua)


def ultima_ora():
    """Il titolo d'apertura dell'ultimo numero, per la home; None se il
    giornale non e' ancora uscito."""
    from world import giornale

    try:
        numero = giornale.ultimo()
    except Exception:
        return None  # la home non deve dipendere dal giornale
    if not numero:
        return None
    lingua = lingua_attuale()
    apertura = next((a for a in numero["articoli"] if a["sezione"] != "cielo"), numero["articoli"][0])
    return {
        "titolo": per_il_sito(apertura["titolo"][lingua], lingua),
        "testo": per_il_sito(giornale.testo_di(apertura, lingua, sito=True), lingua),
        "data": _testo(giornale.data_estesa(datetime.date.fromisoformat(numero["data"])), lingua),
    }


class OsservatoreView(TemplateView):
    template_name = "website/osservatore.html"

    def get_context_data(self, data=None, **kwargs):
        from world import giornale

        contesto = super().get_context_data(**kwargs)
        lingua = lingua_attuale()
        numeri = giornale.numeri()
        numero = next((n for n in numeri if n["data"] == data), None) if data else next(iter(numeri), None)
        if data and numero is None:
            raise Http404("numero inesistente")  # non tradurre
        contesto.update(
            descrizione_sito=DESCRIZIONE.per(lingua),
            testata=_testo(giornale.TESTATA, lingua),
            motto=_testo(giornale.MOTTO, lingua),
            numero=None,
            arretrati=[
                {"data": n["data"],
                 "nome": _testo(giornale.data_estesa(datetime.date.fromisoformat(n["data"])), lingua),
                 "attuale": numero is not None and n["data"] == numero["data"]}
                for n in numeri
            ],
        )
        if numero is None:
            return contesto
        contesto["numero"] = numero
        contesto["riga_testata"] = _testo(giornale.testata(numero), lingua)
        contesto["sezioni"] = [
            {
                "chiave": chiave,
                "nome": _testo(nome, lingua),
                "articoli": [
                    {"titolo": per_il_sito(a["titolo"][lingua], lingua),
                     "testo": per_il_sito(giornale.testo_di(a, lingua, sito=True), lingua)}
                    for a in articoli
                ],
            }
            for chiave, nome, articoli in giornale.sezioni_di(numero)
        ]
        return contesto
