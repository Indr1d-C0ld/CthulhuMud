"""
Le regolazioni: costanti di gioco modificabili dal pannello di regia.

Ogni voce indica il modulo e il nome della costante. Il valore scelto
dall'amministratore si salva in ServerConfig (chiave
"regia_regolazioni", un dizionario {chiave: valore}) e si applica
SOVRASCRIVENDO la costante nel suo modulo, all'avvio del server e a ogni
cambio. Il predefinito e' il valore scritto nel codice, letto prima di
qualunque sovrascrittura.

Funziona solo se il codice di gioco legge la costante dal modulo al
momento dell'uso. Per ogni costante qui sotto e' stato controllato che
nessun modulo la importi per valore a livello di modulo
(`from world.x import COSTANTE` in cima al file fisserebbe il valore
all'import). Le due importazioni dentro una funzione che esistono
(typeclasses/living.py per PROBABILITA_INTERRUZIONE_COMBATTIMENTO,
world/combat.py per BONUS_DANNO_LUNA_PIENA) vengono eseguite a ogni
chiamata, quindi leggono gia' il valore attuale.

Se si aggiunge una voce: stesso controllo con grep prima di farlo.

Tipi: "int", "float", "bool", "percento" (un intero da 0 a 100 che e'
una percentuale). Le probabilita' scritte nel codice come frazione
(0.25) restano "float" fra 0 e 1, e la descrizione lo dice.
"""

import importlib
import math

# Testi solo per il pannello dell'amministratore: in italiano.

CHIAVE_SERVERCONFIG = "regia_regolazioni"

# (chiave = nome della costante, modulo, gruppo, nome, descrizione, tipo, min, max)
_VOCI = [
    # ---------------------------------------------------------- esperienza
    ("MOLTIPLICATORE_XP", "world.esperienza", "Esperienza",
     "Moltiplicatore globale dell'esperienza",  # non tradurre
     "Moltiplica tutta l'esperienza guadagnata (uccisioni e dibattiti). 1 = normale, "  # non tradurre
     "2 = doppia (per un fine settimana di eventi), 0,5 = dimezzata.",  # non tradurre
     "float", 0.1, 10.0),
    ("XP_BASE_PER_LIVELLO", "world.esperienza", "Esperienza",
     "XP base per livello",  # non tradurre
     "Esperienza necessaria per salire dal livello n al successivo: questo valore per (n + 1). "  # non tradurre
     "Piu' alto = si sale piu' lentamente.",  # non tradurre
     "int", 10, 10000),
    ("XP_PERSA_PER_MORTE", "world.esperienza", "Esperienza",
     "XP persa a ogni morte",  # non tradurre
     "Esperienza tolta a ogni morte, oltre la soglia di livello qui sotto. Se non basta "  # non tradurre
     "l'esperienza accumulata, il personaggio perde un livello.",  # non tradurre
     "int", 0, 100000),
    ("SOGLIA_LIVELLO_PERDITA_MORTE", "world.esperienza", "Esperienza",
     "Livello da cui la morte costa esperienza",  # non tradurre
     "Sotto questo livello (della professione attiva) morire non fa perdere esperienza.",  # non tradurre
     "int", 0, 1000),
    ("TRAINS_PER_LIVELLO", "world.esperienza", "Esperienza",
     "Train per livello",  # non tradurre
     "Sessioni di allenamento (TRAIN) guadagnate a ogni nuovo livello.",  # non tradurre
     "int", 0, 20),
    ("XP_PERSA_PER_FUGA", "world.combat", "Esperienza",
     "XP persa fuggendo",  # non tradurre
     "Esperienza tolta a chi fugge da un combattimento (FLEE).",  # non tradurre
     "int", 0, 1000),
    # -------------------------------------------------------------- mostri
    ("PROBABILITA_MOVIMENTO", "world.mostri_movimento", "Mostri",
     "Probabilita' che un mostro si sposti",  # non tradurre
     "A ogni giro dello script dei mostri, probabilita' che ciascun mostro vagante cambi "  # non tradurre
     "stanza (frazione: 0,25 = 25%).",  # non tradurre
     "float", 0.0, 1.0),
    ("PROBABILITA_FRASE_AMBIENTE", "world.mostri_movimento", "Mostri",
     "Probabilita' di una frase d'ambiente",  # non tradurre
     "A ogni giro, probabilita' che un mostro con giocatori vicini dica o faccia qualcosa "  # non tradurre
     "di ambientazione (frazione: 0,15 = 15%).",  # non tradurre
     "float", 0.0, 1.0),
    ("MARGINE_AGGRESSIONE", "world.mostri", "Mostri",
     "Margine di aggressione",  # non tradurre
     "Un mostro aggressivo attacca a vista solo i personaggi di livello non superiore al "  # non tradurre
     "suo piu' questo margine. Piu' alto = i mostri attaccano anche personaggi piu' forti.",  # non tradurre
     "int", -50, 500),
    ("BONUS_DANNO_LUNA_PIENA", "world.mostri", "Mostri",
     "Danno in piu' con la luna piena",  # non tradurre
     "Danno aggiunto a ogni colpo dei mostri sensibili alla luna quando la luna e' piena.",  # non tradurre
     "int", 0, 100),
    ("INTERVALLO_ZONA_VUOTA", "world.repop", "Mostri",
     "Ripopolamento di una zona vuota (secondi)",  # non tradurre
     "Ogni quanti secondi si ripopolano i mostri di una zona dove non c'e' nessun giocatore.",  # non tradurre
     "int", 30, 86400),
    ("INTERVALLO_ZONA_OCCUPATA", "world.repop", "Mostri",
     "Ripopolamento di una zona abitata (secondi)",  # non tradurre
     "Ogni quanti secondi si ripopolano i mostri di una zona dove ci sono giocatori.",  # non tradurre
     "int", 30, 86400),
    # ------------------------------------------------- invasione del sabato
    ("INVASIONI_ATTIVE", "world.invasione", "Invasione del sabato",  # non tradurre
     "Invasioni del sabato",  # non tradurre
     "Se vero, ogni sabato sera ne comincia una da sola. INVADE funziona comunque.",  # non tradurre
     "bool", None, None),
    ("ORA_INVASIONE", "world.invasione", "Invasione del sabato",  # non tradurre
     "Ora d'inizio",  # non tradurre
     "L'ora italiana in cui comincia, il sabato.",  # non tradurre
     "int", 8, 23),
    ("DURATA_MINUTI", "world.invasione", "Invasione del sabato",  # non tradurre
     "Durata massima in minuti",  # non tradurre
     "Dopo questo tempo le creature se ne vanno, senza premi e senza danni. Vale dalla prossima.",  # non tradurre
     "int", 15, 240),
    ("CREATURE_PER_ONDATA", "world.invasione", "Invasione del sabato",  # non tradurre
     "Creature per ondata",  # non tradurre
     "Quante per un giocatore solo; ogni giocatore in piu' nell'area ne porta altre due.",  # non tradurre
     "int", 1, 10),
    # ------------------------------------------------------------------ PK
    ("LIVELLO_NEWBIE_MIN", "world.pk", "PK e taglie",  # non tradurre
     "Livello minimo da novizio",  # non tradurre
     "Primo livello in cui un personaggio conta come novizio: protetto dal PK, e non puo' "  # non tradurre
     "aggredire altri giocatori. Decisione del 16 dicembre 2026: 0 (prima 3).",  # non tradurre
     "int", 0, 1000),
    ("LIVELLO_NEWBIE_MAX", "world.pk", "PK e taglie",  # non tradurre
     "Livello massimo da novizio",  # non tradurre
     "Ultimo livello in cui un personaggio conta come novizio (protetto dal PK).",  # non tradurre
     "int", 0, 1000),
    ("DURATA_MISSIONE_SECONDI", "world.pk", "PK e taglie",  # non tradurre
     "Durata di una missione (secondi)",  # non tradurre
     "Tempo per completare una missione della Gilda delle Taglie.",  # non tradurre
     "int", 60, 86400),
    ("COOLDOWN_COMPLETAMENTO_SECONDI", "world.pk", "PK e taglie",  # non tradurre
     "Attesa dopo una missione completata (secondi)",  # non tradurre
     "Dopo aver completato una missione, quanto aspettare prima di chiederne un'altra.",  # non tradurre
     "int", 0, 86400),
    ("COOLDOWN_NESSUNA_MISSIONE_SECONDI", "world.pk", "PK e taglie",  # non tradurre
     "Attesa se non ci sono missioni (secondi)",  # non tradurre
     "Quanto aspettare quando l'ufficio risponde che non ci sono missioni disponibili.",  # non tradurre
     "int", 0, 86400),
    ("COOLDOWN_MISSIONE_SCADUTA_SECONDI", "world.pk", "PK e taglie",  # non tradurre
     "Attesa dopo una missione scaduta (secondi)",  # non tradurre
     "Quanto aspettare dopo aver lasciato scadere una missione.",  # non tradurre
     "int", 0, 86400),
    ("PROBABILITA_NESSUNA_MISSIONE", "world.pk", "PK e taglie",  # non tradurre
     "Probabilita' che non ci siano missioni",  # non tradurre
     "Percentuale di richieste di missione a cui l'ufficio risponde che non c'e' nulla.",  # non tradurre
     "percento", 0, 100),
    # ------------------------------------------------------- combattimento
    # Audit del 15 dicembre 2026 (CMB-9, decisione del 17 dicembre 2026)
    ("TEMPO_DI_GRAZIA_SECONDI", "world.grazia", "Combattimento",
     "Tempo di grazia alla caduta della linea (secondi)",  # non tradurre
     "Se a un giocatore che combatte cade la connessione, il personaggio resta nella stanza e "  # non tradurre
     "continua a battersi per questi secondi; chi si ricollega in tempo lo riprende con IC. "  # non tradurre
     "0 = esce subito (la caduta della linea torna a essere una fuga). Vale per le cadute "  # non tradurre
     "successive al cambio.",  # non tradurre
     "int", 0, 300),
    # --------------------------------------------------------------- mondo
    ("LIVELLO_PRIMI_PASSI", "world.mostri", "Mondo",
     "Protezione dei primi passi (livello)",  # non tradurre
     "Sotto questo livello i mostri non attaccano per primi; se vengono attaccati si difendono. "  # non tradurre
     "0 = nessuna protezione.",  # non tradurre
     "int", 0, 20),
    # Decisione dell'utente del 22 dicembre 2026 (CMB-31)
    ("SECONDI_PORTA_CHIUSA", "world.porte", "Mondo",
     "Riapertura delle porte chiuse (secondi)",  # non tradurre
     "Dopo quanti secondi una porta chiusa da un giocatore si riapre da sola. Vale per le "  # non tradurre
     "porte chiuse dopo il cambio.",  # non tradurre
     "int", 10, 3600),
    # --------------------------------------------------------------- magia
    ("TEMPO_LANCIO_SECONDI", "world.magic", "Magia",
     "Tempo di lancio (secondi)",  # non tradurre
     "Secondi fra l'inizio del lancio di un incantesimo e il suo effetto.",  # non tradurre
     "int", 0, 30),
    ("PROBABILITA_INTERRUZIONE_COMBATTIMENTO", "world.magic", "Magia",
     "Interruzione del lancio in combattimento",  # non tradurre
     "Percentuale di probabilita' che un colpo subito interrompa un incantesimo in corso.",  # non tradurre
     "percento", 0, 100),
    # -------------------------------------------------------------- sanita'
    ("SOGLIA_ERRATICO", "world.sanita", "Sanita'",
     "Soglia delle azioni erratiche",  # non tradurre
     "Sotto questa sanita' il personaggio rischia azioni erratiche (follia).",  # non tradurre
     "int", 0, 1000),
    ("SOGLIA_GRAVE", "world.sanita", "Sanita'",
     "Soglia della follia grave",  # non tradurre
     "Sotto questa sanita' il rischio di azioni erratiche raddoppia.",  # non tradurre
     "int", 0, 1000),
    ("PROBABILITA_ALLUCINAZIONE", "world.allucinazioni", "Sanita'",
     "Probabilita' di un'allucinazione",  # non tradurre
     "Ogni minuto, sotto la soglia delle azioni erratiche. 0 = mai.",  # non tradurre
     "percento", 0, 100),
    ("PROBABILITA_ALLUCINAZIONE_GRAVE", "world.allucinazioni", "Sanita'",
     "Probabilita' di un'allucinazione, follia grave",  # non tradurre
     "Ogni minuto, sotto la soglia grave. 0 = mai.",  # non tradurre
     "percento", 0, 100),
    # ------------------------------------------------------------ economia
    ("TASSO_INTERESSE", "world.banca", "Economia",
     "Interesse bancario",  # non tradurre
     "Interesse pagato sui depositi a ogni scadenza dello script della banca "  # non tradurre
     "(frazione: 0,01 = 1%).",  # non tradurre
     "float", 0.0, 0.5),
    # Decisioni del 16 dicembre 2026 (audit, ECO-17 ed ECO-18): rivedibili da qui
    ("INTERESSE_MASSIMO_GIORNALIERO", "world.banca", "Economia",
     "Interesse massimo al giorno",  # non tradurre
     "Tetto, in oro, dell'interesse di ogni accredito giornaliero (0 = nessun interesse).",  # non tradurre
     "int", 0, 1000000),
    ("GIORNI_INATTIVITA_SENZA_INTERESSI", "world.banca", "Economia",
     "Giorni di assenza senza interessi",  # non tradurre
     "Chi non entra nel gioco da piu' di tanti giorni non matura interessi.",  # non tradurre
     "int", 1, 3650),
    ("ORO_INIZIALE", "typeclasses.characters", "Economia",
     "Oro iniziale",  # non tradurre
     "Oro di un personaggio appena creato. Vale per i personaggi creati dopo il cambio.",  # non tradurre
     "int", 0, 100000),
    ("ORO_MOSTRO_MIN_PER_LIVELLO", "world.mostri", "Economia",
     "Oro dei mostri: minimo per livello",  # non tradurre
     "Oro minimo lasciato da un mostro ucciso, per ogni suo livello (0 e 0 = i mostri non lasciano oro).",  # non tradurre
     "int", 0, 1000),
    ("ORO_MOSTRO_MAX_PER_LIVELLO", "world.mostri", "Economia",
     "Oro dei mostri: massimo per livello",  # non tradurre
     "Oro massimo lasciato da un mostro ucciso, per ogni suo livello.",  # non tradurre
     "int", 0, 1000),
    ("COSTO_RIPARAZIONE_PER_PUNTO", "world.equipment", "Economia",
     "Riparazione: oro per punto",  # non tradurre
     "Oro chiesto dai riparatori per ogni punto di condizione recuperato.",  # non tradurre
     "int", 0, 1000),
    ("COSTO_FORGE", "world.forgiatura", "Economia",
     "Forgiatura: movimento",  # non tradurre
     "Punti movimento spesi per forgiare un oggetto (FORGE).",  # non tradurre
     "int", 0, 5000),
    ("COSTO_FIX", "world.forgiatura", "Economia",
     "Riparazione alla forgia: movimento",  # non tradurre
     "Punti movimento spesi per riparare un oggetto da se' (FIX).",  # non tradurre
     "int", 0, 5000),
    ("COSTO_REFIT", "world.forgiatura", "Economia",
     "Adattamento: movimento",  # non tradurre
     "Punti movimento spesi per adattare un oggetto (REFIT).",  # non tradurre
     "int", 0, 5000),
    ("COSTO_GUNSMITH", "world.munizioni", "Economia",
     "Armaiolo, arma: movimento",  # non tradurre
     "Punti movimento spesi per fabbricare un'arma da fuoco (GUNSMITH).",  # non tradurre
     "int", 0, 5000),
    ("COSTO_GUNSMITH_AMMO", "world.munizioni", "Economia",
     "Armaiolo, munizioni: movimento",  # non tradurre
     "Punti movimento spesi per fabbricare un caricatore.",  # non tradurre
     "int", 0, 5000),
    # ----------------------------------------------------- equipaggiamento
    ("LIVELLO_MASSIMO_RELATIVO", "world.equipment", "Equipaggiamento",
     "Livello degli oggetti utilizzabili",  # non tradurre
     "Si possono usare oggetti fino a questo numero di livelli sopra il proprio.",  # non tradurre
     "int", 0, 1000),
    # -------------------------------------------------------------- remort
    ("LIVELLO_PRIMO_REMORT", "world.remort", "Remort",
     "Livello per il primo remort",  # non tradurre
     "Livello della professione attiva richiesto per il primo remort.",  # non tradurre
     "int", 1, 10000),
    ("LIVELLO_REMORT_SUCCESSIVO", "world.remort", "Remort",
     "Livello per i remort successivi",  # non tradurre
     "Livello richiesto dal secondo remort in poi.",  # non tradurre
     "int", 1, 10000),
    ("LIVELLO_DOPO_REMORT", "world.remort", "Remort",
     "Livello dopo il remort",  # non tradurre
     "Livello da cui riparte la professione attiva dopo un remort.",  # non tradurre
     "int", 0, 1000),
    ("PROBABILITA_PERDITA_SKILL", "world.remort", "Remort",
     "Skill intaccate dal remort",  # non tradurre
     "Percentuale di probabilita', per ogni skill, di perdere qualche punto al remort.",  # non tradurre
     "percento", 0, 100),
    # --------------------------------------------------- chat prima del login
    ("LUNGHEZZA_MASSIMA", "world.chat_pre_login", "Chat prima del login",  # non tradurre
     "Lunghezza massima di un messaggio",  # non tradurre
     "Caratteri al massimo per un messaggio della chat della schermata di login.",  # non tradurre
     "int", 10, 2000),
    ("INTERVALLO_MINIMO_SECONDI", "world.chat_pre_login", "Chat prima del login",  # non tradurre
     "Pausa minima fra due messaggi (secondi)",  # non tradurre
     "Secondi da aspettare fra un messaggio e il successivo nella chat prima del login.",  # non tradurre
     "int", 0, 300),
    ("MESSAGGI_PER_MINUTO", "world.chat_pre_login", "Chat prima del login",  # non tradurre
     "Messaggi al minuto",  # non tradurre
     "Messaggi al massimo in un minuto per la stessa connessione, prima del login.",  # non tradurre
     "int", 1, 120),
    # ------------------------------------------------------- sopravvivenza
    ("DURATA_DECADIMENTO_MINUTI", "world.combat", "Sopravvivenza",
     "Durata dei cadaveri (minuti)",  # non tradurre
     "Minuti reali prima che un cadavere si dissolva. Vale per i cadaveri creati dopo "  # non tradurre
     "il cambio.",  # non tradurre
     "int", 1, 1440),
    ("AUMENTO_PER_TICK", "world.sopravvivenza", "Sopravvivenza",
     "Fame e sete per giro",  # non tradurre
     "Quanto salgono fame e sete a ogni giro dello script della sopravvivenza (0 = mai).",  # non tradurre
     "int", 0, 100),
    # Decisione del 16 dicembre 2026 (audit, CMB-20): rivedibile da qui
    ("FAME_SETE_FERMANO_RIGENERAZIONE_HP", "world.sopravvivenza", "Sopravvivenza",
     "Fame e sete possono uccidere",  # non tradurre
     "Se vero, oltre la soglia critica di fame o sete i punti ferita non si rigenerano: chi "  # non tradurre
     "non mangia ne' beve per ore muore, come nella fonte. Se falso restano solo le penalita'.",  # non tradurre
     "bool", None, None),
]

VOCI = [
    {"chiave": c, "modulo": m, "gruppo": g, "nome": n, "descrizione": d, "tipo": t, "min": lo, "max": hi}
    for c, m, g, n, d, t, lo, hi in _VOCI
]
PER_CHIAVE = {v["chiave"]: v for v in VOCI}

_predefiniti = {}


def _modulo(voce):
    return importlib.import_module(voce["modulo"])


def _cattura_predefiniti():
    """Legge una volta sola i valori scritti nel codice, prima che una
    sovrascrittura li cambi."""
    if _predefiniti:
        return
    for voce in VOCI:
        try:
            _predefiniti[voce["chiave"]] = getattr(_modulo(voce), voce["chiave"])
        except Exception:
            _predefiniti[voce["chiave"]] = None


def _salvate():
    from evennia.server.models import ServerConfig

    valori = ServerConfig.objects.conf(CHIAVE_SERVERCONFIG, default=None)
    return dict(valori) if valori else {}


def _salva(valori):
    from evennia.server.models import ServerConfig

    ServerConfig.objects.conf(CHIAVE_SERVERCONFIG, dict(valori))


def converti(voce, valore):
    """Controlla e converte un valore secondo il tipo e i limiti della
    voce. Solleva ValueError con un messaggio per l'amministratore."""
    tipo = voce["tipo"]
    if tipo == "bool":
        if isinstance(valore, bool):
            return valore
        if isinstance(valore, str) and valore.strip().lower() in ("true", "1", "si", "sì", "vero"):
            return True
        if isinstance(valore, str) and valore.strip().lower() in ("false", "0", "no", "falso"):
            return False
        if isinstance(valore, (int, float)):
            return bool(valore)
        raise ValueError("valore non valido: serve vero o falso")  # non tradurre
    if isinstance(valore, bool):
        raise ValueError("valore non valido: serve un numero")  # non tradurre
    try:
        if isinstance(valore, str):
            valore = valore.strip().replace(",", ".")
        numero = float(valore)
    except (TypeError, ValueError, OverflowError):
        raise ValueError("valore non valido: serve un numero")  # non tradurre
    # Audit del 15 dicembre 2026 (REG-5): "nan" passava i controlli di
    # minimo e massimo (ogni confronto con NaN e' falso), restava salvato e
    # rompeva ogni guadagno di esperienza; "inf" su un intero dava un errore
    # interno. Ora solo numeri finiti; un NaN gia' salvato viene scartato
    # da applica_tutte, che passa di qui.
    if not math.isfinite(numero):
        raise ValueError("valore non valido: serve un numero finito")  # non tradurre
    if tipo in ("int", "percento"):
        if numero != int(numero):
            raise ValueError("valore non valido: serve un numero intero")  # non tradurre
        numero = int(numero)
    if voce["min"] is not None and numero < voce["min"]:
        raise ValueError(f"valore troppo basso: il minimo e' {voce['min']}")  # non tradurre
    if voce["max"] is not None and numero > voce["max"]:
        raise ValueError(f"valore troppo alto: il massimo e' {voce['max']}")  # non tradurre
    return numero


def _applica(voce, valore):
    setattr(_modulo(voce), voce["chiave"], valore)


def applica_tutte():
    """All'avvio: applica le regolazioni salvate. Una voce non valida
    (per esempio una costante tolta dal codice) si salta."""
    _cattura_predefiniti()
    applicate = 0
    for chiave, valore in _salvate().items():
        voce = PER_CHIAVE.get(chiave)
        if not voce:
            continue
        try:
            _applica(voce, converti(voce, valore))
            applicate += 1
        except Exception:
            continue
    return applicate


def elenco():
    _cattura_predefiniti()
    risultato = []
    for voce in VOCI:
        try:
            valore = getattr(_modulo(voce), voce["chiave"])
        except Exception:
            valore = None
        risultato.append({
            "chiave": voce["chiave"], "gruppo": voce["gruppo"], "nome": voce["nome"],
            "descrizione": voce["descrizione"], "tipo": voce["tipo"],
            "min": voce["min"], "max": voce["max"],
            "predefinito": _predefiniti.get(voce["chiave"]), "valore": valore,
            "modulo": voce["modulo"],
        })
    return risultato


def imposta(chiave, valore):
    """Cambia una regolazione, la salva e la applica subito.
    Ritorna (valore_precedente, valore_nuovo)."""
    _cattura_predefiniti()
    voce = PER_CHIAVE.get(chiave)
    if not voce:
        raise KeyError(chiave)
    nuovo = converti(voce, valore)
    precedente = getattr(_modulo(voce), chiave)
    valori = _salvate()
    if nuovo == _predefiniti.get(chiave):
        valori.pop(chiave, None)
    else:
        valori[chiave] = nuovo
    _salva(valori)
    _applica(voce, nuovo)
    return precedente, nuovo


def ripristina(chiave):
    """Torna al valore scritto nel codice. Ritorna (precedente, predefinito)."""
    _cattura_predefiniti()
    voce = PER_CHIAVE.get(chiave)
    if not voce:
        raise KeyError(chiave)
    precedente = getattr(_modulo(voce), chiave)
    valori = _salvate()
    valori.pop(chiave, None)
    _salva(valori)
    predefinito = _predefiniti.get(chiave)
    _applica(voce, predefinito)
    return precedente, predefinito
