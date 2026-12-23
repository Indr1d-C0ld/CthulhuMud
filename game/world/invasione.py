"""
L'invasione del sabato sera (mondo vivo, seconda tornata, 23 dicembre 2026).

DALLA FONTE
-----------
- INVADE, comando dei QUESTOR: "schedules an invasion for the area. During
  an invasion, several mobs are summoned to random points in the area to
  attack players and NPCs" (helps/invade.txt).
- MPINVASION: "schedules an invasion in the area", che comincia al primo
  ripopolamento (immhelp_mobcommands.txt).

SCELTE DI DESIGN (la fonte non dice altro)
------------------------------------------
- Una alla settimana, il sabato alle ORA_INVASIONE (ora italiana), in
  un'area ogni volta diversa: i sei temi di world/invasione_testi.py, a
  turno. L'Osservatore di Arkham la annuncia il venerdi' e il sabato, e la
  domenica dice com'e' andata. Lo staff ne comincia una con INVADE.
- Tre ondate: la seconda arriva quando la prima e' finita, la terza ha un
  capo, che aspetta in un luogo preciso. Al massimo dura DURATA_MINUTI.
- Dev'essere affrontabile da soli: quante sono e quanto sono forti dipende
  da chi c'e' nell'area (vedi misura()), le creature sono sparse e non si
  aiutano fra loro. La forza si ricalcola finche' nessuno ha toccato
  l'ondata: chi arriva da solo trova un'ondata per uno.
- Restano all'aperto: negozi, edifici e stanze di partenza sono sicuri. I
  personaggi del mondo non li toccano: il gioco dipende da loro.
- Finche' dura, i mostri del posto non attaccano per primi (world/mostri.py:
  tenta_aggro). Sotto LIVELLO_PRIMI_PASSI non attaccano nemmeno gli
  invasori, come ogni mostro.
- La loro mente non si lascia prendere (Possessione, MINDTRANSFER).
- Chi la respinge ha un premio; se il tempo scade se ne vanno da soli, e
  nessuno perde niente.

Lo stato sta nello script globale "invasione" (db.invasione, None quando
non ce n'e'), cosi' sopravvive ai riavvii. Gli invasori portano db.invasore
e NON db.bestiario_chiave: ripopolamento, vagabondaggio, oro e lingua dei
mostri di sempre non li riguardano.
"""

import datetime
import random
import time

from world.invasione_testi import ORDINE, TEMI
from world.lingua import N, T, TN, con_maiuscola, imposta_bilingue, imposta_inglese, unisci
from world.tempo import FUSO, adesso_locale

INVASIONI_ATTIVE = True
ORA_INVASIONE = 21
DURATA_MINUTI = 90
CREATURE_PER_ONDATA = 3

SABATO = 5
# Il primo sabato: da qui i temi girano nell'ordine di ORDINE
PRIMO_SABATO = datetime.date(2026, 12, 26)
PREAVVISO_MINUTI = 15
# Se il server torna su a invasione gia' cominciata, entro questo ritardo
# comincia lo stesso
RITARDO_MASSIMO_MINUTI = 45

ONDATE = 3
CREATURE_PER_GIOCATORE_IN_PIU = 2
CREATURE_MASSIME = 12
PROBABILITA_PASSO = 0.25
PROBABILITA_VOCE = 0.10
# Senza nessuno in gioco da cui prendere la misura
LIVELLO_PREDEFINITO, DANNO_PREDEFINITO = 5, 5

NOMI_ZONE = {
    "arkham": T("Arkham", "Arkham"),
    "cairo": T("Il Cairo", "Cairo"),
    "dreamlands": T("le Dreamlands", "the Dreamlands"),
}
COME_ARRIVARE = {
    "arkham": T("Arkham si raggiunge a piedi dalla Miskatonic University, per nave dal Cairo e con |wSVEGLIATI|n dal "
                "sogno.",
                "Arkham is reached on foot from Miskatonic University, by ship from Cairo and with |wWAKE|n from the "
                "dream."),
    "cairo": T("Il Cairo si raggiunge in nave: ai Moli Passeggeri di Arkham scrivi |wNAVE|n.",
               "Cairo is reached by ship: at the Passenger Docks in Arkham type |wSHIP|n."),
    "dreamlands": T("Le Dreamlands si raggiungono sognando, con |wSOGNA|n; per tornare, |wSVEGLIATI|n.",
                    "The Dreamlands are reached by dreaming, with |wDREAM|n; to come back, |wWAKE|n."),
}


# ---------------------------------------------------------------------
# Quando
# ---------------------------------------------------------------------

def inizio_del(giorno):
    return datetime.datetime.combine(giorno, datetime.time(ORA_INVASIONE), FUSO)


def tema_del(giorno):
    """Il tema della settimana del sabato dato."""
    return ORDINE[(giorno - PRIMO_SABATO).days // 7 % len(ORDINE)]


def prossima(adesso=None):
    """(inizio, tema) del prossimo appuntamento, o None se sono spente."""
    if not INVASIONI_ATTIVE:
        return None
    adesso = adesso or adesso_locale()
    giorno = adesso.date() + datetime.timedelta(days=(SABATO - adesso.weekday()) % 7)
    if inizio_del(giorno) <= adesso:
        giorno += datetime.timedelta(days=7)
    return inizio_del(giorno), tema_del(giorno)


# ---------------------------------------------------------------------
# Lo stato
# ---------------------------------------------------------------------

def _script():
    from evennia.scripts.models import ScriptDB

    return ScriptDB.objects.filter(db_key="invasione").first()


def stato():
    """L'invasione in corso come dizionario, o None."""
    from evennia.utils.dbserialize import deserialize

    script = _script()
    return deserialize(script.db.invasione) if script is not None and script.db.invasione else None


# La zona invasa, a portata di mano: la chiede ogni mostro che sta per
# attaccare (world/mostri.py). "?" = da leggere dal database.
_zona = ["?"]


def _salva(dati):
    script = _script()
    if script is not None:
        script.db.invasione = dati
        _zona[0] = TEMI[dati["tema"]]["zona"] if dati else None


def zona_invasa():
    """La zona dell'invasione in corso, o None."""
    if _zona[0] == "?":
        dati = stato()
        _zona[0] = TEMI[dati["tema"]]["zona"] if dati else None
    return _zona[0]


def _ammessa(stanza, zona):
    """All'aperto nella zona; mai le stanze di partenza (obitori, stanze di
    rinascita, luoghi delle indagini) ne' chi offre un servizio."""
    from world.meteo import CATEGORIE_AREA, area_aperta

    categorie = {t.db_category for t in stanza.tags.all(return_objs=True)}
    return (area_aperta(stanza) == zona
            and any(CATEGORIE_AREA.get(c) == zona for c in categorie)
            and "start_room" not in categorie
            and not any(getattr(o, "intoccabile", False) for o in stanza.contents))


def stanze_della_zona(zona):
    """Le stanze dove gli invasori possono comparire e camminare."""
    from evennia.objects.models import ObjectDB

    from world.meteo import CATEGORIE_AREA

    categorie = [c for c, area in CATEGORIE_AREA.items() if area == zona]
    stanze = ObjectDB.objects.filter(db_location__isnull=True, db_tags__db_category__in=categorie).distinct()
    return [s for s in stanze if _ammessa(s, zona)]


def nella_zona(oggetto, zona):
    """Vero anche al chiuso: chi e' in un negozio di Arkham e' ad Arkham."""
    from world.meteo import area_di

    return area_di(getattr(oggetto, "location", None)) == zona


def _invasori(dati):
    """Gli invasori ancora vivi e al mondo."""
    from evennia.objects.models import ObjectDB

    trovati = ObjectDB.objects.filter(id__in=dati["invasori"]) if dati["invasori"] else []
    return [o for o in trovati if o.db.invasore and o.location is not None and (o.db.hp or 0) > 0]


def _liberi(invasori):
    """Senza quelli che un giocatore tiene ammaliati: non fermano l'ondata."""
    from world.mostri_movimento import controllato

    return [o for o in invasori if not controllato(o)]


def _presenti(zona):
    """I giocatori che contano per la misura: nell'area, vivi e con una
    professione."""
    from typeclasses.scripts import personaggi_in_gioco

    return [p for p in personaggi_in_gioco()
            if p.db.active_profession and p.vivo and nella_zona(p, zona)]


# ---------------------------------------------------------------------
# Quanti e quanto forti
# ---------------------------------------------------------------------

def misura(zona):
    """(livello, giocatori, danno di un colpo) su cui tagliare le ondate: la
    media di chi e' nell'area; se non c'e' nessuno, un giocatore solo come
    la media di chi e' in gioco."""
    from typeclasses.scripts import personaggi_in_gioco
    from world.esperienza import livello_effettivo

    presenti = _presenti(zona)
    riferimento = presenti or [p for p in personaggi_in_gioco() if p.db.active_profession]
    if not riferimento:
        return LIVELLO_PREDEFINITO, 1, DANNO_PREDEFINITO
    n = len(riferimento)
    return (round(sum(livello_effettivo(p) for p in riferimento) / n), max(1, len(presenti)),
            round(sum(p.danno_medio() for p in riferimento) / n))


def quante(ondata, giocatori):
    """Le creature di un'ondata, senza contare il capo dell'ultima."""
    n = max(1, CREATURE_PER_ONDATA) + CREATURE_PER_GIOCATORE_IN_PIU * (giocatori - 1)
    return min(CREATURE_MASSIME, n if ondata < ONDATE else max(1, n - 1))


def forza(livello, danno, capo=False):
    """Le cifre di un invasore per giocatori di quel livello, che tolgono in
    media `danno` a colpo. Molto piu' debole dei mostri del posto (che a
    pari livello sono una scommessa), perche' da soli se ne affrontano una
    decina di fila: regge COLPI colpi andati a segno, pochi ai primi
    livelli. Cifre provate con le formule vere del combattimento: da solo,
    a mani nude e riposando fra uno scontro e l'altro, si vince quasi
    sempre."""
    livello = max(0, livello)
    colpi = min(12, 2.5 + livello / 3) * (1.6 if capo else 1)
    hp = max(4, round(danno * colpi))
    if capo:
        return {"livello": livello + 1, "hp_max": hp, "mani": min(65, 5 + 3 * livello),
                "schivata": min(30, 4 + livello), "forza": min(12, 1 + livello // 2)}
    return {"livello": max(1, livello - 1), "hp_max": hp, "mani": min(55, 2 * livello),
            "schivata": min(25, livello), "forza": min(10, 1 + livello // 3)}


def _imponi_forza(npc, livello, danno):
    cifre = forza(livello, danno, capo=bool(npc.db.capo_invasione))
    npc.db.livello = cifre["livello"]
    npc.db.hp_max = npc.db.hp = cifre["hp_max"]
    npc.db.forza = cifre["forza"]
    npc.db.skills = {"hand_to_hand": cifre["mani"], "dodge": cifre["schivata"]}


# ---------------------------------------------------------------------
# Le creature
# ---------------------------------------------------------------------

def _crea(voce, stanza, tema, misura, capo=False):
    from evennia.utils import create

    from world.lingua import rendi
    from world.mostri import BESTIARIO

    base = BESTIARIO[voce["base"]]
    npc = create.create_object("typeclasses.npcs.NPC", key=rendi(voce["nome"], "it"), location=stanza,
                               aliases=list(voce["alias"]))
    imposta_bilingue(npc, "desc", voce["desc"])
    imposta_inglese(npc, nome=rendi(voce["nome"], "en"), alias=voce["alias_en"])
    npc.db.invasore = tema
    npc.db.capo_invasione = capo
    npc.db.ostile = npc.db.attacca_a_vista = True
    npc.db.alignment = base["allineamento"]
    npc.db.non_morto = base.get("non_morto", False)
    # poca sanita' per volta: se ne incontra una decina in una sera
    npc.db.orrore, npc.db.tipo_orrore = 3 if capo else 1, base["tipo_orrore"]
    npc.db.stanza_origine = stanza
    livello, _giocatori, danno = misura
    _imponi_forza(npc, livello, danno)
    return npc


def _scegli_stanze(zona, n, tranne=()):
    """`n` stanze diverse finche' bastano, prima quelle senza altri mostri
    e senza giocatori: nessuno si trova un invasore addosso."""
    stanze = [s for s in stanze_della_zona(zona) if s not in tranne]
    random.shuffle(stanze)

    def affollata(stanza):
        presenti = stanza.contents
        return (any(p.has_account for p in presenti)) * 2 + any(p.db.ostile for p in presenti)

    stanze.sort(key=affollata)
    return [stanze[i % len(stanze)] for i in range(n)] if stanze else []


def _manda(dati, n, con_capo=False):
    """Crea `n` creature (e il capo); aggiorna dati["invasori"]."""
    from evennia.utils import search

    tema = TEMI[dati["tema"]]
    # il capo sta da solo: gli altri compaiono altrove
    tag, categoria = tema["capo"]["dove"]
    tana = list(search.search_tag(tag, category=categoria))[:1]
    nuovi = [_crea(tema["creature"][i % len(tema["creature"])], stanza, dati["tema"], dati["misura"])
             for i, stanza in enumerate(_scegli_stanze(tema["zona"], n, tranne=tana))]
    if con_capo:
        dove = tana or _scegli_stanze(tema["zona"], 1)
        if dove:
            nuovi.append(_crea(tema["capo"], dove[0], dati["tema"], dati["misura"], capo=True))
    for npc in nuovi:
        _compare(npc)
    dati["invasori"] = list(dati["invasori"]) + [npc.id for npc in nuovi]
    return nuovi


def _compare(npc):
    npc.location.msg_contents(T("|r{chi} compare, e si guarda intorno.|n", "|r{chi} appears, and looks around.|n").format(
        chi=con_maiuscola(N(npc))), exclude=[])
    _aggredisci(npc)


def _aggredisci(npc):
    from world.mostri import tenta_aggro

    for presente in list(npc.location.contents):
        if presente.is_typeclass("typeclasses.characters.Character", exact=False) and tenta_aggro(npc, presente):
            return


def _intatta(invasori, dati):
    """Nessuno ha ancora toccato l'ondata in corso."""
    return len(invasori) == dati["mandati"] and all(
        not o.db.combat_target and (o.db.hp or 0) >= (o.db.hp_max or 0) for o in invasori)


def adatta():
    """Rifa' i conti su chi c'e' adesso, se l'ondata e' intatta. La chiamano
    il giro dello script e l'ingresso di un giocatore in una stanza con degli
    invasori (typeclasses/rooms.py), prima che attacchino."""
    dati = stato()
    if not dati:
        return False
    zona = TEMI[dati["tema"]]["zona"]
    if not _presenti(zona):
        return False   # chi se n'e' andato torna, e la trova com'era
    nuova = list(misura(zona))
    invasori = _invasori(dati)
    if nuova == list(dati["misura"]) or not _intatta(invasori, dati):
        return False
    dati["misura"] = nuova
    for npc in invasori:
        _imponi_forza(npc, nuova[0], nuova[2])
    semplici = [o for o in invasori if not o.db.capo_invasione]
    mancano = quante(dati["ondata"], nuova[1]) - len(semplici)
    for npc in semplici[:max(0, -mancano)]:
        dati["invasori"].remove(npc.id)
        npc.delete()
    dati["mandati"] += mancano
    # si salva prima di mandarne altri: comparendo possono attaccare, e chi
    # combatte puo' ripassare di qui
    _salva(dati)
    if mancano > 0:
        _manda(dati, mancano)
        _salva(dati)
    return True


# ---------------------------------------------------------------------
# Gli annunci
# ---------------------------------------------------------------------

def _avvisa(testo, solo_zona=None):
    from typeclasses.scripts import personaggi_in_gioco
    from world.avvisi import vuole

    for personaggio in personaggi_in_gioco():
        if vuole(personaggio, "invasioni") and (solo_zona is None or nella_zona(personaggio, solo_zona)):
            personaggio.msg(testo)


def _colora(testo):
    return "|r" + testo + "|n"


INVITO = T(" Scrivi |wINVASIONE|n per sapere dove.", " Type |wINVASION|n to know where.")


def avviso_al_rientro(personaggio):
    """A chi entra in gioco mentre un'invasione e' in corso."""
    from world.avvisi import vuole

    dati = stato()
    if dati and personaggio.db.active_profession and vuole(personaggio, "invasioni"):
        personaggio.msg(_colora(T("Invasione in corso: {nome}.", "Invasion under way: {nome}.").format(
            nome=TEMI[dati["tema"]]["nome"])) + INVITO)


def _registra(testo, **dati):
    """Un evento per la regia e per il giornale: mai un errore nel gioco."""
    try:
        from world.regia import eventi

        eventi.registra("invasione", testo, **dati)
    except Exception:
        pass


# ---------------------------------------------------------------------
# Come si svolge
# ---------------------------------------------------------------------

def comincia(tema, da_staff=False):
    """Manda la prima ondata. Ritorna lo stato, o None se ce n'e' gia' una o
    se manca lo script o l'area."""
    if _script() is None or stato() or not stanze_della_zona(TEMI[tema]["zona"]):
        return None
    ripulisci()
    voce = TEMI[tema]
    adesso = time.time()
    dati = {"tema": tema, "inizio": adesso, "fine": adesso + DURATA_MINUTI * 60, "ondata": 1,
            "misura": list(misura(voce["zona"])), "mandati": 0, "invasori": [], "uccisi": 0,
            "partecipanti": {}, "da_staff": da_staff}
    _avvisa(_colora(voce["arrivo"]) + INVITO)
    _ondata(dati)
    _registra(f"{voce['nome'].per('it')}: comincia", tema=tema, fase="inizio",  # non tradurre
              livello=dati["misura"][0], giocatori=dati["misura"][1], da_staff=da_staff)
    return dati


def _ondata(dati):
    n, con_capo = quante(dati["ondata"], dati["misura"][1]), dati["ondata"] == ONDATE
    dati["mandati"] = n + con_capo
    # gli ammaliati di un'ondata precedente restano nel conto dei vivi, non
    # in quello di questa: si azzerano qui
    dati["invasori"] = []
    _salva(dati)
    _manda(dati, n, con_capo)
    _salva(dati)


def tick_invasione(adesso=None):
    """Dall'InvasioneScript, ogni mezzo minuto."""
    dati = stato()
    if dati:
        _prosegui(dati)
        return
    script = _script()
    if script is None or not INVASIONI_ATTIVE:
        return
    adesso = adesso or adesso_locale()
    if adesso.weekday() != SABATO:
        return
    oggi, inizio = adesso.date(), inizio_del(adesso.date())
    if script.db.ultima_data == oggi.isoformat():
        return
    minuti = (adesso - inizio).total_seconds() / 60
    if -PREAVVISO_MINUTI <= minuti < 0:
        if script.db.ultimo_preavviso != oggi.isoformat():
            script.db.ultimo_preavviso = oggi.isoformat()
            _avvisa(_colora(TEMI[tema_del(oggi)]["preavviso"]) + INVITO)
    elif 0 <= minuti <= RITARDO_MASSIMO_MINUTI:
        script.db.ultima_data = oggi.isoformat()
        comincia(tema_del(oggi))


def _prosegui(dati):
    invasori = _invasori(dati)
    liberi = _liberi(invasori)
    if not liberi:
        if dati["ondata"] >= ONDATE:
            _vittoria(dati)
            return
        dati["ondata"] += 1
        tema = TEMI[dati["tema"]]
        dati["misura"] = list(misura(tema["zona"])) if _presenti(tema["zona"]) else dati["misura"]
        _avvisa(_colora(tema["ondate"][dati["ondata"] - 2]), solo_zona=tema["zona"])
        _ondata(dati)
        return
    if time.time() >= dati["fine"]:
        # chi sta combattendo finisce: ancora qualche minuto, poi basta
        if any(o.db.combat_target for o in liberi) and time.time() < dati["fine"] + 5 * 60:
            return
        finisci(dati)
        return
    adatta()
    for npc in liberi:
        if npc.pk:
            _vaga(npc, TEMI[dati["tema"]])


def _vaga(npc, tema):
    """Un passo ogni tanto, all'aperto, mai dove c'e' gia' un altro invasore;
    il capo non si muove. O una battuta."""
    if npc.db.combat_target or npc.location is None:
        return
    if not npc.db.capo_invasione and random.random() < PROBABILITA_PASSO:
        vie = [u for u in npc.location.exits if u.destination and not u.db.chiusa
               and _ammessa(u.destination, tema["zona"])
               and not any(o.db.invasore for o in u.destination.contents)]
        if vie:
            from world.lingua import verso

            uscita = random.choice(vie)
            chi = con_maiuscola(N(npc))
            npc.location.msg_contents(T("{chi} se ne va verso {uscita}.", "{chi} leaves {uscita}.").format(
                chi=chi, uscita=verso(uscita)), exclude=[])
            npc.move_to(uscita.destination, quiet=True)
            npc.location.msg_contents(T("{chi} arriva.", "{chi} arrives.").format(chi=chi), exclude=[])
            _aggredisci(npc)
            return
    if random.random() < PROBABILITA_VOCE:
        from world.colori import AMBIENTE, RESET

        npc.location.msg_contents(AMBIENTE + random.choice(tema["voci"]) + RESET, exclude=[])


def invasore_sconfitto(npc, uccisore):
    """Da NPC.at_death: conta il colpo e chi c'era (il gruppo presente, e il
    padrone di un seguace)."""
    dati = stato()
    if not dati or npc.id not in dati["invasori"]:
        return
    dati["uccisi"] += 1
    if uccisore is not None:
        from world.gruppo import membri_gruppo
        from world.pk import responsabile

        chi = getattr(uccisore.db, "yithian_originale", None) or responsabile(uccisore)
        if chi.is_typeclass("typeclasses.characters.Character", exact=False):
            for membro in {chi, *(m for m in membri_gruppo(chi) if m.location == npc.location)}:
                dati["partecipanti"][membro.id] = dati["partecipanti"].get(membro.id, 0) + 1
    _salva(dati)
    # l'ultimo caduto chiama subito l'ondata seguente (o la fine), senza
    # aspettare il giro dello script
    rimasti = [o for o in _liberi(_invasori(dati)) if o.id != npc.id]
    if rimasti:
        _avvisa(TN(len(rimasti), "|rNe resta {n}.|n", "|rNe restano {n}.|n",
                   "|r{n} left.|n", "|r{n} left.|n").format(n=len(rimasti)), solo_zona=TEMI[dati["tema"]]["zona"])
        return
    from evennia.utils import delay

    delay(4, _dopo_l_ultimo, dati["inizio"], dati["ondata"])


def _dopo_l_ultimo(inizio, ondata):
    dati = stato()
    if dati and dati["inizio"] == inizio and dati["ondata"] == ondata:
        _prosegui(dati)


def premio(personaggio):
    """(esperienza, oro, fama, sanita') per chi ha respinto l'invasione."""
    from world.esperienza import applica_moltiplicatore, livello_effettivo, xp_necessaria

    livello = livello_effettivo(personaggio)
    return applica_moltiplicatore(max(100, xp_necessaria(livello) * 2 // 5)), 50 + 5 * livello, 5, 10


def _vittoria(dati):
    from typeclasses.scripts import personaggi_in_gioco
    from world.esperienza import guadagna_xp

    tema = TEMI[dati["tema"]]
    # si chiude prima di premiare: un errore nei premi non la fa ripetere
    _chiudi()
    _avvisa("|g" + tema["vittoria"] + "|n")
    premiati = [p for p in personaggi_in_gioco() if p.id in dati["partecipanti"]]
    for personaggio in premiati:
        xp, oro, fama, sanita = premio(personaggio)
        massimo = personaggio.db.sanity_max or 100
        sanita = max(0, min(sanita, massimo - (personaggio.db.sanity or 0)))
        personaggio.db.gold = (personaggio.db.gold or 0) + oro
        personaggio.db.fame = (personaggio.db.fame or 0) + fama
        personaggio.db.sanity = (personaggio.db.sanity or 0) + sanita
        personaggio.db.invasioni_respinte = (personaggio.db.invasioni_respinte or 0) + 1
        personaggio.msg(T(
            "|gHai respinto l'invasione: {xp} punti esperienza, {oro} monete d'oro, {fama} punti Fama, {sanita} di "
            "sanita'.|n",
            "|gYou have repelled the invasion: {xp} experience points, {oro} gold, {fama} Fame points, {sanita} "
            "sanity.|n").format(xp=xp, oro=oro, fama=fama, sanita=sanita))
        for messaggio in guadagna_xp(personaggio, xp):
            personaggio.msg(messaggio)
    _registra(f"{tema['nome'].per('it')}: respinta",  # non tradurre
              tema=dati["tema"], fase="fine", esito="respinta",
              personaggi=[p.key for p in premiati], uccisi=dati["uccisi"], ondata=dati["ondata"])


def finisci(dati=None, da_staff=False):
    """Il tempo e' scaduto, o lo staff ha detto basta: se ne vanno."""
    dati = dati or stato()
    if not dati:
        return False
    tema = TEMI[dati["tema"]]
    _chiudi()
    _avvisa(_colora(tema["fine"]))
    _registra(f"{tema['nome'].per('it')}: " + ("fermata dallo staff" if da_staff else "passata"),  # non tradurre
              tema=dati["tema"], fase="fine", esito="fermata" if da_staff else "passata",
              uccisi=dati["uccisi"], ondata=dati["ondata"])
    return True


def _chiudi():
    _salva(None)
    ripulisci()


def ripulisci():
    """Toglie ogni invasore rimasto al mondo. Ritorna quanti erano."""
    from evennia.objects.models import ObjectDB

    tolti = 0
    for npc in ObjectDB.objects.get_by_attribute(key="invasore"):
        if not npc.db.invasore:
            continue
        if npc.location is not None:
            npc.location.msg_contents(T("{chi} si volta e non c'e' piu'.", "{chi} turns away and is gone.").format(
                chi=con_maiuscola(N(npc))), exclude=[])
            for presente in npc.location.contents:
                if presente.db.combat_target == npc:
                    presente.ferma_combattimento()
        padrone = npc.db.padrone
        if padrone is not None and padrone.db.seguaci:
            padrone.db.seguaci = [s for s in padrone.db.seguaci if s is not None and s != npc]
        npc.ferma_combattimento()
        npc.delete()
        tolti += 1
    return tolti


# ---------------------------------------------------------------------
# Che cosa ne sa un giocatore
# ---------------------------------------------------------------------

def quando(inizio, adesso=None):
    """"stasera alle 21", "domani sera alle 21" o "sabato 26 dicembre alle
    21"; ora italiana."""
    from world.giornale import data_estesa

    adesso = adesso or adesso_locale()
    giorni = (inizio.date() - adesso.date()).days
    # 21 e 9 p.m.
    dodici = (inizio.hour - 1) % 12 + 1
    ora = T("{it}", "{it} a.m." if inizio.hour < 12 else "{it} p.m.").format(it=T(str(inizio.hour), str(dodici)))
    if giorni == 0:
        return T("stasera alle {ora}", "tonight at {ora}").format(ora=ora)
    if giorni == 1:
        return T("domani sera alle {ora}", "tomorrow evening at {ora}").format(ora=ora)
    return T("{data} alle {ora}", "on {data} at {ora}").format(data=data_estesa(inizio.date()), ora=ora)


def riassunto(personaggio=None):
    """Il testo di INVASION."""
    dati = stato()
    if not dati:
        appuntamento = prossima()
        if appuntamento is None:
            return T("Nessuna invasione in vista.", "No invasion in sight.")
        inizio, tema = appuntamento
        zona = TEMI[tema]["zona"]
        return unisci("\n", [
            T("Nessuna invasione in corso.", "No invasion under way."),
            T("La prossima, |w{nome}|n: {quando} (ora italiana). Colpira' {zona}.",
              "The next one, |w{nome}|n: {quando} (Italian time). It will strike {zona}.").format(
                nome=TEMI[tema]["nome"], quando=quando(inizio), zona=NOMI_ZONE[zona]),
            COME_ARRIVARE[zona],
            T("Le creature si adattano a chi c'e': si puo' affrontare anche da soli.",
              "The creatures adapt to whoever is there: it can be faced alone."),
        ])
    tema = TEMI[dati["tema"]]
    vivi = _liberi(_invasori(dati))
    minuti = max(1, round((dati["fine"] - time.time()) / 60))
    righe = [
        "|r" + tema["nome"] + "|n",
        TN(minuti, "Ondata {n} di {tot}. Creature rimaste: {vive}. Se ne andranno fra {minuti} minuto.",
           "Ondata {n} di {tot}. Creature rimaste: {vive}. Se ne andranno fra {minuti} minuti.",
           "Wave {n} of {tot}. Creatures left: {vive}. They will leave in {minuti} minute.",
           "Wave {n} of {tot}. Creatures left: {vive}. They will leave in {minuti} minutes.").format(
            n=dati["ondata"], tot=ONDATE, vive=len(vivi), minuti=minuti),
    ]
    if not vivi:
        # i pochi secondi fra l'ultimo caduto e quello che succede dopo
        righe[1] = (T("L'ondata {n} di {tot} e' respinta. Un momento di silenzio: poi ne arriva un'altra.",
                      "Wave {n} of {tot} has been driven back. A moment of silence: then another one comes.")
                    if dati["ondata"] < ONDATE else
                    T("L'ultima ondata e' respinta.", "The last wave has been driven back.")).format(
                        n=dati["ondata"], tot=ONDATE)
    for npc in sorted(vivi, key=lambda o: not o.db.capo_invasione):
        righe.append(T("  {chi}: {dove}", "  {chi}: {dove}").format(chi=con_maiuscola(N(npc)), dove=N(npc.location)))
    if personaggio is not None and not nella_zona(personaggio, tema["zona"]):
        righe.append(COME_ARRIVARE[tema["zona"]])
    righe.append(T("Restano all'aperto: negozi ed edifici sono sicuri.",
                   "They stay outdoors: shops and buildings are safe."))
    return unisci("\n", righe)


def in_breve():
    """Una riga in italiano per il pannello di regia."""
    dati = stato()
    if dati:
        return (f"{TEMI[dati['tema']]['nome'].per('it')}: ondata {dati['ondata']} di {ONDATE}, "  # non tradurre
                f"{len(_liberi(_invasori(dati)))} creature rimaste")  # non tradurre
    appuntamento = prossima()
    if appuntamento is None:
        return "spente"  # non tradurre
    inizio, tema = appuntamento
    return f"{quando(inizio).per('it')}, {TEMI[tema]['nome'].per('it')} ({NOMI_ZONE[TEMI[tema]['zona']].per('it')})"  # non tradurre


def avvia_invasioni():
    """Avvia lo script globale, se non c'e' gia' (idempotente, come
    world/repop.py:avvia_repop)."""
    from evennia.utils import create

    return _script() or create.create_script("typeclasses.scripts.InvasioneScript")
