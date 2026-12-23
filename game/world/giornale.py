"""
L'Osservatore di Arkham (mondo vivo, 23 dicembre 2026).

Il quotidiano della citta' esiste nella fonte solo come indirizzo (The
Arkham Observer, 209 East College Street, world/arkham_catalog.py); qui
esce davvero, un numero al giorno, alle sei del mattino, ora italiana. Si
legge in gioco con NEWS (NOTIZIE) e sul sito, nelle due lingue.

COME SI COMPONE UN NUMERO
-------------------------
- I fatti veri delle ventiquattr'ore prima, dal registro della regia
  (world/regia/eventi.py): morti, mostri abbattuti, livelli, rinascite,
  indagini chiuse, nuovi arrivi, l'esito di un'invasione; e l'annuncio di
  quella del sabato (world/invasione.py).
- Il cielo: il tempo nelle tre aree all'ora di stampa e gli orari della
  luna piena (world/meteo.py, world/sottorazze.py).
- La cronaca inventata, le lettere, i consigli e gli annunci, da un mazzo
  che si rimescola solo quando e' finito (world/giornale_testi.py): il
  giornale non resta mai vuoto, e non si ripete per giorni.

I NOMI
------
In gioco i nomi dei personaggi si stampano. Sul sito, che e' pubblico, no:
ogni articolo coi nomi ha un secondo testo che non li contiene ("sito").
Le uccisioni fra giocatori non dicono mai chi e' stato.

I finali delle indagini non si raccontano: il numero dice solo che un caso
e' stato chiuso.

DOVE STANNO I NUMERI
--------------------
Negli attributi del GiornaleScript (db.numeri, {data ISO: numero}), gli
ultimi NUMERI_CONSERVATI. I testi si salvano come dizionari
{"it": ..., "en": ...} e non come Testo, che un attributo appiattirebbe.
"""

import datetime
import random

from world.lingua import T, con_maiuscola, unisci
from world.tempo import FUSO, adesso_locale

NUMERI_CONSERVATI = 30
ORA_DI_STAMPA = 6

# Il numero della testata: l'Osservatore esce da molto prima di noi
GIORNO_ZERO = datetime.date(2026, 12, 24)
NUMERO_ZERO = 14207

# Quanti pezzi inventati per numero
CRONACHE, LETTERE, CONSIGLI, ANNUNCI = 2, 1, 1, 3

SEZIONI = {
    "fatti": T("Cronaca cittadina", "Town News"),
    "cielo": T("Il cielo", "The Sky"),
    "cronaca": T("Dalle nostre strade", "From Our Streets"),
    "lettere": T("Lettere al direttore", "Letters to the Editor"),
    "consigli": T("Per chi e' appena arrivato", "For New Arrivals"),
    "annunci": T("Piccoli annunci", "Classified"),
}

TESTATA = T("L'OSSERVATORE DI ARKHAM", "THE ARKHAM OBSERVER")
MOTTO = T("Tutto cio' che e' lecito sapere", "All That It Is Lawful to Know")

MESI = (
    T("gennaio", "January"), T("febbraio", "February"), T("marzo", "March"), T("aprile", "April"),
    T("maggio", "May"), T("giugno", "June"), T("luglio", "July"), T("agosto", "August"),
    T("settembre", "September"), T("ottobre", "October"), T("novembre", "November"), T("dicembre", "December"),
)
GIORNI = (
    T("lunedi'", "Monday"), T("martedi'", "Tuesday"), T("mercoledi'", "Wednesday"), T("giovedi'", "Thursday"),
    T("venerdi'", "Friday"), T("sabato", "Saturday"), T("domenica", "Sunday"),
)


def data_estesa(giorno):
    """Giorno e mese senza l'anno: il gioco non dice mai in che anno si e'."""
    return T("{giorno} {n} {mese}", "{giorno}, {mese} {n}").format(
        giorno=GIORNI[giorno.weekday()], n=giorno.day, mese=MESI[giorno.month - 1])


def numero_di_testata(giorno):
    return NUMERO_ZERO + (giorno - GIORNO_ZERO).days


def testata(numero):
    """"n. 14.207 - giovedi' 24 dicembre", nelle due lingue."""
    migliaia = f"{numero['numero']:,}"
    return T("n. {n} - {data}", "No. {n} - {data}").format(
        n=T(migliaia.replace(",", "."), migliaia), data=data_estesa(datetime.date.fromisoformat(numero["data"])))


def _due(testo):
    """Un Testo come dizionario, per gli attributi."""
    if hasattr(testo, "per"):
        return {"it": testo.per("it"), "en": testo.per("en")}
    return {"it": str(testo), "en": str(testo)}


def _articolo(sezione, titolo, testo, sito=None):
    voce = {"sezione": sezione, "titolo": _due(titolo), "testo": _due(testo)}
    if sito is not None:
        voce["sito"] = _due(sito)
    return voce


# ---------------------------------------------------------------------
# I fatti veri
# ---------------------------------------------------------------------

def _eventi(da, a):
    """{tipo: [dati]} del registro fra due istanti; vuoto se il registro
    non risponde: il giornale esce lo stesso."""
    raccolti = {}
    try:
        from world.regia import eventi

        for tipo in ("morte", "uccisione", "livello", "remort", "caso", "nuovo_personaggio",
                     "invasione"):
            raccolti[tipo] = [e["dati"] for e in eventi.leggi(dopo=da, limite=5000, tipo=tipo) if e["ts"] <= a]
    except Exception:
        from evennia.utils import logger
        logger.log_trace("giornale: registro degli eventi non leggibile")  # non tradurre
    return raccolti


def _nomi(dati, campo="personaggio"):
    """I nomi distinti, nell'ordine in cui compaiono."""
    return list(dict.fromkeys(d[campo] for d in dati if d.get(campo)))


def _elenco(nomi, massimo=6):
    """"A, B e C"; oltre il massimo, "e altri N"."""
    in_piu = len(nomi) - massimo
    if in_piu > 0:
        return T("{nomi} e altri {n}", "{nomi} and {n} more").format(nomi=", ".join(nomi[:massimo]), n=in_piu)
    if len(nomi) == 1:
        return nomi[0]
    return T("{primi} e {ultimo}", "{primi} and {ultimo}").format(primi=", ".join(nomi[:-1]), ultimo=nomi[-1])


def _luogo(dati):
    """Il nome bilingue della stanza di un evento, o None."""
    from evennia.objects.models import ObjectDB

    from world.lingua import N

    if not dati.get("stanza_id"):
        return None
    stanza = ObjectDB.objects.filter(id=dati["stanza_id"]).first()
    return N(stanza) if stanza else None


def _fatti(raccolti):
    articoli = []

    morti = raccolti.get("morte") or []
    if morti:
        nomi = _nomi(morti)
        ultimo = _luogo(morti[-1])
        dove = (T(" L'ultimo ritrovamento: {luogo}.", " Most recent discovery: {luogo}.").format(luogo=ultimo)
                if ultimo else T("", ""))
        coda = T("Lo sceriffo invita la cittadinanza a non girare da sola, e i defunti a presentarsi in ufficio "
                 "per le formalita'.",
                 "The sheriff asks townsfolk not to walk alone, and the deceased to call at his office for the "
                 "paperwork.")
        n = len(morti)
        quante = (T("Una morte violenta", "One violent death") if n == 1
                  else T("{n} morti violente", "{n} violent deaths").format(n=n))
        articoli.append(_articolo(
            "fatti", T("{quante} in un giorno", "{quante} in a day").format(quante=quante),
            T("Il medico legale ha scritto un nome dopo l'altro: {nomi}.{dove} {coda}",
              "The coroner wrote down one name after another: {nomi}.{dove} {coda}").format(
                nomi=_elenco(nomi), dove=dove, coda=coda) if len(nomi) > 1 else
            T("Il medico legale ha scritto un nome solo: {nomi}.{dove} {coda}",
              "The coroner wrote down a single name: {nomi}.{dove} {coda}").format(
                nomi=_elenco(nomi), dove=dove, coda=coda),
            T("Il medico legale non ha voluto fare nomi.{dove} {coda}",
              "The coroner declined to give names.{dove} {coda}").format(dove=dove, coda=coda)))
        if any(d.get("uccisore_giocatore") for d in morti):
            testo = T("Almeno una delle vittime non e' caduta per mano di una bestia. La polizia segue una pista, e "
                      "la pista cammina ancora fra noi.",
                      "At least one of the victims did not fall to a beast. The police are following a lead, and the "
                      "lead still walks among us.")
            articoli.append(_articolo("fatti", T("Mano umana?", "A Human Hand?"), testo))

    cacce = [d for d in raccolti.get("uccisione") or [] if d.get("specie")]
    if cacce:
        articoli.append(_caccia(cacce))

    chiusi = raccolti.get("caso") or []
    risolti = [d for d in chiusi if _caso_chiuso(d)]
    if risolti:
        nomi = _nomi(risolti)
        titoli = list(dict.fromkeys(_titolo_caso(d) for d in risolti))
        titolo = T("Si chiude un caso", "A Case Is Closed") if len(risolti) == 1 else T(
            "Si chiudono {n} casi", "{n} Cases Are Closed").format(n=len(risolti))
        quali = unisci(", ", titoli)
        articoli.append(_articolo(
            "fatti", titolo,
            T("Sul registro delle indagini risolte: {quali}. Il merito va a {nomi}. Come sia finita, chi c'era "
              "preferisce non dirlo.",
              "In the ledger of solved investigations: {quali}. The credit goes to {nomi}. As for how it ended, "
              "those who were there would rather not say.").format(quali=quali, nomi=_elenco(nomi)),
            T("Sul registro delle indagini risolte: {quali}. Come sia finita, chi c'era preferisce non dirlo.",
              "In the ledger of solved investigations: {quali}. As for how it ended, those who were there would "
              "rather not say.").format(quali=quali)))

    saliti = (raccolti.get("livello") or []) + (raccolti.get("remort") or [])
    if saliti:
        nomi = _nomi(saliti)
        articoli.append(_articolo(
            "fatti", T("Nomi di cui si parla", "Names on Everyone's Lips"),
            T("In citta' si parla di {nomi}: sanno cose che ieri non sapevano. Si vede dagli occhi.",
              "The town is talking about {nomi}: they know things they did not know yesterday. It shows in the "
              "eyes.").format(nomi=_elenco(nomi)) if len(nomi) > 1 else
            T("In citta' si parla di {nomi}: sa cose che ieri non sapeva. Si vede dagli occhi.",
              "The town is talking about {nomi}, who knows things that were unknown yesterday. It shows in the "
              "eyes.").format(nomi=_elenco(nomi)),
            T("In citta' c'e' chi oggi sa cose che ieri non sapeva. Si vede dagli occhi.",
              "Someone in town knows things today that were unknown yesterday. It shows in the eyes.")))

    arrivi = _nomi(raccolti.get("nuovo_personaggio") or [])
    if arrivi:
        articoli.append(_articolo(
            "fatti", T("Facce nuove", "New Faces"),
            T("Registrati fra gli arrivi: {nomi}. Li accolga chi puo', e nessuno racconti tutto il primo giorno.",
              "Entered among the arrivals: {nomi}. Make them welcome if you can, and let no one tell them "
              "everything on the first day.").format(nomi=_elenco(arrivi)),
            T("Il registro degli arrivi segna {n} nomi nuovi. Li accolga chi puo', e nessuno racconti tutto il "
              "primo giorno.",
              "The register of arrivals shows {n} new names. Make them welcome if you can, and let no one tell them "
              "everything on the first day.").format(n=len(arrivi)) if len(arrivi) > 1 else
            T("Il registro degli arrivi segna un nome nuovo. Che trovi buona accoglienza, e nessuno racconti tutto "
              "il primo giorno.",
              "The register of arrivals shows one new name. Let there be a welcome, and let no one tell everything "
              "on the first day.")))
    return articoli


def _invasioni(raccolti):
    """Com'e' finita l'invasione di ieri sera (world/invasione.py). Di
    quelle fermate dallo staff non si parla."""
    from world.invasione_testi import TEMI

    articoli = []
    for dati in raccolti.get("invasione") or []:
        tema = TEMI.get(dati.get("tema"))
        if not tema or dati.get("esito") not in ("respinta", "passata"):
            continue
        nomi = dati.get("personaggi") or []
        if dati["esito"] == "passata":
            articoli.append(_articolo("fatti", *tema["passata"]))
        elif nomi:
            titolo, testo, senza_nomi = tema["respinta"]
            articoli.append(_articolo("fatti", titolo, testo.format(nomi=_elenco(nomi)), senza_nomi))
        else:
            articoli.append(_articolo("fatti", tema["respinta"][0], tema["respinta"][2]))
    return articoli


def _annuncio(stampa):
    """L'invasione di stasera o di domani sera, il venerdi' e il sabato."""
    from world import invasione
    from world.invasione_testi import TEMI

    appuntamento = invasione.prossima(stampa)
    if appuntamento is None or (appuntamento[0].date() - stampa.date()).days > 1:
        return []
    inizio, tema = appuntamento
    titolo, testo = TEMI[tema]["annuncio"]
    quando = invasione.quando(inizio, stampa)
    coda = T(" L'ora e' quella italiana. Per sapere dove: |wINVASIONE|n.",
             " The time is Italian. To know where: |wINVASION|n.")
    return [_articolo("fatti", titolo, testo.format(quando=quando, Quando=con_maiuscola(quando)) + coda)]


def _caccia(cacce):
    from collections import Counter

    from world.mostri import BESTIARIO

    quante = len(cacce)
    specie, quanti = Counter(d["specie"] for d in cacce).most_common(1)[0]
    voce = BESTIARIO.get(specie)
    cacciatore = Counter(d["personaggio"] for d in cacce if d.get("personaggio")).most_common(1)
    if quante == 1:
        base = T("Una creatura in meno.", "One fewer creature.")
    else:
        base = T("{n} creature in meno.", "{n} fewer creatures.").format(n=quante)
    if voce and quanti > 1:
        base = base + T(" La piu' cacciata: {specie} ({n}).", " Most hunted: {specie} ({n}).").format(
            specie=voce["nome"], n=quanti)
    elif voce:
        base = base + T(" Fra le prede: {specie}.", " Among the kills: {specie}.").format(specie=voce["nome"])
    coda = T(" I resti, come al solito, sono spariti prima dell'alba.", " The remains, as usual, were gone by dawn.")
    con_nomi = base
    if cacciatore:
        con_nomi = con_nomi + T(" In testa ai cacciatori: {chi}.", " Leading the hunters: {chi}.").format(
            chi=cacciatore[0][0])
    return _articolo("fatti", T("La caccia di ieri", "Yesterday's Hunt"), con_nomi + coda, base + coda)


def _caso_chiuso(dati):
    """Un evento "caso" che chiude un'indagine: la tappa finale del caso
    Harlow, o il "finale ..." delle altre (world/indagini/motore.py)."""
    if dati.get("caso"):
        return bool(dati.get("finale"))
    from world.caso_harlow import CONCLUSO

    return dati.get("tappa") == CONCLUSO


def _titolo_caso(dati):
    if dati.get("caso"):
        from world.indagini import casi

        for caso in casi():
            if caso.id == dati["caso"]:
                return caso.titolo
    return T("Il caso Harlow", "The Harlow Case")


# ---------------------------------------------------------------------
# Il cielo
# ---------------------------------------------------------------------

def lune_piene(da, ore=24):
    """Gli istanti in cui comincia la luna piena nelle `ore` dopo `da` (un
    datetime col suo fuso, che resta quello), a passi di cinque minuti."""
    from world.sottorazze import FASI_LUNARI, fase_lunare

    piena = FASI_LUNARI[4].per("it")

    def e_piena(quando):
        utc = quando.astimezone(datetime.timezone.utc).replace(tzinfo=None)
        return fase_lunare(utc).per("it") == piena

    passo = datetime.timedelta(minutes=5)
    inizi, prima = [], e_piena(da - passo)
    for i in range(ore * 12):
        quando = da + i * passo
        adesso = e_piena(quando)
        if adesso and not prima:
            inizi.append(quando)
        prima = adesso
    return inizi


def _cielo(quando):
    from world import meteo

    voci = [T("{area}, {tempo}", "{area}, {tempo}").format(area=nome, tempo=meteo.NOMI[meteo.tempo(area)])
            for area, nome in meteo.NOMI_AREE.items()]
    testo = T("All'ora di stampa: {voci}.", "At press time: {voci}.").format(voci=unisci("; ", voci))
    lune = lune_piene(quando)
    if lune:
        testo = testo + T(
            " La luna diventa piena alle {orari} (ora italiana), e lo resta ogni volta per una quarantina di "
            "minuti. Chi la teme chiuda le imposte; chi la aspetta sa gia' che cosa fare.",
            " The moon turns full at {orari} (Italian time), and stays full for some forty minutes each time. Those "
            "who fear it should close the shutters; those who wait for it already know what to do.").format(
                orari=_elenco([f"{q:%H:%M}" for q in lune]))
    return _articolo("cielo", T("Tempo e luna", "Weather and Moon"), testo)


# ---------------------------------------------------------------------
# La cronaca inventata
# ---------------------------------------------------------------------

def _dal_mazzo(mazzo, quanti, giorno):
    """`quanti` pezzi per il giorno dato. Il mazzo si percorre tutto prima
    di rimescolarlo, quindi un pezzo torna solo dopo l'intero giro; il
    risultato dipende solo dalla data."""
    giri = len(mazzo) // quanti
    giro, posto = divmod(giorno.toordinal(), giri)
    ordine = list(range(len(mazzo)))
    random.Random(f"{giro}-{len(mazzo)}").shuffle(ordine)
    return [mazzo[i] for i in ordine[posto * quanti:(posto + 1) * quanti]]


def _inventati(giorno):
    from world import giornale_testi as testi

    articoli = [_articolo("cronaca", t, c) for t, c in _dal_mazzo(testi.CRONACHE, CRONACHE, giorno)]
    articoli += [_articolo("lettere", t, c) for t, c in _dal_mazzo(testi.LETTERE, LETTERE, giorno)]
    articoli += [_articolo("consigli", t, c) for t, c in _dal_mazzo(testi.CONSIGLI, CONSIGLI, giorno)]
    articoli += [_articolo("annunci", T("", ""), c) for c in _dal_mazzo(testi.ANNUNCI, ANNUNCI, giorno)]
    return articoli


# ---------------------------------------------------------------------
# I numeri
# ---------------------------------------------------------------------

def componi(giorno):
    """Il numero del giorno dato, con i fatti delle 24 ore prima della
    stampa."""
    stampa = datetime.datetime.combine(giorno, datetime.time(ORA_DI_STAMPA), FUSO)
    raccolti = _eventi((stampa - datetime.timedelta(days=1)).timestamp(), stampa.timestamp())
    fatti = _invasioni(raccolti) + _annuncio(stampa) + _fatti(raccolti)
    return {
        "data": giorno.isoformat(),
        "numero": numero_di_testata(giorno),
        "articoli": fatti + [_cielo(stampa)] + _inventati(giorno),
    }


def _script():
    from evennia.scripts.models import ScriptDB

    return ScriptDB.objects.filter(db_key="giornale").first()


def numeri():
    """I numeri conservati, dal piu' recente."""
    script = _script()
    if script is None:
        return []
    from evennia.utils.dbserialize import deserialize

    raccolta = deserialize(script.db.numeri or {})
    return [raccolta[data] for data in sorted(raccolta, reverse=True)]


def ultimo():
    return next(iter(numeri()), None)


def numero_del(data_iso):
    return next((n for n in numeri() if n["data"] == data_iso), None)


def stampa_se_serve(adesso=None):
    """Dal GiornaleScript: manda in stampa il numero di oggi, se e' l'ora e
    non e' gia' uscito. Ritorna il numero nuovo, o None."""
    adesso = adesso or adesso_locale()
    script = _script()
    if script is None or adesso.hour < ORA_DI_STAMPA:
        return None
    oggi = adesso.date()
    if oggi.isoformat() in (script.db.numeri or {}):
        return None
    numero = componi(oggi)
    raccolta = dict(script.db.numeri or {})
    raccolta[numero["data"]] = numero
    script.db.numeri = {data: raccolta[data] for data in sorted(raccolta)[-NUMERI_CONSERVATI:]}
    _strilloni()
    return numero


def _strilloni():
    """Avverte chi e' in gioco che il giornale e' uscito."""
    from typeclasses.scripts import personaggi_in_gioco
    from world.avvisi import vuole

    for personaggio in personaggi_in_gioco():
        if vuole(personaggio, "giornale"):
            personaggio.msg(AVVISO)


AVVISO = T("|yE' uscito l'Osservatore di Arkham di oggi.|n Scrivi |wNOTIZIE|n per leggerlo.",
           "|yToday's Arkham Observer is out.|n Type |wNEWS|n to read it.")


def avvisa_all_ingresso(personaggio):
    """All'ingresso in gioco, a chi non ha ancora letto l'ultimo numero. Non
    a chi entra per la prima volta: ha gia' abbastanza da leggere (vedi
    world/caso_harlow.py:accogli)."""
    from world.avvisi import vuole

    if not personaggio.db.active_profession or not vuole(personaggio, "giornale"):
        return
    numero = ultimo()
    if numero and personaggio.db.giornale_letto != numero["data"]:
        personaggio.msg(AVVISO)


def testo_di(articolo, lingua, sito=False):
    """Il testo di un articolo; per il sito, quello senza nomi."""
    return ((sito and articolo.get("sito")) or articolo["testo"])[lingua]


def sezioni_di(numero):
    """[(chiave, nome della sezione, articoli)] nell'ordine di SEZIONI."""
    gruppi = []
    for chiave, nome in SEZIONI.items():
        articoli = [a for a in numero["articoli"] if a["sezione"] == chiave]
        if articoli:
            gruppi.append((chiave, nome, articoli))
    return gruppi


def impagina(numero, lingua):
    """Il numero come testo per il gioco, nella lingua data."""
    riga = "|540" + "=" * 72 + "|n"
    righe = [riga, "|w" + TESTATA.per(lingua).center(72).rstrip() + "|n",
             MOTTO.per(lingua).center(72).rstrip(), testata(numero).per(lingua).center(72).rstrip(), riga]
    for chiave, nome, articoli in sezioni_di(numero):
        righe += ["", "|y" + nome.per(lingua).upper() + "|n"]
        for i, articolo in enumerate(articoli):
            if i and chiave != "annunci":
                righe.append("")
            testo = testo_di(articolo, lingua)
            titolo = articolo["titolo"][lingua]
            if chiave == "annunci":
                righe.append("- " + testo)
            elif titolo:
                righe += ["|w" + titolo + "|n", testo]
            else:
                righe.append(testo)
    return "\n".join(righe)


def avvia_giornale():
    """Avvia lo script globale del giornale, se non c'e' gia' (idempotente,
    come world/repop.py:avvia_repop), e stampa subito il primo numero."""
    from evennia.utils import create

    esistente = _script()
    if esistente:
        return esistente
    script = create.create_script("typeclasses.scripts.GiornaleScript")
    stampa_se_serve()
    return script
