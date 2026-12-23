"""
NOTIFY: quali avvisi ricevere (helps/notify.txt).

"The NOTIFY system provides players with a way to customize the amount of
information that they receive about the events in the game. Players can
decide if they want to see weather messages, level messages, login
messages, death messages, etc."

Qui ci sono gli avvisi che il gioco manda davvero: il meteo che cambia
(world/meteo.py), il numero nuovo del giornale (world/giornale.py) e le
invasioni (world/invasione.py). Sono
accesi finche' non si spengono: db.avvisi_spenti elenca gli spenti.
"""

from world.lingua import T

# chiave -> (nome, parole che lo indicano, descrizione)
AVVISI = {
    "meteo": (T("meteo", "weather"), ("meteo", "weather", "tempo"),  # non tradurre: parole
              T("il tempo che cambia, quando sei all'aperto", "changes in the weather, when you are outdoors")),
    "giornale": (T("giornale", "newspaper"),
                 ("giornale", "newspaper", "news", "osservatore", "observer"),  # non tradurre: parole
                 T("il numero nuovo dell'Osservatore di Arkham", "a new issue of the Arkham Observer")),
    "invasioni": (T("invasioni", "invasions"),
                  ("invasioni", "invasione", "invasions", "invasion"),  # non tradurre: parole
                  T("le invasioni del sabato sera: preavviso, ondate, esito",
                    "the Saturday night invasions: warning, waves, outcome")),
}


def vuole(personaggio, avviso):
    return avviso not in (personaggio.db.avvisi_spenti or [])


def trova(parola):
    parola = (parola or "").strip().lower()
    return next((k for k, (_n, parole, _d) in AVVISI.items() if parola in parole), None)


def imposta(personaggio, avvisi, acceso):
    """Accende o spegne gli avvisi dati (chiavi di AVVISI)."""
    spenti = set(personaggio.db.avvisi_spenti or [])
    spenti = spenti - set(avvisi) if acceso else spenti | set(avvisi)
    personaggio.db.avvisi_spenti = sorted(spenti)
