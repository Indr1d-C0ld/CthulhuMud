"""
Le invasioni del sabato (world/invasione.py): chi arriva, dove e con che
parole. Contenuto originale di questo porting, nelle due lingue.

Ogni tema ha:
- zona: una chiave di world.popola_mostri.ZONA_CATEGORIE;
- creature: i tipi che compongono le ondate; "base" e' la voce del
  bestiario (world/mostri.py) da cui prendono skill, tipo di orrore e
  specie; livello e punti ferita li decide world/invasione.py;
- capo: arriva con l'ultima ondata e aspetta in un luogo ("dove");
- voci: battute d'ambiente comuni a tutti;
- preavviso, arrivo, ondate, vittoria, fine: gli annunci in gioco;
- annuncio, respinta, passata: gli articoli dell'Osservatore
  (world/giornale.py). In "respinta" il terzo testo, senza nomi, e' per il
  sito. {quando}, {Quando} e {nomi} li riempie chi stampa.

L'ordine conta: un tema a settimana, e l'area cambia ogni volta.
"""

from world.lingua import T


def _creatura(base, nome, alias, desc):
    """alias = (parole italiane, parole inglesi)."""
    return {"base": base, "nome": nome, "alias": alias[0], "alias_en": alias[1], "desc": desc}


TEMI = {
    # ------------------------------------------------------------- Arkham
    "marea": {
        "zona": "arkham",
        "nome": T("La marea nera", "The Black Tide"),
        "creature": (
            _creatura("ibrido_profondo", T("un pescatore dalle branchie aperte", "a fisherman with open gills"),
                      (("pescatore",), ("fisherman",)),  # non tradurre: parole
                      T("Indossa ancora la cerata, e gli stivali pieni d'acqua. Le branchie sul collo si aprono e si "
                        "chiudono, a vuoto, con un rumore di carta bagnata.",
                        "He still wears his oilskins, and boots full of water. The gills on his neck open and close on "
                        "nothing, with a sound like wet paper.")),
            _creatura("marinaio_annegato", T("un annegato coi ganci", "a drowned man with hooks"),
                      (("annegato",), ("drowned man", "drowned")),  # non tradurre: parole
                      T("Qualcuno ha provato a ripescarlo, e i ganci sono rimasti. Li tiene in mano, adesso, e ha "
                        "imparato a usarli.",
                        "Someone tried to fish him out, and the hooks stayed in. He holds them in his hands now, and has "
                        "learned to use them.")),
        ),
        "capo": {
            **_creatura("marinaio_annegato", T("il capitano senza nave", "the captain without a ship"),
                        (("capitano",), ("captain",)),  # non tradurre: parole
                        T("La giubba e' di un secolo fa, i bottoni sono di madrepora. Guarda Arkham come si guarda una "
                          "nave da comandare, e ha gia' deciso la rotta: verso il fondo.",
                          "The coat is a century old, the buttons are coral. He looks at Arkham the way one looks at a "
                          "ship to command, and has already set the course: straight down.")),
            "dove": ("building_passenger_docks", "arkham_building"),
        },
        "voci": (
            T("Acqua salata cola da una manica, e non finisce.", "Salt water runs from a sleeve, and does not stop."),
            T("Una voce gorgogliante chiama un nome che era su una lapide.",
              "A gurgling voice calls a name that was on a gravestone."),
            T("L'aria sa di alghe e di porto vecchio.", "The air smells of seaweed and old harbor."),
        ),
        "preavviso": T("Il Miskatonic ha smesso di scorrere verso il mare. Fra un quarto d'ora qualcosa risalira' i moli "
                       "di Arkham.",
                       "The Miskatonic has stopped flowing toward the sea. In a quarter of an hour something will come up "
                       "the docks of Arkham."),
        "arrivo": T("Le campane di Arkham suonano a martello: la marea nera e' salita sui moli, e cammina.",
                    "The bells of Arkham ring the alarm: the black tide has come up the docks, and it is walking."),
        "ondate": (
            T("Dal fiume sale altra acqua, e l'acqua si alza in piedi.",
              "More water comes up from the river, and the water gets to its feet."),
            T("Una sirena da nebbia suona sotto il fiume. Ai moli qualcuno scende a terra per ultimo, come fanno i "
              "capitani.",
              "A foghorn sounds beneath the river. At the docks someone comes ashore last, as captains do."),
        ),
        "vittoria": T("Il fiume riprende la sua corrente e si porta via tutto. Arkham e' salva, e puzza di pesce.",
                      "The river takes up its current again and carries everything away. Arkham is safe, and smells of "
                      "fish."),
        "fine": T("La marea si ritira da sola, sazia. Sui moli mancano tre barche e qualche nome.",
                  "The tide withdraws on its own, sated. Three boats are missing from the docks, and a few names."),
        "annuncio": (
            T("Il fiume e' in ritardo", "The River Is Running Late"),
            T("La capitaneria avverte che {quando} e' attesa una marea non prevista dalle tavole. Chi abita vicino ai "
              "moli sprangi le porte. Chi sa tenere un'arma in mano, invece, scenda in strada: da soli o in compagnia, "
              "il lavoro non manchera'.",
              "The harbor master warns that {quando} a tide is expected that appears in no table. Those who live near "
              "the docks should bar their doors. Those who can hold a weapon should take to the streets instead: alone "
              "or in company, there will be work enough.")),
        "respinta": (
            T("La marea respinta ai moli", "Tide Turned Back at the Docks"),
            T("Le acque sono tornate al loro posto, e il merito va a {nomi}. Il comune ha offerto un brindisi. Nessuno "
              "ha voluto acqua.",
              "The waters have gone back where they belong, and the credit goes to {nomi}. The town offered a toast. No "
              "one wanted water."),
            T("Le acque sono tornate al loro posto, grazie a chi e' sceso in strada. Il comune ha offerto un brindisi. "
              "Nessuno ha voluto acqua.",
              "The waters have gone back where they belong, thanks to those who took to the streets. The town offered a "
              "toast. No one wanted water.")),
        "passata": (
            T("Marea alta, molto alta", "High Tide, Very High"),
            T("L'acqua e' salita, ha camminato per le strade fino a tardi e se n'e' andata quando ha voluto. Si contano "
              "i danni, e si preferisce non contare altro.",
              "The water rose, walked the streets until late and left when it pleased. The damage is being counted, and "
              "people would rather not count anything else.")),
    },
    # -------------------------------------------------------------- Cairo
    "processione": {
        "zona": "cairo",
        "nome": T("La processione dei senza nome", "The Procession of the Nameless"),
        "creature": (
            _creatura("mummia_custode", T("un portatore bendato", "a bandaged bearer"),
                      (("portatore",), ("bearer",)),  # non tradurre: parole
                      T("Porta sulle spalle un trono vuoto che nessun altro vede, e cammina piegato sotto il peso. Le "
                        "bende sono nuove. Quello che c'e' sotto, no.",
                        "On its shoulders it carries an empty throne that no one else can see, and it walks bent beneath "
                        "the weight. The bandages are new. What is under them is not.")),
            _creatura("sciacallo_mutato", T("uno sciacallo dal passo umano", "a jackal that walks like a man"),
                      (("sciacallo",), ("jackal",)),  # non tradurre: parole
                      T("Cammina su due zampe con grande dignita', le altre due incrociate sul petto. Annusa i vivi e "
                        "prende nota.",
                        "It walks on two legs with great dignity, the other two crossed on its chest. It sniffs at the "
                        "living and takes note.")),
        ),
        "capo": {
            **_creatura("mummia_custode", T("la maschera del Faraone Nero", "the mask of the Black Pharaoh"),
                        (("maschera", "faraone"), ("mask", "pharaoh")),  # non tradurre: parole
                        T("Una maschera d'ossidiana sospesa ad altezza d'uomo. Dietro non c'e' una faccia: c'e' una fila "
                          "di altre maschere, una dentro l'altra, fino in fondo.",
                          "An obsidian mask hanging at the height of a man. There is no face behind it: there is a row of "
                          "other masks, one inside the other, all the way down.")),
            "dove": ("cairo_sphinx", "cairo_room"),
        },
        "voci": (
            T("Un tamburo batte un colpo ogni sette passi.", "A drum beats once every seven steps."),
            T("Polvere d'incenso cade da dove non c'e' un soffitto.",
              "Incense dust falls from where there is no ceiling."),
            T("Molte voci recitano un elenco di nomi cancellati.", "Many voices recite a list of names struck out."),
        ),
        "preavviso": T("Al Cairo i tamburi si sentono da sotto la sabbia. Fra un quarto d'ora la processione arrivera' in "
                       "superficie.",
                       "In Cairo the drums can be heard from under the sand. In a quarter of an hour the procession will "
                       "reach the surface."),
        "arrivo": T("La sabbia del Cairo si apre in silenzio, e la processione dei senza nome entra in citta'.",
                    "The sand of Cairo opens in silence, and the procession of the nameless enters the city."),
        "ondate": (
            T("I tamburi riprendono: la processione aveva una seconda fila.",
              "The drums start again: the procession had a second row."),
            T("I tamburi tacciono tutti insieme. Davanti alla Sfinge qualcosa di nero si alza, e tutti gli altri si "
              "inchinano.",
              "The drums fall silent all at once. Before the Sphinx something black rises, and all the others bow."),
        ),
        "vittoria": T("I tamburi del Cairo si spengono sotto la sabbia. All'alba resta solo una fila d'impronte, tutte in "
                      "uscita.",
                      "The drums of Cairo die away beneath the sand. At dawn only a row of footprints is left, all of "
                      "them leaving."),
        "fine": T("La processione finisce il suo giro e rientra sotto la sabbia, in fila. Qualcuno, in coda, prima non "
                  "c'era.",
                  "The procession completes its round and goes back beneath the sand, in line. Someone at the end of it "
                  "was not there before."),
        "annuncio": (
            T("Dal Cairo: si consiglia di non inchinarsi", "From Cairo: Bowing Is Not Advised"),
            T("Il nostro corrispondente telegrafa che {quando} una processione non autorizzata attraversera' Il Cairo, "
              "dal deserto alla Sfinge. Le autorita' cercano persone di polso, anche una sola per volta, disposte a "
              "disperderla.",
              "Our correspondent wires that {quando} an unauthorized procession will cross Cairo, from the desert to the "
              "Sphinx. The authorities are looking for people with steady nerves, even one at a time, willing to "
              "disperse it.")),
        "respinta": (
            T("Dispersa la processione del Cairo", "Cairo Procession Dispersed"),
            T("Non ha raggiunto la fine del percorso: sulla sua strada ha trovato {nomi}. Il museo chiede indietro le "
              "bende.",
              "It did not reach the end of its route: in its way stood {nomi}. The museum would like the bandages back."),
            T("Non ha raggiunto la fine del percorso: qualcuno le ha sbarrato la strada. Il museo chiede indietro le "
              "bende.",
              "It did not reach the end of its route: someone stood in its way. The museum would like the bandages "
              "back.")),
        "passata": (
            T("Al Cairo la processione e' passata", "In Cairo the Procession Passed"),
            T("Ha fatto tutto il giro, in ordine e senza fretta. Al mattino, sui muri, c'erano molti nomi cancellati. Si "
              "cercano i proprietari.",
              "It went all the way round, orderly and unhurried. In the morning there were many struck-out names on the "
              "walls. Their owners are being sought.")),
    },
    # --------------------------------------------------------- Dreamlands
    "galera": {
        "zona": "dreamlands",
        "nome": T("La galera nera", "The Black Galley"),
        "creature": (
            _creatura("cultista", T("un mercante dal turbante troppo largo", "a merchant with too wide a turban"),
                      (("mercante", "turbante"), ("merchant", "turban")),  # non tradurre: parole
                      T("Sorride molto, con una bocca troppo larga, e il turbante copre due protuberanze. Offre rubini. "
                        "Per il prezzo, dice, ci si mettera' d'accordo a bordo.",
                        "He smiles a great deal, with too wide a mouth, and his turban covers two bulges. He offers "
                        "rubies. As for the price, he says, that can be settled on board.")),
            _creatura("bestia_lunare", T("una bestia pallida senza occhi", "a pale beast without eyes"),
                      (("bestia", "pallida"), ("beast", "pale beast")),  # non tradurre: parole
                      T("Grande, molle, grigiastra; al posto del muso ha un ciuffo di tentacoli rosa che si voltano verso "
                        "di te tutti insieme.",
                        "Large, soft and grayish; in place of a muzzle it has a tuft of pink tentacles that all turn "
                        "toward you at once.")),
        ),
        "capo": {
            **_creatura("bestia_lunare", T("il timoniere della galera nera", "the helmsman of the black galley"),
                        (("timoniere",), ("helmsman",)),  # non tradurre: parole
                        T("Tiene ancora fra le zampe la ruota del timone, strappata con i suoi perni. La gira appena, e "
                          "il sentiero sotto i tuoi piedi vira.",
                          "In its paws it still holds the ship's wheel, torn off with its pins. It turns it slightly, and "
                          "the path beneath your feet veers.")),
            "dove": ("dlo_lungofiume_skai", "dreamlands_overworld"),
        },
        "voci": (
            T("Un flauto stridulo suona da molto lontano, e qualcuno risponde da vicino.",
              "A shrill flute plays from very far away, and someone answers from nearby."),
            T("L'aria porta un odore di stiva che nessun vento riesce a lavare.",
              "The air carries a smell of ship's hold that no wind can wash away."),
            T("Qualcosa di molle striscia una catena sui sassi.", "Something soft drags a chain over the stones."),
        ),
        "preavviso": T("Nelle Dreamlands una galera nera risale lo Skai a remi, senza rematori. Fra un quarto d'ora "
                       "tocchera' terra.",
                       "In the Dreamlands a black galley is rowing up the Skai, with no one at the oars. In a quarter of an "
                       "hour it will touch land."),
        "arrivo": T("La galera nera ha gettato l'ancora sullo Skai, e i suoi mercanti cercano merce che cammina.",
                    "The black galley has dropped anchor in the Skai, and its merchants are looking for goods that walk."),
        "ondate": (
            T("Dalla galera cala una seconda passerella.", "A second gangway is lowered from the galley."),
            T("I flauti smettono. Sul lungofiume scende chi tiene il timone, e nessuno piu' guida la nave.",
              "The flutes stop. The one who holds the helm comes down to the riverside, and no one steers the ship any "
              "more."),
        ),
        "vittoria": T("La galera nera salpa verso la luna con la stiva vuota. Sullo Skai i gatti di Ulthar la guardano "
                      "andare.",
                      "The black galley sets sail for the moon with an empty hold. On the Skai the cats of Ulthar watch it "
                      "go."),
        "fine": T("La galera nera salpa verso la luna, e pesca piu' in basso di quando e' arrivata.",
                  "The black galley sets sail for the moon, and sits lower in the water than when it came."),
        "annuncio": (
            T("Chi sogna faccia attenzione ai rubini", "Dreamers, Beware of Rubies"),
            T("Piu' lettori riferiscono lo stesso sogno: {quando} una galera nera attracchera' sullo Skai, nelle "
              "Dreamlands, per caricare. A chi si addormenta con una spada accanto si chiede di fare un salto laggiu', "
              "anche da solo.",
              "Several readers report the same dream: {quando} a black galley will moor on the Skai, in the Dreamlands, "
              "to take on cargo. Those who fall asleep with a sword at their side are asked to look in, even on their "
              "own.")),
        "respinta": (
            T("La galera e' ripartita vuota", "The Galley Left Empty"),
            T("Chi ha dormito bene stanotte ringrazi {nomi}. La galera ha tolto l'ancora senza carico, e senza "
              "timoniere.",
              "If you slept well last night, thank {nomi}. The galley weighed anchor without cargo, and without a "
              "helmsman."),
            T("Chi ha dormito bene stanotte ringrazi chi non ha dormito affatto. La galera ha tolto l'ancora senza "
              "carico, e senza timoniere.",
              "If you slept well last night, thank those who did not sleep at all. The galley weighed anchor without "
              "cargo, and without a helmsman.")),
        "passata": (
            T("Letti vuoti, porte chiuse", "Empty Beds, Locked Doors"),
            T("La galera ha caricato con comodo ed e' ripartita prima dell'alba. Chi si e' svegliato con un rubino in "
              "mano e' pregato di non venderlo.",
              "The galley took on cargo at its leisure and left before dawn. Those who woke with a ruby in their hand are "
              "asked not to sell it.")),
    },
    # ------------------------------------------------------------- Arkham
    "banchetto": {
        "zona": "arkham",
        "nome": T("Il banchetto dei ghoul", "The Ghouls' Banquet"),
        "creature": (
            _creatura("ghoul", T("un ghoul in abito da sera", "a ghoul in evening dress"),
                      (("ghoul",), ("ghoul",)),
                      T("L'abito e' buono, tagliato per qualcun altro e sepolto con lui. Ha il tovagliolo gia' annodato.",
                        "The suit is a good one, cut for someone else and buried with him. The napkin is already tied "
                        "on.")),
            _creatura("sciacallo_mutato", T("un cane da cimitero", "a graveyard hound"),
                      (("cane",), ("hound", "dog")),  # non tradurre: parole
                      T("Magro, paziente, con la terra fresca sul muso. Al collo ha una targhetta: c'e' inciso il nome di "
                        "una famiglia, non il suo.",
                        "Thin and patient, with fresh earth on its muzzle. There is a tag on its collar: it is engraved "
                        "with the name of a family, not its own.")),
        ),
        "capo": {
            **_creatura("ghoul", T("il padrone di casa", "the host"),
                        (("padrone",), ("host",)),  # non tradurre: parole
                        T("Il piu' vecchio, e il piu' educato. Ha apparecchiato una tomba di famiglia con l'argenteria "
                          "buona. Ti indica il posto: c'e' gia' il cartellino.",
                          "The oldest one, and the most polite. He has laid a family tomb with the good silver. He shows "
                          "you to your seat: the place card is already there.")),
            "dove": ("building_olde_towne_cemetery", "arkham_building"),
        },
        "voci": (
            T("Qualcuno batte un cucchiaino su un bicchiere, come prima di un discorso.",
              "Someone taps a teaspoon on a glass, as if before a speech."),
            T("Senti una risata educata, e poi un rumore di ossa.", "You hear polite laughter, and then the sound of bones."),
            T("C'e' odore di terra smossa e di acqua di colonia.", "There is a smell of turned earth and cologne."),
        ),
        "preavviso": T("Al Cimitero della Citta' Vecchia stanno apparecchiando. Fra un quarto d'ora gli ospiti "
                       "usciranno a cercare il pranzo.",
                       "In the Olde Towne Cemetery someone is laying the table. In a quarter of an hour the guests will go "
                       "out looking for dinner."),
        "arrivo": T("I cancelli del Cimitero della Citta' Vecchia si aprono dall'interno: il banchetto dei ghoul e' "
                    "cominciato, e manca il piatto forte.",
                    "The gates of the Olde Towne Cemetery open from within: the ghouls' banquet has begun, and the main "
                    "course is missing."),
        "ondate": (
            T("Si annuncia la seconda portata. Altri ospiti escono in strada.",
              "The second course is announced. More guests come out into the streets."),
            T("Si sente una sedia spostarsi, al Cimitero. Il padrone di casa si e' alzato da tavola.",
              "A chair is heard scraping at the cemetery. The host has risen from the table."),
        ),
        "vittoria": T("Il banchetto e' finito per mancanza di ospiti. Arkham richiude i cancelli, e stavolta anche a "
                      "chiave.",
                      "The banquet is over for lack of guests. Arkham closes the gates again, and this time locks them "
                      "too."),
        "fine": T("Gli ospiti tornano sottoterra, sazi, e ringraziano. Sul cancello c'e' gia' l'invito per la prossima "
                  "volta.",
                  "The guests go back underground, full, and say thank you. The invitation for next time is already on "
                  "the gate."),
        "annuncio": (
            T("Un invito che conviene rifiutare", "An Invitation Best Declined"),
            T("Molte famiglie di Arkham hanno ricevuto un biglietto bordato di nero: \"{Quando}, al Cimitero della Citta' "
              "Vecchia. Si cena\". Lo sceriffo invita la gente a restare in casa, e chi non ha paura del buio a "
              "presentarsi senza fame.",
              "Many families in Arkham have received a black-edged card: \"{Quando}, at the Olde Towne Cemetery. Dinner "
              "will be served\". The sheriff asks people to stay at home, and those with no fear of the dark to turn up "
              "without an appetite.")),
        "respinta": (
            T("Cena annullata", "Dinner Is Cancelled"),
            T("Il banchetto e' stato interrotto prima del dolce, e il conto porta la firma di {nomi}. L'argenteria e' in "
              "commissariato, a disposizione degli eredi.",
              "The banquet was cut short before dessert, and the bill was presented by {nomi}. The silver is at the police "
              "station, at the disposal of the heirs."),
            T("Il banchetto e' stato interrotto prima del dolce da ospiti non invitati. L'argenteria e' in commissariato, "
              "a disposizione degli eredi.",
              "The banquet was cut short before dessert by uninvited guests. The silver is at the police station, at the "
              "disposal of the heirs.")),
        "passata": (
            T("Hanno cenato", "They Have Dined"),
            T("Nessuno ha disturbato la serata, e il cimitero e' in perfetto ordine. Lo sceriffo prega le famiglie di "
              "contarsi con calma.",
              "No one disturbed the evening, and the cemetery is in perfect order. The sheriff asks families to count "
              "themselves without hurry.")),
    },
    # -------------------------------------------------------------- Cairo
    "piena": {
        "zona": "cairo",
        "nome": T("La piena del fiume sbagliato", "The Flood of the Wrong River"),
        "creature": (
            _creatura("ibrido_profondo", T("un barcaiolo dagli occhi gialli", "a boatman with yellow eyes"),
                      (("barcaiolo",), ("boatman",)),  # non tradurre: parole
                      T("Le palpebre gli si chiudono di lato. Tiene il remo come una lancia e ti chiede, gentile, se devi "
                        "attraversare.",
                        "His eyelids close sideways. He holds his oar like a spear and asks you, kindly, whether you need "
                        "to cross.")),
            _creatura("cultista", T("un pellegrino coperto di limo", "a pilgrim caked in silt"),
                      (("pellegrino",), ("pilgrim",)),  # non tradurre: parole
                      T("Il fango gli si e' seccato addosso, e sotto le crepe qualcosa si muove controcorrente.",
                        "The mud has dried on him, and beneath the cracks something moves against the current.")),
        ),
        "capo": {
            **_creatura("ibrido_profondo", T("il Signore della Piena", "the Lord of the Flood"),
                        (("signore", "piena"), ("lord", "flood")),  # non tradurre: parole
                        T("Lungo come una barca, seduto con la schiena dritta. Ha le mani giunte e i denti fuori dalle "
                          "labbra chiuse. Dove siede lui, il selciato e' gia' riva.",
                          "As long as a boat, sitting with a straight back. His hands are folded and his teeth show "
                          "outside his closed lips. Where he sits, the paving is already riverbank.")),
            "dove": ("cairo_docks", "cairo_room"),
        },
        "voci": (
            T("Acqua scura filtra fra le pietre e torna indietro.", "Dark water seeps between the stones and draws back."),
            T("Un remo batte sul selciato, a tempo.", "An oar beats on the paving, in time."),
            T("L'aria e' umida, e al Cairo non dovrebbe.", "The air is damp, and in Cairo it should not be."),
        ),
        "preavviso": T("Il Nilo, al Cairo, e' salito di un palmo in un minuto, e non e' il Nilo. Fra un quarto d'ora "
                       "arrivera' alle strade.",
                       "In Cairo the Nile has risen a hand's breadth in a minute, and it is not the Nile. In a quarter of "
                       "an hour it will reach the streets."),
        "arrivo": T("Un fiume che non e' sulle carte entra al Cairo dal porto, con tutte le sue barche.",
                    "A river that is on no map enters Cairo from the docks, with all its boats."),
        "ondate": (
            T("L'acqua sale di un altro gradino, e altri scendono dalle barche.",
              "The water rises another step, and others come down from the boats."),
            T("Le barche si aprono in due file. Al porto approda qualcuno che non ha bisogno di remare.",
              "The boats part into two rows. At the docks lands someone who has no need to row."),
        ),
        "vittoria": T("Il fiume sbagliato rientra nel suo letto, dovunque sia. Al Cairo il Nilo torna a essere uno solo.",
                      "The wrong river goes back to its bed, wherever that may be. In Cairo there is only one Nile again."),
        "fine": T("La piena cala da sola prima dell'alba. Ha lasciato barche legate a porte del secondo piano.",
                  "The flood goes down on its own before dawn. It has left boats tied to second-floor doors."),
        "annuncio": (
            T("Dal Cairo: due fiumi, uno di troppo", "From Cairo: Two Rivers, One Too Many"),
            T("Il nostro corrispondente misura il Nilo e trova due correnti. La seconda dovrebbe raggiungere il porto "
              "{quando}. Si cercano volontari che sappiano nuotare e, meglio ancora, impedire ad altri di farlo. Ne basta "
              "uno per cominciare.",
              "Our correspondent has measured the Nile and found two currents. The second should reach the docks "
              "{quando}. Volunteers are sought who can swim and, better still, stop others from doing so. One is enough "
              "to start with.")),
        "respinta": (
            T("Il Cairo all'asciutto", "Cairo Stays Dry"),
            T("La piena si e' fermata al porto, dove ha trovato ad aspettarla {nomi}. Il comune vende all'asta quaranta remi.",
              "The flood stopped at the docks, where {nomi} stood waiting. The city is auctioning forty oars."),
            T("La piena si e' fermata al porto, dove qualcuno l'aspettava. Il comune vende all'asta quaranta remi.",
              "The flood stopped at the docks, where someone stood waiting. The city is auctioning forty oars.")),
        "passata": (
            T("Acqua in casa, al Cairo", "Water in the House, in Cairo"),
            T("La piena e' arrivata al secondo piano, si e' guardata intorno e se n'e' andata. Il fango rimasto ha la "
              "forma di molte mani.",
              "The flood reached the second floor, looked around and left. The mud that remains has the shape of many "
              "hands.")),
    },
    # --------------------------------------------------------- Dreamlands
    "ali": {
        "zona": "dreamlands",
        "nome": T("La notte delle ali", "The Night of Wings"),
        "creature": (
            _creatura("cacciatore_notturno", T("un'ombra dalle ali di gomma", "a shadow with rubbery wings"),
                      (("ombra",), ("shadow",)),  # non tradurre: parole
                      T("Nera, liscia, senza faccia. Non fa rumore, nemmeno quando cade. Le dita cercano dove soffri il "
                        "solletico, e poi molto piu' in la'.",
                        "Black, smooth, faceless. It makes no sound, not even when it falls. Its fingers look for where "
                        "you are ticklish, and then go much further.")),
            _creatura("byakhee", T("un corriere delle stelle", "a courier from the stars"),
                      (("corriere",), ("courier",)),  # non tradurre: parole
                      T("Un po' corvo, un po' talpa, un po' morto. Ha una busta sigillata legata a una zampa, e il "
                        "destinatario sei tu.",
                        "Part crow, part mole, part corpse. A sealed envelope is tied to one leg, and it is addressed to "
                        "you.")),
        ),
        "capo": {
            **_creatura("byakhee", T("il vento con le mani", "the wind with hands"),
                        (("vento",), ("wind",)),  # non tradurre: parole
                        T("Lo vedi solo da cio' che tiene: foglie, piume, un cappello, una lanterna accesa. Le mani sono "
                          "molte, e nessuna e' la seconda di un'altra.",
                          "You see it only by what it holds: leaves, feathers, a hat, a lit lantern. The hands are many, "
                          "and no two of them make a pair.")),
            "dove": ("dlo_crocevia", "dreamlands_overworld"),
        },
        "voci": (
            T("Un battito d'ali passa sopra di te, e l'aria si ferma.", "A beat of wings passes above you, and the air stands still."),
            T("Una piuma nera cade verso l'alto.", "A black feather falls upward."),
            T("Le stelle si spengono una a una, e poi si riaccendono: era qualcosa in mezzo.",
              "The stars go out one by one, and then come back: something was in the way."),
        ),
        "preavviso": T("Nelle Dreamlands gli uccelli sono scesi a terra e camminano. Fra un quarto d'ora il cielo sara' "
                       "di qualcun altro.",
                       "In the Dreamlands the birds have come down to the ground and are walking. In a quarter of an hour "
                       "the sky will belong to someone else."),
        "arrivo": T("Il cielo delle Dreamlands si riempie di ali che non fanno rumore. Cominciano a posarsi.",
                    "The sky of the Dreamlands fills with wings that make no sound. They are beginning to settle."),
        "ondate": (
            T("Un altro stormo gira sopra i sentieri, e scende.", "Another flock circles above the paths, and descends."),
            T("Tutte le ali si chiudono insieme. Al Crocevia il vento posa le mani a terra.",
              "All the wings close at once. At the Crossroads the wind lays its hands on the ground."),
        ),
        "vittoria": T("Il cielo delle Dreamlands si vuota, e gli uccelli ricominciano a usarlo, con prudenza.",
                      "The sky of the Dreamlands empties, and the birds start using it again, with caution."),
        "fine": T("Lo stormo riparte tutto insieme verso le stelle. Porta con se' la posta, e qualche destinatario.",
                  "The flock leaves all at once for the stars. It takes the mail with it, and some of the recipients."),
        "annuncio": (
            T("Previsioni per chi dorme: ali", "Forecast for Sleepers: Wings"),
            T("Gli ornitologi del sogno segnalano per {quando} un passaggio di specie non catalogate sulle Dreamlands. "
              "Dormire con le finestre chiuse non serve. Serve chi le aspetti al Crocevia, anche senza compagnia.",
              "The ornithologists of dream report that species unknown to science will pass over the Dreamlands {quando}. "
              "Sleeping with the windows shut will not help. What helps is someone to meet them at the Crossroads, even "
              "without company.")),
        "respinta": (
            T("Cielo sgombro sulle Dreamlands", "Clear Skies over the Dreamlands"),
            T("Lo stormo ha cambiato rotta dopo aver incontrato {nomi}. Le piume rimaste non si spazzano: tornano su.",
              "The flock changed course after meeting {nomi}. The feathers it left behind cannot be swept up: they rise."),
            T("Lo stormo ha cambiato rotta: al Crocevia c'era qualcuno ad aspettarlo. Le piume rimaste non si spazzano: "
              "tornano su.",
              "The flock changed course: someone was waiting at the Crossroads. The feathers it left behind cannot be "
              "swept up: they rise.")),
        "passata": (
            T("Lo stormo si e' posato", "The Flock Has Settled"),
            T("Per tutta la sera nessuno, nelle Dreamlands, ha guardato in su. All'alba le ali sono ripartite. Chi manca "
              "all'appello risultera' in viaggio.",
              "All evening no one in the Dreamlands looked up. At dawn the wings left again. Those missing from the roll "
              "call will be listed as travelling.")),
    },
}

ORDINE = ("marea", "processione", "galera", "banchetto", "piena", "ali")
