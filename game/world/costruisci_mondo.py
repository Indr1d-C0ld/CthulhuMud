"""
Punto d'ingresso unico per la costruzione del mondo di CthulhuMUD.

PERCHE' QUESTO MODULO ESISTE
----------------------------
Il mondo e' stato costruito nel tempo chiamando a mano, una per una, le
funzioni di costruzione sparse nei moduli di world/. Finche' il database
esiste la cosa non si nota; ma se il database andasse perso, l'ordine
delle chiamate esisterebbe solo nella memoria di chi le ha fatte. Questo
modulo mette quell'ordine per iscritto, in modo eseguibile.

Non e' quindi una comodita': e' la differenza fra "il mondo e' un file
.db3 da custodire" e "il mondo e' codice, e il .db3 e' solo la partita in
corso".

TRE TRAPPOLE CHE QUESTO MODULO DISINNESCA
-----------------------------------------
1. Esistono TRE funzioni diverse chiamate popola_tutto(), in
   world/popola_mostri.py, world/popola_scenografia.py e
   world/popola_scenografia_arkham.py, e coprono cose diverse. Chiamarne
   una sola sembra aver fatto tutto. Qui sono elencate tutte e tre, con
   il modulo esplicito.
2. La scenografia di Arkham, Cairo e Zoog NON sta dentro
   popola_scenografia.popola_tutto(): sta in tre moduli separati.
3. espandi_inventari_negozi() deve girare DOPO i popolatori dei negozi.
   Se gira prima non trova mercanti da espandere e riesce in silenzio,
   senza errori e senza effetto.

IDEMPOTENZA E CONVERGENZA
-------------------------
Tutti i costruttori elencati qui si dichiarano idempotenti nei loro
docstring: rilanciarli non duplica nulla. Alcuni (rooms_ulthar,
rooms_dreamlands_overworld, rooms_bounty_office) dichiarano inoltre di
RIMANDARE i collegamenti verso zone non ancora costruite. Per questo la
fase della topologia viene eseguita due volte: la prima passata crea le
stanze, la seconda chiude i collegamenti incrociati che la prima ha
dovuto rimandare. Con l'ordine qui sotto la seconda passata non dovrebbe
trovare nulla da fare - ma resta, perche' costa poco ed e' cio' che rende
il risultato indipendente da eventuali riordini futuri.

USO
---
    from world.costruisci_mondo import costruisci_mondo
    esito = costruisci_mondo()

oppure, da dentro il gioco e con permessi da Developer:

    costruiscimondo
    costruiscimondo/elenco       (elenca le fasi senza eseguirle)
"""

from evennia.objects.models import ObjectDB

from world.lingua import T


# ---------------------------------------------------------------------
# LE FASI
#
# Ogni voce e': (modulo, funzione, descrizione).
# I moduli si importano al momento dell'uso e non in testa al file:
# molti moduli di world/ si importano fra loro, e caricarli tutti qui
# creerebbe cicli di import che al momento non esistono.
# ---------------------------------------------------------------------

# Fase 0 - infrastruttura che non dipende da nessuna stanza.
INFRASTRUTTURA = [
    ("world.canali", "crea_canali", T("canali di comunicazione", "communication channels")),
]

# Fase 1 - topologia: stanze e collegamenti.
#
# L'ordine NON e' alfabetico ne' casuale: gli hub newbie vengono per
# primi perche' quasi tutto il resto vi si aggancia; le Dreamlands
# vengono dopo Ulthar e Zoog perche' li collegano entrambi; l'ufficio
# taglie dopo gli hub perche' si attacca al recall di Dylath-Leen;
# collega_hub_al_mondo() viene per ultimo perche' presuppone che
# esistano sia gli hub sia le zone a cui agganciarli.
TOPOLOGIA = [
    ("world.rooms_newbie", "crea_stanze_newbie",
     T("8 hub newbie (recall/respawn/morgue)", "8 newbie hubs (recall/respawn/morgue)")),
    ("world.rooms_arkham", "crea_vie_arkham",
     T("32 vie di Arkham", "32 streets of Arkham")),
    ("world.rooms_arkham_edifici", "crea_tutti_edifici",
     T("73 edifici di Arkham", "73 buildings of Arkham")),
    ("world.rooms_cairo", "crea_cairo",
     T("Cairo e i 7 negozi del Bazaar", "Cairo and the 7 shops of the Bazaar")),
    ("world.rooms_submarine", "crea_sottomarino",
     T("relitto dello U-29 (23 stanze)", "wreck of the U-29 (23 rooms)")),
    ("world.rooms_ulthar", "crea_ulthar",
     T("Ulthar (richiede gli hub newbie)", "Ulthar (needs the newbie hubs)")),
    ("world.rooms_zoogvillage", "crea_zoogvillage",
     T("Zoog Village (richiede gli hub newbie)", "Zoog Village (needs the newbie hubs)")),
    ("world.rooms_dreamlands_overworld", "crea_dreamlands_overworld",
     T("sentieri delle Dreamlands (richiede Ulthar, Zoog, Dylath)", "paths of the Dreamlands (needs Ulthar, Zoog, Dylath)")),
    ("world.rooms_bounty_office", "crea_ufficio_taglie",
     T("ufficio taglie (richiede il recall di Dylath-Leen)", "bounty office (needs the Dylath-Leen recall room)")),
    ("world.rooms_hub_alieni", "costruisci_hub_alieni",
     T("4 aree non umane (Y'ha-nthlei, Mi-Go, Yuggoth, Biblioteca)", "4 non-human areas (Y'ha-nthlei, Mi-Go, Yuggoth, Library)")),
    ("world.rooms_newbie", "collega_hub_al_mondo",
     T("aggancio degli hub al mondo costruito", "linking the hubs to the built world")),
    # Rete di sicurezza: va per ultima, quando ogni modulo d'area ha gia'
    # collegato cio' che gli compete, cosi' interviene solo su cio' che e'
    # rimasto davvero isolato.
    ("world.rooms_newbie", "collega_ruoli_isolati_agli_hub",
     T("uscite per le stanze di respawn/obitorio rimaste isolate", "exits for isolated respawn/morgue rooms")),
]

# Fase 2 - popolamento: NPC, mostri, scenografia, negozi, oggetti.
#
# I negozi vanno popolati PRIMA di espandere i loro inventari (vedi la
# trappola 3 in testa al file): espandi_inventari_negozi e' volutamente
# l'ultima voce dei negozi.
POPOLAMENTO = [
    ("world.npcs_newbie", "crea_npc_newbie",
     T("NPC degli hub newbie", "NPCs of the newbie hubs")),

    # --- NPC di ambientazione ---
    #
    # DEVONO precedere i mostri. I tre popolatori qui sotto saltano una
    # stanza se contiene GIA' UN NPC QUALSIASI (non solo un NPC di
    # ambientazione), e i mostri sono NPC: popolando prima i mostri, gli
    # NPC di ambientazione delle stanze occupate non nascono affatto.
    # L'ordine inverso e' invece sicuro, perche' il reset dei mostri
    # controlla la presenza per bestiario_chiave e un NPC di
    # ambientazione, che non ne ha una, non lo blocca.
    ("world.caso_harlow", "crea_caso_harlow",
     T("l'indagine guidata: il caso Harlow", "the guided investigation: the Harlow Case")),
    ("world.indagini", "crea_indagini",
     T("i luoghi delle indagini di Arkham", "the places of the Arkham investigations")),
    ("world.popola_npc_ambientazione", "popola_npc_ambientazione",
     T("NPC di ambientazione (Arkham e Dreamlands)", "ambient NPCs (Arkham and Dreamlands)")),
    ("world.popola_npc_ambientazione_cairo", "popola_npc_ambientazione_cairo",
     T("NPC di ambientazione del Cairo", "ambient NPCs of Cairo")),
    ("world.popola_npc_ambientazione_zoog", "popola_npc_ambientazione_zoog",
     T("NPC di ambientazione di Zoog Village", "ambient NPCs of Zoog Village")),
    # Le guardie (sergente, guardia di frontiera, sentinella) sono "protette":
    # si attaccano solo con MURDER, diventando criminali. La funzione esisteva
    # ma nessuno la chiamava: in un mondo ricostruito nessun PNG era
    # protetto e il sistema criminali/taglie non era raggiungibile (audit
    # del 15 dicembre 2026, CMB-16, ECO-13). Va dopo i PNG d'ambientazione.
    ("world.pk", "marca_npc_protetti",
     T("guardie protette (MURDER, criminali, taglie)", "protected guards (MURDER, criminals, bounties)")),

    # --- Mostri ---
    # NON usare popola_mostri.popola_tutto() qui: genera l'intera
    # tabella di reset a ogni chiamata senza guardare cosa c'e' gia', e
    # su un mondo popolato accumula ~70 mostri per esecuzione. La
    # versione di repop crea solo le voci mancanti.
    ("world.repop", "popola_tutte_le_zone_mancanti",
     T("mostri di Arkham, Cairo, sommergibile, Dreamlands", "monsters of Arkham, Cairo, the submarine, the Dreamlands")),
    ("world.popola_hub_alieni", "popola_hub_alieni",
     T("NPC, mercanti e ostili delle 4 aree non umane", "NPCs, merchants and hostiles of the 4 non-human areas")),

    # --- Scenografia (extra descriptions) ---
    # Attenzione: le tre chiamate seguenti sono TUTTE necessarie, non
    # sono l'una il superinsieme dell'altra.
    ("world.popola_scenografia", "popola_tutto",
     T("scenografia di sommergibile, Dreamlands, Ulthar", "scenery of the submarine, the Dreamlands, Ulthar")),
    ("world.popola_scenografia_arkham", "popola_tutto",
     T("scenografia di Arkham (vie ed edifici)", "scenery of Arkham (streets and buildings)")),
    ("world.popola_scenografia_cairo", "popola_eds_cairo",
     T("scenografia del Cairo", "scenery of Cairo")),
    ("world.popola_scenografia_zoog", "popola_eds_zoog",
     T("scenografia di Zoog Village", "scenery of Zoog Village")),

    # --- Negozi e mercanti ---
    ("world.popola_negozi", "popola_negozi_demo",
     T("prima tornata di mercanti", "first batch of merchants")),
    ("world.popola_negozi_generici", "popola_negozi_generici",
     T("negozi generici", "general shops")),
    ("world.popola_negozi_abbigliamento", "popola_negozi_abbigliamento",
     T("negozi di abbigliamento", "clothing shops")),
    ("world.popola_negozi_cibo", "popola_negozi_cibo",
     T("negozi di cibo", "food shops")),
    ("world.popola_negozi_cairo", "popola_negozi_cairo",
     T("negozi del Cairo", "shops of Cairo")),
    ("world.popola_negozi_zoog", "popola_negozi_zoog",
     T("negozi di Zoog Village", "shops of Zoog Village")),
    ("world.espandi_inventari_negozi", "espandi_inventari_negozi",
     T("espansione degli inventari (DEVE seguire i negozi)", "inventory expansion (MUST follow the shops)")),

    # --- Servizi e oggetti sparsi ---
    ("world.popola_alberghi", "popola_alberghi",
     T("alberghi e locandieri", "hotels and innkeepers")),
    ("world.popola_terapeuti", "popola_terapeuti",
     T("terapeuti della sanita' mentale", "sanity therapists")),
    ("world.popola_forgiatura", "popola_forgiatura",
     T("fucine e fabbri", "forges and smiths")),
    ("world.popola_cristalli_focus", "popola_cristalli_focus",
     T("cristalli focus", "focus crystals")),
    # Audit del 15 dicembre 2026 (ECO-10): l'armaiolo di Arkham, il sacerdote
    # e il Maestro Atal di Ulthar insegnano le skill che otto professioni
    # avanzate chiedono oltre i tetti di PRACTICE e LEARN. Dopo i negozi e i
    # terapeuti, che sono due di loro.
    ("world.insegnanti", "insegna_skill_avanzate",
     T("insegnanti di armi, teologia e occultismo", "teachers of weapons, theology and occult")),
    # Audit del 15 dicembre 2026 (CMB-31): porte senza chiavi, aperte, negli
    # edifici dove la fonte le descrive. Solo attributi e lock: non crea oggetti.
    ("world.porte", "metti_porte_degli_edifici",
     T("porte degli edifici (senza chiavi)", "building doors (no keys)")),

    # --- Manutenzione ---
    # Per ultima: completa gli attributi di base mancanti di chi e' stato
    # creato prima che quei default esistessero (il caso del Dr. Armitage,
    # senza punti vita). Non crea oggetti, quindi il contatore di questa
    # fase resta a zero anche quando lavora.
    ("world.costruisci_mondo", "completa_attributi_viventi",
     T("attributi di base mancanti di personaggi e NPC", "missing base attributes of characters and NPCs")),
    ("world.costruisci_mondo", "riallinea_mostri_al_bestiario",
     T("campi del bestiario mancanti nei mostri nati prima che esistessero", "bestiary fields missing from monsters born before they existed")),
    # Audit del 15 dicembre 2026 (MAG-10): nessun modulo assegnava il tag
    # "privata", e la protezione delle stanze private era codice morto. Marca
    # private le stanze di servizio (il Limbo) e "fuori portata" le
    # Dreamlands e la Biblioteca Yithiana, che Teletrasporto e Visione non
    # devono scegliere. Solo tag, nessun oggetto: idempotente.
    ("world.magic", "marca_stanze_riservate",
     T("stanze private e fuori portata per la magia di movimento", "private and out-of-reach rooms for movement magic")),
    # Audit del 15 dicembre 2026 (ECO-17): i 50 oro iniziali, una volta
    # sola, ai personaggi nati prima che la creazione li desse.
    ("world.costruisci_mondo", "dai_oro_iniziale_mancante",
     T("oro iniziale ai personaggi nati prima che esistesse", "starting gold for characters born before it existed")),
]

# Fase 3 - script globali: i "battiti" del mondo.
#
# Difetto trovato ricostruendo il mondo da un database vuoto (prova del
# 13 dicembre 2026): nessuno creava questi sei script. Esistevano nel
# database di produzione perche' le loro funzioni avvia_* erano state
# chiamate a mano una volta, ma su un database nuovo il mondo nasceva
# immobile - niente rigenerazione, fame e sete, ripopolamento, mostri
# erranti, cristalli focus, interessi - e senza alcun errore visibile.
# Il controllo del "battito" in server/conf/at_server_startstop.py
# RIARMA gli script esistenti ma non puo' creare quelli che mancano.
#
# Vanno per ultimi perche' agiscono su un mondo che deve gia' esistere.
# Ogni avvia_* e' idempotente (cerca lo script per chiave prima di
# crearlo), quindi rilanciare la fase su un mondo vivo non duplica nulla.
SCRIPT_GLOBALI = [
    ("world.posizione", "avvia_rigenerazione", T("rigenerazione di HP/mana/movimento", "regeneration of HP/mana/moves")),
    ("world.sopravvivenza", "avvia_sopravvivenza", T("fame e sete", "hunger and thirst")),
    ("world.repop", "avvia_repop", T("ripopolamento dei mostri", "monster repopulation")),
    ("world.mostri_movimento", "avvia_movimento_mostri", T("mostri erranti", "wandering monsters")),
    ("world.focus_crystal", "avvia_cristalli_focus", T("cristalli focus", "focus crystals")),
    ("world.banca", "avvia_interesse_bancario", T("interessi bancari", "bank interest")),
    ("world.meteo", "avvia_meteo", T("meteo", "weather")),
    ("world.giornale", "avvia_giornale", T("L'Osservatore di Arkham", "the Arkham Observer")),
    ("world.allucinazioni", "avvia_allucinazioni", T("allucinazioni", "hallucinations")),
    ("world.invasione", "avvia_invasioni", T("invasione del sabato", "Saturday invasion")),
]


def avvia_script_globali(esito, verboso):
    """Avvia gli script globali che mancano.

    Gli script non sono oggetti, quindi il conteggio su ObjectDB usato
    per le altre fasi qui resterebbe sempre a zero: si contano invece le
    righe di ScriptDB prima e dopo ogni chiamata, e si riportano i nomi
    degli script creati in questa esecuzione."""
    from evennia.scripts.models import ScriptDB
    esito.setdefault("script_creati", [])
    for modulo, funzione, descrizione in SCRIPT_GLOBALI:
        etichetta = f"{modulo.split('.')[-1]}.{funzione}()"
        prima = ScriptDB.objects.count()
        try:
            mod = __import__(modulo, fromlist=[funzione])
            getattr(mod, funzione)()
        except Exception as err:
            esito["errori"].append((etichetta, repr(err)))
            if verboso:
                print(f"  !! {etichetta}: {err!r}")
            continue
        creato = ScriptDB.objects.count() > prima
        if creato:
            esito["script_creati"].append(descrizione)
        if verboso:
            segno = "  +1" if creato else "   ="
            print(f"  {segno:>5}  {etichetta:<52} {descrizione}")


def allinea_lingua(esito, verboso):
    """Fase 3a - le due lingue (world/lingua.py, dicembre 2026).

    I costruttori delle zone danno nome, descrizione e alias inglesi agli
    oggetti che creano E a quelli che ritrovano gia' esistenti, quindi un
    mondo vecchio si allinea gia' rilanciando le fasi qui sopra. Qui si
    completa il resto:

    - le uscite-direzione (nord/north, su/up, fuori/out...), tutte;
    - ogni funzione `allinea_inglese()` definita in un modulo di world/:
      ciascun sottosistema mette li' l'allineamento di cio' che non nasce
      da un costruttore (oggetti gia' negli inventari, mostri nati da un
      ripopolamento, dati salvati sui personaggi). Si trovano da sole,
      senza registrarle in questo file.

    Idempotente come tutto il resto."""
    import importlib
    import pkgutil

    import world
    from world.lingua import allinea_uscite

    voci = [("world.lingua", "allinea_uscite",
             T("nomi e alias inglesi delle uscite-direzione", "English names and aliases of direction exits"))]
    for info in sorted(pkgutil.iter_modules(world.__path__), key=lambda m: m.name):
        try:
            modulo = importlib.import_module(f"world.{info.name}")
        except Exception as errore:  # un modulo rotto non ferma la fase
            esito["errori"].append((f"world.{info.name} (import)", repr(errore)))  # non tradurre
            continue
        if callable(getattr(modulo, "allinea_inglese", None)):
            voci.append((f"world.{info.name}", "allinea_inglese",
                         T("inglese di world.{modulo}", "English of world.{modulo}").format(modulo=info.name)))
    for voce in voci:
        _esegui(*voce, esito, verboso)


def testo_fase(descrizione):
    """La descrizione di una fase come testo bilingue, per mostrarla allo
    staff. Quelle delle liste qui sopra sono gia' T(); quelle che
    allinea_lingua() compone da se' si traducono qui."""
    if not isinstance(descrizione, str) or hasattr(descrizione, "per"):
        return descrizione
    if descrizione == "nomi e alias inglesi delle uscite-direzione":  # non tradurre
        return T(descrizione, "English names and aliases of the direction exits")
    if descrizione.startswith("inglese di "):  # non tradurre
        modulo = descrizione[len("inglese di "):]  # non tradurre
        return T("inglese di {modulo}", "English for {modulo}").format(modulo=modulo)
    return descrizione


def completa_attributi_viventi():
    """Completa gli attributi di base mancanti di ogni personaggio e NPC
    (typeclasses/living.py:completa_default_mancanti). Non crea oggetti e
    non tocca valori esistenti. Ritorna {id: [campi completati]} per le
    sole entita' toccate."""
    from evennia.objects.models import ObjectDB
    toccati = {}
    for o in ObjectDB.objects.filter(
            db_typeclass_path__in=("typeclasses.characters.Character", "typeclasses.npcs.NPC")):
        if hasattr(o, "completa_default_mancanti"):
            campi = o.completa_default_mancanti()
            if campi:
                toccati[o.id] = campi
    return toccati


# Campi che crea_mostro() copia dal bestiario e che descrivono la SPECIE,
# non lo stato del singolo mostro (HP, zona, posizione restano fuori).
CAMPI_BESTIARIO = {
    "orrore": ("orrore", None),
    "tipo_orrore": ("tipo_orrore", "sconosciuto"),
    "attacca_a_vista": ("attacca_a_vista", False),
    "wimpy_soglia": ("wimpy_soglia", 0),
    "insegue_chi_fugge": ("insegue_chi_fugge", False),
    "frasi_ambiente": ("frasi_ambiente", []),
    "non_morto": ("non_morto", False),
    "sensibile_luna": ("sensibile_luna", False),
}

# Audit del 15 dicembre 2026 (ECO-14): campi del bestiario che ogni PNG
# riceve gia' alla nascita con un valore di base (typeclasses/npcs.py,
# typeclasses/living.py), quindi non «mancano» mai. Se un mostro ha
# ancora quel valore di base ma la sua specie ne prevede un altro, il
# valore e' quello della creazione, non una scelta: si corregge. Nel
# database in esercizio 7 ghoul e 2 mummie avevano non_morto = False.
CAMPI_BESTIARIO_CON_BASE = {"non_morto": False, "wimpy_soglia": 0}


_NESSUNA_BASE = object()


def riallinea_mostri_al_bestiario():
    """Aggiunge ai mostri i campi del bestiario che non hanno.

    Analisi del 13 dicembre 2026: confrontando il mondo in esercizio con
    uno ricostruito da zero, 70 mostri su 79 risultavano privi di
    tipo_orrore e sensibile_luna. Erano nati prima che il bestiario
    (world/mostri.py) prevedesse quei campi, e non erano piu' morti da
    allora: il ripopolamento crea mostri nuovi, ma solo al posto di quelli
    uccisi. Nel mondo reale la perdita di sanita' per tipo di orrore e il
    bonus di luna piena dei mostri erano cosi' quasi spenti.

    Come completa_attributi_viventi, aggiunge solo cio' che MANCA e non
    tocca i valori presenti (tranne quelli ancora al valore di base della
    creazione, vedi CAMPI_BESTIARIO_CON_BASE): e' sicura su un mondo in
    piena partita.
    Ritorna {id: [campi aggiunti]}."""
    from evennia.objects.models import ObjectDB
    from world.mostri import BESTIARIO
    toccati = {}
    for mostro in ObjectDB.objects.get_by_attribute(key="bestiario_chiave"):
        dati = BESTIARIO.get(mostro.db.bestiario_chiave)
        if not dati:
            continue
        aggiunti = []
        for attributo, (campo, predefinito) in CAMPI_BESTIARIO.items():
            if mostro.attributes.has(attributo):
                base = CAMPI_BESTIARIO_CON_BASE.get(attributo, _NESSUNA_BASE)
                specie = dati.get(campo, predefinito)
                if base is not _NESSUNA_BASE and mostro.attributes.get(attributo) == base and specie != base:
                    mostro.attributes.add(attributo, specie)
                    aggiunti.append(attributo)
                continue
            valore = dati.get(campo, predefinito)
            if valore is None:
                continue
            mostro.attributes.add(attributo, list(valore) if isinstance(valore, list) else valore)
            aggiunti.append(attributo)
        if aggiunti:
            toccati[mostro.id] = aggiunti
    return toccati


# Audit del 15 dicembre 2026 (ECO-17), decisione dell'utente del 17
# dicembre: i 50 oro iniziali anche ai personaggi nati prima. La dotazione
# alla nascita (typeclasses/characters.py, ORO_INIZIALE) e' in esercizio
# dal reload della terza tornata, il 16 dicembre 2026 alle 17:18 UTC
# (commit e10a6fc, ANALISI_2026-12-15.md § 12): chi e' nato da allora l'ha
# gia' ricevuta, anche se non porta ancora il segno db.oro_iniziale_dato
# (che la creazione mette solo dal 17 dicembre).
from datetime import datetime, timezone

ORO_INIZIALE_ALLA_NASCITA_DAL = datetime(2026, 12, 16, 17, 18, tzinfo=timezone.utc)


def dai_oro_iniziale_mancante():
    """Da' ORO_INIZIALE, una volta sola, a ogni personaggio giocante che non
    l'ha mai ricevuto, e lo segna con db.oro_iniziale_dato. Chi e' nato dopo
    ORO_INIZIALE_ALLA_NASCITA_DAL viene solo segnato. Non crea oggetti;
    idempotente: al secondo giro non trova nessuno. Ritorna
    {"dati": [id], "segnati": [id]}."""
    from evennia.objects.models import ObjectDB
    from typeclasses.characters import ORO_INIZIALE
    esito = {"dati": [], "segnati": []}
    for personaggio in ObjectDB.objects.filter(db_typeclass_path="typeclasses.characters.Character"):
        if personaggio.attributes.get("oro_iniziale_dato"):
            continue
        if personaggio.db_date_created and personaggio.db_date_created >= ORO_INIZIALE_ALLA_NASCITA_DAL:
            esito["segnati"].append(personaggio.id)
        else:
            personaggio.db.gold = (personaggio.db.gold or 0) + ORO_INIZIALE
            esito["dati"].append(personaggio.id)
            if personaggio.sessions.count():
                personaggio.msg(T("Ricevi {oro} oro: la dotazione iniziale che i personaggi nati prima "
                                  "non avevano avuto.",
                                  "You receive {oro} gold: the starting allowance that characters born "
                                  "earlier never got.").format(oro=ORO_INIZIALE))
        personaggio.db.oro_iniziale_dato = True
    return esito


def _esegui(modulo, funzione, descrizione, esito, verboso):
    """Esegue una singola fase, misurando quanti oggetti ha creato.

    Il conteggio e' fatto sul numero di righe in ObjectDB prima e dopo,
    invece che leggendo il valore di ritorno della funzione: i
    costruttori ritornano cose eterogenee (dizionari, liste, tuple,
    None) e interpretarle una per una sarebbe fragile. Il delta sul
    database e' invece uniforme e non mente.

    Un'eccezione in una fase non ferma le altre: viene registrata e si
    prosegue, perche' un mondo costruito all'85% con un errore visibile
    a video e' piu' utile di un mondo costruito al 30% con un traceback.
    """
    prima = ObjectDB.objects.count()
    etichetta = f"{modulo.split('.')[-1]}.{funzione}()"
    try:
        mod = __import__(modulo, fromlist=[funzione])
        getattr(mod, funzione)()
    except Exception as err:
        esito["errori"].append((etichetta, repr(err)))
        if verboso:
            print(f"  !! {etichetta}: {err!r}")
        return
    creati = ObjectDB.objects.count() - prima
    esito["fasi"].append((etichetta, creati, descrizione))
    if verboso:
        segno = f"+{creati}" if creati else "  ="
        print(f"  {segno:>5}  {etichetta:<52} {descrizione}")


def costruisci_mondo(verboso=True):
    """Costruisce (o completa) l'intero mondo di gioco.

    Idempotente: su un mondo gia' costruito non crea nulla e si limita a
    confermare che ogni fase non ha trovato niente da fare. Su un
    database vuoto ricostruisce il mondo da zero.

    Ritorna un dizionario con le fasi eseguite, gli oggetti creati da
    ciascuna e gli eventuali errori.
    """
    esito = {"fasi": [], "errori": [], "oggetti_prima": ObjectDB.objects.count()}

    if verboso:
        print(f"\nOggetti in partenza: {esito['oggetti_prima']}")
        print("\n--- infrastruttura ---")
    for voce in INFRASTRUTTURA:
        _esegui(*voce, esito, verboso)

    if verboso:
        print("\n--- topologia (prima passata) ---")
    for voce in TOPOLOGIA:
        _esegui(*voce, esito, verboso)

    # Seconda passata: chiude i collegamenti che i costruttori delle
    # zone dipendenti hanno dovuto rimandare. Con l'ordine attuale non
    # dovrebbe creare nulla; se crea qualcosa, vuol dire che l'ordine
    # della lista TOPOLOGIA non e' piu' corretto e va rivisto.
    if verboso:
        print("\n--- topologia (seconda passata: collegamenti rimandati) ---")
    recuperi = 0
    for modulo, funzione, descrizione in TOPOLOGIA:
        prima = ObjectDB.objects.count()
        _esegui(modulo, funzione, descrizione, esito, verboso=False)
        recuperi += ObjectDB.objects.count() - prima
    esito["recuperi_seconda_passata"] = recuperi
    if verboso:
        if recuperi:
            print(f"  ATTENZIONE: {recuperi} oggetti creati solo alla seconda "
                  f"passata: l'ordine di TOPOLOGIA andrebbe rivisto.")
        else:
            print("  nulla da recuperare: l'ordine della prima passata e' corretto.")

    if verboso:
        print("\n--- popolamento ---")
    for voce in POPOLAMENTO:
        _esegui(*voce, esito, verboso)

    if verboso:
        print("\n--- lingua inglese ---")
    allinea_lingua(esito, verboso)

    if verboso:
        print("\n--- script globali ---")
    avvia_script_globali(esito, verboso)

    esito["oggetti_dopo"] = ObjectDB.objects.count()
    esito["creati"] = esito["oggetti_dopo"] - esito["oggetti_prima"]

    if verboso:
        print(f"\nOggetti finali: {esito['oggetti_dopo']} "
              f"(creati in questa esecuzione: {esito['creati']})")
        if esito["errori"]:
            print(f"\n{len(esito['errori'])} FASI IN ERRORE:")  # non tradurre
            # le voci sono (etichetta, errore), ma allinea_lingua() aggiunge
            # anche (modulo, "import", errore): si prendono prima e ultima
            for errore in esito["errori"]:
                print(f"  {errore[0]}: {errore[-1]}")  # non tradurre
        else:
            print("Nessun errore.")

    return esito


def elenca_fasi():
    """Elenca le fasi nell'ordine in cui verrebbero eseguite, senza
    eseguirle. Utile per rivedere l'ordine senza toccare il mondo."""
    righe = []  # testi nella lingua attiva: la lista va a chi ha dato il comando
    for titolo, gruppo in ((T("infrastruttura", "infrastructure"), INFRASTRUTTURA),
                           (T("topologia", "topology"), TOPOLOGIA),
                           (T("popolamento", "population"), POPOLAMENTO),
                           (T("script globali", "global scripts"), SCRIPT_GLOBALI)):
        righe.append(f"--- {titolo} ---")
        for modulo, funzione, descrizione in gruppo:
            righe.append(f"  {modulo.split('.')[-1]}.{funzione}()  -  {descrizione}")
    return righe
