"""
Sottorazze permanenti: Lich, Vampiri, Licantropi ("Were") - Fase G,
ottava tornata. Confermate dalla scansione esaustiva (helps/subraces.txt,
helps/liches.txt, helps/vampires.txt, helps/weres.txt, helps/lineage.txt)
come un intero sistema non ancora costruito.

Meccaniche comuni a tutte e tre (confermate verbatim dalla fonte):
- Trasformazione PERMANENTE e irreversibile - un giocatore deve essere
  avvertito chiaramente prima di sceglierla.
- Si inizia alla 4a generazione. Un membro esistente puo' "iniziare" un
  nuovo membro (LICH BESTOW / VAMPIRE EMBRACE / WERE BITE): il nuovo
  membro riceve generazione = generazione del maestro + 1, e ne eredita
  la casa/gilda. Piu' ci si avvicina alla 1a generazione (piu' "puri"),
  piu' le abilita' sono forti e piu' risorse (sangue/lumen/potere) si
  possono accumulare.
- LINEAGE mostra razza/sottorazza/generazione/ascendenza/casa di tutti i
  personaggi connessi (terminologia della fonte: Progeny/Blood/Scion/
  Child per un discendente minore, Kin/House/Dynasty/People per il
  gruppo, a seconda del tipo).

NON specificato dalla fonte per Lich e Vampiro: come si diventa la
PRIMA volta un Lich/Vampiro (nessuna pagina descrive un rituale o una
quest d'ingresso per questi due) - qui e' un'azione riservata allo
staff (vedi commands/cthulhu_sottorazze.py, CmdSubrace, permesso
Builder+). **Correzione (ventiseiesima tornata, audit sottorazze)**:
questo NON vale per i Were - helps/weres.txt/wolfbite.txt descrivono
l'incantesimo CAST WOLFBITE (nessuna nota "disabled", a differenza di
CAST LICH) come rituale d'ingresso reale e giocabile, gia' costruito
(world/magic.py:_effetto_wolfbite) - SUBRACE resta comunque disponibile
come scorciatoia per lo staff, ma per i Were la fonte descrive anche
una via ordinaria.

Le formule numeriche esatte di ogni comando/abilita' non sono
specificate dalla fonte: scelte di design esplicite documentate nei
singoli comandi.

Gap chiusi nella ventiseiesima tornata (vedi anche
commands/cthulhu_sottorazze.py per i comandi):
- Tetto al pool (sangue/lumen/potere) legato alla generazione (helps/
  subraces.txt: "the more blood and power you can accumulate" - prima
  nessun tetto esisteva). Vedi pool_massimo().
- LICH TOUCH/VAMPIRE SUCK richiedono ora una vittima addormentata
  (helps/lich.txt/vampires.txt: "sleeping or STUNNED victim" - questo
  porting non ha mai avuto una meccanica di stordimento reale, gia'
  dichiarato altrove (world/pk.py) per AUTOKILL: qui si controlla solo
  il sonno, l'unico dei due stati che esiste davvero).
- LICH DOMINATE ora ha una vera probabilita' legata al divario di
  livello (helps/lich.txt: "the bigger the difference... the harder").
- LICH EMPOWER/ENHANCE ora hanno effetti REALI e DISTINTI: EMPOWER
  alza davvero la percentuale di successo degli incantesimi (nuovo
  campo db.bonus_incantesimi, letto da world/magic.py) e impedisce
  l'uso di armi (letto da typeclasses/living.py); ENHANCE alza
  Intelligenza e Saggezza per davvero (mod_temp_int/mod_temp_wis, gia'
  usati da altri incantesimi, mai da qui).
- VAMPIRE MAJESTY ora alza davvero la classe armatura (letta da
  world/equipment.py) e spaventa via i nemici piu' deboli presenti.
- VAMPIRE MISTFORM ora impedisce davvero di colpire e di essere
  colpiti facilmente (letto da typeclasses/living.py).
- Nuovo comando BITE (helps/bite.txt): attacco di combattimento per
  chi ha le zanne fuori, basato sulla skill Corpo a Corpo.
- WERE HEAL non spende piu' lumen oltre il necessario (helps/were.txt:
  "any amount over the base is not spent" - bug reale, spendeva tutto
  il dichiarato anche in eccesso).
- Il pool lumen dei Were ora si ricarica per davvero (helps/weres.txt:
  "in your were form and in moonlight... every 10 seconds... ~3
  lumens") - agganciato al tick di rigenerazione gia' esistente
  (world/posizione.py), approssimato a "di notte" per mancanza di un
  concetto di "outdoor" in questo porting (nessuna pagina lo descrive).
- WERE CHANGE: solo i Were piu' "esperti" (qui: generazione bassa, la
  stessa metrica di "purezza" gia' usata per moltiplicatore_generazione)
  possono trasformarsi A VOLONTA' (helps/weres.txt: "more experienced
  and powerful weres can perform this change at will") - gli altri
  possono farlo solo a luna piena.
- WERE FURY ora scala con la generazione (helps/weres.txt: "boosted an
  amount appropriate to your generation and lumen pool expenditure" -
  prima solo il lumen speso contava).
- WERE GROWL ora spaventa davvero le creature piu' deboli presenti
  (helps/weres.txt: "anyone nearby who hears your growling may panic
  and run away in fear").
- LINEAGE ora mostra tutti i personaggi connessi, non solo quelli
  nella stanza (helps/lineage.txt: "all currently connected players").
- Nuovo comando PRIVACY (helps/lineage.txt lo cita: "use the PRIVACY
  command to hide it") per nascondere la propria riga da LINEAGE altrui.
"""

import random

from world.colori import pericolo
from world.lingua import N, T, imposta_bilingue

GENERAZIONE_INIZIALE = 4

# helps/lineage.txt: Scion/Dynasty (lich), Blood/House (vampire),
# Progeny/Kin (were)
TERMINOLOGIA = {
    "lich": {"discendente": T("scion", "scion"), "gruppo": T("dinastia", "dynasty"),
             "pool": T("potere", "power")},
    "vampire": {"discendente": T("sangue", "blood"), "gruppo": T("casata", "house"),
                "pool": T("sangue", "blood")},
    "were": {"discendente": T("progenie", "progeny"), "gruppo": T("branco", "kin"),
             "pool": T("lumen", "lumen")},
}

NOMI_SOTTORAZZA = {"lich": T("Lich", "Lich"), "vampire": T("Vampiro", "Vampire"),
                   "were": T("Licantropo", "Werewolf")}


def diventa_sottorazza(personaggio, tipo, casa=None):
    """Azione PERMANENTE e irreversibile: rende personaggio un membro di
    tipo ('lich'/'vampire'/'were') alla generazione iniziale (4a)."""
    if tipo not in TERMINOLOGIA:
        return False, T("Sottorazza sconosciuta.", "Unknown subrace.")
    if personaggio.db.sottorazza:
        return False, T("{nome} e' gia' {sottorazza}.", "{nome} is already a {sottorazza}.").format(
            nome=N(personaggio), sottorazza=NOMI_SOTTORAZZA[personaggio.db.sottorazza])
    personaggio.db.sottorazza = tipo
    personaggio.db.generazione = GENERAZIONE_INIZIALE
    personaggio.db.pool_sottorazza = 0
    personaggio.db.casa_sottorazza = casa
    personaggio.db.genitore_sottorazza = None
    if tipo == "were":
        personaggio.db.in_forma_animale = False
    return True, T("{nome} e' ora {sottorazza} (generazione {generazione}).",
                   "{nome} is now a {sottorazza} (generation {generazione}).").format(
        nome=N(personaggio), sottorazza=NOMI_SOTTORAZZA[tipo], generazione=GENERAZIONE_INIZIALE)


def induce(maestro, vittima, tipo):
    """LICH BESTOW / VAMPIRE EMBRACE / WERE BITE: porta un membro gia'
    esistente della sottorazza (o una vittima "grezza" gia' resa tale)
    un passo piu' vicino al maestro nella catena. La fonte specifica che
    questi comandi NON creano una nuova sottorazza dal nulla: agiscono
    solo su chi e' gia' di quel tipo."""
    # Audit del 15 dicembre 2026 (CMB-14): il comando si applicava a
    # chiunque fosse presente, anche a se stessi e anche a chi era gia' piu'
    # puro, peggiorandone per sempre la generazione senza chiederglielo. Ora
    # vale solo se avvicina davvero la vittima alla 1a generazione, mai su
    # se stessi, e diventa un'offerta che la vittima deve accettare
    # (<sottorazza> accept, entro DURATA_OFFERTA_INDUZIONE secondi).
    ok, messaggio = _induzione_valida(maestro, vittima, tipo)
    if not ok:
        return False, messaggio
    import time
    vittima.ndb.offerta_induzione = {
        "maestro": maestro, "tipo": tipo, "scade": time.time() + DURATA_OFFERTA_INDUZIONE,
    }
    nuova = (maestro.db.generazione or GENERAZIONE_INIZIALE) + 1
    vittima.msg(T(
        "{maestro} ti offre il proprio lignaggio: diventeresti {discendente} di {maestro}, "
        "alla generazione {generazione} (ora sei alla {attuale}). Il cambiamento e' permanente. "
        "Per accettare: |w{comando} accept|n (entro {secondi} secondi).",
        "{maestro} offers you their lineage: you would become {discendente} of {maestro}, "
        "of generation {generazione} (you are now of generation {attuale}). The change is permanent. "
        "To accept: |w{comando} accept|n (within {secondi} seconds).",
    ).format(maestro=N(maestro), discendente=TERMINOLOGIA[tipo]["discendente"], generazione=nuova,
             attuale=vittima.db.generazione or GENERAZIONE_INIZIALE, comando=tipo,
             secondi=DURATA_OFFERTA_INDUZIONE))
    return True, T("Offri il tuo lignaggio a {nome}: deve accettare con {comando} accept.",
                   "You offer your lineage to {nome}: they must accept with {comando} accept.").format(
        nome=N(vittima), comando=tipo)


# Audit del 15 dicembre 2026 (CMB-14): quanto resta valida un'offerta di
# LICH BESTOW / VAMPIRE EMBRACE / WERE BITE prima di dover essere ripetuta.
DURATA_OFFERTA_INDUZIONE = 120


def _induzione_valida(maestro, vittima, tipo):
    """I controlli di induce(), ripetuti all'accettazione."""
    if maestro.db.sottorazza != tipo:
        return False, T("Non sei {sottorazza}.", "You are not a {sottorazza}.").format(
            sottorazza=NOMI_SOTTORAZZA[tipo])
    if vittima is maestro:
        return False, T("Non puoi farlo su te stesso/a.", "You can't do that to yourself.")
    if not getattr(vittima, "db", None) or vittima.db.sottorazza != tipo:
        return False, T("{nome} non e' {sottorazza}.", "{nome} is not a {sottorazza}.").format(
            nome=N(vittima), sottorazza=NOMI_SOTTORAZZA[tipo])
    nuova = (maestro.db.generazione or GENERAZIONE_INIZIALE) + 1
    if nuova >= (vittima.db.generazione or GENERAZIONE_INIZIALE):
        return False, T("{nome} e' gia' alla generazione {attuale}: il tuo lignaggio non lo/la "
                        "avvicinerebbe alla purezza.",
                        "{nome} is already of generation {attuale}: your lineage would not bring "
                        "them closer to purity.").format(
            nome=N(vittima), attuale=vittima.db.generazione or GENERAZIONE_INIZIALE)
    return True, None


def offri_morso_di_lupo(lanciatore, vittima):
    """Audit del 15 dicembre 2026 (MAG-12), decisione dell'utente del 17
    dicembre: l'incantesimo Morso di Lupo (world/magic.py:_effetto_wolfbite)
    non rende piu' licantropo all'istante chi e' nel gruppo del lanciatore,
    ma gli offre il morso, come BESTOW ed EMBRACE offrono il lignaggio
    (CMB-14). La vittima, che non ha ancora una sottorazza, accetta con WERE
    ACCEPT entro DURATA_OFFERTA_INDUZIONE secondi. Ritorna (ok, messaggio
    per il lanciatore)."""
    import time
    if vittima.db.sottorazza:
        return False, T("{nome} e' gia' {sottorazza}.", "{nome} is already a {sottorazza}.").format(
            nome=N(vittima), sottorazza=NOMI_SOTTORAZZA.get(vittima.db.sottorazza, vittima.db.sottorazza))
    vittima.ndb.offerta_induzione = {
        "maestro": lanciatore, "tipo": "were", "morso_di_lupo": True,
        "scade": time.time() + DURATA_OFFERTA_INDUZIONE,
    }
    vittima.msg(T(
        "{maestro} ti offre il morso del lupo: diventeresti Licantropo (generazione {generazione}). "
        "Il cambiamento e' permanente e non si torna indietro. "
        "Per accettare: |wwere accept|n (entro {secondi} secondi).",
        "{maestro} offers you the wolf's bite: you would become a Werewolf (generation {generazione}). "
        "The change is permanent and cannot be undone. "
        "To accept: |wwere accept|n (within {secondi} seconds).",
    ).format(maestro=N(lanciatore), generazione=GENERAZIONE_INIZIALE, secondi=DURATA_OFFERTA_INDUZIONE))
    return True, T("Offri il morso del lupo a {nome}: deve accettare con were accept.",
                   "You offer the wolf's bite to {nome}: they must accept with were accept.").format(nome=N(vittima))


def _accetta_morso_di_lupo(vittima, lanciatore):
    """WERE ACCEPT di un'offerta di Morso di Lupo: i controlli si ripetono
    (stessa stanza, ancora senza sottorazza), poi la vittima diventa
    Licantropo."""
    if vittima.db.sottorazza:
        return False, T("Sei gia' {sottorazza}.", "You are already a {sottorazza}.").format(
            sottorazza=NOMI_SOTTORAZZA.get(vittima.db.sottorazza, vittima.db.sottorazza))
    ok, messaggio = diventa_sottorazza(vittima, "were")
    if not ok:
        return False, messaggio
    from world.colori import orrore
    vittima.msg(orrore(T("Un dolore lancinante ti attraversa: qualcosa di ferino si e' "
                         "risvegliato dentro di te...",
                         "A piercing pain runs through you: something feral has awakened "
                         "within you...")))
    if vittima.location:
        vittima.location.msg_contents(messaggio, exclude=[vittima])
    return True, messaggio


def accetta_induzione(vittima, tipo):
    """<sottorazza> accept: la vittima accetta l'offerta ricevuta con
    induce() (o, per i Licantropi, con l'incantesimo Morso di Lupo:
    offri_morso_di_lupo). Ritorna (ok, messaggio)."""
    import time
    offerta = vittima.ndb.offerta_induzione
    if not offerta or offerta.get("tipo") != tipo or offerta.get("scade", 0) < time.time():
        vittima.ndb.offerta_induzione = None
        if tipo == "were" and not vittima.db.sottorazza:
            return False, T("Nessuno ti ha offerto il morso del lupo.", "Nobody has offered you the wolf's bite.")
        return False, T("Nessuno ti ha offerto il proprio lignaggio.", "Nobody has offered you their lineage.")
    maestro = offerta.get("maestro")
    vittima.ndb.offerta_induzione = None
    if not maestro or not maestro.pk or maestro.location != vittima.location:
        return False, T("Chi ti ha fatto l'offerta non e' piu' qui.", "Whoever made you the offer is no longer here.")
    if offerta.get("morso_di_lupo"):
        return _accetta_morso_di_lupo(vittima, maestro)
    ok, messaggio = _induzione_valida(maestro, vittima, tipo)
    if not ok:
        return False, messaggio
    vittima.db.generazione = (maestro.db.generazione or GENERAZIONE_INIZIALE) + 1
    vittima.db.casa_sottorazza = maestro.db.casa_sottorazza
    vittima.db.genitore_sottorazza = maestro.key
    testo = T(
        "{nome} e' ora alla generazione {generazione}, "
        "{discendente} di {maestro}.",
        "{nome} is now of generation {generazione}, "
        "{discendente} of {maestro}.",
    ).format(nome=N(vittima), generazione=vittima.db.generazione,
             discendente=TERMINOLOGIA[tipo]["discendente"], maestro=N(maestro))
    maestro.msg(testo)
    return True, testo


def moltiplicatore_generazione(personaggio):
    """Piu' la generazione e' bassa (vicina a 1), piu' forte l'effetto -
    scelta di design esplicita: 1a generazione = x2, ogni generazione
    in piu' riduce il moltiplicatore del 10% (minimo x0.5)."""
    generazione = personaggio.db.generazione or GENERAZIONE_INIZIALE
    return max(0.5, 2.0 - (generazione - 1) * 0.1)


def spendi_pool(personaggio, quantita):
    pool = personaggio.db.pool_sottorazza or 0
    if quantita > pool:
        return False
    personaggio.db.pool_sottorazza = pool - quantita
    return True


def pool_massimo(personaggio):
    """helps/subraces.txt: "the more blood and power you can accumulate"
    - piu' bassa la generazione (piu' vicina a 1, la piu' pura), piu'
    alto il tetto. Nessuna formula dalla fonte: scelta di design
    esplicita, lineare, con un minimo per non punire troppo chi e'
    lontano dalla 1a generazione."""
    generazione = personaggio.db.generazione or GENERAZIONE_INIZIALE
    return max(20, 150 - generazione * 10)


def guadagna_pool(personaggio, quantita):
    """Aggiunge quantita' al pool, rispettando il tetto di pool_massimo."""
    massimo = pool_massimo(personaggio)
    attuale = personaggio.db.pool_sottorazza or 0
    personaggio.db.pool_sottorazza = min(massimo, attuale + quantita)
    return personaggio.db.pool_sottorazza - attuale


def vittima_vulnerabile_a_drenaggio(vittima):
    """helps/lich.txt/vampires.txt: LICH TOUCH/VAMPIRE SUCK richiedono
    una vittima "sleeping or stunned" - questo porting non ha mai avuto
    una meccanica di stordimento reale (dichiarato in world/pk.py per
    AUTOKILL), quindi qui si controlla solo il sonno (naturale o
    magico)."""
    from world.posizione import DORMENDO
    from world.effetti import ha_stato
    return (vittima.db.posizione or "in_piedi") == DORMENDO or ha_stato(vittima, "addormentato")


PROBABILITA_BASE_DOMINATE = 70
PENALITA_DOMINATE_PER_LIVELLO_DIVARIO = 5


def probabilita_dominate(maestro, npc):
    """helps/lich.txt: "The bigger the difference between your level and
    the victim's the harder it will be" - qui inteso come il livello
    dell'NPC che supera quello del Lich: nessuna formula dalla fonte."""
    divario = max(0, (npc.db.livello or 1) - maestro.livello_per_equip())
    return max(5, PROBABILITA_BASE_DOMINATE - divario * PENALITA_DOMINATE_PER_LIVELLO_DIVARIO)


SOGLIA_GENERAZIONE_WERE_ESPERTO = 5


def were_puo_trasformarsi_a_volonta(personaggio):
    """helps/weres.txt: "more experienced and powerful weres can perform
    this change at will" (gli altri, implicitamente, solo a luna piena
    - vedi CmdWere._change). "Esperienza/potenza" qui e' la stessa
    metrica di "purezza" gia' usata per moltiplicatore_generazione:
    nessuna soglia esatta dalla fonte."""
    generazione = personaggio.db.generazione or GENERAZIONE_INIZIALE
    return generazione <= SOGLIA_GENERAZIONE_WERE_ESPERTO


LUMEN_PER_TICK_MIN, LUMEN_PER_TICK_MAX = 2, 5


def tenta_ricarica_lumen(personaggio):
    """helps/weres.txt: "To recharge your lumen pool you must be in your
    were form and in moonlight... every 10 seconds... approximately 3
    lumens plus some variable amount." Agganciato al tick di
    rigenerazione gia' esistente (world/posizione.py), non a un timer
    di 10 secondi dedicato: l'intervallo reale del tick varia (15-45s,
    vedi typeclasses.scripts.RigenerazioneScript), quindi qui si
    approssima con un guadagno per tick invece che per 10 secondi
    esatti. "In moonlight" e' approssimato a "di notte" (world/tempo.py:
    ora_di_gioco) perche' questo porting non ha un concetto di stanza
    "outdoor" da incrociare con la fase lunare - nessuna pagina della
    fonte lo specifica comunque in dettaglio."""
    if personaggio.db.sottorazza != "were" or not personaggio.db.in_forma_animale:
        return
    from world.tempo import ora_di_gioco
    ora = ora_di_gioco()
    e_notte = ora >= 20 or ora < 6
    if not e_notte:
        return
    guadagna_pool(personaggio, random.randint(LUMEN_PER_TICK_MIN, LUMEN_PER_TICK_MAX))


SECONDI_REALI_PER_ORA_DI_GIOCO = 30   # confermato dalla fonte, immhelp_conditions.txt
GIORNI_CICLO_LUNARE = 28              # confermato dalla fonte: "standard 28 day cycle"

# T creati al caricamento: valgono come l'italiano nei confronti
# (luna_piena() confronta con "piena")
FASI_LUNARI = (
    T("nuova", "new"), T("crescente", "waxing crescent"), T("primo quarto", "first quarter"),
    T("gibbosa crescente", "waxing gibbous"), T("piena", "full"),
    T("gibbosa calante", "waning gibbous"), T("ultimo quarto", "last quarter"),
    T("calante", "waning crescent"),
)


def fase_lunare(quando=None):
    """Fase lunare calcolata sul calendario di GIOCO accelerato, non su
    quello reale. Confermato dalla fonte (immhelp_conditions.txt): la
    condizione "moon low high" segue "a standard 28 day cycle" - nello
    stesso paragrafo in cui ogni altra condizione temporale (hour_of_day,
    day_of_month, ecc.) e' esplicitamente ancorata al tempo di GIOCO, con
    "1 hour gametime is 30 seconds real time". Un ciclo di 28 giorni di
    gioco dura quindi 28*24*30 = 20160 secondi reali (~5,6 ore reali),
    non i ~29,5 giorni REALI usati per errore nella prima implementazione
    di questo sistema (Fase G, ottava tornata) - scoperto durante una
    rilettura del codex, corretto qui su richiesta esplicita dell'utente.
    L'epoca (istante reale in cui il calendario di gioco segna "giorno 0,
    luna nuova") non e' specificata dalla fonte: scelta di design
    esplicita, arbitraria."""
    import datetime

    # Audit del 15 dicembre 2026 (AGG-12): utcnow() e' deprecata da Python
    # 3.12; stesso valore (UTC senza fuso), come le date passate dai chiamanti.
    quando = quando or datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
    epoca_calendario = datetime.datetime(2000, 1, 6)
    secondi_reali_trascorsi = (quando - epoca_calendario).total_seconds()
    secondi_reali_per_giorno_di_gioco = 24 * SECONDI_REALI_PER_ORA_DI_GIOCO
    giorni_di_gioco_trascorsi = secondi_reali_trascorsi / secondi_reali_per_giorno_di_gioco
    frazione_ciclo = (giorni_di_gioco_trascorsi % GIORNI_CICLO_LUNARE) / GIORNI_CICLO_LUNARE
    return FASI_LUNARI[round(frazione_ciclo * 8) % 8]


def luna_piena():
    return fase_lunare().per("it") == "piena"  # non tradurre


def applica_buff_temporaneo(personaggio, campo, delta, durata_secondi, messaggio_scadenza=None):
    """Applica +delta a db.<campo> (o crea il campo se assente) e
    programma il ripristino al valore precedente dopo durata_secondi
    (vedi typeclasses.scripts.SottorazzaBuffExpireScript).

    Bug reale corretto (Fase K, ventiseiesima tornata, scoperto testando
    dal vivo LICH EMPOWER due volte di fila): se il buff viene rinnovato
    mentre uno precedente sullo stesso campo e' ancora attivo, il
    "valore originale" da ripristinare deve restare quello di PRIMA del
    PRIMO buff, non quello (gia' alterato) al momento del rinnovo -
    altrimenti il campo resta alterato per sempre anche dopo la
    scadenza. Lo script precedente va anche fermato esplicitamente,
    altrimenti scadrebbe comunque al suo orario originale e
    ripristinerebbe il campo troppo presto, a meta' del rinnovo.

    Attenzione (seconda correzione, stesso test dal vivo): `scripts.get()`
    per chiave ritorna ANCHE gli script gia' scaduti/fermati in passato
    per lo stesso campo (il "quirk" gia' noto di accumulo - vedi
    world/effetti.py:rimuovi_stato - .stop() disattiva ma non cancella
    la riga). Bisogna quindi filtrare esplicitamente solo quelli ancora
    DAVVERO attivi, altrimenti si rischia di agganciarsi al
    valore_precedente stantio di uno script vecchio invece che a quello
    del buff realmente in corso (o di trattare un rinnovo come se non
    ci fosse nulla di attivo, quando invece c'e')."""
    # Quarta correzione (audit globale pre-beta): `.stop()` lasciava la riga
    # nel database (vedi la nota in world/effetti.py), da cui sia l'accumulo
    # descritto sopra sia il rischio che il workaround di riavvio la
    # resuscitasse ripristinando un valore_precedente ormai stantio.
    # Con `.delete()` il filtro su is_active qui sotto diventa una semplice
    # cintura di sicurezza per le righe gia' presenti nel database.
    esistenti = [s for s in personaggio.scripts.get(f"buff_{campo}") if s.is_active]
    if esistenti:
        valore_precedente = esistenti[0].db.valore_precedente
    else:
        valore_precedente = getattr(personaggio.db, campo, 0) or 0
    for script_vecchio in personaggio.scripts.get(f"buff_{campo}"):
        script_vecchio.delete()
    # Audit del 15 dicembre 2026 (CMB-4, MAG-4): al rinnovo il delta si
    # sommava al valore GIA' potenziato. 40 WERE RAGE davano +400 a
    # colpire, 30 LICH ENHANCE portavano WIS da 12 a 42 (e un passaggio di
    # livello in quel momento regalava practice per sempre), cinque Scudi
    # +120 alla classe armatura. Ora un solo potenziamento per campo: il
    # rinnovo riparte dal valore originale e fa ripartire la durata.
    setattr(personaggio.db, campo, (valore_precedente or 0) + delta)
    script = personaggio.scripts.add(
        "typeclasses.scripts.SottorazzaBuffExpireScript",
        key=f"buff_{campo}",
    )
    script.db.campo = campo
    script.db.valore_precedente = valore_precedente
    # con un T bilingue salva anche il gemello inglese (TRADUZIONE.md 3.4)
    if messaggio_scadenza is None:
        script.db.messaggio_scadenza = None
    else:
        imposta_bilingue(script, "messaggio_scadenza", messaggio_scadenza)
    # Terza correzione, stesso test dal vivo: assegnare .interval come
    # semplice attributo NON riarma il timer gia' avviato da .add() -
    # stesso identico problema gia' risolto per RigenerazioneScript in
    # ventiduesima tornata (typeclasses/scripts.py). Va richiamato
    # esplicitamente .start(), altrimenti lo script non scade mai nel
    # tempo dichiarato (scoperto solo ora perche' nessun uso precedente
    # di questa funzione era mai stato verificato con un'attesa reale).
    script.start(interval=durata_secondi, force_restart=True)


def tenta_bite(vampiro, vittima):
    """BITE (helps/bite.txt): "This combat command... can only be used
    by characters who have fangs [visibili, VAMPIRE FANGS]...
    effectiveness is based off... HAND TO HAND skill." Nessuna formula
    di danno dalla fonte: qui un colpo disarmato con le zanne come arma
    naturale, indipendente da qualunque arma impugnata."""
    if vampiro.db.sottorazza != "vampire":
        return False, T("Non sei un Vampiro.", "You are not a Vampire.")
    if not vampiro.db.zanne_visibili:
        return False, T("Devi prima scoprire le zanne (VAMPIRE FANGS).", "You must bare your fangs first (VAMPIRE FANGS).")
    # NPC di servizio (NPC.intoccabile): altrimenti il morso annuncerebbe un danno che
    # subisci_danno poi annulla
    from world.pk import e_intoccabile, messaggio_intoccabile, puo_aggredire
    if e_intoccabile(vittima):
        return False, messaggio_intoccabile(vittima)
    # Audit del 15 dicembre 2026 (CMB-3, CMB-7, CMB-8): il morso non
    # consultava le regole PK (12 morsi uccidevano un newbie), si poteva
    # mordere se stessi (e incassare la propria taglia) e qualunque cosa,
    # senza attesa. Ora: un altro essere vivente, le regole PK, un morso
    # per round come le mosse speciali.
    if vittima is vampiro:
        return False, T("Non puoi mordere te stesso/a.", "You can't bite yourself.")
    # Audit del 15 dicembre 2026 (CMB-8): solo un essere vivo (un'uscita
    # diventava il bersaglio del combattimento, con un traceback)
    if not hasattr(vittima, "subisci_danno") or not getattr(vittima, "vivo", False):
        return False, T("Non puoi mordere questo.", "You can't bite that.")
    ok, messaggio = puo_aggredire(vampiro, vittima)
    if not ok:
        return False, messaggio
    import time
    adesso = time.time()
    if (vampiro.ndb.prossima_mossa or 0) > adesso:
        return False, T("Non hai ancora ritrovato la posizione per un altro morso.",
                        "You haven't yet found your footing for another bite.")
    vampiro.ndb.prossima_mossa = adesso + 3.0
    if vampiro.db.combat_target is not vittima:
        vampiro.avvia_combattimento(vittima)
    if random.uniform(0, 100) > vampiro.calcola_hit_chance(vittima, forza_disarmato=True):
        vampiro.location.msg_contents(
            pericolo(T("{attore} tenta di morsicare {vittima}, ma manca.", "{attore} tries to bite {vittima}, but misses.")),
            mapping={"attore": vampiro, "vittima": vittima})
        return True, None
    forza = vampiro.valore_attributo("str") if hasattr(vampiro, "valore_attributo") else 10
    danno = random.randint(2, 6) + forza // 5 + vampiro.skill_rating("enhanced_damage") // 25
    vampiro.location.msg_contents(
        pericolo(T("{attore} morde {vittima} per {danno} danni!", "{attore} bites {vittima} for {danno} damage!")),
        mapping={"attore": vampiro, "vittima": vittima, "danno": danno})
    morto = vittima.subisci_danno(danno)
    if morto:
        from world.combat import gestisci_morte
        gestisci_morte(vittima, vampiro)
    return True, None


def lineage_di(personaggio):
    """Una riga di LINEAGE per un personaggio."""
    from world.races import nome_razza

    razza = nome_razza(personaggio.db.race) if personaggio.db.race else "?"
    riga = N(personaggio) + " - " + razza
    tipo = personaggio.db.sottorazza
    if tipo:
        info = TERMINOLOGIA[tipo]
        riga += T(", {sottorazza} generazione {generazione}", ", {sottorazza} generation {generazione}").format(
            sottorazza=NOMI_SOTTORAZZA[tipo], generazione=personaggio.db.generazione)
        if personaggio.db.casa_sottorazza:
            riga += " (" + info["gruppo"] + f": {personaggio.db.casa_sottorazza})"
        if personaggio.db.genitore_sottorazza:
            riga += T(" - {discendente} di {genitore}", " - {discendente} of {genitore}").format(
                discendente=info["discendente"], genitore=personaggio.db.genitore_sottorazza)
    return riga
