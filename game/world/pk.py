"""
Criminale/MURDER/PK e sistema Taglie&Missioni (Fase G, decima tornata).
Confermato dalla scansione esaustiva (helps/murder.txt, helps/kill.txt,
helps/pk.txt, helps/criminal.txt, helps/bounty.txt):

- KILL su un NPC "protetto" (es. un poliziotto) si rifiuta e indirizza
  a MURDER; MURDER funziona sempre, ma se il bersaglio era protetto
  rende il personaggio un CRIMINALE.
- Un criminale puo' subire una taglia (BOUNTY <giocatore> <importo>,
  pagata da chi la mette); chi lo uccide incassa la taglia. BOUNTY
  BRIBE toglie la propria taglia pagando il doppio del suo importo.
  La morte rimuove sempre lo status di criminale.
- PK e' permesso SOLO con una ragione IC valida (guerra tra clan,
  taglia, furto subito...) - la fonte lascia la valutazione della
  legittimita' allo staff Immortal caso per caso: non e' qualcosa che
  si possa far rispettare automaticamente dal codice, quindi qui non
  viene imposto un divieto tecnico al PK in generale (sarebbe
  infedele: la fonte descrive CthulhuMUD come "a full PK game"),
  semplicemente MURDER/KILL restano disponibili tra personaggi come
  sempre, e le regole IC restano una questione di moderazione umana.
- MISSION: missioni casuali (corriere/recupero/caccia) alla Gilda dei
  Cacciatori di Taglie di Dylath-Leen (gia' costruita separatamente,
  vedi world/rooms_bounty_office.py), a cooldown, con ricompense in
  oro/practice/train/Fama (gia' esistente: Character.db.fame).

NON specificato dalla fonte (scelte di design esplicite): gli importi
esatti di taglia/ricompensa, la durata delle missioni, le percentuali
di successo. Semplificazione dichiarata: le missioni di caccia
scelgono come bersaglio un NPC "criminale" generato apposta (finche'
non esistono NPC ostili veri - milestone immediatamente successiva a
questa) invece di un giocatore o un mostro selvatico gia' nel mondo.

Fase K, ventiseiesima tornata - chiusi molti gap trovati dall'audit
(helps/death.txt, newbie.txt, bounty.txt, autokill.txt):
- Immunita' PK dei newbie (helps/newbie.txt: "a NEWBIE is officially
  defined as a non-remort player-character between the levels of 3
  and 14" - "you cannot attack them for ANY reason"): vedi e_newbie().
- Il cadavere di un GIOCATORE (non di un mostro) e' ora protetto:
  solo il proprietario o il suo gruppo puo' frugarci dentro (vedi
  world/combat.py:crea_cadavere, db.proprietario, e il controllo in
  commands/cthulhu.py:CmdGet._get_da_contenitore).
- MISSION COMPLETE ora richiede di essere all'Ufficio Taglie di
  Dylath-Leen, TRANNE per le missioni di corriere (helps/bounty.txt:
  "you must return to the Bounty Office... The exception to this is
  courier missions, in which case the person to whom you are
  delivering the item will give you reward").
- MISSION REQUEST ora ha una vera possibilita' di "nessuna missione
  disponibile" (prima ne generava sempre una) - helps/bounty.txt: "If
  you are told there are no missions currently available, you will
  have to wait 5 minutes before trying again." Introdotta una
  costante distinta per questo caso, separata da quella (gia'
  esistente ma riusata a sproposito) per una missione scaduta.
- MISSION LIST/BUY: la fonte dice solo "spent at the Bounty Office on
  various items and services" senza un listino - qui un piccolo
  catalogo dichiarato (CATALOGO_MISSION_BUY).
- BOUNTY ora mostra solo giocatori ONLINE (helps/bounty.txt: "a list
  of online players who have a bounty"), e accetta taglie solo su
  bersagli gia' marcati come criminali (helps/bounty.txt inquadra la
  taglia come strumento "to deal with players who are criminals").
- AUTOGOLD/AUTOLOOT/AUTOKILL/NOLOOT (helps/autokill.txt) come nuovi
  toggle in commands/cthulhu_pk.py. Semplificazione dichiarata per
  AUTOKILL: questo porting non ha mai avuto una risoluzione di
  combattimento "stordisci senza uccidere" (0 HP e' sempre morte reale,
  scelta di design fin dalla Fase F) - il toggle e' tracciato e
  visibile in AUTOLIST ma non altera ancora l'esito del combattimento,
  dato che costruire un vero percorso "stordito" in sicurezza
  attraverso tutti i sistemi che assumono "0 HP = morto" (taglie,
  cadaveri, missioni di caccia) e' un lavoro a se stante, non un
  semplice toggle. AUTOSAC deliberatamente NON implementato: dipende
  da un intero sistema WORSHIP/deita'/pieta' che questo porting non ha
  mai costruito (fuori scope per un audit di morte/cadaveri/PK).
"""

import random

from world.colori import pericolo
from world.lingua import N, T, imposta_bilingue, imposta_inglese, nome_per

DURATA_MISSIONE_SECONDI = 20 * 60
COOLDOWN_COMPLETAMENTO_SECONDI = 30 * 60
COOLDOWN_NESSUNA_MISSIONE_SECONDI = 5 * 60  # "no missions available": attendi 5 minuti
COOLDOWN_MISSIONE_SCADUTA_SECONDI = 5 * 60  # missione scaduta senza completarla
COSTO_ABORT_FAMA = 5
PROBABILITA_NESSUNA_MISSIONE = 20  # % - non specificato dalla fonte
# Audit del 15 dicembre 2026 (ECO-4): l'oggetto rubato e il fuggitivo
# nascono in una stanza a questa distanza (in passi, cioe' uscite)
# dall'Ufficio Taglie, non nella stanza stessa del giocatore.
DISTANZA_MIN_OBIETTIVO = 2
DISTANZA_MAX_OBIETTIVO = 8

TIPI_MISSIONE = ("corriere", "recupero", "caccia")
# I tipi di missione come li legge il giocatore (le chiavi restano italiane).
NOMI_TIPI_MISSIONE = {
    "corriere": T("corriere", "courier"),
    "recupero": T("recupero", "retrieval"),
    "caccia": T("caccia", "hunt"),
}

# Audit del 15 dicembre 2026 (CMB-29, decisione dell'utente): la fonte
# protegge i livelli 3-14 perche' i livelli 1-2 si passano nella scuola
# dei newbie, che qui non esiste. I personaggi nascono al livello 0: senza
# protezione da 0 a 2 si potevano uccidere appena creati (e con PERMAPK
# cancellare). Protetti dal livello 0 al 14.
LIVELLO_NEWBIE_MIN = 0
LIVELLO_NEWBIE_MAX = 14

CATALOGO_MISSION_BUY = {
    "practice": ("1 practice", 5),  # non tradurre (uguale in inglese)
    "train": ("1 train", 10),  # non tradurre (uguale in inglese)
    "oro": (T("50 oro", "50 gold"), 8),
}
# Audit del 15 dicembre 2026 (ECO-16): la chiave «oro» si mostra e si
# accetta anche in inglese («gold»).
CHIAVI_MISSION_BUY = {"oro": T("oro", "gold")}
ALIAS_MISSION_BUY = {"gold": "oro"}  # non tradurre (chiave interna)


def e_newbie(personaggio):
    """helps/newbie.txt: "a NEWBIE is officially defined as a non-remort
    player-character between the levels of 3 and 14" (qui da
    LIVELLO_NEWBIE_MIN a LIVELLO_NEWBIE_MAX, vedi sopra). Chi ha gia'
    remortato non conta piu' come newbie, indipendentemente dal
    livello raggiunto dopo il remort."""
    if not hasattr(personaggio, "db") or personaggio.db.remortato:
        return False
    if not hasattr(personaggio, "livello_personaggio"):
        return False
    livello = personaggio.livello_personaggio()
    return LIVELLO_NEWBIE_MIN <= livello <= LIVELLO_NEWBIE_MAX


def _e_staff(personaggio):
    """Lo staff (Builder e oltre) non e' trattato da newbie quando agisce:
    i suoi personaggi nascono al livello 0."""
    account = getattr(personaggio, "account", None)
    try:
        return bool(account and (account.is_superuser or account.permissions.check("Builder")))
    except Exception:
        return False


def diventa_criminale(personaggio):
    personaggio.db.criminale = True
    personaggio.msg(pericolo(T("Sei diventato/a un criminale.", "You have become a criminal."))
                    + T(" Altri potranno mettere una taglia sulla tua testa.",
                        " Others may now put a bounty on your head."))


def rimuovi_status_criminale(personaggio):
    personaggio.db.criminale = False


# Gli attributi con cui un PNG rimanda a chi lo controlla: seguaci
# (RECRUIT), evocati, Guardiano degli Antichi, zombie di Inquietudine.
_ATTRIBUTI_RESPONSABILE = ("padrone", "evocato_da", "guardiano_elder", "scatenato_da")


def responsabile(attaccante):
    """Chi risponde di un'aggressione: il personaggio stesso, oppure, se
    ad agire e' un PNG controllato (seguace con ORDER, evocato, Guardiano
    degli Antichi, zombie di Inquietudine), chi lo controlla. Audit del 15
    dicembre 2026 (CMB-3, MAG-5): la regola newbie guardava solo chi
    colpiva materialmente, e un seguace o un evocato uccidevano un newbie
    al posto del loro padrone."""
    corrente = attaccante
    for _ in range(3):
        db = getattr(corrente, "db", None)
        if db is None:
            break
        prossimo = None
        for attr in _ATTRIBUTI_RESPONSABILE:
            valore = getattr(db, attr, None)
            if valore is not None and hasattr(valore, "db") and valore is not corrente:
                prossimo = valore
                break
        if prossimo is None:
            break
        corrente = prossimo
    return corrente


MESSAGGIO_SCOLLEGATO = T("{nome} non e' in gioco in questo momento.",
                         "{nome} is not in the game right now.")


def e_scollegato(personaggio, attaccante=None):
    """Vero per un personaggio giocante senza nessuna sessione collegata:
    fuori dal gioco, non puo' difendersi ne' fuggire.

    Audit del 15 dicembre 2026 (CMB-9): nel tempo di grazia dopo la caduta
    della linea (world/grazia.py) il personaggio resta nella stanza e
    combatte. Per chi sta gia' combattendo con lui (`attaccante`, o chi lo
    controlla) non e' scollegato: lo scontro continua con mosse speciali e
    incantesimi. Per tutti gli altri si': nessuno comincia un nuovo
    combattimento con un giocatore che non c'e'."""
    if not hasattr(personaggio, "is_typeclass") or not personaggio.is_typeclass(
        "typeclasses.characters.Character", exact=False
    ):
        return False
    if getattr(personaggio.db, "yithian_originale", None):
        return False
    try:
        if personaggio.sessions.count():
            return False
    except Exception:
        return False
    if attaccante is not None:
        from world.grazia import in_grazia, ingaggiati

        if in_grazia(personaggio) and ingaggiati(personaggio, attaccante):
            return False
    return True


def uccidi_o_murder(attaccante, bersaglio, comando_murder):
    """Logica condivisa da KILL/MURDER (vedi commands/cthulhu_pk.py):
    ritorna (ok: bool, messaggio: str|None). Se ok, il chiamante avvia
    normalmente il combattimento con avvia_combattimento()."""
    # NPC di servizio (NPC.intoccabile): nemmeno MURDER (a differenza di db.protetto,
    # che si puo' forzare diventando criminali).
    if e_intoccabile(bersaglio):
        return False, messaggio_intoccabile(bersaglio)
    # Audit del 15 dicembre 2026 (CMB-9): un giocatore rimasto nella stanza
    # per il tempo di grazia (linea caduta in combattimento) lo attacca
    # solo chi combatteva gia' con lui.
    if e_scollegato(bersaglio, attaccante):
        return False, MESSAGGIO_SCOLLEGATO.format(nome=N(bersaglio))
    # Un PNG controllato (seguace, evocato) risponde alle regole del suo
    # padrone, e il padrone diventa criminale al suo posto (audit del 15
    # dicembre 2026, CMB-3).
    chi = responsabile(attaccante)
    fra_giocatori = (
        chi.is_typeclass("typeclasses.characters.Character", exact=False)
        and bersaglio.is_typeclass("typeclasses.characters.Character", exact=False)
    )
    if fra_giocatori and e_newbie(bersaglio):
        return False, T("{nome} e' un newbie: non puoi attaccarlo/a per nessun motivo.",
                        "{nome} is a newbie: you cannot attack them for any reason.").format(nome=N(bersaglio))
    if fra_giocatori and e_newbie(chi) and not _e_staff(chi):
        # Audit del 15 dicembre 2026 (CMB-29, decisione dell'utente): un
        # newbie attaccava chiunque e, finito lo scontro, non poteva essere
        # attaccato a sua volta. Un newbie non aggredisce altri giocatori
        # (i mostri si'). I contrattacchi non passano di qui.
        return False, T("Sei ancora un newbie (fino al livello {massimo}): non puoi aggredire altri giocatori.",
                        "You are still a newbie (up to level {massimo}): you cannot attack other players.").format(
            massimo=LIVELLO_NEWBIE_MAX)
    protetto = getattr(bersaglio.db, "protetto", False)
    if protetto and not comando_murder:
        return False, T(
            "{nome} e' protetto/a: per attaccarlo/a devi usare MURDER "
            "(diventerai un criminale).",
            "{nome} is protected: to attack them you must use MURDER "
            "(you will become a criminal).",
        ).format(nome=N(bersaglio))
    if protetto and comando_murder:
        diventa_criminale(chi)
    return True, None


def puo_aggredire(attaccante, bersaglio):
    """Le regole di KILL applicate a ogni ALTRO modo di nuocere a
    qualcuno: incantesimi ostili, LICH STRIKE, VOODOO, SUCK.

    Analisi del 13 dicembre 2026: le regole sulle uccisioni fra giocatori
    stavano solo in KILL e MURDER. Gli altri percorsi di danno non le
    consultavano, e un Lich o una bambola voodoo potevano uccidere un
    newbie - a distanza, nel caso del voodoo, e per sempre con PERMAPK.

    Vale la regola di KILL, non quella di MURDER: un bersaglio protetto
    si puo' aggredire solo con MURDER, diventando criminali, e nessuno
    di questi percorsi e' un MURDER. Un bersaglio che non e' un essere
    vivente (un oggetto, per gli incantesimi che li colpiscono) non e'
    affare di queste regole. Ritorna (ok, messaggio)."""
    if bersaglio is None or bersaglio is attaccante:
        return True, None
    if not hasattr(bersaglio, "subisci_danno"):
        return True, None
    if responsabile(attaccante) is bersaglio:
        # un evocato o un seguace non si rivolta contro chi lo controlla
        return False, T("{nome} non si rivolta contro chi lo controlla.",
                        "{nome} will not turn on its master.").format(nome=N(attaccante))
    if e_scollegato(bersaglio, attaccante):
        # Audit del 15 dicembre 2026 (MAG-8, MAG-9): Agonia e voodoo
        # uccidevano a distanza chi non era nemmeno collegato.
        return False, MESSAGGIO_SCOLLEGATO.format(nome=N(bersaglio))
    return uccidi_o_murder(attaccante, bersaglio, comando_murder=False)


def aggredisci(attaccante, bersaglio, avvisa=True):
    """Il punto d'ingresso comune delle azioni ostili VOLONTARIE che non
    passano da KILL/MURDER: mosse speciali, morso, voodoo, poteri delle
    sottorazze, incantesimi. Controlla che il bersaglio sia un altro
    essere vivente e applica `puo_aggredire`. Ritorna True se l'azione
    puo' procedere; altrimenti avvisa chi agisce (se `avvisa`) e ritorna
    False. Non avvia il combattimento: lo fa chi chiama, come prima.

    Audit del 15 dicembre 2026 (CMB-34): ogni comando ostile rifaceva a
    mano questi controlli, o li dimenticava (CMB-2, CMB-3, MAG-8, MAG-9).
    I contrattacchi e l'assistenza automatica del gruppo NON passano di
    qui: chi viene attaccato da una guardia deve potersi difendere."""
    def _no(messaggio):
        if avvisa and messaggio and hasattr(attaccante, "msg"):
            attaccante.msg(messaggio)
        return False

    if bersaglio is None:
        return False
    if bersaglio is attaccante:
        return _no(T("Non puoi farlo a te stesso/a.", "You can't do that to yourself."))
    if not hasattr(bersaglio, "subisci_danno"):
        return _no(T("Non puoi farlo a questo.", "You can't do that to this."))
    ok, messaggio = puo_aggredire(attaccante, bersaglio)
    if not ok:
        return _no(messaggio)
    return True


def incassa_taglia(uccisore, vittima):
    """Se la vittima era un criminale con una taglia, l'uccisore la
    incassa. Ritorna l'importo incassato (0 se nessuna taglia)."""
    taglia = vittima.db.taglia_oro or 0
    if taglia <= 0:
        return 0
    vittima.db.taglia_oro = 0
    uccisore.db.gold = (uccisore.db.gold or 0) + taglia
    uccisore.msg(T("Incassi una taglia di {taglia} oro per la morte di {nome}.",
                   "You collect a bounty of {taglia} gold for the death of {nome}.").format(
        taglia=taglia, nome=N(vittima)))
    return taglia


def metti_taglia(pagante, bersaglio, importo):
    if not bersaglio.db.criminale:
        return False, T("{nome} non e' un criminale: non puoi mettere una taglia su di lui/lei.",
                        "{nome} is not a criminal: you cannot put a bounty on them.").format(nome=N(bersaglio))
    oro = pagante.db.gold or 0
    if importo <= 0:
        return False, T("Devi indicare un importo positivo.", "You must give a positive amount.")
    if oro < importo:
        return False, T("Non hai {importo} oro.", "You don't have {importo} gold.").format(importo=importo)
    pagante.db.gold = oro - importo
    bersaglio.db.taglia_oro = (bersaglio.db.taglia_oro or 0) + importo
    return True, T("Metti una taglia di {importo} oro sulla testa di {nome} (totale: {totale}).",
                   "You put a bounty of {importo} gold on {nome}'s head (total: {totale}).").format(
        importo=importo, nome=N(bersaglio), totale=bersaglio.db.taglia_oro)


def paga_bribe(personaggio):
    taglia = personaggio.db.taglia_oro or 0
    if taglia <= 0:
        return False, T("Non hai nessuna taglia sulla tua testa.", "There is no bounty on your head.")
    costo = taglia * 2
    oro = personaggio.db.gold or 0
    if oro < costo:
        return False, T("Toglierti la taglia costerebbe {costo} oro (il doppio della taglia): non ne hai abbastanza.",
                        "Clearing your bounty would cost {costo} gold (twice the bounty): you don't have enough."
                        ).format(costo=costo)
    personaggio.db.gold = oro - costo
    personaggio.db.taglia_oro = 0
    return True, T("Paghi {costo} oro ai Cacciatori di Taglie: la taglia sulla tua testa sparisce.",
                   "You pay {costo} gold to the Bounty Hunters: the bounty on your head is gone.").format(costo=costo)


def genera_missione(personaggio):
    """MISSION REQUEST: genera una missione casuale. Ritorna (ok, messaggio)."""
    _scadenza(personaggio)
    if personaggio.db.missione:
        return False, T("Hai gia' una missione in corso.", "You already have a mission in progress.")
    # Audit del 15 dicembre 2026 (ECO-4, CMB-22): le missioni si chiedono
    # all'Ufficio Taglie (helps/bounty.txt), non in una stanza qualunque.
    if not _all_ufficio_taglie(personaggio.location):
        return False, T("Le missioni si chiedono all'Ufficio Taglie di Dylath-Leen.",
                        "Missions are handed out at the Bounty Office in Dylath-Leen.")
    adesso = _adesso()
    prossima = personaggio.db.missione_prossima_disponibile or 0
    if adesso < prossima:
        return False, T("Devi aspettare ancora {secondi} secondi prima di una nuova missione.",
                        "You must wait {secondi} more seconds before a new mission.").format(
            secondi=int(prossima - adesso))

    if random.randint(1, 100) <= PROBABILITA_NESSUNA_MISSIONE:
        # helps/bounty.txt: "If you are told there are no missions
        # currently available, you will have to wait 5 minutes."
        personaggio.db.missione_prossima_disponibile = adesso + COOLDOWN_NESSUNA_MISSIONE_SECONDI
        return False, T("Al momento non ci sono missioni disponibili. Riprova tra qualche minuto.",
                        "There are no missions available at the moment. Try again in a few minutes.")

    tipo = random.choice(TIPI_MISSIONE)
    missione = {"tipo": tipo, "scadenza": adesso + DURATA_MISSIONE_SECONDI, "stato": "in corso"}  # non tradurre (stato interno)

    # Audit del 15 dicembre 2026 (ECO-4): fuggitivo e oggetto rubato
    # nascevano nella stanza del giocatore (anche in un negozio), e il
    # recupero si chiudeva con GET e MISSION COMPLETE senza muoversi.
    # Ora stanno in una stanza a qualche passo dall'Ufficio, che la
    # missione nomina.
    if tipo in ("caccia", "recupero"):
        luogo = _scegli_stanza_lontana(personaggio.location) or personaggio.location
        missione["luogo_nome"] = luogo.key
        missione["luogo_nome_en"] = nome_per(luogo, "en")

    if tipo == "caccia":
        from evennia.utils import create
        bersaglio = create.create_object(
            "typeclasses.npcs.NPC", key="un fuggitivo ricercato", location=luogo,
        )
        imposta_inglese(bersaglio, nome="a wanted fugitive", alias=("fugitive",))  # non tradurre
        bersaglio.db.livello = max(1, personaggio.livello_per_equip())
        bersaglio.db.ostile = True
        bersaglio.db.bersaglio_missione_di = personaggio.key
        missione["bersaglio_dbref"] = bersaglio.dbref
        messaggio = T("Missione di caccia: elimina {nome}, avvistato/a in {luogo}.",
                      "Hunt mission: eliminate {nome}, last seen in {luogo}.").format(
            nome=N(bersaglio), luogo=N(luogo))
    elif tipo == "corriere":
        from evennia.utils import create
        pacco = create.create_object(
            "typeclasses.objects.Object", key="un pacco sigillato", location=personaggio,
        )
        imposta_inglese(pacco, nome="a sealed package", alias=("package", "parcel"))  # non tradurre
        imposta_bilingue(pacco, "desc", T("Un pacco avvolto in tela cerata, da consegnare a destinazione.",
                                          "A package wrapped in oilcloth, to be delivered to its destination."))
        pacco.db.pacco_missione_di = personaggio.key
        missione["oggetto_dbref"] = pacco.dbref
        # Analisi del 13 dicembre 2026: la missione non aveva un
        # destinatario, e DELIVER accettava qualunque PNG - bastava il primo
        # che passava, anche nella stanza stessa dell'Ufficio Taglie. Ora
        # il destinatario e' scelto qui, lontano dal personaggio, e DELIVER
        # accetta solo lui.
        destinatario = _scegli_destinatario(personaggio)
        if destinatario:
            missione["destinatario_dbref"] = destinatario.dbref
            missione["destinatario_nome"] = destinatario.key
            missione["destinatario_luogo"] = destinatario.location.key
            # le due lingue: i nomi inglesi accanto (str, non T: e' un attributo)
            missione["destinatario_nome_en"] = nome_per(destinatario, "en")
            missione["destinatario_luogo_en"] = nome_per(destinatario.location, "en")
            messaggio = T(
                "Missione di corriere: consegna il pacco sigillato a {nome}, "
                "che si trova in {luogo} (usa DELIVER <nome>).",
                "Courier mission: deliver the sealed package to {nome}, "
                "who can be found in {luogo} (use DELIVER <name>).",
            ).format(nome=N(destinatario), luogo=N(destinatario.location))
        else:
            messaggio = T("Missione di corriere: consegna il pacco sigillato che hai ricevuto (usa DELIVER <npc>).",
                          "Courier mission: deliver the sealed package you have received (use DELIVER <npc>).")
    else:
        from evennia.utils import create
        oggetto = create.create_object(
            "typeclasses.objects.Object", key="un oggetto rubato", location=luogo,
        )
        imposta_inglese(oggetto, nome="a stolen object", alias=("object", "stolen"))  # non tradurre
        imposta_bilingue(oggetto, "desc", T("Un oggetto di valore, chiaramente rubato a qualcuno.",
                                            "A valuable object, clearly stolen from someone."))
        oggetto.db.oggetto_missione_di = personaggio.key
        missione["oggetto_dbref"] = oggetto.dbref
        messaggio = T("Missione di recupero: trova {nome}, nascosto in {luogo}, e riportalo all'Ufficio Taglie.",
                      "Retrieval mission: find {nome}, hidden in {luogo}, and bring it back to the Bounty Office.").format(
            nome=N(oggetto), luogo=N(luogo))

    personaggio.db.missione = missione
    return True, messaggio


def _scegli_destinatario(personaggio):
    """Un PNG pacifico, in un'altra stanza dello stesso mondo (veglia o
    sogno) del personaggio, a cui consegnare il pacco di una missione di
    corriere. None se non ce n'e' nessuno adatto."""
    from evennia.objects.models import ObjectDB
    from world.dreamlands import in_dreamlands
    nel_sogno = in_dreamlands(personaggio.location)
    candidati = []
    for npc in ObjectDB.objects.filter(db_typeclass_path="typeclasses.npcs.NPC"):
        stanza = npc.location
        if not stanza or stanza == personaggio.location:
            continue
        if npc.db.ostile or npc.db.bestiario_chiave or npc.db.padrone or npc.db.evocato_da:
            continue
        if in_dreamlands(stanza) != nel_sogno:
            continue
        candidati.append(npc)
    return random.choice(candidati) if candidati else None


def _scegli_stanza_lontana(origine):
    """Una stanza raggiungibile a piedi da `origine` fra
    DISTANZA_MIN_OBIETTIVO e DISTANZA_MAX_OBIETTIVO passi, dove far
    nascere il fuggitivo o l'oggetto rubato. Esclude le stanze di
    partenza, respawn e obitorio (tag "start_room") e quelle con un PNG
    di servizio (negozi, alberghi, istruttori). None se non ce n'e'.
    Audit del 15 dicembre 2026 (ECO-4)."""
    if origine is None:
        return None
    distanze = {origine.id: 0}
    coda = [origine]
    candidate = []
    while coda:
        stanza = coda.pop(0)
        passi = distanze[stanza.id]
        if passi >= DISTANZA_MAX_OBIETTIVO:
            continue
        for uscita in stanza.exits:
            dest = uscita.destination
            if dest is None or dest.id in distanze:
                continue
            distanze[dest.id] = passi + 1
            coda.append(dest)
            if passi + 1 < DISTANZA_MIN_OBIETTIVO:
                continue
            if dest.tags.get(category="start_room"):
                continue
            if any(e_intoccabile(o) for o in dest.contents):
                continue
            candidate.append(dest)
    return random.choice(candidate) if candidate else None


def _pulisci_missione(personaggio, missione=None):
    """Cancella dal mondo cio' che la missione aveva creato e che ne
    resta: il fuggitivo ancora vivo, il pacco non consegnato, l'oggetto
    rubato (anche se gia' raccolto). Audit del 15 dicembre 2026 (ECO-4,
    CMB-22): abbandoni, scadenze e completamenti lasciavano tutto nel
    database e nelle stanze, per sempre."""
    missione = missione or personaggio.db.missione
    if not missione:
        return
    marcatori = ("bersaglio_missione_di", "pacco_missione_di", "oggetto_missione_di")
    for campo in ("bersaglio_dbref", "oggetto_dbref"):
        oggetto = _risolvi_dbref(missione.get(campo))
        if oggetto is None:
            continue
        # solo se e' davvero l'oggetto di questa missione (un dbref puo'
        # essere riusato dopo una cancellazione)
        if not any(oggetto.attributes.get(m) == personaggio.key for m in marcatori):
            continue
        if hasattr(oggetto, "ferma_combattimento"):
            for presente in list(oggetto.location.contents if oggetto.location else []):
                if getattr(getattr(presente, "db", None), "combat_target", None) is oggetto:
                    presente.ferma_combattimento()
            oggetto.ferma_combattimento()
        oggetto.delete()


def _scadenza(personaggio):
    """Chiude la missione scaduta: la ripulisce, la toglie e mette
    l'attesa di COOLDOWN_MISSIONE_SCADUTA_SECONDI. Ritorna True se era
    scaduta. Audit del 15 dicembre 2026 (ECO-5): la scadenza si vedeva
    solo con MISSION COMPLETE, e intanto la missione restava «in corso»
    (REQUEST rifiutata, ABORT a pagamento)."""
    missione = personaggio.db.missione
    if not missione or _adesso() <= missione.get("scadenza", 0):
        return False
    _pulisci_missione(personaggio, missione)
    personaggio.db.missione = None
    personaggio.db.missione_prossima_disponibile = _adesso() + COOLDOWN_MISSIONE_SCADUTA_SECONDI
    return True


def info_missione(personaggio):
    if _scadenza(personaggio):
        return T("La missione e' scaduta.", "The mission has expired.")
    missione = personaggio.db.missione
    if not missione:
        return T("Non sei in missione.", "You are not on a mission.")
    rimanente = int(missione["scadenza"] - _adesso())
    testo = T("Missione di tipo '{tipo}', {secondi} secondi rimanenti.",
              "Mission type '{tipo}', {secondi} seconds remaining.").format(
        tipo=NOMI_TIPI_MISSIONE.get(missione["tipo"], missione["tipo"]), secondi=max(0, rimanente))
    if missione.get("destinatario_nome"):
        nome = T(missione["destinatario_nome"],
                 missione.get("destinatario_nome_en") or missione["destinatario_nome"])
        luogo_it = missione.get("destinatario_luogo", "?")
        luogo = T(luogo_it, missione.get("destinatario_luogo_en") or luogo_it)
        testo += T(" Il pacco va consegnato a {nome}, in {luogo}.",
                   " The package must be delivered to {nome}, in {luogo}.").format(nome=nome, luogo=luogo)
    elif missione.get("luogo_nome"):
        luogo_it = missione["luogo_nome"]
        luogo = T(luogo_it, missione.get("luogo_nome_en") or luogo_it)
        testo += T(" Luogo: {luogo}.", " Place: {luogo}.").format(luogo=luogo)
    return testo


def tempo_missione(personaggio):
    _scadenza(personaggio)
    if personaggio.db.missione:
        rimanente = int(personaggio.db.missione["scadenza"] - _adesso())
        return max(0, rimanente)
    prossima = personaggio.db.missione_prossima_disponibile or 0
    rimanente = int(prossima - _adesso())
    return max(0, rimanente)


def stato_missione(personaggio):
    """Il campo MSTATUS di SCORE (helps/bounty.txt): MISSION/WAITING/READY."""
    _scadenza(personaggio)
    if personaggio.db.missione:
        return "MISSION"
    prossima = personaggio.db.missione_prossima_disponibile or 0
    if _adesso() < prossima:
        return "WAITING"
    return "READY"


def _all_ufficio_taglie(stanza):
    from world.rooms_bounty_office import TAG_UFFICIO, TAG_CATEGORY
    return bool(stanza and stanza.tags.has(TAG_UFFICIO, category=TAG_CATEGORY))


def completa_missione(personaggio):
    if _scadenza(personaggio):
        return False, T("La missione e' scaduta.", "The mission has expired.")
    missione = personaggio.db.missione
    if not missione:
        return False, T("Non sei in missione.", "You are not on a mission.")

    # helps/bounty.txt: "you must return to the Bounty Office and use
    # MISSION COMPLETE... The exception to this is courier missions, in
    # which case the person to whom you are delivering the item will
    # give you reward" - per il corriere la consegna stessa (DELIVER)
    # gia' chiama questa funzione sul posto, senza bisogno dell'ufficio.
    if missione["tipo"] != "corriere" and not _all_ufficio_taglie(personaggio.location):
        return False, T("Devi essere all'Ufficio Taglie di Dylath-Leen per completare la missione.",
                        "You must be at the Bounty Office in Dylath-Leen to complete the mission.")

    completata = False
    if missione["tipo"] == "caccia":
        completata = missione.get("bersaglio_ucciso", False)
    elif missione["tipo"] == "recupero":
        oggetto = _risolvi_dbref(missione.get("oggetto_dbref"))
        completata = bool(oggetto and oggetto.location == personaggio)
    elif missione["tipo"] == "corriere":
        completata = missione.get("pacco_consegnato", False)

    if not completata:
        return False, T("Non hai ancora completato gli obiettivi della missione.",
                        "You have not yet completed the mission's objectives.")

    ricompensa_oro = random.randint(20, 60)
    ricompensa_practice = random.randint(1, 3)
    ricompensa_fama = random.randint(3, 10)
    personaggio.db.gold = (personaggio.db.gold or 0) + ricompensa_oro
    personaggio.db.practices = (personaggio.db.practices or 0) + ricompensa_practice
    personaggio.db.fame = (personaggio.db.fame or 0) + ricompensa_fama
    # Audit del 15 dicembre 2026 (ECO-4): l'oggetto rubato restava in
    # tasca al giocatore dopo la consegna.
    _pulisci_missione(personaggio, missione)
    personaggio.db.missione = None
    personaggio.db.missione_prossima_disponibile = _adesso() + COOLDOWN_COMPLETAMENTO_SECONDI

    return True, T(
        "Missione completata! Ricevi {oro} oro, {practice} practice "
        "e {fama} punti Fama.",
        "Mission complete! You receive {oro} gold, {practice} practice "
        "and {fama} Fame points.",
    ).format(oro=ricompensa_oro, practice=ricompensa_practice, fama=ricompensa_fama)


def abort_missione(personaggio):
    if _scadenza(personaggio):
        return False, T("La missione era gia' scaduta: non ti costa nulla.",
                        "The mission had already expired: it costs you nothing.")
    if not personaggio.db.missione:
        return False, T("Non sei in missione.", "You are not on a mission.")
    if (personaggio.db.fame or 0) < COSTO_ABORT_FAMA:
        return False, T("Abbandonare la missione costa {costo} Fama: non ne hai abbastanza.",
                        "Abandoning the mission costs {costo} Fame: you don't have enough.").format(
            costo=COSTO_ABORT_FAMA)
    personaggio.db.fame -= COSTO_ABORT_FAMA
    # Audit del 15 dicembre 2026 (ECO-4, CMB-22): niente residui, e la
    # stessa attesa di una missione scaduta.
    _pulisci_missione(personaggio)
    personaggio.db.missione = None
    # Audit del 15 dicembre 2026 (CMB-22): abbandonare una missione mette la
    # stessa attesa della scadenza (letta qui, perche' la regia la cambia);
    # prima si rilanciava subito finche' non usciva la missione comoda.
    personaggio.db.missione_prossima_disponibile = _adesso() + COOLDOWN_MISSIONE_SCADUTA_SECONDI
    return True, T("Abbandoni la missione (costo: {costo} Fama). Potrai chiederne un'altra tra {minuti} minuti.",
                   "You abandon the mission (cost: {costo} Fame). You can ask for another in {minuti} minutes.").format(
        costo=COSTO_ABORT_FAMA, minuti=COOLDOWN_MISSIONE_SCADUTA_SECONDI // 60)


def lista_mission_buy():
    """MISSION LIST: helps/bounty.txt non da' un listino - catalogo
    dichiarato, spendibile solo all'Ufficio Taglie (vedi mission_buy)."""
    return [(CHIAVI_MISSION_BUY.get(chiave, chiave), nome, costo)
            for chiave, (nome, costo) in CATALOGO_MISSION_BUY.items()]


def mission_buy(personaggio, chiave):
    if not _all_ufficio_taglie(personaggio.location):
        return False, T("Devi essere all'Ufficio Taglie di Dylath-Leen per comprare qualcosa.",
                        "You must be at the Bounty Office in Dylath-Leen to buy anything.")
    chiave = ALIAS_MISSION_BUY.get(chiave, chiave)
    voce = CATALOGO_MISSION_BUY.get(chiave)
    if not voce:
        return False, T("Oggetto sconosciuto. Usa MISSION LIST per vedere cosa e' disponibile.",
                        "Unknown item. Use MISSION LIST to see what is available.")
    nome, costo = voce
    if (personaggio.db.fame or 0) < costo:
        return False, T("{nome} costa {costo} Fama: non ne hai abbastanza.",
                        "{nome} costs {costo} Fame: you don't have enough.").format(
            nome=nome.capitalize(), costo=costo)
    personaggio.db.fame -= costo
    if chiave == "practice":
        personaggio.db.practices = (personaggio.db.practices or 0) + 1
    elif chiave == "train":
        personaggio.db.trains = (personaggio.db.trains or 0) + 1
    elif chiave == "oro":
        personaggio.db.gold = (personaggio.db.gold or 0) + 50
    return True, T("Compri {nome} per {costo} Fama.", "You buy {nome} for {costo} Fame.").format(
        nome=nome, costo=costo)


def permapk_attivo():
    """PERMAPK (helps/permapk.txt, comando Immortale, Livello IMPLEMENTOR):
    toggle globale - se attivo, la morte di un GIOCATORE cancella il
    personaggio dal database (vedi world/combat.py:_morte_personaggio)."""
    from evennia.server.models import ServerConfig
    return ServerConfig.objects.conf("permapk", default=False)


def _adesso():
    import time
    return time.time()


def _risolvi_dbref(dbref):
    if not dbref:
        return None
    from evennia.utils import search
    risultati = search.search_object(dbref)
    return risultati[0] if risultati else None


# NPC gia' costruiti in tornate precedenti che si prestano bene al
# ruolo di "protetto" (forze dell'ordine/militari) secondo l'esempio
# canonico della fonte ("killing a police officer... is understandably
# against the law"): marcati qui invece che ricreati da zero.
CHIAVI_NPC_PROTETTI = (
    "un sergente di polizia",  # non tradurre (chiave dell'NPC)
    "una guardia di frontiera",  # non tradurre (chiave dell'NPC)
    "una sentinella britannica",  # non tradurre (chiave dell'NPC)
)


def marca_npc_protetti():
    """Segna come protetto=True gli NPC gia' esistenti il cui nome
    combacia con CHIAVI_NPC_PROTETTI. Idempotente: puo' essere
    richiamata piu' volte senza effetti collaterali."""
    from evennia.objects.models import ObjectDB

    marcati = []
    for npc in ObjectDB.objects.filter(db_typeclass_path="typeclasses.npcs.NPC"):
        if npc.key in CHIAVI_NPC_PROTETTI and not npc.db.protetto:
            npc.db.protetto = True
            marcati.append(npc.key)
    return marcati


# ---------------------------------------------------------------------
# NPC di servizio intoccabili (scelta di design, vedi
# typeclasses/npcs.py:NPC.intoccabile)
# ---------------------------------------------------------------------

def e_intoccabile(obj):
    """Vero se obj e' un NPC che nessun giocatore puo' danneggiare ne'
    fare suo. Sicura su qualunque oggetto: chi non ha la proprieta' non e'
    intoccabile."""
    return bool(getattr(obj, "intoccabile", False))


def messaggio_intoccabile(obj):
    """Lo stesso messaggio ovunque la regola scatti, cosi' il giocatore
    capisce che e' una regola del gioco e non un guasto."""
    return T("Non puoi fare del male a {nome}: istruttori, mercanti, "
             "terapeuti, albergatori e l'Ufficio Taglie sono intoccabili.",
             "You cannot harm {nome}: instructors, merchants, "
             "therapists, innkeepers and the Bounty Office are untouchable.").format(nome=N(obj))
