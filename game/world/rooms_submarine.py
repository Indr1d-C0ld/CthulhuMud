"""
Il relitto dello U-29 ("Nightmare Submarine"), ricostruito dalla mappa
del sito ufficiale (submarine.gif, attribuita a "Morgan" nel Dossier
Miskatonic). E' un piccolo dungeon autoconclusivo: un U-Boot della
Grande Guerra affondato al largo della costa, coerente col tono anni
'20 del gioco.

Fedelta' alla mappa originale: tutti i 23 nomi di stanza, il punto di
partenza (Portside of the U-29), il punto di resurrezione dedicato
(Infirmary) e il cadavere fisso nel buio (Cramped Torpedo Tube Bow)
sono presi identici dalla mappa e tradotti in italiano.

Topologia dei collegamenti (CONNECTIONS) riletta e corretta il
2026-09-13 confrontando di nuovo, con attenzione, la mappa originale
("Nightmare Submarine", ghetto map di Morgan) - la prima stesura
(Fase F) aveva alcuni errori reali, non solo imprecisioni di dettaglio:
- Il tubo lanciasiluri d'uscita di poppa (21) era agganciato alla
  stanza 6 invece che alla 4 ("Tubi Lanciasiluri di Poppa") - la mappa
  mostra chiaramente la stessa struttura del lato prua (22 agganciato a
  11, "Tubi Lanciasiluri di Prua"): stesso nome, stessa logica, lato
  opposto.
- Mancava del tutto il collegamento 19-20 (Sala Motori Elettrici/Sala
  Compressori d'Aria): la sequenza delle sale motori 17-18-19-20 e'
  chiaramente una catena continua sulla mappa, non un vicolo cieco a 19.
- La direzione dell'intera dorsale centrale 8-10-11 era invertita
  (la mappa disegna 8, la Scaletta della Torretta di Comando - "diversi
  corridoi si diramano da questo punto" - SOPRA la stanza di partenza
  1, non sotto) - la prima stesura aveva la catena 1->7->8 quando in
  realta' e' 8->1->7.
- La Cambusa (14) si dirama da Sala Mensa (13, adiacenza logica
  cucina/mensa), non dallo snodo 8: le due ramificazioni erano state
  fuse per errore.
Rimangono scelte di lettura non certe al 100%, dichiarate qui: la
connessione 8-23 (Infermeria) e' trattata come corridoio laterale
(ovest) anziche' come cambio di ponte (su/giu), anche se la legenda
della mappa raggruppa l'Infermeria fra le stanze "Below" insieme alle
sale motori e ai tubi lanciasiluri d'uscita; la linea tratteggiata fra
15 e 16 sulla mappa e' trattata come un passaggio normale, non essendo
chiaro se indichi qualcosa di meccanicamente diverso (porta bloccata,
passaggio segreto). Se in futuro emergesse altro materiale sulla mappa,
questi due punti sono i primi da rivedere.

Non ancora collegato al resto del mondo di gioco (Arkham non esiste
ancora come stanze): le due boccaporte di uscita (21 e 22) portano a
un'unica stanza "acque aperte" in attesa che la costa di Arkham venga
costruita.
"""

from evennia.utils import create, search

from world.altri_mondi_lingua import allinea, en, it
from world.lingua import T

TAG_CATEGORY = "submarine_room"

# numero_mappa -> (nome, descrizione)
ROOMS = {
    1: (
        T("Lato di Sinistra dello U-29", "Portside of the U-29"),
        T("Il relitto giace inclinato sul fondale, e questo tratto di scafo "
          "e' quello meno danneggiato. E' da qui che chiunque si avventuri "
          "nel relitto finisce per ritrovarsi, senza sapere bene come.",
          "The wreck lies tilted on the seabed, and this stretch of hull is "
          "the least damaged. It is here that anyone who ventures into the "
          "wreck ends up finding themselves, without quite knowing how."),
    ),
    2: (
        T("Vano Biblioteca", "Library Room"),
        T("Scaffali di metallo arrugginito, un tempo pieni di manuali "
          "tecnici e mappe nautiche, ora ridotti a poltiglia di carta "
          "marcita.",
          "Rusted metal shelves, once full of technical manuals and nautical "
          "charts, now reduced to a pulp of rotted paper."),
    ),
    3: (
        T("Alloggio del Comandante", "Captain's Quarters"),
        T("Una cuccetta stretta, una scrivania avvitata al pavimento, un "
          "diario di bordo ormai illeggibile. Qualcosa qui dentro non "
          "vuole essere trovato.",
          "A narrow bunk, a desk bolted to the floor, a logbook now illegible. "
          "Something in here does not want to be found."),
    ),
    4: (
        T("Tubi Lanciasiluri di Poppa", "Aft Torpedo Tubes"),
        T("Due lunghi tubi metallici puntano verso l'oscurita' oltre lo "
          "scafo squarciato. Uno dei due sembra ancora carico.",
          "Two long metal tubes point toward the darkness beyond the torn "
          "hull. One of them still seems to be loaded."),
    ),
    5: (
        T("Un Altro Stretto Corridoio", "Another Narrow Corridor"),
        T("Il corridoio si restringe ulteriormente qui, costringendo a "
          "muoversi di lato tra le lamiere contorte.",
          "The corridor narrows even further here, forcing you to move "
          "sideways between the twisted plates."),
    ),
    6: (
        T("Sotto il Doppio Boccaporto", "Below the Double Hatch"),
        T("Un boccaporto sopra la testa e' saldato dalla ruggine e non si "
          "apre. Qualunque cosa ci fosse sopra, e' rimasta lassu' per "
          "sempre.",
          "A hatch overhead is rusted shut and will not open. Whatever was "
          "above it has stayed up there forever."),
    ),
    7: (
        T("Postazione del Timoniere", "Helmsman's Station"),
        T("La ruota del timone e' bloccata a meta' corsa, come se l'ultimo "
          "ordine impartito non fosse mai stato completato.",
          "The helm wheel is jammed halfway round, as if the last order given "
          "had never been carried out."),
    ),
    8: (
        T("Scaletta della Torretta di Comando", "Conning Tower Ladder"),
        T("Una scaletta verticale arrugginita sale verso la torretta di "
          "comando. Diversi corridoi si diramano da questo punto.",
          "A rusted vertical ladder climbs toward the conning tower. Several "
          "corridors branch off from this point."),
    ),
    9: (
        T("Torretta di Comando", "Conning Tower"),
        T("Il periscopio e' piegato su se stesso, inutile. Da qui il "
          "comandante avrebbe dovuto vedere il nemico avvicinarsi.",
          "The periscope is bent over on itself, useless. From here the "
          "captain should have seen the enemy approaching."),
    ),
    10: (
        T("Corridoio Stretto", "Narrow Corridor"),
        T("Un budello di metallo che corre lungo l'asse dello scafo, "
          "appena largo abbastanza per una persona alla volta.",
          "A metal gut running along the axis of the hull, barely wide enough "
          "for one person at a time."),
    ),
    11: (
        T("Tubi Lanciasiluri di Prua", "Forward Torpedo Tubes"),
        T("I tubi di prua, ancora innescati. Meglio non toccare nulla che "
          "sembri un grilletto.",
          "The bow tubes, still primed. Better not to touch anything that "
          "looks like a trigger."),
    ),
    12: (
        T("Alloggi dell'Equipaggio", "Crew Quarters"),
        T("File di brande sovrapposte, alcune ancora stranamente rifatte, "
          "come se qualcuno si aspettasse di tornare a dormirci.",
          "Rows of stacked bunks, some still strangely made, as if someone "
          "expected to come back and sleep in them."),
    ),
    13: (
        T("Sala Mensa", "Mess Hall"),
        T("Un tavolo lungo e stretto, piatti di latta sparsi sul "
          "pavimento inclinato. Il pasto e' rimasto incompiuto.",
          "A long, narrow table, tin plates scattered across the tilted floor. "
          "The meal was left unfinished."),
    ),
    14: (
        T("La Cambusa", "The Galley"),
        T("Fornelli arrugginiti e barattoli di conserve gonfi, pronti a "
          "esplodere al minimo urto.",
          "Rusted stoves and swollen tins of preserves, ready to burst at the "
          "slightest bump."),
    ),
    15: (
        T("Lato di Dritta dello U-29", "Starboard Side of the U-29"),
        T("Lo scafo qui e' squarciato verso l'esterno: qualcosa e' uscito "
          "da questa falla, oppure qualcosa e' entrato.",
          "The hull here is torn outward: something came out through this "
          "breach, or something came in."),
    ),
    16: (
        T("Alloggi degli Ufficiali", "Officers' Quarters"),
        T("Piu' spaziosi delle brande dell'equipaggio, ma altrettanto "
          "vuoti. Un cappotto d'ordinanza pende ancora da un gancio.",
          "Roomier than the crew's bunks, but just as empty. A service "
          "greatcoat still hangs from a hook."),
    ),
    17: (
        T("Sala Motori Diesel", "Diesel Engine Room"),
        T("Due enormi motori diesel, silenziosi da decenni, dominano "
          "questo ambiente stretto e claustrofobico.",
          "Two enormous diesel engines, silent for decades, dominate this "
          "narrow, claustrophobic space."),
    ),
    18: (
        T("Sala Batterie", "Battery Room"),
        T("File di batterie corrose riempiono l'aria di un odore acre "
          "che non dovrebbe piu' esistere dopo tutto questo tempo.",
          "Rows of corroded batteries fill the air with an acrid smell that "
          "should no longer exist after all this time."),
    ),
    19: (
        T("Sala Motori Elettrici", "Electric Motor Room"),
        T("I motori elettrici di propulsione silenziosa, usati in "
          "immersione, sono ricoperti da un sottile strato di alghe "
          "fosforescenti.",
          "The electric motors for silent running, used when submerged, are "
          "covered by a thin layer of phosphorescent algae."),
    ),
    20: (
        T("Sala Compressori d'Aria", "Air Compressor Room"),
        T("I compressori che un tempo rifornivano d'aria l'intero "
          "equipaggio giacciono immobili, avvolti in un silenzio "
          "innaturale.",
          "The compressors that once supplied the whole crew with air lie "
          "motionless, wrapped in an unnatural silence."),
    ),
    21: (
        T("Angusto Tubo Lanciasiluri (Poppa)", "Cramped Torpedo Tube (Stern)"),
        T("Uno stretto tubo lanciasiluri di poppa, abbastanza largo da "
          "farci passare una persona magra. L'acqua scura filtra da "
          "una fessura verso l'esterno.",
          "A narrow stern torpedo tube, wide enough for a thin person to "
          "squeeze through. Dark water seeps in through a crack from outside."),
    ),
    22: (
        T("Angusto Tubo Lanciasiluri (Prua)", "Cramped Torpedo Tube (Bow)"),
        T("E' buio pesto qui dentro. Un cadavere giace rannicchiato "
          "contro la parete del tubo, da chissa' quanto tempo.",
          "It is pitch dark in here. A corpse lies curled up against the wall "
          "of the tube, for who knows how long."),
    ),
    23: (
        T("Infermeria", "Infirmary"),
        T("Una branda di metallo con cinghie di contenimento occupa il "
          "centro della stanza. Chi muore nel relitto si risveglia "
          "sempre qui, senza sapere perche'.",
          "A metal cot with restraining straps fills the middle of the room. "
          "Whoever dies in the wreck always wakes up here, without knowing why."),
    ),
}

NOMI_PER_NUMERO = {num: nome for num, (nome, _desc) in ROOMS.items()}

# (numero_a, direzione_da_a_a_b, numero_b) - l'uscita di ritorno viene generata
# automaticamente nella direzione opposta.
CONNECTIONS = [
    # Cluster di prua, in cima alla mappa
    (11, "ovest", 12),
    (11, "est", 13),
    (11, "su", 22),        # boccaporto di prua, verso l'esterno
    (11, "sud", 10),
    (13, "sud", 14),
    (14, "sud", 15),
    (15, "sud", 16),
    # Corridoio centrale e scaletta della torretta di comando
    (10, "sud", 8),
    (10, "giu", 17),       # scaletta verso il ponte inferiore (sale motori)
    (8, "su", 9),          # scaletta verso la torretta di comando
    (8, "ovest", 23),
    (8, "sud", 1),
    # Dalla stanza di partenza verso poppa
    (1, "est", 7),
    (1, "sud", 2),
    (2, "sud", 3),
    (7, "sud", 6),
    (6, "sud", 4),
    (4, "est", 5),
    (4, "sud", 21),        # boccaporto di poppa, verso l'esterno
    (5, "giu", 20),
    # Ponte inferiore: sale motori in sequenza
    (17, "sud", 18),
    (18, "sud", 19),
    (19, "sud", 20),
]

OPPOSTA = {
    "nord": "sud", "sud": "nord",
    "est": "ovest", "ovest": "est",
    "su": "giu", "giu": "su",
}

START_ROOM_NUM = 1
RESURRECT_ROOM_NUM = 23
CORPSE_ROOM_NUM = 22
OUT_ROOM_NUMS = (21, 22)

WATERS_TAG = "submarine_waters"

# Alias inglesi delle due uscite dalle acque verso il relitto (il nome
# intero, "into the wreck (...)", e' lungo da scrivere). "bow" no: e' un
# social.
ALIAS_RELITTO_EN = {21: ("aft", "stern"), 22: ("fore",)}


# Fase K, sedicesima tornata (world/illuminazione.py): l'unica stanza
# gia' descritta nel testo come intrinsecamente buia ("E' buio pesto
# qui dentro") - le altre menzioni di buio nel porting sono su
# corridoi/cunicoli non visitabili oltre l'uscita, non sulla stanza
# corrente.
NUMERI_BUIO_PERMANENTE = (22,)


NOME_ACQUE = T("Acque Scure al Largo della Costa", "Dark Waters off the Coast")
DESC_ACQUE = T("Acqua nera e gelida in ogni direzione. In lontananza, appena "
               "visibile, si intuisce la sagoma spezzata di un vecchio "
               "sommergibile adagiato sul fondale. Verso nord-ovest, oltre le "
               "onde, si distinguono le luci dei Moli Passeggeri di Arkham.",
               "Black, icy water in every direction. In the distance, barely "
               "visible, you can make out the broken outline of an old submarine "
               "resting on the seabed. To the northwest, beyond the waves, the "
               "lights of the Arkham Passenger Docks can be seen.")

NOME_CADAVERE = T("un vecchio cadavere", "an old corpse")
DESC_CADAVERE = T("I resti di un marinaio, rannicchiati contro la parete curva "
                  "del tubo lanciasiluri. L'uniforme e' quasi del tutto "
                  "disfatta. E' impossibile dire da quanto tempo sia qui.",
                  "The remains of a sailor, curled up against the curved wall of the "
                  "torpedo tube. The uniform has almost completely fallen apart. It is "
                  "impossible to say how long it has been here.")

ALIAS_CADAVERE_EN = ("corpse",)


def _get_or_create_room(numero):
    """Trova la stanza del sommergibile numero <numero>, o la crea."""
    tag_key = f"sub_{numero}"
    existing = search.search_tag(tag_key, category=TAG_CATEGORY)
    nome, descrizione = ROOMS[numero]
    if existing:
        room = existing[0]
        room.db.buio_permanente = numero in NUMERI_BUIO_PERMANENTE
        return allinea(room, nome=nome, desc=descrizione)
    room = create.create_object("typeclasses.rooms.Room", key=it(nome))
    room.db.desc = it(descrizione)
    room.db.buio_permanente = numero in NUMERI_BUIO_PERMANENTE
    room.tags.add(tag_key, category=TAG_CATEGORY)
    return allinea(room, nome=nome, desc=descrizione)


def _get_or_create_waters_room():
    """Stanza-placeholder delle acque aperte fuori dal relitto."""
    existing = search.search_tag(WATERS_TAG, category=TAG_CATEGORY)
    if existing:
        return allinea(existing[0], nome=NOME_ACQUE, desc=DESC_ACQUE)
    room = create.create_object("typeclasses.rooms.Room", key=it(NOME_ACQUE))
    room.db.desc = it(DESC_ACQUE)
    room.tags.add(WATERS_TAG, category=TAG_CATEGORY)
    return allinea(room, nome=NOME_ACQUE, desc=DESC_ACQUE)


def _get_or_create_exit(origine, destinazione, chiave, alias, inglese=None):
    """Crea un'uscita da origine a destinazione se non esiste gia'."""
    # inglese: (nome, alias) inglesi delle uscite che non sono direzioni
    # (le direzioni li prendono da sole, vedi typeclasses/exits.py).
    uscita = None
    for obj in origine.exits:
        if obj.destination and obj.destination.id == destinazione.id:
            uscita = obj
            break
    if uscita is None:
        uscita = create.create_object(
            "typeclasses.exits.Exit",
            key=chiave,
            aliases=[alias] if alias else [],
            location=origine,
            destination=destinazione,
        )
    if inglese and uscita.key == chiave:
        nome_en, alias_en = inglese
        allinea(uscita, nome=T(chiave, nome_en), alias=alias_en)
    return uscita


def _collega_arkham(acque_room):
    """
    Collega le acque aperte del relitto ai Moli Passeggeri di Arkham
    (world/rooms_arkham_edifici.py), se quell'edificio esiste gia'.
    Idempotente; se Arkham non e' ancora stata costruita, non fa nulla
    e viene ritentato alla prossima chiamata di crea_sottomarino().
    """
    docks = search.search_tag("building_passenger_docks", category="arkham_building")
    if not docks:
        return
    docks_room = docks[0]

    _get_or_create_exit(docks_room, acque_room, "largo", "mare", ("offshore", ("sea",)))
    _get_or_create_exit(acque_room, docks_room, "moli", "molo", ("docks", ("dock", "pier")))


def crea_sottomarino():
    """
    Crea (se non esiste gia') l'intero relitto dello U-29: 23 stanze,
    tutti i collegamenti, la stanza delle acque aperte fuori dalle due
    boccaporte, il cadavere fisso nel tubo di prua, e il tag di
    resurrezione sull'infermeria. Idempotente.

    Ritorna il dizionario {numero: Room} di tutte le 23 stanze.
    """
    stanze = {numero: _get_or_create_room(numero) for numero in ROOMS}

    for num_a, direzione, num_b in CONNECTIONS:
        room_a = stanze[num_a]
        room_b = stanze[num_b]
        direzione_opposta = OPPOSTA[direzione]
        alias_a = direzione[0] if direzione not in ("su", "giu") else direzione
        alias_b = direzione_opposta[0] if direzione_opposta not in ("su", "giu") else direzione_opposta
        _get_or_create_exit(room_a, room_b, direzione, alias_a)
        _get_or_create_exit(room_b, room_a, direzione_opposta, alias_b)

    acque = _get_or_create_waters_room()
    for numero in OUT_ROOM_NUMS:
        stanza = stanze[numero]
        _get_or_create_exit(stanza, acque, "fuori", "fu")
        _get_or_create_exit(acque, stanza, f"dentro il relitto ({it(NOMI_PER_NUMERO[numero]).lower()})", None,  # non tradurre
                            ("into the wreck - " + en(NOMI_PER_NUMERO[numero]).lower(),  # non tradurre
                             ALIAS_RELITTO_EN.get(numero, ())))

    _collega_arkham(acque)

    resurrect_room = stanze[RESURRECT_ROOM_NUM]
    if not resurrect_room.tags.get("submarine_resurrect", category=TAG_CATEGORY):
        resurrect_room.tags.add("submarine_resurrect", category=TAG_CATEGORY)

    corpse_room = stanze[CORPSE_ROOM_NUM]
    cadavere_esistente = [
        obj for obj in corpse_room.contents
        if obj.tags.get("submarine_fixed_corpse", category=TAG_CATEGORY)
    ]
    if not cadavere_esistente:
        cadavere = create.create_object(
            "typeclasses.objects.Object",
            key=it(NOME_CADAVERE),
            location=corpse_room,
        )
        cadavere.db.desc = it(DESC_CADAVERE)
        cadavere.locks.add("get:false()")
        cadavere.tags.add("submarine_fixed_corpse", category=TAG_CATEGORY)
        cadavere_esistente = [cadavere]
    for cadavere in cadavere_esistente:
        allinea(cadavere, nome=NOME_CADAVERE, desc=DESC_CADAVERE, alias=ALIAS_CADAVERE_EN)

    return stanze
