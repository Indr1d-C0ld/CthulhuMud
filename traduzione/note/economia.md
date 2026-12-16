# Note della sottosessione `economia`

Ramo: `claude/traduzione-economia-7da58c` (cavato da `inglese`, f1db953).

## Fatto

Tutti i 24 file della sezione `economia` di `traduzione/incarichi.md`:
`controlla_traduzioni.py` a zero (ERRORE, DA TRADURRE, AIUTO, DUBBIO), anche
con `--soglia 1`; `importa_moduli.py` 24/24 senza errori. Il file
`world/prototypes.py` contiene solo commenti d'esempio di Evennia: nulla da
tradurre.

Provato su una **copia** del database (`server/evennia.db3` copiato nello
scratchpad, mai toccato l'originale): allineamento dei 48 mercanti e degli
oggetti gia' comprati, LIST/BUY/SELL/EAT/WEAR/EQ/MONEY nelle due lingue,
idempotenza di `allinea_inglese()`, nomi inglesi di oggetti forgiati,
armi da fuoco, caricatori e incudini.

## Come funziona (per chi scrive negozi nuovi)

Nei dati dei negozi i testi di una voce si scrivono con `T()`:

```python
{"chiave": T("pesce", "fish"), "nome": T("un pesce fresco", "a fresh fish"),
 "prezzo": 3, "descrizione": T("...", "..."), "cibo": 20}
```

- `world/economia.py`:
  - `voce_per_db(voce)` / `inventario_per_db(inv)`: ogni `T` diventa il campo
    italiano + il gemello `<campo>_en` (`chiave_en`, `nome_en`,
    `descrizione_en`). **Va usato ogni volta che si scrive `db.negozio`**: un
    `T` salvato cosi' com'e' perderebbe l'inglese.
  - `crea_mercante(stanza, nome, descrizione, inventario)` accetta `T` per
    nome e descrizione (e str normali, come prima).
  - `allinea_mercante(mercante, nome, descrizione, inventario)`: per i
    mercanti ritrovati; aggiunge solo i gemelli inglesi (nome/desc se
    l'italiano e' ancora quello dei dati; voci ritrovate per chiave italiana),
    non cambia prezzi ne' voci.
  - `trova_voce(negozio, parola)`: BUY accetta la chiave italiana o inglese.
  - `testo_voce(voce, campo)`, `chiave_voce(voce, lingua)`,
    `imposta_inglese_da_voce(oggetto, voce)`.
  - `allinea_inglese()`: mercanti e inventari di tutti i negozi dei dati, piu'
    gli oggetti gia' comprati (inventari, stanze, armadietti), ritrovati per
    nome italiano; la descrizione inglese solo se quella italiana e' ancora
    quella del negozio.
- L'oggetto comprato riceve `nome_en`, `desc_en` e come alias il nome inglese
  e la `chiave_en` (`buy fish`, poi `eat fish`).
- `world/forgiatura.py` e `world/munizioni.py` hanno il proprio
  `allinea_inglese()` per gli oggetti gia' forgiati (chiave
  "`<tipo> forgiato da <autore>`", "`<tipo> calibro <c> di <autore>`",
  "`un caricatore calibro <c>`"). Le incudini si allineano in
  `popola_forgiatura` (`_crea_incudine`).
- `world/valute.py`: `NOMI_VALUTE` sono `T`; `valuta_da_nome(parola)` accetta
  `dollari/dollars/dollar`, `oro/gold`, `corone/crowns/crown`, `rame/copper`,
  `yuggos/yuggo`. EXCHANGE la usa.
- `world/equipment.py`: le etichette degli slot (`SLOTS`) e
  `descrizione_condizione()` sono `T`. Nessun comando legge un nome di slot
  scritto dal giocatore, quindi non e' servito un traduttore di slot.
- `world/sopravvivenza.py`: `stato_bisogno()` restituisce `T` creati al
  caricamento del modulo, che valgono come la parola italiana nei confronti
  (SCORE controlla `!= "nessuno"`).

## Termini scelti (italiano → inglese)

| Italiano | Inglese |
|---|---|
| oro (valuta, nei messaggi) | gold |
| saldo in banca | bank balance |
| tasso (di cambio) | rate |
| interessi | interest |
| impugnato in mano / portato come scudo / indossato in testa, sul corpo, sulle mani, sulle gambe, ai piedi, come amuleto | wielded / worn as shield / worn on head, on body, on hands, on legs, on feet, as amulet |
| rotto / molto danneggiato / danneggiato | broken / badly damaged / damaged |
| condizione | condition |
| riporre (un'arma) | put away |
| fame: critico / grave / presente / nessuno | critical / severe / present / none |
| nutrire a forza | force-feed |
| forgiare, riparare, adattare | forge, fix (repair), refit |
| fattura pregiata / robusta | fine / sturdy workmanship |
| caricatore | clip (alias clip, magazine, ammo) |
| calibro | caliber |
| colpi | rounds |
| incudine | anvil |
| materiale grezzo | raw material |
| cristallo grezzo, pepita d'oro, diamante grezzo, scheggia di mithril | raw crystal, gold nugget, rough diamond, mithril shard |
| Maro, il fabbro | Maro, the blacksmith |

Nomi propri dei negozianti (Barlow, Hans Yodin, Miss Ann, V. Carrington...)
invariati. I mestieri seguono l'inglese americano anni Venti: fishmonger,
tobacconist, tanner, pharmacist, wine seller, tavern keeper, maitre d'.

## Decisioni

- **Chiavi d'acquisto inglesi** (`chiave_en`): una parola sola, senza spazi
  (come le italiane), unica nel negozio e diversa dalle chiavi italiane delle
  altre voci dello stesso negozio (controllato su tutti i 48 negozi).
- **Nomi degli oggetti forgiati**: la chiave italiana resta quella di sempre
  ("sword forgiato da Bob": il tipo era gia' inglese); l'inglese e'
  "sword forged by Bob", "Bob's .38 caliber handgun", "a .38 caliber clip".
  Il tipo (sword, handgun) diventa anche alias.
- **FORGE/GUNSMITH**: i tipi (dagger, sword, ... handgun) erano gia' i nomi
  inglesi della fonte: restano gli stessi nelle due lingue.
- **Righe di tabella** (LIST, EQ, MONEY, armadietto) composte a mano: escono
  nella lingua di chi ha dato il comando (lingua attiva), con i nomi inglesi
  degli oggetti.
- I messaggi alla stanza (compra, indossa, impugna, si toglie, si ritira per
  la notte, "X si rompe!") usano `mapping`: ogni destinatario legge nella sua
  lingua.

## Per gli altri incarichi e per il referente

- **`altri_mondi`, `world/popola_hub_alieni.py` (righe ~324-325)**: per i
  mercanti gia' esistenti fa `gia.db.negozio = inventario`. Se gli inventari
  diventano `T(...)`, va scritto `gia.db.negozio = inventario_per_db(inventario)`
  (e il confronto `gia.db.negozio != inventario` con
  `inventario_per_db(inventario)`), import da `world.economia`. Per nome e
  descrizione del mercante gia' esistente: `allinea_mercante(gia, nome,
  descrizione)`. `crea_mercante` accetta gia' i `T`. I 4 mercanti degli hub
  alieni sono gli unici che il mio `allinea_inglese()` non copre.
- **`sistema`, `world/colori.py`**: `pericolo(T(...))` appiattisce il testo
  (vedi la nota di `altri_mondi`); in `sopravvivenza.py` compongo
  `PERICOLO + T(...) + RESET` direttamente, quindi non dipendo dalla correzione.
- **`magia`, `world/sottorazze.applica_buff_temporaneo`**: `bevi()` gli passa
  un `T` come messaggio di scadenza (Benedizione); secondo la nota di `magia`
  sul loro ramo lo salvano gia' come attributi gemelli.
- **`sistema`, `typeclasses/characters.py` (SCORE)**: usa `NOMI_VALUTE[...]` e
  `stato_bisogno()` dentro f-string: escono gia' nella lingua di chi legge.
  Restano italiane le etichette "Fame:"/"Sete:" (loro file).

## Dubbi e difetti visti (non corretti: fuori dalla traduzione)

- `gunsmith <tipo> 12 gauge`: il comando divide gli argomenti sugli spazi,
  quindi il calibro "12 gauge" non si puo' scrivere (diventa "12"). Il
  calibro esiste solo nell'elenco. In inglese il nome sarebbe comunque
  "12 gauge caliber clip", un po' goffo: da sistemare insieme, se serve.
- `world/forgiatura.MATERIALI` non e' usato da nessuno (i materiali veri sono
  in `popola_forgiatura.MATERIALI_MARO`). L'ho tradotto comunque.
- Il nome italiano degli oggetti forgiati ("sword forgiato da Bob") mescola le
  lingue: e' cosi' da prima, non l'ho toccato.

## Nomi degli oggetti in vendita (italiano → inglese)

Generato dai dati (`world.economia.cataloghi_negozi()`).

**Sarah, la pescivendola** → *Sarah, the fishmonger* (`building_fish_market`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| pesce | fish | un pesce fresco | a fresh fish |
| aringa | herring | un'aringa affumicata | a smoked herring |
| ostriche | oysters | un cesto di ostriche | a basket of oysters |
| granchio | crab | un granchio vivo in un secchio | a live crab in a bucket |
| olio | oil | una boccetta di olio di fegato di merluzzo | a vial of cod liver oil |
| anguilla | eel | un'anguilla affumicata | a smoked eel |
| esca | bait | un secchiello di esche vive | a bucket of live bait |

**Prentice, il libraio** → *Prentice, the bookseller* (`building_prentices_books`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| romanzo | novel | un romanzo economico | a cheap novel |
| manuale | handbook | un manuale di storia locale | a handbook of local history |
| tomo | tome | un tomo dall'aria proibita | a forbidden-looking tome |
| mappa | map | una mappa di Arkham e dintorni | a map of Arkham and its surroundings |
| rivista | magazine | un numero arretrato di un pulp d'avventura | a back issue of an adventure pulp |
| penna | pen | una penna stilografica | a fountain pen |
| segnalibro | bookmark | un segnalibro di seta ricamato | an embroidered silk bookmark |

**Strausberg, il tabaccaio** → *Strausberg, the tobacconist* (`building_strausbergs_tobacco`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| sigari | cigars | una scatola di sigari pregiati | a box of fine cigars |
| pipa | pipe | una pipa di radica | a briar pipe |
| tabacco | tobacco | un sacchetto di tabacco aromatico | a pouch of aromatic tobacco |
| accendino | lighter | un accendino a benzina | a petrol lighter |
| portasigari | cigarcase | un portasigari in pelle | a leather cigar case |
| fiammiferi | matches | una scatola di fiammiferi | a box of matches |
| portatabacco | pouch | un portatabacco impermeabile | a waterproof tobacco pouch |

**Yusuf, il fornaio** → *Yusuf, the baker* (`cairo_shop_bakery`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| pane | bread | una pagnotta di pane arabo | a loaf of Arabic bread |
| dolce | sweet | un dolce al miele | a honey pastry |
| baklava | baklava | un vassoio di baklava | a tray of baklava |
| biscotti | biscuits | un sacchetto di biscotti al sesamo | a bag of sesame biscuits |
| te | tea | un bricco di te' alla menta | a pot of mint tea |
| formaggio | cheese | una forma di formaggio fresco di capra | a round of fresh goat cheese |
| olive | olives | un vasetto di olive in salamoia | a jar of olives in brine |

**Fatima, la mercante di stoffe** → *Fatima, the cloth merchant* (`cairo_shop_cloth_merchant`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| lino | linen | un taglio di lino egiziano | a length of Egyptian linen |
| seta | silk | una sciarpa di seta colorata | a colorful silk scarf |
| tappeto | rug | un piccolo tappeto tessuto a mano | a small hand-woven rug |
| cotone | cotton | un rotolo di cotone grezzo | a bolt of raw cotton |
| turbante | turban | un turbante di lino bianco | a white linen turban |
| veloda | veil | un velo da testa ricamato | an embroidered head veil |
| bottoni | buttons | una scatola di bottoni di madreperla | a box of mother-of-pearl buttons |

**Madame Duval, la sarta da sposa** → *Madame Duval, the bridal dressmaker* (`building_bridal_boutique`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| velo | veil | un velo da sposa ricamato | an embroidered bridal veil |
| abito | gown | un abito da sposa color avorio | an ivory wedding gown |
| guanti | gloves | un paio di guanti di pizzo | a pair of lace gloves |
| scarpette | slippers | un paio di scarpette da sposa in raso | a pair of satin bridal slippers |
| diadema | tiara | un diadema di fiori d'arancio finti | a tiara of artificial orange blossoms |
| giarrettiera | garter | una giarrettiera di raso azzurro | a pale blue satin garter |
| bouquet | bouquet | un bouquet di fiori di seta | a bouquet of silk flowers |

**Giovanni** → *Giovanni* (`building_giovanni_clothing`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| completo | suit | un completo di lana pettinata | a worsted wool suit |
| bombetta | bowler | un cappello a bombetta | a bowler hat |
| cravatta | tie | una cravatta di seta | a silk tie |
| camicia | shirt | una camicia di cotone bianco | a white cotton shirt |
| gilet | vest | un gilet a righe sottili | a pinstriped vest |
| bretelle | suspenders | un paio di bretelle in pelle | a pair of leather suspenders |
| fazzoletto | handkerchief | un fazzoletto da taschino | a pocket square |

**Hans Yodin** → *Hans Yodin* (`building_hans_yodin`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| scarpe | shoes | un paio di scarpe in cuoio | a pair of leather shoes |
| stivali | boots | un paio di stivali da lavoro | a pair of work boots |
| lucido | polish | un barattolo di lucido da scarpe | a tin of shoe polish |
| lacci | laces | un paio di lacci di ricambio | a pair of spare laces |
| solette | insoles | un paio di solette imbottite | a pair of padded insoles |
| ghette | spats | un paio di ghette in tela | a pair of canvas spats |
| pantofole | slippers | un paio di pantofole di feltro | a pair of felt slippers |

**Miss Ann** → *Miss Ann* (`building_miss_ann`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| vestito | dress | un vestito da giorno | a day dress |
| cappellino | cloche | un cappellino con veletta | a small hat with a veil |
| ventaglio | fan | un ventaglio dipinto a mano | a hand-painted fan |
| borsetta | handbag | una borsetta di pelle scamosciata | a suede handbag |
| calze | stockings | un paio di calze di seta | a pair of silk stockings |
| scialle | shawl | uno scialle di lana leggera | a light wool shawl |
| spilla | brooch | una spilla a forma di farfalla | a butterfly brooch |

**V. Carrington** → *V. Carrington* (`building_carrington_milliner`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| cilindro | tophat | un cappello a cilindro | a top hat |
| cappello | hat | un elegante cappello da donna | an elegant lady's hat |
| spilla | hatpin | una spilla per cappello | a hatpin |
| coppola | flatcap | una coppola di tweed | a tweed flat cap |
| piuma | feather | una piuma decorativa | a decorative feather |
| nastro | ribbon | un nastro di raso colorato | a colorful satin ribbon |
| velino | hatveil | un piccolo velo da cappello | a small hat veil |

**Watkins** → *Watkins* (`building_watkins_formal`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| smoking | tuxedo | uno smoking nero | a black tuxedo |
| papillon | bowtie | un papillon bianco | a white bow tie |
| guantibianchi | whitegloves | un paio di guanti bianchi | a pair of white gloves |
| gemelli | cufflinks | un paio di gemelli d'argento | a pair of silver cufflinks |
| sciarpa | scarf | una sciarpa di seta bianca | a white silk scarf |
| bastone | cane | un bastone da passeggio con pomo d'argento | a silver-topped walking cane |
| mantello | cloak | un mantello da sera foderato di seta | a silk-lined evening cloak |

**Barlow** → *Barlow* (`building_barlows_butcher`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| manzo | beef | un taglio di carne di manzo | a cut of beef |
| salsicce | sausages | una treccia di salsicce | a braid of sausages |
| prosciutto | ham | un prosciutto stagionato | a cured ham |
| pollo | chicken | un pollo intero spennato | a whole plucked chicken |
| lardo | lard | un blocco di lardo salato | a block of salted lard |
| agnello | lamb | un cosciotto d'agnello | a leg of lamb |
| trippa | tripe | un sacchetto di trippa | a bag of tripe |

**Il barista del Black Dahlia** → *The Black Dahlia bartender* (`building_black_dahlia`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| whiskey | whiskey | un bicchiere di whiskey di contrabbando | a glass of bootleg whiskey |
| sigaretta | cigarette | un pacchetto di sigarette | a pack of cigarettes |
| ingresso | entrance | un gettone d'ingresso al Black Dahlia | an entrance token for the Black Dahlia |
| gin | gin | un bicchierino di gin scadente | a shot of cheap gin |
| noccioline | peanuts | una ciotola di noccioline salate | a bowl of salted peanuts |
| assenzio | absinthe | un bicchiere di assenzio verde | a glass of green absinthe |
| carte | cards | un mazzo di carte da gioco usato | a used deck of playing cards |

**Il maitre della Sala da Ballo Blu** → *The maitre d' of the Blue Ballroom* (`building_blue_ballroom`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| champagne | champagne | una coppa di champagne | a coupe of champagne |
| biglietto | ticket | un biglietto d'ingresso alla Sala Blu | an entrance ticket to the Blue Ballroom |
| fiore | flower | un fiore all'occhiello | a buttonhole flower |
| sigaro | cigar | un sigaro da fumatoio | a smoking-room cigar |
| programma | program | un programma di sala stampato | a printed dance program |
| cioccolatini | chocolates | una scatola di cioccolatini | a box of chocolates |
| guantielegan | gloves | un paio di guanti da ballo | a pair of dancing gloves |

**Il taverniere** → *The tavern keeper* (`building_cat_and_fiddle`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| birra | beer | un boccale di birra scura | a tankard of dark beer |
| stufato | stew | una scodella di stufato | a bowl of stew |
| sidro | cider | un boccale di sidro | a tankard of cider |
| pane | bread | una pagnotta di pane casereccio | a loaf of country bread |
| formaggio | cheese | un tagliere di formaggi locali | a board of local cheeses |
| torta | pie | una fetta di torta di mele | a slice of apple pie |
| dadi | dice | un set di dadi da taverna | a set of tavern dice |

**Dover** → *Dover* (`building_dovers_groceries`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| farina | flour | un sacco di farina | a sack of flour |
| conserve | preserves | un vasetto di conserve | a jar of preserves |
| uova | eggs | una dozzina di uova | a dozen eggs |
| latte | milk | una bottiglia di latte fresco | a bottle of fresh milk |
| zucchero | sugar | un sacchetto di zucchero | a bag of sugar |
| caffe | coffee | un sacchetto di caffe' macinato | a bag of ground coffee |
| candela | candle | una candela di sego | a tallow candle |

**il conciapelli** → *the tanner* (`building_leatherworks`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| valigia | suitcase | una valigia di cuoio | a leather suitcase |
| cintura | belt | una cintura in cuoio | a leather belt |
| finimenti | harness | un set di finimenti da cavallo | a set of horse harness |
| borsello | pouch | un borsello di cuoio scuro | a dark leather pouch |
| guanti | gloves | un paio di guanti di cuoio da lavoro | a pair of leather work gloves |
| grembiule | apron | un grembiule di cuoio spesso | a thick leather apron |
| fodero | sheath | un fodero di cuoio vuoto | an empty leather sheath |

**il farmacista** → *the pharmacist* (`building_medical_supplies`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| bende | bandages | un rotolo di bende | a roll of bandages |
| tintura | iodine | una boccetta di tintura di iodio | a vial of tincture of iodine |
| bisturi | scalpel | un bisturi chirurgico | a surgical scalpel |
| sali | salts | un flacone di sali da fiuto | a bottle of smelling salts |
| siringa | syringe | una siringa di vetro con ago d'ottone | a glass syringe with a brass needle |
| termometro | thermometer | un termometro a mercurio | a mercury thermometer |
| aspirina | aspirin | una scatoletta di compresse contro il mal di testa | a little box of headache tablets |

**Burns** → *Burns* (`building_burns_agricultural`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| sementi | seeds | un sacchetto di sementi | a bag of seeds |
| vanga | spade | una vanga da lavoro | a work spade |
| fieno | hay | una balla di fieno | a bale of hay |
| falce | scythe | una falce ben affilata | a well-sharpened scythe |
| concime | manure | un sacco di concime | a sack of manure |
| rastrello | rake | un rastrello da giardino | a garden rake |
| innaffiatoio | wateringcan | un innaffiatoio di latta | a tin watering can |

**Carla** → *Carla* (`building_carlas_collectibles`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| francobolli | stamps | un album di francobolli | a stamp album |
| monete | coin | una monetina d'epoca | an old coin |
| cartolina | postcard | una cartolina d'epoca | an old postcard |
| distintivo | badge | un distintivo militare arrugginito | a rusty military badge |
| fotografia | photograph | una vecchia fotografia in cornice | an old framed photograph |
| medaglia | medal | una medaglia commemorativa | a commemorative medal |
| biglia | marble | una biglia di vetro colorata | a colored glass marble |

**Charles Browning** → *Charles Browning* (`building_browning_gunsmith`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| fucile | shotgun | un fucile da caccia | a hunting shotgun |
| rivoltella | revolver | una rivoltella a sei colpi | a six-shot revolver |
| munizioni | ammunition | una scatola di munizioni | a box of ammunition |
| coltello | knife | un coltello da caccia | a hunting knife |
| kitpulizia | cleaningkit | un kit di pulizia per armi | a gun cleaning kit |
| cartucciera | bandolier | una cartucciera da spalla | a shoulder bandolier |
| bersaglio | target | un bersaglio di carta stampato | a printed paper target |

**Clarke** → *Clarke* (`building_clarke_furniture`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| sedia | chair | una sedia imbottita | an upholstered chair |
| credenza | sideboard | una credenza intagliata | a carved sideboard |
| specchio | mirror | uno specchio con cornice dorata | a gilt-framed mirror |
| lampada | lamp | una lampada da tavolo con paralume | a table lamp with a shade |
| tavolino | teatable | un tavolino da the' intarsiato | an inlaid tea table |
| libreria | bookcase | una piccola libreria in legno di ciliegio | a small cherrywood bookcase |
| cuscino | cushion | un cuscino ricamato | an embroidered cushion |

**Eddie** → *Eddie* (`building_eddies_bikes`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| bicicletta | bicycle | una bicicletta da città | a city bicycle |
| campanello | bell | un campanello da bicicletta | a bicycle bell |
| kit | kit | un kit di riparazione per gomme | a tire repair kit |
| lucchetto | padlock | un lucchetto con catena | a padlock and chain |
| fanale | headlamp | un fanale a carburo per bicicletta | a carbide bicycle lamp |
| pompa | pump | una pompa manuale per gomme | a hand tire pump |
| cestello | basket | un cestello anteriore in vimini | a wicker front basket |

**Garrick** → *Garrick* (`building_garricks_knickknacks`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| ninnolo | knickknack | un ninnolo di vetro colorato | a colored glass knickknack |
| bottone | buttons | una scatola di bottoni assortiti | a box of assorted buttons |
| chincaglia | gewgaw | una chincaglia dall'uso misterioso | a gewgaw of mysterious use |
| gomitolo | twine | un gomitolo di spago | a ball of twine |
| scatolina | tinbox | una scatolina di latta arrugginita | a rusty little tin box |
| lente | lens | una lente d'ingrandimento incrinata | a cracked magnifying glass |
| portachiavi | keyring | un portachiavi con un ciondolo strano | a key ring with a strange charm |

**Jamison** → *Jamison* (`building_jamisons_hunting`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| trappola | trap | una trappola da caccia | a hunting trap |
| richiamo | call | un richiamo per uccelli | a bird call |
| cartucce | shells | una scatola di cartucce da caccia | a box of hunting shells |
| borraccia | canteen | una borraccia di metallo | a metal canteen |
| mantella | cape | una mantella mimetica | a camouflage cape |
| coltellotasca | pocketknife | un coltellino tascabile multiuso | a multipurpose pocketknife |
| stivali | boots | un paio di stivali da palude | a pair of swamp boots |

**Janson** → *Janson* (`building_janson_hardware`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| chiodi | nails | un sacchetto di chiodi | a bag of nails |
| martello | hammer | un martello da carpentiere | a carpenter's hammer |
| corda | rope | un rotolo di corda | a coil of rope |
| cacciavite | screwdriver | un cacciavite a taglio | a flathead screwdriver |
| lanterna | lantern | una lanterna a petrolio | an oil lantern |
| sega | saw | una sega a mano | a handsaw |
| vite | screws | una scatola di viti assortite | a box of assorted screws |

**Harold Wingham** → *Harold Wingham* (`building_wingham_shipwright`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| bussola | compass | una bussola nautica | a nautical compass |
| corda | line | una cima da ormeggio | a mooring line |
| modellino | model | un modellino di nave | a model ship |
| ancora | anchor | una piccola ancora da imbarcazione | a small boat anchor |
| cannocchiale | spyglass | un cannocchiale da capitano | a captain's spyglass |
| remo | oar | un remo di frassino | an ash oar |
| salvagente | lifebuoy | un salvagente di sughero | a cork life buoy |

**Heaple** → *Heaple* (`building_heaples_toys`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| trenino | train | un trenino a molla | a clockwork toy train |
| bambola | doll | una bambola di porcellana | a porcelain doll |
| palla | ball | una palla di gomma colorata | a colorful rubber ball |
| soldatini | soldiers | una scatola di soldatini di piombo | a box of lead soldiers |
| aquilone | kite | un aquilone di carta colorata | a colored paper kite |
| yoyo | yoyo | uno yo-yo di legno dipinto | a painted wooden yo-yo |
| puzzle | puzzle | un puzzle di legno incompleto | an incomplete wooden puzzle |

**Margaret** → *Margaret* (`building_margarets_curio`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| maschera | mask | una maschera tribale | a tribal mask |
| pietra | stone | una pietra levigata dal mare | a sea-smoothed stone |
| libro | book | un libro rilegato in modo insolito | an unusually bound book |
| teschio | skull | un piccolo teschio di animale | a small animal skull |
| boccetta | vial | una boccetta di liquido scuro sigillata | a sealed vial of dark liquid |
| statuetta | statuette | una statuetta scolpita in una pietra ignota | a statuette carved from an unknown stone |
| diario | diary | un diario con le ultime pagine strappate | a diary with its last pages torn out |

**Marvin** → *Marvin* (`building_marvins_tattoo`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| ancora | anchor | un tatuaggio a forma di ancora | an anchor tattoo |
| sirena | mermaid | un tatuaggio a forma di sirena | a mermaid tattoo |
| simbolo | symbol | un tatuaggio con un simbolo sconosciuto | a tattoo of an unknown symbol |
| rondine | swallow | un tatuaggio a forma di rondine | a swallow tattoo |
| inchiostro | ink | un flacone di inchiostro da tatuaggio | a bottle of tattoo ink |
| ago | needle | un ago da tatuaggio sterilizzato | a sterilized tattoo needle |
| teschiotatoo | skulltattoo | un tatuaggio a forma di teschio sorridente | a grinning skull tattoo |

**McHugh** → *McHugh* (`building_mchughs_antiques`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| orologio | clock | un orologio da parete fermo | a stopped wall clock |
| specchio | mirror | uno specchio annerito dal tempo | a mirror blackened with age |
| baule | trunk | un baule antico | an antique trunk |
| candelabro | candelabrum | un candelabro d'argento annerito | a tarnished silver candelabrum |
| ritratto | portrait | un ritratto a olio di uno sconosciuto | an oil portrait of a stranger |
| vaso | vase | un vaso di ceramica screpolata | a crackled ceramic vase |
| portapenne | inkstand | un calamaio con portapenne d'ottone | an inkwell with a brass pen stand |

**McNally** → *McNally* (`building_mcnally_motors`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| automobile | automobile | un'automobile usata ma affidabile | a used but reliable automobile |
| clacson | horn | un clacson di ricambio | a spare horn |
| benzina | gasoline | una tanica di benzina | a can of gasoline |
| manovella | crank | una manovella d'avviamento | a starting crank |
| candela | sparkplugs | una scatola di candele per motore | a box of spark plugs |
| pneumatico | tire | un pneumatico di ricambio | a spare tire |
| cric | jack | un cric da officina | a garage jack |

**il commesso di Peabody Pets** → *the Peabody Pets clerk* (`building_peabody_pets`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| canarino | canary | un canarino in gabbia | a canary in a cage |
| pescerosso | goldfish | un pesce rosso in una boccia | a goldfish in a bowl |
| mangime | birdseed | un sacchetto di mangime per uccelli | a bag of birdseed |
| guinzaglio | leash | un guinzaglio di cuoio | a leather leash |
| cuccia | dogbed | una piccola cuccia imbottita | a small padded dog bed |
| gabbia | cage | una gabbia per piccoli animali | a cage for small animals |
| collare | collar | un collare con campanellino | a collar with a little bell |

**Prescott** → *Prescott* (`building_prescotts_gems`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| rubino | ruby | un piccolo rubino | a small ruby |
| zaffiro | sapphire | uno zaffiro blu | a blue sapphire |
| quarzo | quartz | un cristallo di quarzo grezzo | a raw quartz crystal |
| smeraldo | emerald | un piccolo smeraldo | a small emerald |
| opale | opal | un opale iridescente | an iridescent opal |
| topazio | topaz | un topazio dorato | a golden topaz |
| ambra | amber | un frammento d'ambra con un insetto intrappolato | a piece of amber with a trapped insect |

**Prince** → *Prince* (`building_princes_jewelry`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| anello | ring | un anello d'oro | a gold ring |
| collana | necklace | una collana di perle | a pearl necklace |
| bracciale | bracelet | un bracciale d'argento | a silver bracelet |
| orecchini | earrings | un paio di orecchini d'oro | a pair of gold earrings |
| spilla | brooch | una spilla con pietra centrale | a brooch with a center stone |
| fermacravatta | tieclip | un fermacravatta d'oro | a gold tie clip |
| orologiotasca | pocketwatch | un orologio da taschino placcato oro | a gold-plated pocket watch |

**Salter** → *Salter* (`building_salters_antiques`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| lanterna | lantern | una lanterna d'ottone antica | an antique brass lantern |
| mappa | chart | una vecchia mappa nautica | an old nautical chart |
| moneta | coin | una moneta antica | an ancient coin |
| sestante | sextant | un sestante d'ottone | a brass sextant |
| medaglione | locket | un medaglione inciso | an engraved locket |
| clessidra | hourglass | una clessidra di legno e vetro | a wood and glass hourglass |
| penna | quill | una penna d'oca con calamaio da viaggio | a quill pen with a traveling inkwell |

**Zimmerman** → *Zimmerman* (`building_zimmerman_luggage`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| baule | trunk | un baule da viaggio | a traveling trunk |
| valigetta | briefcase | una valigetta di cuoio | a leather briefcase |
| etichetta | tags | un set di etichette da bagaglio | a set of luggage tags |
| borsone | duffel | un borsone da viaggio in tela cerata | an oilcloth travel bag |
| lucchettovaligia | combolock | un piccolo lucchetto a combinazione | a small combination padlock |
| cappelliera | hatbox | una cappelliera rigida | a rigid hatbox |
| cinghia | straps | un set di cinghie da bagaglio | a set of luggage straps |

**un contadino** → *a farmer* (`cairo_shop_farmers_stall`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| datteri | dates | un cesto di datteri | a basket of dates |
| melograno | pomegranate | un melograno maturo | a ripe pomegranate |
| lenticchie | lentils | un sacchetto di lenticchie | a bag of lentils |
| fichi | figs | un cesto di fichi secchi | a basket of dried figs |
| spezie | spices | un sacchetto di spezie miste | a bag of mixed spices |
| limoni | lemons | una rete di limoni | a net of lemons |
| ceci | chickpeas | un sacchetto di ceci secchi | a bag of dried chickpeas |

**Abdul** → *Abdul* (`cairo_shop_abduls_armoury`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| sciabola | saber | una sciabola curva | a curved saber |
| pugnale | dagger | un pugnale cerimoniale | a ceremonial dagger |
| scudo | shield | un piccolo scudo di cuoio | a small leather shield |
| lancia | spear | una lancia corta da caccia | a short hunting spear |
| corazza | breastplate | una corazza di cuoio borchiato | a studded leather breastplate |
| elmo | helmet | un elmo di cuoio rinforzato | a reinforced leather helmet |
| faretra | quiver | una faretra con frecce | a quiver of arrows |

**il vinaio** → *the wine seller* (`cairo_shop_winemakers_shop`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| vino | wine | un'anfora di vino egiziano | an amphora of Egyptian wine |
| birraegizia | barleybeer | una brocca di birra d'orzo | a jug of barley beer |
| coppa | cup | una coppa decorata | a decorated cup |
| brandy | brandy | una bottiglia di brandy di datteri | a bottle of date brandy |
| otre | wineskin | un otre di pelle per il vino | a leather wineskin |
| narghile | hookah | un narghile' d'ottone | a brass hookah |
| melassa | molasses | una brocca di melassa di canna | a jug of cane molasses |

**il mercante d'armi europee** → *the European arms dealer* (`cairo_shop_falcon_armory`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| pistola | pistol | una pistola semi-automatica | a semi-automatic pistol |
| fucile | rifle | un fucile da guerra | a military rifle |
| proiettili | bullets | una scatola di proiettili | a box of bullets |
| fondina | holster | una fondina di cuoio | a leather holster |
| binocolo | binoculars | un binocolo da campo | a pair of field binoculars |
| baionetta | bayonet | una baionetta da fucile | a rifle bayonet |
| cartuccera | bandolier | una cartucciera da cintura | an ammunition belt |

**Klorl** → *Klorl* (`zv_klorl_shop`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| fungo | mushroom | un fungo luminoso | a glowing mushroom |
| radice | root | una radice curativa | a healing root |
| muschio | moss | un ciuffo di muschio secco | a tuft of dried moss |
| spora | spores | una boccetta di spore addormentate | a vial of sleeping spores |
| bacca | berries | un pugno di bacche fosforescenti | a handful of phosphorescent berries |
| polline | pollen | un sacchetto di polline dorato | a bag of golden pollen |
| corteccia | bark | una striscia di corteccia curativa | a strip of healing bark |

**Thussis** → *Thussis* (`zv_thussis_shop`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| amuleto | amulet | un amuleto di legno intagliato | a carved wooden amulet |
| corda | rope | una corda di ragnatela intrecciata | a rope of braided spider silk |
| lanterna | lantern | una lanterna di lucciole | a firefly lantern |
| piuma | feather | una piuma di pipistrello notturno | a night bat's feather |
| collana | necklace | una collana di semi colorati | a necklace of colored seeds |
| borsellino | purse | un borsellino di pelliccia | a fur purse |
| bracciale | bracelet | un bracciale di rametti intrecciati | a bracelet of woven twigs |

**Flaerr** → *Flaerr* (`zv_flaerr_shop`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| utensile | tool | un utensile riparato alla bell'e meglio | a roughly repaired tool |
| cianfrusaglia | trinket | una cianfrusaglia onirica | a dream trinket |
| campanellino | bell | un campanellino d'ottone | a small brass bell |
| chiave | key | una chiave arrugginita senza serratura | a rusty key without a lock |
| specchietto | mirror | uno specchietto incrinato | a cracked hand mirror |
| ingranaggio | gear | un piccolo ingranaggio solitario | a lonely little gear |
| boccetta | vial | una boccetta vuota etichettata male | a mislabeled empty vial |

**Silaer** → *Silaer* (`zv_bakery_silaer`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| panemiele | honeybread | un panetto al miele di fiori onirici | a dream-flower honey bun |
| dolcefungino | mushroomcake | un dolce a base di funghi zuccherati | a sugared mushroom cake |
| torta | pie | una piccola torta di bacche del bosco | a small wild berry pie |
| biscottozoog | acorncookie | un biscotto a forma di ghianda | an acorn-shaped cookie |
| sciroppo | syrup | una fiala di sciroppo di resina dolce | a vial of sweet resin syrup |
| marmellata | jam | un vasetto di marmellata di bacche notturne | a jar of night-berry jam |
| pandizenzero | gingerbread | un pan di zenzero a forma di Zoog | a Zoog-shaped gingerbread |

**Chorl** → *Chorl* (`zv_blacksmith_chorl`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| lama | blade | una lama sottile come un ago | a needle-thin blade |
| punta | arrowhead | una punta di freccia in metallo | a metal arrowhead |
| chiodo | nail | un chiodo di ferro battuto | a wrought-iron nail |
| martelletto | hammer | un piccolo martello da forgia | a small forge hammer |
| catenella | chain | una catenella di ferro sottile | a thin iron chain |
| tenaglia | tongs | una piccola tenaglia da forgia | a small pair of forge tongs |
| fibbia | buckle | una fibbia di metallo battuto | a beaten metal buckle |

**un vecchio Zoog custode** → *an old Zoog keeper* (`zv_gem_cavern`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| cristallo | crystal | un cristallo onirico grezzo | a raw dream crystal |
| gemma | gem | una piccola gemma scintillante | a small sparkling gem |
| scheggia | shard | una scheggia luminosa | a glowing shard |
| geode | geode | un geode spaccato a meta' | a geode split in half |
| polvere | dust | una fiala di polvere di cristallo | a vial of crystal dust |
| ametista | amethyst | un ciondolo di ametista grezza | a raw amethyst pendant |
| roccia | moonrock | un frammento di roccia lunare | a fragment of moon rock |

**Maro, il fabbro** → *Maro, the blacksmith* (`ulthar_fucina_maro`)

| chiave | chiave_en | nome | nome_en |
|---|---|---|---|
| cristallo | crystal | un cristallo grezzo | a raw crystal |
| oro | gold | una pepita d'oro | a gold nugget |
| diamante | diamond | un diamante grezzo | a rough diamond |
| mithril | mithril | una scheggia di mithril | a mithril shard |
