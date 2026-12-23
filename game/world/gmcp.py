"""
GMCP: dati fuori banda per i client MUD (fase 2 e 3 del lavoro
sull'interfaccia).

A COSA SERVE
------------
Un client come Mudlet non puo' disegnare una mappa leggendo il testo
delle stanze: gli serve un canale separato che gli dica, a ogni
spostamento, dove si trova il giocatore e quali uscite ci sono. Quel
canale e' GMCP (Generic MUD Communication Protocol), che Evennia
supporta gia' e che il nostro MSSP annuncia gia' come disponibile
(server/conf/mssp.py, "GMCP": "1").

Qui si manda quello che serve a due cose:

  Room.Info   - la stanza corrente: numero, nome, area, uscite. E'
                il pacchetto che il mapper generico di Mudlet (in stile
                IRE) si aspetta, con gli stessi nomi di campo.
  Char.Vitals - HP, mana, movimento e sanita' mentale, per le barre di
                stato del client.

COME EVENNIA FORMA IL NOME DEL PACCHETTO
----------------------------------------
session.msg(oob=("room_info", [], {...})) diventa il pacchetto GMCP
"Room.Info": evennia/server/portal/gmcp_utils.py trasforma gli
underscore in punti e mette le iniziali maiuscole. Non serve quindi
nessuna modifica a Evennia: basta scegliere il nome giusto.

UNA COSA DA SAPERE SULLA MAPPA
------------------------------
Nel nostro mondo circa un terzo delle uscite (184 su 502) ha un nome
proprio ("tribunale", "navata") invece di una direzione, e 158 stanze su
243 hanno solo uscite da griglia (DIREZIONI_CARDINALI, compresi "fuori"
e "dentro"). Cifre del mondo ricostruito da zero, contate con questa
stessa tabella (audit del 15 dicembre 2026, DOC-5: prima il testo diceva
54% e 69 stanze, cifre che tornano solo escludendo "fuori"). Mudlet dispone sulla
griglia le uscite cardinali e tratta le altre come "special exits":
restano cliccabili e utilizzabili per lo speedwalk, ma non vengono
posizionate geometricamente. E' una conseguenza di com'e' fatto il mondo
della fonte, non un limite di questo modulo: per questo le uscite
vengono mandate in DUE campi separati, cosi' il client puo' distinguerle
invece di doverle indovinare.
"""

from world.lingua import T, lingua_di, nome_per

# Direzioni che Mudlet sa disporre sulla griglia. Le chiavi sono i nomi
# italiani usati nel mondo, i valori le sigle che il mapper si aspetta.
DIREZIONI_CARDINALI = {
    "nord": "n", "n": "n",
    "sud": "s", "s": "s",
    "est": "e", "e": "e",
    "ovest": "w", "o": "w",
    "nordest": "ne", "nordovest": "nw",
    "sudest": "se", "sudovest": "sw",
    "su": "up", "giu": "down",
    "alto": "up", "basso": "down",
    "dentro": "in", "fuori": "out",
}

# tag di zona -> nome leggibile dell'area, per il pannello aree di Mudlet.
# Bilingue: il client riceve il nome nella lingua della sessione.
# L'ordine conta: e' la priorita' con cui _area_di sceglie quando una
# stanza ha piu' tag di zona (le 36 vie hanno sia arkham_street sia
# arkham_location; le stanze di partenza hanno start_room e talvolta il
# tag della loro zona).
AREE = {
    "arkham_street": T("Arkham - Vie", "Arkham - Streets"),
    "arkham_building": T("Arkham - Edifici", "Arkham - Buildings"),
    "arkham_location": T("Arkham - Luoghi", "Arkham - Places"),
    "cairo_room": T("Il Cairo", "Cairo"),
    "submarine_room": T("Relitto dello U-29", "Wreck of the U-29"),
    "ulthar_room": T("Ulthar", "Ulthar"),
    "zoogvillage_room": T("Villaggio degli Zoog", "Zoog Village"),
    "dreamlands_overworld": T("Dreamlands", "Dreamlands"),
    "hub_alieno_room": T("Aree non umane", "Non-human Realms"),
    "start_room": T("Luoghi di partenza", "Starting Places"),
}

ALTROVE = T("Altrove", "Elsewhere")


def area_del_tag(chiave, categoria):
    """La chiave di AREE per un tag di zona. Le stanze sognate delle indagini
    (world/indagini/motore.py) hanno il tag start_room perche' i mostri non ci
    entrino, ma sulla mappa stanno nelle Dreamlands."""
    from world.indagini.motore import CATEGORIA_STANZE, PREFISSO_SOGNO

    if categoria == CATEGORIA_STANZE and (chiave or "").startswith(PREFISSO_SOGNO):
        return "dreamlands_overworld"
    return categoria


def _area_di(stanza, lingua="it"):
    """Nome dell'area a cui appartiene la stanza, dai suoi tag, nella
    lingua data.

    Audit del 15 dicembre 2026 (DOC-24): prima vinceva il primo tag
    trovato, nell'ordine del database, e le 36 vie (che hanno anche il
    tag arkham_location) finivano tutte in "Arkham - Luoghi": l'area
    "Arkham - Vie" non arrivava mai. Ora decide l'ordine di AREE."""
    categorie = {area_del_tag(tag.db_key, tag.db_category) for tag in stanza.tags.all(return_objs=True)}
    for categoria, nome in AREE.items():
        if categoria in categorie:
            return nome.per(lingua)
    return ALTROVE.per(lingua)


def dati_stanza(personaggio, lingua="it"):
    """Il dizionario Room.Info per la stanza in cui si trova, con i
    nomi (stanza, area, uscite con nome proprio) nella lingua data:
    quella della sessione che lo riceve (vedi _invia).

    Ritorna None se il personaggio non e' da nessuna parte (per esempio
    mentre e' scollegato).

    Campi:
      num       identificativo stabile della stanza (il dbref di Evennia)
      name      nome della stanza
      area      area di appartenenza
      exits     {direzione_mudlet: num} - solo le uscite cardinali, che
                Mudlet puo' disporre sulla griglia
      specials  {nome: num} - le uscite con nome proprio, che Mudlet
                gestisce come collegamenti speciali
      lingua    "it" o "en": la lingua della sessione che lo riceve.
                Audit del 15 dicembre 2026 (DOC-25): il pacchetto Mudlet
                la indovinava solo da quello che il giocatore scriveva, e
                chi aveva scelto l'inglese sul sito riceveva i messaggi
                del pacchetto nelle due lingue finche' non scriveva
                LANGUAGE o MAP. I client che non conoscono il campo lo
                ignorano.
    """
    stanza = personaggio.location
    if not stanza:
        return None

    cardinali, speciali = {}, {}
    for uscita in stanza.exits:
        if not uscita.destination:
            continue
        chiave = DIREZIONI_CARDINALI.get(uscita.key.lower())
        if chiave:
            cardinali[chiave] = uscita.destination.id
        else:
            # il nome inglese di un'uscita e' anche un suo alias: il
            # client che lo rimanda come comando la trova lo stesso
            speciali[nome_per(uscita, lingua)] = uscita.destination.id

    return {
        "num": stanza.id,
        "name": nome_per(stanza, lingua),
        "area": _area_di(stanza, lingua),
        "exits": cardinali,
        "specials": speciali,
        "lingua": "en" if lingua == "en" else "it",
    }


def dati_vitali(personaggio):
    """Il dizionario Char.Vitals per le barre di stato del client."""
    return {
        "hp": personaggio.db.hp or 0,
        "maxhp": personaggio.db.hp_max or 0,
        "mana": personaggio.db.mana or 0,
        "maxmana": personaggio.db.mana_max or 0,
        "mv": personaggio.db.move or 0,
        "maxmv": personaggio.db.move_max or 0,
        "sanity": personaggio.db.sanity if personaggio.db.sanity is not None else 0,
        "maxsanity": personaggio.db.sanity_max or 100,
    }


def _e_web(sessione):
    """True per il client web. Sul Portal il protocollo si chiama
    "webclient/websocket" (o "webclient/ajax"), ma sulla sessione del
    Server, l'unica visibile da qui, e' solo "websocket": verificato dal
    vivo."""
    protocollo = str(getattr(sessione, "protocol_key", "")).lower()
    return "websocket" in protocollo or "ajax" in protocollo or "webclient" in protocollo


def _invia(personaggio, nome_oob, dati):
    """Manda un pacchetto OOB a tutte le sessioni del personaggio.

    `dati` e' il dizionario, oppure una funzione lingua -> dizionario
    quando il contenuto dipende dalla lingua della sessione (i nomi di
    Room.Info): ogni sessione lo riceve nella sua.

    Silenzioso per chi non e' connesso o usa un client senza GMCP: il
    protocollo prevede che il client dichiari cosa supporta, e Evennia
    scarta da sola i pacchetti verso chi non li ha chiesti. Un errore
    qui non deve mai impedire un movimento, quindi si ingoia."""
    if dati is None:
        return
    try:
        sessioni = personaggio.sessions.all()
    except Exception:
        return
    for sessione in sessioni:
        # Il client web riceve tutto quello che gli si manda (dichiara
        # OOB) ma, se non sa che farsene, stampa un "Error or Unhandled
        # event" in rosso a ogni passo (difetto del 13 dicembre 2026). Dal
        # 22 dicembre il nostro sa disegnare mappa e barre e lo dice appena
        # si collega (inputfuncs.py, client_grafico): solo allora riceve i
        # pacchetti. Una pagina vecchia rimasta nella memoria del browser
        # non lo dice, e continua a non riceverli.
        if _e_web(sessione) and not sessione.protocol_flags.get("CLIENT_GRAFICO"):
            continue
        try:
            pacchetto = dati(lingua_di(sessione)) if callable(dati) else dati
            if pacchetto is None:
                continue
            sessione.msg(**{nome_oob: ((), pacchetto)})
        except Exception:
            pass


def invia_stanza(personaggio):
    """Manda Room.Info. Da chiamare a ogni cambio di stanza."""
    if not personaggio.location:
        return
    _invia(personaggio, "room_info", lambda lingua: dati_stanza(personaggio, lingua))


def invia_vitali(personaggio):
    """Manda Char.Vitals. Da chiamare quando HP/mana/movimento/sanita'
    cambiano in modo visibile."""
    dati = dati_vitali(personaggio)
    personaggio.ndb.vitali_inviati = dati
    _invia(personaggio, "char_vitals", dati)


def aggiorna_vitali(personaggio):
    """Manda Char.Vitals solo se qualcosa e' cambiato dall'ultimo invio.

    Prima le barre si muovevano solo con un passo o una ferita: chi
    riposava le vedeva ferme, e chi lanciava un incantesimo non vedeva
    scendere il mana. Si chiama dopo ogni comando del giocatore
    (server/conf/inputfuncs.py) e a ogni tick di rigenerazione. Come il
    resto del modulo, non deve mai far fallire chi la chiama."""
    try:
        if personaggio is None or not personaggio.sessions.count():
            return
        if dati_vitali(personaggio) != personaggio.ndb.vitali_inviati:
            invia_vitali(personaggio)
    except Exception:
        pass


def invia_tutto(personaggio):
    """Entrambi i pacchetti: usata al login e dopo un teletrasporto."""
    invia_stanza(personaggio)
    invia_vitali(personaggio)
