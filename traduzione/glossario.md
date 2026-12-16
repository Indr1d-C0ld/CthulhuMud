# Glossario italiano → inglese

Termini fissi della traduzione. Vale per il gioco, il sito, il pacchetto
Mudlet e il Codex. Lo mantiene il referente (la sessione principale): le
sottosessioni propongono i termini nuovi nelle loro note
(`traduzione/note/<incarico>.md`).

Regola generale: dove l'italiano traduce un nome dell'originale inglese di
CthulhuMUD, si torna all'**originale** (chiavi dei dizionari, citazioni
della fonte nei commenti, `research/site_corpus/`). Lovecraft nella forma
canonica inglese. Ortografia americana.

## Il gioco

| Italiano | Inglese | Note |
|---|---|---|
| CthulhuMud ITA Redux | CthulhuMud ITA Redux | nome del gioco, invariato |
| il Codex | the Codex | il manuale |
| personaggio | character | |
| giocatore | player | |
| account | account | |
| staff, amministratore, costruttore | staff, admin, builder | |
| Immortale (membro dello staff) | Immortal | mai «Antico»: si confonde coi Grandi Antichi del Mythos |
| livello | level | |
| esperienza (XP) | experience (XP) | |
| remort | remort | |
| professione | profession | |
| professioni per principianti / avanzate | newbie / advanced professions | |
| razza | race | |
| sottorazza | subrace | Licantropi/Lich/Vampiri |
| abilità (skill) | skill | |
| incantesimo | spell | |
| disciplina (magica) | discipline | |
| componente materiale | material component | |
| lanciare (un incantesimo) | cast | |
| allenare / esercitarsi / imparare / dibattere | train / practice / learn / debate | comandi originali |
| impresa | deed | |
| missione (Ufficio Taglie) | mission | comando MISSION, `commands/cthulhu_pk.py` |
| quest | quest | comando QUEST, `commands/cthulhu_imprese.py` |
| società segreta, clan | society, clan | |
| divinità, culto | god, worship | |
| sanità mentale | sanity | |
| follia | insanity, madness | |
| orrore | horror | tipo_orrore |
| terapia | therapy | |
| punti ferita (HP) | hit points (HP) | nel codice italiano «punti ferita» o «HP», mai «punti vita»/«PV» |
| mana | mana | |
| movimento | movement (moves) | |
| fame, sete | hunger, thirst | |
| sogno, sognare | dream, dreaming | |
| le Terre del Sogno | the Dreamlands | |
| il mondo della veglia | the waking world | |
| uccisione fra giocatori (PK) | player killing (PK) | |
| taglia, caccia | bounty, hunt | |
| seguace | follower | |
| gruppo | group | |
| canale | channel | |
| bacheca | board | |

## Attributi

| Italiano | Inglese | Abbreviazione |
|---|---|---|
| Forza | Strength | STR |
| Intelligenza | Intelligence | INT |
| Saggezza | Wisdom | WIS |
| Destrezza | Dexterity | DEX |
| Costituzione | Constitution | CON |
| Fortuna | Luck | LUCK |
| Carisma | Charisma | CHA |

## Razze

| Italiano | Inglese | Plurale |
|---|---|---|
| Umano | Human | Humans |
| Profondo | Deep One | Deep Ones |
| Mi-Go | Mi-Go | Mi-Go |
| Shoggoth | Shoggoth | Shoggoths |
| Yithiano | Yithian | Yithians |
| Zoog | Zoog | Zoogs |
| Licantropo | Werewolf | Werewolves |
| Lich | Lich | Liches |
| Vampiro | Vampire | Vampires |

## Denaro

| Italiano | Inglese |
|---|---|
| Oro | Gold |
| Dollari | Dollars |
| Corone | Crowns |
| Rame | Copper |
| Yuggos | Yuggos |
| banca, deposito, prelievo, saldo | bank, deposit, withdrawal, balance |
| negozio, negoziante | shop, shopkeeper |
| locanda, albergo | inn, hotel |
| armadietto | locker |
| fucina, forgiare | forge, forging |

## Luoghi

| Italiano | Inglese |
|---|---|
| Arkham | Arkham |
| Università Miskatonic | Miskatonic University |
| Sala Comune | Common Room |
| il Cairo | Cairo |
| il relitto dello U-29 | the wreck of the U-29 |
| Ulthar | Ulthar |
| il Villaggio degli Zoog | the Zoog Village |
| la Grande Biblioteca (yithiana) | the Great Library (of the Yithians) |
| obitorio | morgue |
| stanza di partenza (RECALL) | recall room |

Le vie e gli edifici di Arkham hanno i nomi inglesi di Lovecraft e del
gioco originale (Garrison Street, French Hill, Rivertown, Pickman...):
dove l'italiano li ha tradotti, si torna all'originale.

## Uscite e direzioni

| Italiano | Inglese | Alias |
|---|---|---|
| nord, sud, est, ovest | north, south, east, west | n, s, e, w |
| nordest, nordovest, sudest, sudovest | northeast, northwest, southeast, southwest | ne, nw, se, sw |
| su, giù | up, down | u, d |
| fuori, dentro | out, in | |

## Equipaggiamento

| Italiano | Inglese |
|---|---|
| arma, armatura, scudo, elmo | weapon, armor, shield, helmet |
| impugnare, indossare, togliere | wield, wear, remove |
| inventario | inventory |
| cadavere | corpse |
| munizioni | ammunition |
| luce, torcia, lanterna | light, torch, lantern |
| cristallo focus | focus crystal |

## Decisioni sui nomi originali (audit del 15 dicembre 2026, LIN-11, LIN-14)

- **Mi-Go** sempre col trattino, anche nei nomi delle professioni
  (*Mi-Go Scientist*, *Mi-Go Surgeon*), benché la fonte scriva *Migo*: il
  nome originale resta in `nome_originale` dove c'è.
- **Y'ha-nthlei** nella grafia canonica di Lovecraft, anche negli epiteti
  generati (*of Y'ha-nthlei*).
- **Colour Spray** resta con la grafia britannica: è il nome originale
  dell'incantesimo (chiave `colour_spray`), un'eccezione voluta alla regola
  dell'ortografia americana. I testi descrittivi usano comunque *color*.
- **Armory** all'americana anche per *Abdul's Armory* (come *Falcon
  Armory*), benché la guida originale scriva *Armoury*.
