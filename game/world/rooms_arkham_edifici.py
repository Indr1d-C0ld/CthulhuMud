"""
Gli edifici di Arkham (Fase D, seconda tornata), agganciati alle vie
costruite in world/rooms_arkham.py. Si procede per categorie, seguendo
il catalogo di world/arkham_catalog.py (73 edifici totali).

Tutte le 9 categorie sono coperte: municipale(7), abbigliamento(6),
cibo(6), negozio(23), culto(7), banca(2), albergo(3), aperto(3),
altro(16) = 73/73.

Schema di collegamento: dalla stanza-via, un'uscita con il nome
(abbreviato) dell'edificio porta dentro; dall'edificio, un'uscita
"fuori" riporta sulla via. Ogni edificio e' una singola stanza (non
un interno multi-stanza) - coerente con l'idea di "una stanza per via
piu' una stanza per edificio", lo stesso principio di semplificazione
concordato per le vie.

Le chiavi delle uscite dalla via verso ciascun edificio sono scelte
apposta brevi e distinte per evitare conflitti quando piu' edifici si
affacciano sulla stessa via (es. Via Derby Ovest ne ospita 4).
"""

from evennia.utils import create, search

from world.lingua import T, imposta_bilingue, imposta_inglese
from world.rooms_arkham import _allinea_direzione, _get_or_create_street
from world.arkham_catalog import ARKHAM_BUILDINGS

TAG_CATEGORY = "arkham_building"

# nome_italiano (world/arkham_catalog.py) -> orari originali (Fase K,
# quindicesima tornata - vedi world/tempo.py). Le chiavi di BUILDINGS
# qui sotto usano quasi sempre lo stesso nome_italiano del catalogo,
# quindi il collegamento e' perlopiu' un semplice lookup per nome.
# 4 edifici furono pero' rinominati quando le stanze sono state
# davvero costruite (Fase D, seconda tornata), senza piu' badare al
# nome esatto del catalogo (es. "Bottega di Hans Yodin..." invece di
# "Hans Yodin, Mastro Calzolaio") - verificato confrontando le due
# liste: qui sotto la corrispondenza esplicita, altrimenti questi 4
# negozi risulterebbero sempre aperti per un semplice mancato match.
# Gli altri 3 nomi non allineati (Mortis & Carver, L'Osservatore,
# Universita' Miskatonic) non necessitano override: nella fonte non
# hanno comunque un orario (None), quindi il mancato match produce
# lo stesso risultato corretto per puro caso.
_ORARI_PER_NOME = {nome_it: orari for (_, nome_it, _, _, _, orari) in ARKHAM_BUILDINGS}
_ORARI_PER_NOME.update({
    "Bottega di Hans Yodin, Mastro Calzolaio": _ORARI_PER_NOME["Hans Yodin, Mastro Calzolaio"],  # non tradurre
    "Cappelleria di V. Carrington": _ORARI_PER_NOME["V. Carrington, Cappellaia Esperta"],  # non tradurre
    "Bottega di Charles Browning, Mastro Armaiolo": _ORARI_PER_NOME["Charles Browning - Mastro Armaiolo"],  # non tradurre
    "Bottega di Harold Wingham, Mastro Carpentiere Navale": _ORARI_PER_NOME["Harold Wingham - Mastro Carpentiere Navale"],  # non tradurre
})

# chiave_edificio -> (nome, via_di_riferimento, chiave_uscita_dalla_via,
#                      alias_uscita, descrizione)
# Nome, uscita e descrizione sono T(italiano, inglese): i nomi inglesi
# degli edifici sono quelli originali (world/arkham_catalog.py); gli
# alias inglesi delle uscite sono in ALIAS_USCITE_EN, piu' sotto.
BUILDINGS = {
    "city_courthouse": (
        T("Tribunale Municipale", "City Courthouse"),
        "college_ovest",
        T("tribunale", "courthouse"),
        "tribunale",
        T("Colonne di granito grigio incorniciano l'ingresso. All'interno, "
          "corridoi di marmo freddo conducono alle aule dove si "
          "decidono i destini di Arkham - e talvolta, si dice, qualcosa "
          "di piu' oscuro delle solite dispute civili.",
          "Columns of gray granite frame the entrance. Inside, corridors "
          "of cold marble lead to the courtrooms where the fates of "
          "Arkham are decided - and sometimes, they say, something darker "
          "than the usual civil disputes."),
    ),
    "city_hall": (
        T("Municipio", "City Hall"),
        "west_sud",
        T("municipio", "city hall"),
        "municipio",
        T("L'edificio piu' imponente della città vecchia, con una cupola "
          "di rame ormai verdastra. Impiegati indaffarati vanno e "
          "vengono tra sportelli di legno scuro.",
          "The most imposing building in the old town, crowned by a "
          "copper dome long since gone green. Busy clerks come and go "
          "between counters of dark wood."),
    ),
    "fire_department": (
        T("Caserma dei Vigili del Fuoco", "Fire Department"),
        "garrison_sud",
        T("caserma", "fire station"),
        "caserma",
        T("Le autopompe rosse luccicano, perfettamente lucidate, in "
          "attesa del prossimo allarme. Un palo di ottone scende dal "
          "piano superiore dei dormitori.",
          "The red fire engines gleam, polished to perfection, awaiting "
          "the next alarm. A brass pole drops down from the dormitories "
          "on the upper floor."),
    ),
    "medical_center": (
        T("Centro Medico Regionale Miskatonic", "Miskatonic Regional Medical Center"),
        "west_sud",
        T("centro medico", "medical center"),
        "ospedale",
        T("L'odore di disinfettante permea ogni corridoio. Infermiere in "
          "uniforme bianca si muovono rapide tra le corsie, mentre "
          "qualche paziente lancia sguardi vitrei al soffitto.",
          "The smell of disinfectant permeates every corridor. Nurses in "
          "white uniforms move briskly between the wards, while a few "
          "patients stare glassily at the ceiling."),
    ),
    "miskatonic_university": (
        T("Ingresso della Miskatonic University", "Miskatonic University Entrance"),
        "church_ovest",
        T("universita", "university"),
        "universita",
        T("Un imponente cancello in ferro battuto segna l'ingresso "
          "principale del campus. Oltre le sue sbarre si intravedono "
          "edifici in stile georgiano e studenti che si affrettano tra "
          "una lezione e l'altra, ignari - per ora - di certi scaffali "
          "della biblioteca universitaria.",
          "An imposing wrought-iron gate marks the main entrance to the "
          "campus. Beyond its bars you glimpse Georgian buildings and "
          "students hurrying from one lecture to the next, unaware - for "
          "now - of certain shelves in the university library."),
    ),
    "police_station": (
        T("Commissariato di Polizia", "Police Station"),
        "peabody_sud",
        T("commissariato", "police station"),
        "commissariato",
        T("Un edificio severo in mattoni rossi. Il tenente di turno alza "
          "appena lo sguardo dalla scrivania quando qualcuno entra, "
          "come se avesse gia' visto tutto cio' che Arkham puo' offrire "
          "- e sapesse di sbagliarsi.",
          "A stern building of red brick. The lieutenant on duty barely "
          "looks up from his desk when someone walks in, as if he had "
          "already seen everything Arkham has to offer - and knew he was "
          "wrong."),
    ),
    "post_office": (
        T("Ufficio Postale", "U.S. Post Office"),
        "church_ovest",
        T("ufficio postale", "post office"),
        "posta",
        T("File ordinate di caselle postali di ottone rivestono una "
          "parete intera. Il ticchettio dei timbri scandisce il tempo "
          "quasi quanto l'orologio a pendolo appeso sopra gli sportelli.",
          "Neat rows of brass post office boxes cover an entire wall. The "
          "clatter of rubber stamps marks the time almost as surely as "
          "the pendulum clock hanging above the counters."),
    ),

    # --- Abbigliamento (6/6) ---
    "bridal_boutique": (
        T("Boutique da Sposa di Arkham", "Arkham Bridal Boutique"),
        "river_ovest",
        T("boutique", "bridal boutique"),
        "boutique",
        T("Abiti color avorio pendono da manichini senza volto, disposti "
          "in vetrina come in una processione silenziosa. La sarta "
          "sorride sempre un po' troppo a lungo alle spose.",
          "Ivory gowns hang from faceless mannequins, arranged in the "
          "window like a silent procession. The seamstress always smiles "
          "at the brides a little too long."),
    ),
    "giovanni_clothing": (
        T("Abbigliamento da Uomo di Giovanni", "Giovanni's Clothing for Men"),
        "west_nord",
        T("sartoria giovanni", "clothier"),
        "giovanni",
        T("Completi di lana pettinata e cappelli a bombetta riempiono gli "
          "scaffali. Giovanni stesso misura ogni cliente con un metro da "
          "sarto e un'attenzione quasi eccessiva.",
          "Worsted wool suits and bowler hats fill the shelves. Giovanni "
          "himself measures every customer with a tailor's tape and an "
          "attention that borders on the excessive."),
    ),
    "hans_yodin": (
        T("Bottega di Hans Yodin, Mastro Calzolaio", "Hans Yodin, Master Cobbler"),
        "fishe_nord",
        T("calzoleria", "cobbler"),
        "calzoleria",
        T("L'odore di cuoio e cera impregna ogni angolo. Hans lavora "
          "curvo sul suo banco, e giura di riconoscere il carattere di "
          "un uomo dalla suola consumata delle sue scarpe.",
          "The smell of leather and wax soaks every corner. Hans works "
          "hunched over his bench, and swears he can tell a man's "
          "character from the worn soles of his shoes."),
    ),
    "miss_ann": (
        T("Moda da Donna di Miss Ann", "Miss Ann's Fashions for Ladies"),
        "church_ovest",
        T("sartoria", "fashions"),
        "sartoria",
        T("Rotoli di seta e merletto sono impilati fino al soffitto. Le "
          "commesse sussurrano tra loro ogni volta che una cliente "
          "distoglie lo sguardo.",
          "Bolts of silk and lace are piled up to the ceiling. The "
          "shopgirls whisper among themselves every time a customer looks "
          "away."),
    ),
    "carrington_milliner": (
        T("Cappelleria di V. Carrington", "V. Carrington, Expert Milliner"),
        "main_ovest",
        T("cappelleria", "milliner"),
        "cappelleria",
        T("Cappelli di ogni foggia occupano teste di legno allineate su "
          "mensole polverose, come un pubblico silenzioso e un po' "
          "inquietante.",
          "Hats of every shape sit on wooden heads lined up along dusty "
          "shelves, like a silent and somewhat unsettling audience."),
    ),
    "watkins_formal": (
        T("Abiti Eleganti Watkins", "Watkins' Formal Wear"),
        "river_ovest",
        T("abiti eleganti", "formal wear"),
        "watkins",
        T("Smoking neri e papillon bianchi sono esposti con cura "
          "maniacale. Qui si vestono gli invitati ai ricevimenti piu' "
          "in vista di Arkham - e talvolta ai loro funerali.",
          "Black tuxedos and white bow ties are displayed with obsessive "
          "care. This is where the guests of Arkham's most prominent "
          "receptions are dressed - and sometimes the guests of their "
          "funerals."),
    ),

    # --- Cibo e locali (6/6) ---
    "fish_market": (
        T("Mercato del Pesce di Arkham", "Arkham Fish Market"),
        "derby_ovest",
        T("mercato del pesce", "fish market"),
        "mercato",
        T("Banchi di ghiaccio esibiscono il pescato del giorno. Alcuni "
          "esemplari, pescati piu' a largo del solito, hanno squame di "
          "una lucentezza che i pescivendoli preferiscono non commentare.",
          "Beds of ice display the day's catch. A few specimens, caught "
          "farther out than usual, have scales of a sheen the fishmongers "
          "would rather not discuss."),
    ),
    "barlows_butcher": (
        T("Macelleria Barlow", "Barlow's Butcher Shop"),
        "church_ovest",
        T("macelleria", "butcher"),
        "macelleria",
        T("Carcasse appese ad ganci di ferro ondeggiano appena a ogni "
          "apertura di porta. Il macellaio affila i coltelli con un "
          "ritmo che mette involontariamente a disagio.",
          "Carcasses hanging from iron hooks sway slightly every time the "
          "door opens. The butcher sharpens his knives with a rhythm that "
          "cannot help but make you uneasy."),
    ),
    "black_dahlia": (
        T("Jazz Club Black Dahlia", "Black Dahlia Jazz Club"),
        "jenkin_nord",
        T("jazz club", "jazz club"),
        "dalia",
        T("Fumo di sigaretta e note di tromba riempiono la sala a "
          "qualunque ora. Si dice che qui si possa comprare molto piu' "
          "del solo contrabbando, per chi sa chi chiedere.",
          "Cigarette smoke and trumpet notes fill the room at any hour. "
          "They say you can buy a great deal more than bootleg liquor "
          "here, if you know whom to ask."),
    ),
    "blue_ballroom": (
        T("La Sala da Ballo Blu", "The Blue Ballroom"),
        "washington_ovest",
        T("sala da ballo", "ballroom"),
        "ballroom",
        T("Un lampadario di cristallo proietta riflessi azzurrastri "
          "sulla pista da ballo lucidata. L'orchestra suona fino "
          "all'alba per chi ha di che pagare l'ingresso.",
          "A crystal chandelier casts bluish reflections on the polished "
          "dance floor. The orchestra plays until dawn for anyone who can "
          "pay the cover."),
    ),
    "cat_and_fiddle": (
        T("Il Pub Il Gatto e il Violino", "The Cat and Fiddle Pub"),
        "derby_est",
        T("pub", "pub"),
        "pub",
        T("Birra scura e chiacchiere sommesse riempiono questo locale dal "
          "soffitto basso. I marinai di passaggio raccontano storie che "
          "gli avventori abituali fingono di non credere.",
          "Dark beer and quiet talk fill this low-ceilinged pub. Sailors "
          "passing through tell stories the regulars pretend not to "
          "believe."),
    ),
    "dovers_groceries": (
        T("Drogheria Dover", "Dover's Groceries"),
        "church_ovest",
        T("drogheria", "grocery"),
        "drogheria",
        T("Barattoli di conserve e sacchi di farina sono impilati con "
          "ordine quasi militare. Il proprietario conosce per nome ogni "
          "famiglia della via, e i loro segreti insieme ai loro debiti.",
          "Jars of preserves and sacks of flour are stacked with almost "
          "military order. The owner knows every family on the street by "
          "name, and their secrets along with their debts."),
    ),

    # --- Altri negozi (23/23) ---
    "leatherworks": (
        T("Lavorazione del Cuoio di Arkham", "Arkham Leatherworks"),
        "college_ovest",
        T("pelletteria", "leatherworks"),
        "pelletteria",
        T("Valigie, cinture e finimenti da cavallo pendono da ogni "
          "parete. L'odore di cuoio conciato e' cosi' intenso da far "
          "lacrimare gli occhi ai clienti meno abituati.",
          "Suitcases, belts and horse harness hang from every wall. The "
          "smell of tanned leather is so strong it makes the eyes of less "
          "hardened customers water."),
    ),
    "medical_supplies": (
        T("Forniture Mediche di Arkham", "Arkham Medical Supplies"),
        "derby_est",
        T("forniture mediche", "medical supplies"),
        "forniture",
        T("Scaffali di vetro espongono strumenti chirurgici lucidati e "
          "boccette etichettate a mano. Alcuni strumenti in fondo alla "
          "vetrina non sembrano avere un uso medico convenzionale.",
          "Glass shelves display polished surgical instruments and hand-labeled vials. Some of the instruments at the back of the case do not seem to have any conventional medical use."),
    ),
    "burns_agricultural": (
        T("Prodotti Agricoli Burns", "Burns Agricultural Goods"),
        "main_ovest",
        T("prodotti agricoli", "agricultural goods"),
        "burns",
        T("Sacchi di sementi e attrezzi agricoli riempiono il negozio "
          "fino al soffitto. Il proprietario parla volentieri del "
          "raccolto, meno volentieri di certi campi ai margini della "
          "città che nessuno vuole più coltivare.",
          "Sacks of seed and farm tools fill the shop to the ceiling. The "
          "owner is happy to talk about the harvest, less happy to talk "
          "about certain fields at the edge of town that nobody wants to "
          "farm anymore."),
    ),
    "carlas_collectibles": (
        T("Da Collezione di Carla", "Carla's Collectibles"),
        "west_sud",
        T("collezionismo", "collectibles"),
        "carla",
        T("Francobolli, monete e cartoline d'epoca riempiono vetrinette "
          "polverose. Carla giura che ogni pezzo ha una storia, e su "
          "alcuni preferisce non dilungarsi.",
          "Stamps, coins and old postcards fill dusty display cases. "
          "Carla swears every piece has a story, and about some of them "
          "she would rather not dwell."),
    ),
    "browning_gunsmith": (
        T("Bottega di Charles Browning, Mastro Armaiolo", "Charles Browning - Master Gun Smith"),
        "garrison_sud",
        T("armeria", "gun shop"),
        "armeria",
        T("Fucili da caccia e rivoltelle sono esposti con la cura di "
          "opere d'arte. Ultimamente, dice Browning, le vendite di "
          "munizioni d'argento sono aumentate in modo curioso.",
          "Hunting rifles and revolvers are displayed with the care due "
          "to works of art. Lately, Browning says, sales of silver "
          "ammunition have risen in a curious way."),
    ),
    "clarke_furniture": (
        T("Mobili di Qualita' Clarke e Figli", "Clarke and Sons Quality Furniture"),
        "hyde_ovest",
        T("mobilificio", "furniture"),
        "mobili",
        T("Credenze intagliate e sedie imbottite riempiono la sala "
          "espositiva. L'odore di vernice fresca copre solo in parte "
          "quello del legno vecchio riciclato da altre case.",
          "Carved sideboards and upholstered chairs fill the showroom. "
          "The smell of fresh varnish only partly covers that of old wood "
          "salvaged from other houses."),
    ),
    "eddies_bikes": (
        T("L'Emporio delle Biciclette di Eddie", "Eddie's Bike Emporium"),
        "peabody_sud",
        T("biciclette", "bicycles"),
        "eddie",
        T("Biciclette lucide sono appese al soffitto e allineate contro "
          "le pareti. Eddie ripara qualunque cosa abbia due ruote, "
          "fischiettando sempre la stessa strana melodia.",
          "Shiny bicycles hang from the ceiling and stand in rows along "
          "the walls. Eddie repairs anything with two wheels, always "
          "whistling the same strange tune."),
    ),
    "garricks_knickknacks": (
        T("Ninnoli di Garrick", "Garrick's Knick-knacks"),
        "crane_ovest",
        T("ninnoli", "knick-knacks"),
        "garrick",
        T("Un caotico assortimento di soprammobili, bottoni e chincaglie "
          "riempie ogni ripiano. Trovare qualcosa di preciso qui è quasi "
          "impossibile - trovare qualcosa di inaspettato, garantito.",
          "A chaotic assortment of ornaments, buttons and trinkets fills "
          "every shelf. Finding something specific here is nearly "
          "impossible - finding something unexpected is guaranteed."),
    ),
    "jamisons_hunting": (
        T("Forniture da Caccia Jamison", "Jamison's Hunting Supplies"),
        "boundary_sud",
        T("forniture da caccia", "hunting supplies"),
        "caccia",
        T("Trappole, richiami e cartucce riempiono gli scaffali. Alcune "
          "trappole esposte in vetrina sembrano pensate per qualcosa di "
          "ben più grande della normale selvaggina locale.",
          "Traps, lures and cartridges fill the shelves. Some of the "
          "traps displayed in the window seem meant for something much "
          "larger than the usual local game."),
    ),
    "janson_hardware": (
        T("Ferramenta e Forniture Famiglia Janson", "Janson Family Hardware and Supplies"),
        "derby_ovest",
        T("ferramenta", "hardware"),
        "ferramenta",
        T("Chiodi, corde e attrezzi di ogni tipo sono ordinati in "
          "cassetti etichettati a mano. Il proprietario sa sempre "
          "esattamente cosa serve, spesso prima ancora che tu lo chieda.",
          "Nails, rope and tools of every kind are sorted into hand-labeled drawers. The owner always knows exactly what you need, often before you even ask."),
    ),
    "wingham_shipwright": (
        T("Bottega di Harold Wingham, Mastro Carpentiere Navale", "Harold Wingham - Master Shipwright"),
        "french_hill_sud",
        T("cantiere navale", "shipwright"),
        "cantiere",
        T("Modellini di navi e attrezzi da carpentiere riempiono la "
          "bottega, con l'odore di catrame e legno di quercia stagionato "
          "che si respira fin dall'ingresso.",
          "Model ships and carpenter's tools fill the workshop, and the "
          "smell of tar and seasoned oak greets you right at the door."),
    ),
    "heaples_toys": (
        T("Giocattoli e Giochi di Heaple", "Heaple's Toys and Games"),
        "washington_ovest",
        T("giocattoli", "toys"),
        "giocattoli",
        T("Trenini a molla e bambole di porcellana riempiono le vetrine. "
          "Alcune bambole, esposte in un angolo poco illuminato, hanno "
          "occhi che sembrano seguire i visitatori.",
          "Wind-up trains and porcelain dolls fill the windows. A few "
          "dolls, set out in a poorly lit corner, have eyes that seem to "
          "follow the visitors."),
    ),
    "margarets_curio": (
        T("Il Negozio di Curiosita' di Margaret", "Margaret's Curio Shop"),
        "curwen_ovest",
        T("curiosita", "curio shop"),
        "margaret",
        T("Maschere tribali, pietre levigate e libri rilegati in modo "
          "insolito riempiono ogni angolo. Margaret non vende mai nulla "
          "a chi fa troppe domande sulla provenienza.",
          "Tribal masks, polished stones and strangely bound books fill "
          "every corner. Margaret never sells anything to those who ask "
          "too many questions about where it came from."),
    ),
    "marvins_tattoo": (
        T("Lo Studio di Tatuaggi di Marvin", "Marvin's Tattoo Parlor"),
        "fishe_nord",
        T("tatuaggi", "tattoo parlor"),
        "tatuaggi",
        T("Disegni di ancore, sirene e simboli meno convenzionali "
          "tappezzano le pareti. Marvin lavora in silenzio, e i suoi "
          "clienti abituali portano tutti lo stesso strano segno.",
          "Designs of anchors, mermaids and less conventional symbols "
          "paper the walls. Marvin works in silence, and his regular "
          "customers all bear the same strange mark."),
    ),
    "mchughs_antiques": (
        T("Antiquariato McHugh", "McHugh's Antiques"),
        "church_ovest",
        T("antiquario mchugh", "mchugh's antiques"),
        "mchugh",
        T("Mobili d'epoca e specchi anneriti dal tempo riempiono la sala. "
          "Alcuni pezzi, dice il proprietario, sono tornati indietro piu' "
          "volte da clienti che non sapevano spiegarne il motivo.",
          "Period furniture and mirrors blackened by time fill the room. "
          "Some pieces, the owner says, have come back more than once "
          "from customers who could not explain why."),
    ),
    "mcnally_motors": (
        T("Veicoli a Motore McNally", "McNally Motor Vehicles"),
        "peabody_sud",
        T("concessionaria", "motor vehicles"),
        "mcnally",
        T("Automobili lucide occupano la sala espositiva, il metallo "
          "cromato che riflette la luce del lampione fuori dalla "
          "vetrina.",
          "Gleaming automobiles fill the showroom, their chrome "
          "reflecting the light of the streetlamp outside the window."),
    ),
    "peabody_pets": (
        T("Animali Peabody", "Peabody Pets"),
        "peabody_sud",
        T("animali", "pet shop"),
        "peabody",
        T("Gabbie di uccelli canori e acquari di pesci tropicali riempiono "
          "il negozio di cinguettii. In fondo alla sala, una gabbia "
          "vuota reca ancora un'etichetta con un nome che nessuno vuole "
          "leggere ad alta voce.",
          "Cages of songbirds and tanks of tropical fish fill the shop "
          "with chirping. At the back of the room, an empty cage still "
          "bears a label with a name nobody wants to read aloud."),
    ),
    "prentices_books": (
        T("Libri e Tomi di Prentice", "Prentice's Books and Tomes"),
        "derby_ovest",
        T("libreria", "bookshop"),
        "libreria",
        T("Scaffali alti fino al soffitto custodiscono romanzi, manuali "
          "e qualche volume più antico tenuto sotto chiave dietro il "
          "bancone, disponibile solo a clienti di fiducia.",
          "Shelves reaching to the ceiling hold novels, manuals and a few "
          "older volumes kept under lock and key behind the counter, "
          "available only to trusted customers."),
    ),
    "prescotts_gems": (
        T("La Gioielleria di Prescott", "Prescott's Gem Shop"),
        "washington_est",
        T("gioielleria prescott", "prescott's gems"),
        "prescott",
        T("Pietre preziose scintillano sotto teche di vetro illuminate. "
          "Prescott valuta ogni pietra con una lente e uno sguardo che "
          "sembra vedere oltre la semplice purezza del taglio.",
          "Precious stones sparkle under lighted glass cases. Prescott "
          "appraises every stone with a loupe and a gaze that seems to "
          "see beyond the mere purity of the cut."),
    ),
    "princes_jewelry": (
        T("La Galleria di Gioielli di Prince", "Prince's Jewelry Galleria"),
        "river_ovest",
        T("gioielleria prince", "prince's jewelry"),
        "prince",
        T("Anelli e collane sono disposti su velluto scuro, illuminati "
          "da lampade che ne esaltano ogni sfaccettatura.",
          "Rings and necklaces are laid out on dark velvet, lit by lamps "
          "that bring out every facet."),
    ),
    "salters_antiques": (
        T("Antiquariato Salter", "Salter's Antiques"),
        "derby_ovest",
        T("antiquario salter", "salter's antiques"),
        "salter",
        T("Orologi da parete fermi a orari diversi tappezzano una parete "
          "intera. Nessuno dei due proprietari, padre e figlio, ha mai "
          "spiegato perche' nessuno venga mai rimesso in moto.",
          "Wall clocks stopped at different hours cover an entire wall. "
          "Neither of the two owners, father and son, has ever explained "
          "why none of them is ever wound again."),
    ),
    "strausbergs_tobacco": (
        T("La Tabaccheria Pregiata di Strausberg", "Strausberg's Fine Tobacco Shop"),
        "armitage_ovest",
        T("tabaccheria", "tobacconist"),
        "tabacco",
        T("L'aroma dolciastro del tabacco da pipa impregna l'aria. "
          "Strausberg vanta miscele importate da porti che pochi dei suoi "
          "clienti saprebbero indicare su una mappa.",
          "The sweetish aroma of pipe tobacco soaks the air. Strausberg "
          "boasts of blends imported from ports few of his customers "
          "could find on a map."),
    ),
    "zimmerman_luggage": (
        T("La Valigeria Zimmerman", "Zimmerman Luggage Shop"),
        "armitage_ovest",
        T("valigeria", "luggage"),
        "valigie",
        T("Bauli da viaggio e valigie di cuoio sono impilati fino al "
          "soffitto, pronti per chiunque debba lasciare Arkham - o per "
          "chi debba nasconderci qualcosa dentro.",
          "Steamer trunks and leather suitcases are stacked to the "
          "ceiling, ready for anyone who must leave Arkham - or who must "
          "hide something inside them."),
    ),

    # --- Luoghi di culto (7/7) ---
    "asbury_methodist": (
        T("Chiesa Metodista-Episcopale Asbury", "Asbury Methodist-Episcopal Church"),
        "boundary_sud",
        T("chiesa metodista", "methodist church"),
        "asbury",
        T("Panche di legno scuro si allineano ordinate sotto vetrate "
          "semplici. Il pastore predica con voce ferma, come se sapesse "
          "esattamente contro cosa sta mettendo in guardia la sua "
          "congregazione.",
          "Pews of dark wood stand in neat rows beneath plain windows. "
          "The pastor preaches in a firm voice, as if he knew exactly "
          "what he is warning his congregation against."),
    ),
    "convent_st_teresa": (
        T("Il Convento di Santa Teresa", "The Convent of St. Teresa"),
        "west_sud",
        T("convento", "convent"),
        "convento",
        T("Un silenzio quasi assoluto regna dietro le sue mura di pietra. "
          "Le suore camminano a passo lento nei corridoi, pregando per "
          "l'anima di una città che forse non merita più preghiere.",
          "An almost absolute silence reigns behind its stone walls. The "
          "nuns walk slowly through the corridors, praying for the soul "
          "of a town that perhaps no longer deserves prayers."),
    ),
    "first_baptist": (
        T("Prima Chiesa Battista di Arkham", "First Baptist Church of Arkham"),
        "church_est",
        T("chiesa battista", "baptist church"),
        "battista",
        T("Un semplice campanile bianco svetta sopra il tetto a "
          "capanna. All'interno, il coro prova gli inni della domenica "
          "con un fervore che rasenta la disperazione.",
          "A plain white steeple rises above the gabled roof. Inside, the "
          "choir rehearses Sunday's hymns with a fervor that verges on "
          "desperation."),
    ),
    "miskatonic_synagogue": (
        T("Sinagoga Miskatonic", "Miskatonic Synagogue"),
        "church_ovest",
        T("sinagoga", "synagogue"),
        "sinagoga",
        T("La Stella di David decora il portale d'ingresso in legno "
          "scolpito. All'interno, antichi testi sono custoditi con una "
          "cura che va oltre il semplice rispetto religioso.",
          "The Star of David adorns the carved wooden doorway. Inside, "
          "ancient texts are kept with a care that goes beyond mere "
          "religious respect."),
    ),
    "st_genisius": (
        T("Basilica di San Genesio", "St. Genisius' Basilica"),
        "parsonage_sud",
        T("basilica", "basilica"),
        "basilica",
        T("Guglie di pietra si innalzano sopra vetrate policrome. "
          "L'odore di incenso e cera d'api accoglie i fedeli fin dalla "
          "soglia della grande navata.",
          "Stone spires rise above stained-glass windows. The smell of "
          "incense and beeswax greets the faithful from the very "
          "threshold of the great nave."),
    ),
    "st_stanislaus": (
        T("Chiesa di San Stanislao", "St. Stanislaus' Church"),
        "derby_est",
        T("chiesa di san stanislao", "st. stanislaus' church"),
        "stanislao",
        T("Una piccola chiesa di mattoni rossi, frequentata soprattutto "
          "dalla comunità polacca della città. Le candele votive non si "
          "spengono mai del tutto, nemmeno di notte.",
          "A small church of red brick, attended mostly by the town's "
          "Polish community. The votive candles never quite go out, not "
          "even at night."),
    ),
    "st_toads_mission": (
        T("Missione di San Rospo", "St. Toad's Mission"),
        "federal_nord",
        T("missione", "st. toad's mission"),
        "missione",
        T("Un edificio modesto che offre pasti caldi e un letto ai "
          "senzatetto della città. Il nome, dicono i più anziani, "
          "risale a una storia che è meglio non chiedere di raccontare "
          "due volte.",
          "A modest building offering hot meals and a bed to the town's "
          "homeless. The name, the old-timers say, goes back to a story "
          "better not asked about twice."),
    ),

    # --- Banche (2/2) ---
    "first_bank": (
        T("Prima Banca di Arkham", "First Bank of Arkham"),
        "college_est",
        T("prima banca", "first bank"),
        "banca",
        T("Un caveau blindato domina il piano interrato, mentre al piano "
          "terra impiegati in gilet scuro contano banconote dietro "
          "sportelli di ottone lucidato.",
          "An armored vault dominates the basement, while on the ground "
          "floor clerks in dark vests count banknotes behind counters of "
          "polished brass."),
    ),
    "second_bank": (
        T("Seconda Banca di Arkham", "Second Bank of Arkham"),
        "church_ovest",
        T("seconda banca", "second bank"),
        "seconda",
        T("Una succursale piu' piccola, incastonata dentro i confini "
          "stessi del campus della Miskatonic University, usata "
          "soprattutto da docenti e studenti facoltosi.",
          "A smaller branch, tucked within the very grounds of the Miskatonic University campus, used mostly by faculty and well-to-do students."),
    ),

    # --- Alberghi (3/3) ---
    "dombrowski_boarding": (
        T("La Pensione di Dombrowski", "Dombrowski's Boarding House"),
        "pickman_est",
        T("pensione", "boarding house"),
        "pensione",
        T("Camere modeste ma pulite, affittate soprattutto a operai e "
          "marinai di passaggio. La padrona di casa non fa mai troppe "
          "domande, purché l'affitto sia pagato in anticipo.",
          "Modest but clean rooms, let mostly to laborers and sailors "
          "passing through. The landlady never asks too many questions, "
          "as long as the rent is paid in advance."),
    ),
    "grand_hotel": (
        T("Il Grand Hotel di Arkham", "The Grand Hotel of Arkham"),
        "jenkin_nord",
        T("grand hotel", "grand hotel"),
        "grandhotel",
        T("Un atrio sfarzoso con lampadari di cristallo accoglie gli "
          "ospiti piu' facoltosi di passaggio ad Arkham. Il personale "
          "in livrea si muove con discrezione quasi innaturale.",
          "A sumptuous lobby with crystal chandeliers welcomes the "
          "wealthiest guests passing through Arkham. The liveried staff "
          "moves with an almost unnatural discretion."),
    ),
    "miskatonic_hotel": (
        T("Hotel Miskatonic", "Miskatonic Hotel"),
        "pickman_ovest",
        T("hotel miskatonic", "miskatonic hotel"),
        "hotel",
        T("Un albergo di categoria media, popolare tra i visitatori "
          "dell'università. La hall profuma sempre vagamente di muffa, "
          "per quanto il personale si sforzi di mascherarlo.",
          "A middling hotel, popular with visitors to the university. The "
          "lobby always smells faintly of mildew, however hard the staff "
          "tries to hide it."),
    ),

    # --- Luoghi all'aperto (3/3) ---
    "municipal_park": (
        T("Parco Municipale di Arkham", "Arkham Municipal Park"),
        "garrison_sud",
        T("parco", "park"),
        "parco",
        T("Vialetti ghiaiosi serpeggiano tra aiuole curate e vecchie "
          "querce. Di notte, pochi cittadini si avventurano oltre la "
          "prima fila di lampioni.",
          "Gravel paths wind between neat flowerbeds and old oaks. At "
          "night, few townsfolk venture past the first row of "
          "streetlamps."),
    ),
    "assyrian_gardens": (
        T("I Giardini Assiri", "Assyrian Gardens"),
        "powder_mill_sud",
        T("giardini", "gardens"),
        "giardini",
        T("Un giardino pubblico in stile esotico, con statue e fontane "
          "ispirate a un'antichità che ha ben poco a che fare con la "
          "Nuova Inghilterra.",
          "A public garden in an exotic style, with statues and fountains "
          "inspired by an antiquity that has very little to do with New "
          "England."),
    ),
    "olde_towne_cemetery": (
        T("Il Cimitero della Citta' Vecchia", "Olde Towne Cemetery"),
        "lich_est",
        T("cimitero", "cemetery"),
        "cimitero",
        T("Lapidi consumate dal tempo si inclinano tra alberi secolari. "
          "Alcune tombe, le piu' antiche, portano nomi che compaiono "
          "ancora, di tanto in tanto, nei registri civici della città.",
          "Time-worn headstones lean among centuries-old trees. Some of "
          "the graves, the oldest ones, bear names that still turn up, "
          "now and then, in the town's civic registers."),
    ),

    # --- Altri luoghi (14/16 - Mortis & Carver e la stazione radio
    # gestiti a parte piu' sotto, la prima perche' riusa una stanza
    # gia' esistente da rooms_newbie.py) ---
    "community_theatre": (
        T("Teatro Comunale di Arkham", "Arkham Community Theatre"),
        "garrison_nord",
        T("teatro", "theatre"),
        "teatro",
        T("Un modesto teatro che ospita rappresentazioni itineranti e "
          "recite scolastiche. Le poltrone in velluto rosso hanno visto "
          "tempi migliori.",
          "A modest theater that hosts touring companies and school "
          "plays. The red velvet seats have seen better days."),
    ),
    "historical_society": (
        T("La Societa' Storica di Arkham", "The Arkham Historical Society"),
        "church_ovest",
        T("societa storica", "historical society"),
        "storia",
        T("Vetrine espongono documenti coloniali e ritratti di antenati "
          "arkhamiti dallo sguardo severo. Alcuni faldoni d'archivio "
          "restano permanentemente chiusi al pubblico.",
          "Display cases show colonial documents and portraits of stern-faced Arkham forebears. Some archive folders remain permanently closed to the public."),
    ),
    "home_elderly": (
        T("Casa di Riposo di Arkham", "Arkham Home for the Elderly"),
        "derby_est",
        T("casa di riposo", "old folks' home"),
        "riposo",
        T("Un edificio tranquillo dove gli anziani della città "
          "trascorrono gli ultimi anni. Alcuni ospiti, dicono le "
          "infermiere, parlano nel sonno di cose che nessun manuale di "
          "medicina saprebbe spiegare.",
          "A quiet building where the town's elderly spend their last "
          "years. Some residents, the nurses say, talk in their sleep "
          "about things no medical textbook could explain."),
    ),
    "institute_of_art": (
        T("Istituto d'Arte di Arkham", "Arkham Institute of Art"),
        "washington_ovest",
        T("istituto arte", "institute of art"),
        "arte",
        T("Corridoi luminosi espongono dipinti di paesaggi locali e "
          "ritratti. Una piccola sala sul retro, poco pubblicizzata, "
          "ospita opere che i curatori preferiscono non commentare.",
          "Bright corridors display paintings of local landscapes and "
          "portraits. A small back room, little advertised, holds works "
          "the curators would rather not discuss."),
    ),
    "museum_history": (
        T("Museo di Storia di Arkham", "Arkham Museum of History"),
        "college_ovest",
        T("museo", "museum"),
        "museo",
        T("Teche di vetro custodiscono reperti coloniali e strumenti "
          "marittimi d'epoca. Un'ala del museo, chiusa da anni per "
          "restauro, non ha mai riaperto.",
          "Glass cases hold colonial relics and antique maritime "
          "instruments. One wing of the museum, closed for restoration "
          "years ago, has never reopened."),
    ),
    "observatory": (
        T("Osservatorio di Arkham", "Arkham Observatory"),
        "miskatonic_ovest",
        T("osservatorio", "observatory"),
        "osservatorio",
        T("Una grande cupola di rame ospita il telescopio principale "
          "dell'università. Gli astronomi qui di stanza lavorano spesso "
          "fino alle ore piccole, annotando posizioni celesti con "
          "un'attenzione quasi ossessiva.",
          "A great copper dome houses the university's main telescope. "
          "The astronomers stationed here often work into the small "
          "hours, noting celestial positions with an almost obsessive "
          "attention."),
    ),
    "arkham_observer": (
        T("L'Osservatore di Arkham", "The Arkham Observer"),
        "college_est",
        T("giornale", "newspaper"),
        "giornale",
        T("Il rumore delle rotative scuote leggermente il pavimento. I "
          "giornalisti qui dentro hanno imparato a non indagare troppo a "
          "fondo su certe sparizioni, per il bene della loro carriera.",
          "The rumble of the printing presses makes the floor tremble "
          "slightly. The reporters in here have learned not to dig too "
          "deeply into certain disappearances, for the good of their "
          "careers."),
    ),
    "passenger_docks": (
        T("Moli Passeggeri di Arkham", "Arkham Passenger Docks"),
        "french_hill_sud",
        T("moli", "docks"),
        "moli",
        T("Piroscafi e pescherecci ormeggiano lungo banchine di legno "
          "consumato. L'odore di sale e catrame si mescola a quello, "
          "piu' sottile, di pesce lasciato marcire troppo a lungo.",
          "Steamers and fishing boats are moored along wharves of worn "
          "timber. The smell of salt and tar mingles with a subtler one, "
          "of fish left to rot far too long."),
    ),
    "pugilists_club": (
        T("Il Club dei Pugili di Arkham", "Arkham Pugilists' Club"),
        "west_nord",
        T("club pugilistico", "boxing club"),
        "pugili",
        T("Un ring consumato occupa il centro della sala, circondato da "
          "gradinate di legno. L'odore di sudore e liniment non se ne va "
          "mai del tutto.",
          "A worn ring fills the middle of the hall, surrounded by wooden "
          "bleachers. The smell of sweat and liniment never quite goes "
          "away."),
    ),
    "skeptical_minds": (
        T("Societa' delle Menti Scettiche di Arkham", "Arkham Society of Skeptical Minds"),
        "college_ovest",
        T("societa scettici", "skeptics' society"),
        "scettici",
        T("Un piccolo circolo di razionalisti si riunisce qui per "
          "smascherare medium e ciarlatani. Ultimamente, dicono i soci "
          "più anziani, e' sempre piu' difficile trovare qualcosa da "
          "smascherare con certezza.",
          "A small circle of rationalists meets here to unmask mediums "
          "and charlatans. Lately, the older members say, it is harder "
          "and harder to find something to unmask with certainty."),
    ),
    "town_auction_hall": (
        T("Sala Aste Comunale di Arkham", "Arkham Town Auction Hall"),
        "bad_water_sud",
        T("sala aste", "auction hall"),
        "aste",
        T("File di sedie pieghevoli fronteggiano un podio consumato. "
          "Certi lotti, quelli provenienti da proprietà rimaste a lungo "
          "disabitate, attirano sempre offerenti particolarmente "
          "insistenti.",
          "Rows of folding chairs face a worn podium. Certain lots, those "
          "coming from properties long left uninhabited, always draw "
          "especially insistent bidders."),
    ),
    "train_station": (
        T("Stazione Ferroviaria di Arkham", "Arkham Train Station"),
        "armitage_ovest",
        T("stazione", "train station"),
        "stazione",
        T("Una tettoia di ferro battuto copre i binari, dove il fischio "
          "dei treni in arrivo da Boston e Providence riecheggia a ogni "
          "ora del giorno.",
          "A wrought-iron canopy shelters the tracks, where the whistle "
          "of trains arriving from Boston and Providence echoes at every "
          "hour of the day."),
    ),
    "old_guild_hall": (
        T("La Vecchia Sala delle Gilde", "Old Guild Hall"),
        "main_ovest",
        T("sala delle gilde", "guild hall"),
        "gilde",
        T("Un edificio austero dove un tempo si riunivano le "
          "corporazioni artigiane della città. Oggi ospita perlopiu' "
          "riunioni civiche e, di tanto in tanto, incontri più "
          "riservati.",
          "An austere building where the town's craft guilds once met. "
          "Today it hosts mostly civic meetings and, now and then, more "
          "private gatherings."),
    ),
    "christmas_grotto": (
        T("La Grotta di Natale di Pearson e Figli", "Pearson and Sons' Christmas Grotto"),
        "garrison_nord",
        T("grotta di natale", "christmas grotto"),
        "grotta",
        T("Decorazioni natalizie scintillano tutto l'anno in questa "
          "bottega stagionale, gestita da una famiglia che sembra non "
          "invecchiare mai quanto dovrebbe.",
          "Christmas decorations sparkle all year round in this seasonal "
          "shop, run by a family that never seems to age quite as much as "
          "it should."),
    ),
}

# Mortis & Carver riusa la stanza-morgue gia' creata in
# world/rooms_newbie.py (stesso edificio, stesso nome italiano gia'
# coniato li'): non va duplicata, va solo agganciata alla sua via.
MORTIS_CARVER_STREET = "lich_est"
MORTIS_CARVER_EXIT = ("impresa funebre", "mortis")  # non tradurre
MORTIS_CARVER_EXIT_EN = ("undertakers", ("funeral home",))  # non tradurre: alias inglese
MORTIS_CARVER_MORGUE_TAG = "arkham_miskatonic_morgue"

# WHPL Arkham Radio
RADIO_KEY = "whpl_radio"
RADIO_DATA = (
    T("Radio WHPL Arkham", "WHPL Arkham Radio"),
    "peabody_nord",
    T("radio", "radio"),
    "radio",
    T("Un piccolo studio gremito di apparecchiature elettriche "
      "ronzanti. Lo speaker legge le notizie della sera con voce "
      "impostata, tacendo accuratamente certi fatti di cronaca che "
      "tutta Arkham conosce comunque.",
      "A small studio crowded with humming electrical equipment. The "
      "announcer reads the evening news in a practiced voice, "
      "carefully leaving out certain news stories that all of Arkham "
      "knows anyway."),
)
BUILDINGS["whpl_radio"] = RADIO_DATA


# Alias inglesi delle uscite dalla via verso ciascun edificio, oltre al
# nome inglese dell'uscita (in BUILDINGS). Controllati contro i nomi e
# gli alias dei comandi: un alias d'uscita vince su un comando con lo
# stesso nome (vedi world/comandi_italiano.py), quindi niente "home",
# "mission", "gunsmith", "bounty"...
ALIAS_USCITE_EN = {
    "city_courthouse": ("court",),
    "city_hall": ("cityhall",),
    "fire_department": ("firehouse",),
    "medical_center": ("hospital",),
    "miskatonic_university": ("miskatonic",),
    "police_station": ("police",),
    "post_office": ("post",),
    "bridal_boutique": ("bridal",),
    "giovanni_clothing": ("menswear",),
    "hans_yodin": ("shoemaker",),
    "miss_ann": ("dressmaker",),
    "carrington_milliner": ("hats",),
    "watkins_formal": (),
    "fish_market": ("market",),
    "barlows_butcher": (),
    "black_dahlia": ("dahlia",),
    "blue_ballroom": (),
    "cat_and_fiddle": ("cat and fiddle",),  # non tradurre: alias inglese
    "dovers_groceries": ("groceries",),
    "leatherworks": ("leather",),
    "medical_supplies": ("supplies",),
    "burns_agricultural": ("farm supplies",),  # non tradurre: alias inglese
    "carlas_collectibles": (),
    "browning_gunsmith": ("guns",),
    "clarke_furniture": (),
    "eddies_bikes": ("bikes",),
    "garricks_knickknacks": ("knickknacks",),
    "jamisons_hunting": ("hunting",),
    "janson_hardware": (),
    "wingham_shipwright": ("shipyard",),
    "heaples_toys": ("toy shop",),  # non tradurre: alias inglese
    "margarets_curio": ("curios",),
    "marvins_tattoo": ("tattoos",),
    "mchughs_antiques": ("antiques",),
    "mcnally_motors": ("cars",),
    "peabody_pets": ("pets",),
    "prentices_books": ("books",),
    "prescotts_gems": ("gems",),
    "princes_jewelry": ("jewelry",),
    "salters_antiques": ("antiques",),
    "strausbergs_tobacco": ("tobacco",),
    "zimmerman_luggage": (),
    "asbury_methodist": ("methodist",),
    "convent_st_teresa": (),
    "first_baptist": ("baptist",),
    "miskatonic_synagogue": (),
    "st_genisius": (),
    "st_stanislaus": ("stanislaus",),
    "st_toads_mission": ("toad",),
    "first_bank": ("bank of arkham",),  # non tradurre: alias inglese
    "second_bank": (),
    "dombrowski_boarding": ("boardinghouse",),
    "grand_hotel": (),
    "miskatonic_hotel": (),
    "municipal_park": (),
    "assyrian_gardens": (),
    "olde_towne_cemetery": ("graveyard",),
    "community_theatre": ("theater",),
    "historical_society": ("history",),
    "home_elderly": ("rest home",),  # non tradurre: alias inglese
    "institute_of_art": ("art",),
    "museum_history": (),
    "observatory": (),
    "arkham_observer": ("observer",),
    "passenger_docks": (),
    "pugilists_club": ("boxing",),
    "skeptical_minds": ("skeptics",),
    "town_auction_hall": ("auctions",),
    "train_station": ("railroad",),
    "old_guild_hall": ("guilds",),
    "christmas_grotto": ("grotto",),
    "whpl_radio": (),
}


def _allinea_edificio(room, chiave):
    """Nome e descrizione inglesi della stanza-edificio, e nome e alias
    inglesi della sua uscita dalla via (idempotente)."""
    nome, via_chiave, uscita_dalla_via, _alias, descrizione = BUILDINGS[chiave]
    imposta_bilingue(room, "desc", descrizione)
    imposta_inglese(room, nome=nome.per("en"))
    for uscita in room.exits:
        _allinea_direzione(uscita)  # "fuori" -> out
    via_room = _get_or_create_street(via_chiave)
    for uscita in via_room.exits:
        if uscita.destination and uscita.destination.id == room.id:
            imposta_inglese(uscita, nome=uscita_dalla_via.per("en"),
                            alias=ALIAS_USCITE_EN.get(chiave, ()))


def _get_or_create_building(chiave):
    """Trova la stanza-edificio <chiave>, o la crea e la collega alla sua
    via. In tutti e due i casi le da' nome e descrizione inglesi."""
    tag_key = f"building_{chiave}"
    nome = BUILDINGS[chiave][0].per("it")
    existing = search.search_tag(tag_key, category=TAG_CATEGORY)
    if existing:
        room = existing[0]
        room.db.orari = _ORARI_PER_NOME.get(nome)
        _allinea_edificio(room, chiave)
        return room

    _nome, via_chiave, uscita_dalla_via, alias, descrizione = BUILDINGS[chiave]
    via_room = _get_or_create_street(via_chiave)

    room = create.create_object("typeclasses.rooms.Room", key=nome)
    room.db.orari = _ORARI_PER_NOME.get(nome)  # world/tempo.py - None se non e' un negozio o manca dalla fonte
    room.tags.add(tag_key, category=TAG_CATEGORY)

    create.create_object(
        "typeclasses.exits.Exit",
        key=uscita_dalla_via.per("it"),
        aliases=[alias] if alias else [],
        location=via_room,
        destination=room,
    )
    create.create_object(
        "typeclasses.exits.Exit",
        key="fuori",
        aliases=["fu"],
        location=room,
        destination=via_room,
    )
    _allinea_edificio(room, chiave)
    return room


def _collega_mortis_carver():
    """
    Aggancia la stanza-morgue dell'hub Miskatonic (gia' creata da
    world/rooms_newbie.py) alla via Lich Street, senza duplicarla.
    """
    morgue_rooms = search.search_tag(MORTIS_CARVER_MORGUE_TAG, category="start_room")
    if not morgue_rooms:
        # le stanze newbie non sono ancora state create: rimandiamo,
        # verra' ritentato alla prossima chiamata di crea_tutti_edifici()
        return None
    morgue_room = morgue_rooms[0]

    via = _get_or_create_street(MORTIS_CARVER_STREET)
    uscita, alias = MORTIS_CARVER_EXIT

    already_linked = any(
        e.destination and e.destination.id == morgue_room.id for e in via.exits
    )
    if not already_linked:
        create.create_object(
            "typeclasses.exits.Exit",
            key=uscita,
            aliases=[alias],
            location=via,
            destination=morgue_room,
        )
    already_back = any(
        e.destination and e.destination.id == via.id for e in morgue_room.exits
    )
    if not already_back:
        create.create_object(
            "typeclasses.exits.Exit",
            key="fuori",
            aliases=["fu"],
            location=morgue_room,
            destination=via,
        )
    # nomi inglesi delle due uscite (anche se c'erano gia')
    nome_en, alias_en = MORTIS_CARVER_EXIT_EN
    for e in via.exits:
        if e.destination and e.destination.id == morgue_room.id:
            imposta_inglese(e, nome=nome_en, alias=alias_en)
    for e in morgue_room.exits:
        if e.destination and e.destination.id == via.id:
            _allinea_direzione(e)
    return morgue_room


def crea_edifici_municipali():
    """Crea (se non esistono gia') i 7 edifici municipali. Idempotente."""
    chiavi = [
        "city_courthouse", "city_hall", "fire_department", "medical_center",
        "miskatonic_university", "police_station", "post_office",
    ]
    return {chiave: _get_or_create_building(chiave) for chiave in chiavi}


def crea_edifici_abbigliamento():
    """Crea (se non esistono gia') i 6 negozi di abbigliamento. Idempotente."""
    chiavi = [
        "bridal_boutique", "giovanni_clothing", "hans_yodin", "miss_ann",
        "carrington_milliner", "watkins_formal",
    ]
    return {chiave: _get_or_create_building(chiave) for chiave in chiavi}


def crea_edifici_cibo():
    """Crea (se non esistono gia') i 6 locali di cibo/svago. Idempotente."""
    chiavi = [
        "fish_market", "barlows_butcher", "black_dahlia", "blue_ballroom",
        "cat_and_fiddle", "dovers_groceries",
    ]
    return {chiave: _get_or_create_building(chiave) for chiave in chiavi}


def crea_edifici_negozi():
    """Crea (se non esistono gia') i 23 altri negozi. Idempotente."""
    chiavi = [
        "leatherworks", "medical_supplies", "burns_agricultural",
        "carlas_collectibles", "browning_gunsmith", "clarke_furniture",
        "eddies_bikes", "garricks_knickknacks", "jamisons_hunting",
        "janson_hardware", "wingham_shipwright", "heaples_toys",
        "margarets_curio", "marvins_tattoo", "mchughs_antiques",
        "mcnally_motors", "peabody_pets", "prentices_books",
        "prescotts_gems", "princes_jewelry", "salters_antiques",
        "strausbergs_tobacco", "zimmerman_luggage",
    ]
    return {chiave: _get_or_create_building(chiave) for chiave in chiavi}


def crea_edifici_culto():
    """Crea (se non esistono gia') i 7 luoghi di culto. Idempotente."""
    chiavi = [
        "asbury_methodist", "convent_st_teresa", "first_baptist",
        "miskatonic_synagogue", "st_genisius", "st_stanislaus",
        "st_toads_mission",
    ]
    return {chiave: _get_or_create_building(chiave) for chiave in chiavi}


def crea_edifici_banche():
    """Crea (se non esistono gia') le 2 banche. Idempotente."""
    chiavi = ["first_bank", "second_bank"]
    return {chiave: _get_or_create_building(chiave) for chiave in chiavi}


def crea_edifici_alberghi():
    """Crea (se non esistono gia') i 3 alberghi. Idempotente."""
    chiavi = ["dombrowski_boarding", "grand_hotel", "miskatonic_hotel"]
    return {chiave: _get_or_create_building(chiave) for chiave in chiavi}


def crea_edifici_aperto():
    """Crea (se non esistono gia') i 3 luoghi all'aperto. Idempotente."""
    chiavi = ["municipal_park", "assyrian_gardens", "olde_towne_cemetery"]
    return {chiave: _get_or_create_building(chiave) for chiave in chiavi}


def crea_edifici_altro():
    """
    Crea (se non esistono gia') i restanti 16 luoghi vari. Idempotente.
    Include il collegamento speciale di Mortis & Carver (riuso della
    stanza-morgue esistente) e WHPL Arkham Radio.
    """
    chiavi = [
        "community_theatre", "historical_society", "home_elderly",
        "institute_of_art", "museum_history", "observatory",
        "arkham_observer", "passenger_docks", "pugilists_club",
        "skeptical_minds", "town_auction_hall", "train_station",
        "old_guild_hall", "christmas_grotto", "whpl_radio",
    ]
    risultato = {chiave: _get_or_create_building(chiave) for chiave in chiavi}
    risultato["mortis_carver"] = _collega_mortis_carver()
    return risultato


def crea_tutti_edifici():
    """
    Crea (se non esistono gia') tutti i 73 edifici di Arkham, in tutte
    le 9 categorie del catalogo. Idempotente: si puo' rilanciare senza
    duplicare nulla.
    """
    risultato = {}
    risultato.update(crea_edifici_municipali())
    risultato.update(crea_edifici_abbigliamento())
    risultato.update(crea_edifici_cibo())
    risultato.update(crea_edifici_negozi())
    risultato.update(crea_edifici_culto())
    risultato.update(crea_edifici_banche())
    risultato.update(crea_edifici_alberghi())
    risultato.update(crea_edifici_aperto())
    risultato.update(crea_edifici_altro())
    return risultato
