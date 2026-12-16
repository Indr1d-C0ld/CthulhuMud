"""
Stanze di partenza per le professioni newbie (RECALL / RESPAWN / MORGUE).

Placeholder minimi: non sono ancora l'area completa (quella arrivera' in
una fase successiva di building, fedele ai 73 edifici di Arkham catalogati
nel Dossier Miskatonic), ma bastano a rendere la creazione del personaggio
completamente funzionante, con le tre stanze previste dal design originale.

Ogni stanza viene taggata con category="start_room" e uno dei tre ruoli
("recall", "respawn", "morgue") cosi' da poterla ritrovare da codice senza
dipendere dal suo dbref. Quando RECALL e RESPAWN coincidono (come
nell'originale, per diversi hub), viene creata una sola stanza con
entrambi i tag.
"""

from evennia.utils import create, search

from world.lingua import DIREZIONI, T, imposta_bilingue, imposta_inglese

# hub -> {ruolo: (nome, descrizione)}, in italiano e in inglese (i nomi
# inglesi sono quelli originali, da info_newbieprofs della fonte)
# se recall e respawn condividono la stessa voce di dizionario (stesso nome),
# viene creata una sola stanza con entrambi i tag.
HUBS = {
    "arkham_miskatonic": {
        "recall": (
            T("Universita' Miskatonic - Sala Comune", "Miskatonic University - Common Room"),
            T("Poltrone di pelle consunta e scaffali di libri di testo riempiono "
              "questa sala comune per studenti, nel cuore della Miskatonic "
              "University di Arkham. E' qui che molte carriere accademiche, e "
              "non solo, hanno inizio.",
              "Worn leather armchairs and shelves of textbooks fill this "
              "student common room, at the heart of Miskatonic University in "
              "Arkham. It is here that many careers, academic and otherwise, "
              "begin."),
        ),
        "respawn": (
            T("Universita' Miskatonic - Infermeria", "Miskatonic University - Infirmary"),
            T("L'infermeria del campus, con letti ordinati e un forte odore di "
              "disinfettante. Chi ci si risveglia sa di essere sopravvissuto "
              "a qualcosa di brutto.",
              "The campus infirmary, with neatly made beds and a strong smell "
              "of disinfectant. Whoever wakes up here knows they have "
              "survived something bad."),
        ),
        "morgue": (
            T("Mortis & Carver, Impresa di Pompe Funebri", "Mortis & Carver, Undertakers"),
            T("Un'elegante impresa di pompe funebri nel centro di Arkham, dove "
              "finiscono - insieme a tutti i loro averi - i corpi di chi non "
              "e' stato altrettanto fortunato.",
              "An elegant funeral parlor in the center of Arkham, where the "
              "bodies of those who were not so lucky end up - together with "
              "all their belongings."),
        ),
    },
    "yhanthlei": {
        "recall": (
            T("Il Nido dei Profondi", "Nest of the Deep Ones"),
            T("Una vasta caverna sommersa, le cui pareti pulsano di una debole "
              "bioluminescenza verdastra. E' il cuore pulsante di Y'ha-nthlei.",
              "A vast submerged cavern whose walls pulse with a faint greenish bioluminescence. It is the beating heart of Y'ha-nthlei."),
        ),
        "respawn": (
            T("Infermeria di Y'ha-nthlei", "Y'ha-nthlei Infirmary"),
            T("Una sacca d'aria naturale nella roccia sommersa, adattata a "
              "infermeria per i Profondi feriti.",
              "A natural air pocket in the submerged rock, turned into an "
              "infirmary for wounded Deep Ones."),
        ),
        "morgue": (
            T("Obitorio di Y'ha-nthlei", "Y'ha-nthlei Morgue"),
            T("Una fredda camera di roccia dove i corpi vengono lasciati prima "
              "di essere restituiti al mare, o a Padre Dagon.",
              "A cold chamber of rock where the bodies are laid before being "
              "returned to the sea, or to Father Dagon."),
        ),
    },
    "migo_mothership": {
        "recall": (
            T("Corridoio della Nave Madre Mi-Go", "Corridor of the Mi-Go Mothership"),
            T("Un corridoio organico dalle pareti fungine, illuminato da una "
              "luce fredda e innaturale. Il ronzio di macchinari incomprensibili "
              "riempie l'aria.",
              "An organic corridor with fungoid walls, lit by a cold and "
              "unnatural light. The hum of incomprehensible machinery fills "
              "the air."),
        ),
        "respawn": (
            T("Corridoio della Nave Madre Mi-Go", "Corridor of the Mi-Go Mothership"),
            T("Un corridoio organico dalle pareti fungine, illuminato da una "
              "luce fredda e innaturale. Il ronzio di macchinari incomprensibili "
              "riempie l'aria.",
              "An organic corridor with fungoid walls, lit by a cold and "
              "unnatural light. The hum of incomprehensible machinery fills "
              "the air."),
        ),
        "morgue": (
            T("Impianto di Riciclaggio", "Recycling Plant"),
            T("Qui i Mi-Go riducono a componenti utili cio' che resta di chi "
              "non sopravvive. Meglio non indugiare a guardare troppo da vicino.",
              "Here the Mi-Go reduce what remains of those who do not survive "
              "to useful components. Better not to linger looking too "
              "closely."),
        ),
    },
    "yuggoth_training": {
        "recall": (
            T("Struttura di Addestramento Primario", "Primary Training Facility"),
            T("Un'ampia sala su Yuggoth dove i giovani Mi-Go vengono istruiti "
              "nelle scienze e nella chirurgia. Strumenti dalla funzione "
              "incerta sono allineati lungo le pareti.",
              "A spacious hall on Yuggoth where young Mi-Go are instructed in "
              "the sciences and in surgery. Instruments of uncertain purpose "
              "are lined up along the walls."),
        ),
        "respawn": (
            T("Struttura di Addestramento Primario", "Primary Training Facility"),
            T("Un'ampia sala su Yuggoth dove i giovani Mi-Go vengono istruiti "
              "nelle scienze e nella chirurgia. Strumenti dalla funzione "
              "incerta sono allineati lungo le pareti.",
              "A spacious hall on Yuggoth where young Mi-Go are instructed in "
              "the sciences and in surgery. Instruments of uncertain purpose "
              "are lined up along the walls."),
        ),
        "morgue": (
            T("Camera Medica del Centro di Addestramento", "Training Center Medical Chamber"),
            T("Una camera asettica dove vengono portati gli studenti feriti "
              "durante gli esperimenti - e, talvolta, i loro resti.",
              "An aseptic chamber where students wounded during experiments "
              "are brought - and, at times, their remains."),
        ),
    },
    "ulthar_temple": {
        "recall": (
            T("Tempio di Ulthar - La Fontana", "Temple of Ulthar - The Fountain"),
            T("Una fontana di pietra bianca zampilla al centro del cortile del "
              "tempio, circondata - come vuole la legge di Ulthar - da gatti "
              "che sonnecchiano al sole delle Dreamlands.",
              "A fountain of white stone splashes in the middle of the temple "
              "courtyard, surrounded - as the law of Ulthar would have it - "
              "by cats dozing in the sun of the Dreamlands."),
        ),
        "respawn": (
            T("Tempio di Ulthar - La Fontana", "Temple of Ulthar - The Fountain"),
            T("Una fontana di pietra bianca zampilla al centro del cortile del "
              "tempio, circondata - come vuole la legge di Ulthar - da gatti "
              "che sonnecchiano al sole delle Dreamlands.",
              "A fountain of white stone splashes in the middle of the temple "
              "courtyard, surrounded - as the law of Ulthar would have it - "
              "by cats dozing in the sun of the Dreamlands."),
        ),
        "morgue": (
            T("Tempio di Ulthar - Obitorio", "Temple of Ulthar - Morgue"),
            T("Una piccola cripta sotto il tempio, dove i sacerdoti vegliano "
              "i caduti prima che i loro sogni si dissolvano per sempre.",
              "A small crypt beneath the temple, where the priests keep vigil "
              "over the fallen before their dreams dissolve forever."),
        ),
    },
    "dylath_reformatory": {
        "recall": (
            T("Dylath-Leen - Riformatorio Minorile", "Dylath-Leen - Youth Reformatory"),
            T("Un edificio di basalto nero, uno dei tanti che caratterizzano "
              "l'architettura inquietante di Dylath-Leen. Qui vengono rinchiusi "
              "i giovani discoli della citta' onirica.",
              "A building of black basalt, one of the many that give Dylath-Leen its unsettling architecture. Here the young delinquents of the dream city are locked away."),
        ),
        "respawn": (
            T("Riformatorio - Infermeria", "Reformatory Sick Ward"),
            T("Una stanza spoglia con brande di ferro, dove i ragazzi feriti "
              "vengono lasciati a riprendersi.",
              "A bare room with iron cots, where wounded boys are left to "
              "recover."),
        ),
        "morgue": (
            T("Riformatorio - Camera Mortuaria", "Reformatory Embalming Chamber"),
            T("Una cella fredda in fondo al corridoio, di cui nessuno parla "
              "volentieri.",
              "A cold cell at the end of the corridor, which nobody likes to "
              "talk about."),
        ),
    },
    "zoog_village": {
        "recall": (
            T("Sotto le Radici", "Beneath the Roots"),
            T("Un cunicolo accogliente scavato tra le enormi radici di un "
              "albero del Bosco Incantato, cuore del villaggio degli Zoog.",
              "A cozy burrow dug among the enormous roots of a tree of the "
              "Enchanted Wood, the heart of the Zoog village."),
        ),
        "respawn": (
            T("La Radura Aperta", "Open Glade"),
            T("Una radura soleggiata nel folto del Bosco Incantato, dove gli "
              "Zoog feriti vengono portati a riprendersi tra risate nervose.",
              "A sunny glade deep in the Enchanted Wood, where wounded Zoogs "
              "are brought to recover amid nervous laughter."),
        ),
        "morgue": (
            T("Sulla Cima del Ceppo", "Atop the Tree Stump"),
            T("La cima piatta di un enorme ceppo cavo, usata dagli Zoog come "
              "luogo - poco cerimonioso - per i loro morti.",
              "The flat top of a huge hollow stump, used by the Zoogs as a "
              "place - with little ceremony - for their dead."),
        ),
    },
    "yithian_library": {
        "recall": (
            T("Centro del Giardino a Cupola", "Center of the Domed Garden"),
            T("Un giardino coperto da un'immensa cupola trasparente, nel cuore "
              "della Grande Biblioteca Yithiana. File infinite di scaffali si "
              "perdono all'orizzonte artificiale.",
              "A garden covered by an immense transparent dome, at the heart "
              "of the Great Library of the Yithians. Endless rows of shelves "
              "vanish toward the artificial horizon."),
        ),
        "respawn": (
            T("Centro del Giardino a Cupola", "Center of the Domed Garden"),
            T("Un giardino coperto da un'immensa cupola trasparente, nel cuore "
              "della Grande Biblioteca Yithiana. File infinite di scaffali si "
              "perdono all'orizzonte artificiale.",
              "A garden covered by an immense transparent dome, at the heart "
              "of the Great Library of the Yithians. Endless rows of shelves "
              "vanish toward the artificial horizon."),
        ),
        "morgue": (
            T("Infermeria della Grande Biblioteca", "Great Library Infirmary"),
            T("Una sala di cura Yithiana, dove corpi - propri o presi in "
              "prestito - vengono lasciati quando non rispondono piu'.",
              "A Yithian healing hall, where bodies - their own or borrowed - "
              "are left when they no longer respond."),
        ),
    },
}

TAG_CATEGORY = "start_room"


def _allinea_stanza(room, nome, descrizione):
    """Nome e descrizione inglesi di una stanza degli hub (idempotente)."""
    imposta_bilingue(room, "desc", descrizione)
    imposta_inglese(room, nome=nome.per("en"))


def _get_or_create_room(nome, descrizione, tag_key):
    """Trova la stanza gia' taggata con tag_key, o la crea. In tutti e
    due i casi le da' nome e descrizione inglesi."""
    existing = search.search_tag(tag_key, category=TAG_CATEGORY)
    if existing:
        _allinea_stanza(existing[0], nome, descrizione)
        return existing[0]
    room = create.create_object("typeclasses.rooms.Room", key=nome.per("it"))
    room.tags.add(tag_key, category=TAG_CATEGORY)
    _allinea_stanza(room, nome, descrizione)
    return room


def crea_stanze_newbie():
    """
    Crea (se non esistono gia') tutte le stanze di RECALL/RESPAWN/MORGUE
    degli 8 hub newbie. Idempotente: si puo' rilanciare senza duplicare nulla.

    Ritorna un dizionario {hub_id: {"recall": Room, "respawn": Room, "morgue": Room}}.
    """
    risultato = {}
    for hub_id, ruoli in HUBS.items():
        nome_recall, desc_recall = ruoli["recall"]
        nome_respawn, desc_respawn = ruoli["respawn"]
        nome_morgue, desc_morgue = ruoli["morgue"]

        recall_tag = f"{hub_id}_recall"
        respawn_tag = f"{hub_id}_respawn"
        morgue_tag = f"{hub_id}_morgue"

        if nome_recall == nome_respawn:
            # stessa stanza: la creiamo una volta e le mettiamo entrambi i tag
            room = _get_or_create_room(nome_recall, desc_recall, recall_tag)
            if not room.tags.get(respawn_tag, category=TAG_CATEGORY):
                room.tags.add(respawn_tag, category=TAG_CATEGORY)
            recall_room = respawn_room = room
        else:
            recall_room = _get_or_create_room(nome_recall, desc_recall, recall_tag)
            respawn_room = _get_or_create_room(nome_respawn, desc_respawn, respawn_tag)

        morgue_room = _get_or_create_room(nome_morgue, desc_morgue, morgue_tag)

        risultato[hub_id] = {
            "recall": recall_room,
            "respawn": respawn_room,
            "morgue": morgue_room,
        }
    return risultato


def stanza_per_ruolo(hub_id, ruolo):
    """Cerca la stanza di un hub per ruolo ('recall', 'respawn', 'morgue')."""
    tag_key = f"{hub_id}_{ruolo}"
    trovate = search.search_tag(tag_key, category=TAG_CATEGORY)
    return trovate[0] if trovate else None


# ---------------------------------------------------------------------
# Collegamento degli hub al mondo costruito
# ---------------------------------------------------------------------
#
# Difetto grave trovato nell'audit pre-beta: le stanze di questo modulo
# venivano create SENZA alcuna uscita, e la creazione del personaggio vi
# colloca il giocatore (world/chargen_menu.py). Risultato: 11 delle 16
# professioni di partenza facevano nascere il personaggio in una stanza
# da cui era letteralmente impossibile muoversi.
#
# Qui si collegano gli hub alle aree gia' costruite del mondo, con uscite
# nei due sensi. La tabella copre solo gli hub la cui area esiste davvero:
# per quelli ancora da costruire (Y'ha-nthlei, nave madre Mi-Go, Yuggoth,
# Biblioteca Yithiana) non c'e' un luogo plausibile a cui agganciarsi, e
# la scelta su cosa farne e' una decisione di contenuto, non tecnica.

# hub_id -> {
#   "ancora": chiave della stanza del mondo a cui agganciarsi,
#   "verso_mondo": nome dell'uscita che porta fuori dall'hub,
#   "ritorno": {ruolo: nome dell'uscita di ritorno verso quel ruolo},
# }
# I nomi di ritorno devono essere DIVERSI fra loro: due uscite omonime
# nella stessa stanza renderebbero ambiguo il comando di movimento.
ANCORE_MONDO = {
    "arkham_miskatonic": {
        "ancora": "Ingresso della Miskatonic University",  # non tradurre: chiavi
        "verso_mondo": "atrio",
        "ritorno": {"recall": "sala comune", "respawn": "infermeria"},  # non tradurre: chiavi
    },
}

# Nomi e alias inglesi delle uscite degli hub che non sono direzioni
# (le direzioni, "fuori" compreso, li prendono da world/lingua.DIREZIONI).
# Controllati contro i comandi: nessuno coincide con un nome di comando.
USCITE_EN = {
    "atrio": ("entrance hall", ("entrance",)),  # non tradurre: chiavi
    "sala comune": ("common room", ("common",)),  # non tradurre: chiavi
    "infermeria": ("infirmary", ()),
    "obitorio": ("morgue", ()),
}


def _allinea_uscite(*stanze):
    """Nomi e alias inglesi delle uscite delle stanze date (idempotente)."""
    for stanza in stanze:
        if not stanza:
            continue
        for uscita in stanza.exits:
            chiave = (uscita.key or "").strip().lower()
            voce = USCITE_EN.get(chiave) or DIREZIONI.get(chiave)
            if voce:
                imposta_inglese(uscita, nome=voce[0], alias=voce[1])


def collega_hub_al_mondo():
    """Crea le uscite fra le stanze newbie e il mondo gia' costruito.

    Idempotente: non duplica un'uscita gia' presente. Ritorna l'elenco
    delle uscite create, per poterlo registrare nei log di popolamento."""
    from evennia.objects.models import ObjectDB

    create_list = []
    for hub_id, cfg in ANCORE_MONDO.items():
        ancora = ObjectDB.objects.filter(
            db_key=cfg["ancora"], db_typeclass_path="typeclasses.rooms.Room"
        ).first()
        if not ancora:
            continue
        for ruolo, nome_ritorno in cfg["ritorno"].items():
            stanza = stanza_per_ruolo(hub_id, ruolo)
            if not stanza:
                continue
            if not any(e.key == cfg["verso_mondo"] for e in stanza.exits):
                create.create_object(
                    "typeclasses.exits.Exit", key=cfg["verso_mondo"],
                    location=stanza, destination=ancora,
                )
                create_list.append(f"{stanza.key} -[{cfg['verso_mondo']}]-> {ancora.key}")
            if not any(e.destination == stanza for e in ancora.exits):
                create.create_object(
                    "typeclasses.exits.Exit", key=nome_ritorno,
                    location=ancora, destination=stanza,
                )
                create_list.append(f"{ancora.key} -[{nome_ritorno}]-> {stanza.key}")
            _allinea_uscite(stanza, ancora)
    return create_list


# ---------------------------------------------------------------------
# Rete di sicurezza: nessuna stanza d'arrivo automatico senza uscite
# ---------------------------------------------------------------------
#
# L'audit di cui sopra corresse le stanze di RECALL, ma non le altre due:
# a Dylath-Leen respawn (#16) e obitorio (#17) sono rimasti senza alcuna
# uscita, perche' quell'hub - a differenza degli altri sette - non ha un
# modulo d'area che glieli colleghi. Le conseguenze erano due, entrambe
# invisibili finche' non si muore davvero in quel punto del mondo:
#
#   - world/combat.py teletrasporta chi muore nella propria respawn_room:
#     un personaggio di Dylath-Leen ci restava chiuso dentro per sempre,
#     perche' non esiste un comando RECALL e l'unica via d'uscita sarebbe
#     l'incantesimo Parola di Richiamo, che un neofita appena morto non
#     conosce e non avrebbe comunque il mana per lanciare;
#   - il cadavere va nella morgue_room: irraggiungibile significa che
#     tutto cio' che il personaggio portava con se' spariva dal gioco.
#
# Invece di una toppa per il solo Dylath-Leen, questa funzione afferma
# l'invariante generale: nessuna stanza in cui il gioco puo' spedire un
# giocatore o il suo cadavere deve essere priva di uscite. Vale anche per
# gli hub che verranno aggiunti in futuro.

# Nome dell'uscita di ritorno verso il recall, per ruolo. "fuori" e' la
# convenzione gia' usata dagli altri hub per uscire da infermerie e
# obitori.
_USCITA_VERSO_RECALL = "fuori"
_USCITA_VERSO_RUOLO = {"respawn": "infermeria", "morgue": "obitorio"}


def collega_ruoli_isolati_agli_hub():
    """Da un'uscita alle stanze di respawn/obitorio rimaste isolate.

    Agisce SOLO sulle stanze che non hanno alcuna uscita: i sette hub gia'
    collegati dai loro moduli d'area non vengono toccati, cosi' non si
    rischia di creare uscite omonime accanto a quelle esistenti.

    Idempotente. Ritorna l'elenco delle uscite create."""
    from evennia.objects.models import ObjectDB

    create_list = []
    for hub_id in HUBS:
        recall = stanza_per_ruolo(hub_id, "recall")
        if not recall:
            continue
        for ruolo in ("respawn", "morgue"):
            stanza = stanza_per_ruolo(hub_id, ruolo)
            # Diversi hub usano la stessa stanza per recall e respawn:
            # in quel caso non c'e' nulla da collegare.
            if not stanza or stanza.id == recall.id:
                continue
            if list(stanza.exits):
                continue

            create.create_object(
                "typeclasses.exits.Exit", key=_USCITA_VERSO_RECALL,
                location=stanza, destination=recall,
            )
            create_list.append(f"{stanza.key} -[{_USCITA_VERSO_RECALL}]-> {recall.key}")

            # Uscita di andata, perche' il cadavere all'obitorio dev'essere
            # anche raggiungibile, non solo abbandonabile. Se il nome e'
            # gia' occupato nella stanza di recall si rinuncia: due uscite
            # omonime nella stessa stanza si scambiano per sbaglio, ed e'
            # un danno peggiore di quello che si sta riparando.
            nome_andata = _USCITA_VERSO_RUOLO[ruolo]
            if any(e.key == nome_andata for e in recall.exits):
                continue
            if any(e.destination and e.destination.id == stanza.id for e in recall.exits):
                continue
            create.create_object(
                "typeclasses.exits.Exit", key=nome_andata,
                location=recall, destination=stanza,
            )
            create_list.append(f"{recall.key} -[{nome_andata}]-> {stanza.key}")
            _allinea_uscite(recall, stanza)
    return create_list


def allinea_inglese():
    """Nomi e descrizioni inglesi delle stanze degli hub e delle loro
    uscite, per un mondo gia' costruito. Idempotente: la chiama
    COSTRUISCIMONDO (fase "lingua inglese")."""
    from evennia.objects.models import ObjectDB

    n = 0
    for hub_id, ruoli in HUBS.items():
        for ruolo, (nome, descrizione) in ruoli.items():
            stanza = stanza_per_ruolo(hub_id, ruolo)
            if not stanza:
                continue
            # recall e respawn possono essere la stessa stanza: vale la
            # voce del recall, come in crea_stanze_newbie()
            if ruolo == "respawn" and stanza == stanza_per_ruolo(hub_id, "recall"):
                nome, descrizione = ruoli["recall"]
            _allinea_stanza(stanza, nome, descrizione)
            _allinea_uscite(stanza)
            n += 1
    for cfg in ANCORE_MONDO.values():
        ancora = ObjectDB.objects.filter(
            db_key=cfg["ancora"], db_typeclass_path="typeclasses.rooms.Room"
        ).first()
        _allinea_uscite(ancora)
    return n
