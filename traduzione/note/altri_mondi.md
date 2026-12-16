# Note della sottosessione `altri_mondi`

Ramo: `claude/traduzione-altri-mondi-bbfa27` (cavato da `inglese`, f1db953).

## File fatti

Tutti i 19 file dell'incarico, piu' un modulo nuovo di supporto:

- `game/world/altri_mondi_lingua.py` (nuovo): `allinea(obj, nome=T, desc=T, alias=())`
  per i costruttori "trova o crea"; `it()`/`en()` per estrarre una lingua da un dato.
  `allinea` scrive la descrizione solo se quella italiana attuale e' vuota o uguale
  ai dati: una descrizione riscritta a mano dallo staff non si tocca.

Controllo (`strumenti/controlla_traduzioni.py`): 557 `T()`, zero ERRORE, DA TRADURRE,
AIUTO, anche con `--soglia 1`. Restano 7 DUBBIO "inglese identico all'italiano": sono
nomi propri gia' inglesi (Anubis Hotel, Falcon Armory, Hatheg Way, Barzai Street,
Xarnes Street, Atal Way, Calico Cross). Tutti i moduli si importano
(`strumenti/importa_moduli.py`).

L'italiano e' identico carattere per carattere: i letterali sono stati avvolti in
`T()` da uno script che lavora sull'AST, e un secondo script confronta ogni
letterale con la versione di f1db953. Le sole differenze sono le f-string diventate
`T(...).format(...)` (mostri, movimento, seguaci), che producono lo stesso italiano.

## Prova su una copia del database (niente server)

Su una copia di `game/server/evennia.db3` (960 oggetti, mondo gia' costruito) ho
lanciato due volte tutti i costruttori e i popolamenti della sezione, piu'
`mostri.allinea_inglese()` e `seguaci.allinea_inglese()`:

- primo giro: 0 oggetti nuovi, 79 mostri allineati, 20 NPC di scena aggiornati
  (battute inglesi), stanze, uscite, NPC e mercanti esistenti con nome, alias e
  descrizione inglesi;
- secondo giro: 0 oggetti nuovi, 0 aggiornamenti (idempotente).

## Come funziona nei miei file

- **Stanze, uscite, NPC, mercanti, oggetti fissi**: i dati sono `T(it, en)`; i
  costruttori creano con la chiave italiana (`it(nome)`, mai `key=T(...)`: con uno
  staff che gioca in inglese la chiave nascerebbe inglese) e poi `allinea()`, sia
  sull'oggetto nuovo sia su quello ritrovato.
- **Uscite che non sono direzioni**: ogni costruttore ha l'inglese accanto
  (`USCITE_NEGOZI_EN`, `USCITA_NAVE_EN` al Cairo, `USCITE_EN` negli hub alieni,
  `("temple", ())` a Ulthar, `offshore`/`docks` e le due uscite verso il relitto nel
  sottomarino). Si applica solo se la chiave dell'uscita e' ancora quella dei dati
  (un'uscita rinominata a mano non si tocca). Tutti i nomi e alias inglesi sono stati
  confrontati con i 862 nomi di comando, alias e social del CharacterCmdSet e
  dell'AccountCmdSet: nessuna collisione. Scartato "bow" (e' un social): l'uscita
  verso il tubo di prua usa "fore".
- **Mostri**: `BESTIARIO` ha `nome`, `descrizione`, `frasi_ambiente` come `T()` e
  `alias_en`. `crea_mostro()` (anche dal ripopolamento) li fa nascere bilingui;
  `mostri.allinea_inglese()` allinea quelli gia' vivi dal `bestiario_chiave` (nome,
  alias, descrizione e battute solo se ancora quelle del bestiario).
- **Battute ambientali** (mostri e NPC di scena): due liste gemelle,
  `db.frasi_ambiente` e `db.frasi_ambiente_en` (stesso ordine), scritte da
  `mostri.imposta_frasi_ambiente(npc, frasi)`. `mostri_movimento.frase_bilingue()`
  le ricompone in un `Testo`: ogni giocatore nella stanza la legge nella sua lingua.
  **Chi da' frasi_ambiente agli NPC in altri file (arkham, popola_npc_ambientazione)
  puo' usare la stessa funzione**: senza `frasi_ambiente_en` la battuta resta
  italiana per tutti.
- **Messaggi dei mostri** (aggressione, aiuto ai compagni, inseguimento, arrivo,
  partenza): `T(...).format(npc=N(npc), ...)` mandati con `msg_contents`, quindi a
  ciascuno nella sua lingua anche dal tick (fuori dai comandi).
- **Seguaci**: i nomi di RECRUIT sono `T()` con alias inglesi (dog, beggar, cat,
  sailor); `seguaci.allinea_inglese()` allinea i reclutati esistenti; ORDER trova il
  seguace anche per nome inglese o alias.
- **Merci dei mercanti alieni**: voci con `T()` (chiave, nome, descrizione),
  salvate nel formato di `economia` (`campo` + `campo_en`, vedi sotto).
- **Oggetti di scena** del Cairo e degli Zoog: formato concordato con `arkham`,
  `(parole, T(testo), parole_en)`.
- `help_en` per DREAM, WAKE, TAME, ORDER.

## Termini scelti (proposte per il glossario)

### Creature (bestiario)

| Italiano | Inglese | Note |
|---|---|---|
| un ghoul | a ghoul | |
| un cultista incappucciato | a hooded cultist | |
| un ibrido dei Profondi | a Deep One hybrid | |
| una mummia custode | a guardian mummy | |
| uno sciacallo mutato | a mutated jackal | |
| un cane di Tindalos | a Hound of Tindalos | canonico |
| un byakhee | a byakhee | |
| un piccolo shoggoth | a small shoggoth | |
| un gug | a gug | |
| una bestia lunare | a moon-beast | canonico (Kadath) |
| un cacciatore notturno | a night-gaunt | la descrizione (alato, nero, senza volto, pelle come corno, muto, afferra e porta via) e' quella dei night-gaunt di Lovecraft: torno al nome canonico invece di "night hunter" |
| un marinaio annegato | a drowned sailor | |

I messaggi dei mostri cominciano con l'articolo minuscolo come in italiano
("a ghoul lunges at ...", come "un ghoul si avventa su ...").

### Luoghi

| Italiano | Inglese |
|---|---|
| Il Bazaar del Cairo, I Moli sul Nilo, Le Porte della Città | The Cairo Bazaar, The Nile Docks, The City Gates |
| Le Piramidi di Giza, La Sfinge, La Grande Moschea | The Pyramids of Giza, The Sphinx, The Great Mosque |
| La Cittadella Britannica, L'Area Amministrativa | The British Citadel, The Administrative Area |
| La Strada Rialzata, Gli Slums | The Causeway, The Slums |
| botteghe del Bazaar | Anubis Hotel, Cloth Merchant, Farmers' Stall, Abdul's Armoury, Winemaker's Shop, Falcon Armory, Bazaar Bakery (nomi della guida originale, `guides_cairo.txt`; "Armoury" e' grafia del nome proprio) |
| In Mare Aperto | On the High Seas |
| il Khedivè | the Khedive |
| Il Grande Tempio di Ulthar, La Fucina di Maro | The Great Temple of Ulthar, Maro's Forge |
| Il Crocevia delle Dreamlands | The Dreamlands Crossroads |
| Il Bosco Incantato | the Enchanted Wood |
| Nei Pressi di Nir / di Hatheg, Lungo il Fiume Skai | Near Nir / Near Hatheg, Along the River Skai |
| stanze di Zoog Village | nomi della mappa originale dove leggibili dalle chiavi: The North Gate, In the Pond, The Cozy Pond, The Tree of Souls, The High Temple, The Chamber of Elders, Slorril's Home, Jhilorin's Burrow, In the Fungus, The Gem Cavern... |
| relitto dello U-29 | Portside of the U-29, Starboard Side of the U-29, Conning Tower, Aft/Forward Torpedo Tubes, Cramped Torpedo Tube (Stern/Bow), Infirmary... |
| Acque Scure al Largo della Costa | Dark Waters off the Coast |
| Moli Passeggeri di Arkham | Arkham Passenger Docks (come `arkham`) |
| La Barriera del Diavolo | Devil Reef (canonico) |
| Padre Dagon, Madre Hydra | Father Dagon, Mother Hydra |
| la Grande Razza (di Yith) | the Great Race |
| il Pozzo Cieco | the Blind Shaft |
| la nave madre (Mi-Go) | the mothership |
| tok'l | tok'l |

### Uscite (non direzioni)

nave/imbarco → ship/embark; largo/mare → offshore/sea; moli/molo → docks/dock, pier;
tempio → temple; botteghe del Bazaar → anubis hotel/hotel, cloth merchant/cloth,
farmers stall/stall, abduls armoury/armoury, winemakers shop/winemaker, wine,
falcon armory, bakery/bread; uscite verso il relitto → "into the wreck - ..." con
alias aft/stern e fore. Hub alieni: vedi `USCITE_EN` in `rooms_hub_alieni.py`
(terraces, nest, temple of dagon/dagon, blind shaft/shaft, surface, dive, vault,
surgery, bay, depot, hold, duct, descend, ascend, quarry, mines, library, nave,
archives, trapdoor/hatch, gateway, yithian library...).

## Modifiche necessarie in file di altri incarichi

1. **`sistema`, `world/colori.py`**: `colora()` e' `f"{colore}{testo}{RESET}"`, che
   appiattisce un `T()` nella lingua attiva (`pericolo(T(...))` diventa una str
   italiana fuori dai comandi). Proposta: `return colore + testo + RESET` (resta un
   `Testo`). Nei miei file intanto compongo `COLORE + T(...) + RESET` a mano. Dettagli
   anche nelle note condivise (`altri_mondi-colori.md`).
2. **`magia`, `world/effetti.py`**: `applica_stato(..., messaggio_scadenza)` salva il
   messaggio in `script.db.messaggio_scadenza`. `cthulhu_dream.py` ora passa un
   `T()` (l'incubo che svanisce): andrebbe salvato con `imposta_bilingue(script,
   "messaggio_scadenza", messaggio)` e riletto con `attributo_T`. Finche' non c'e',
   il salvataggio lo riduce all'italiano (nessun errore).
3. **`economia`**: `popola_hub_alieni.py` usa `world.economia.inventario_per_db` se
   c'e' (ramo economia), altrimenti produce lo stesso formato (`campo` + `campo_en`).
   `crea_mercante()` riceve la chiave italiana e una descrizione `T()`; l'inglese del
   mercante lo do io con `allinea()`. Funziona con entrambe le versioni di
   `crea_mercante`.
4. **`arkham`, `world/scenografia.py`**: chiamo `aggiungi_ed(stanza, parole, testo,
   parole_en)`; se la funzione non ha ancora `parole_en` (prima dell'unione) ripiego
   su `aggiungi_ed(stanza, parole, testo)`.
5. **`staff`, `world/costruisci_mondo.py`** (facoltativo): `CAMPI_BESTIARIO` copia
   `frasi_ambiente` ai mostri che non le hanno; lo fa in italiano. Non serve
   cambiarlo: `mostri.allinea_inglese()` (fase "lingua inglese") scrive anche
   `frasi_ambiente_en`.

## Errori dell'italiano notati (non corretti: l'italiano non si tocca)

- `rooms_cairo.py`, la Sfinge: "Il volto consumato **dalla** Sfinge" (dovrebbe essere
  "della Sfinge"). L'inglese dice "The worn face of the Sphinx".
- `popola_hub_alieni.py`: "**un** Yithiano in consultazione" (altrove nello stesso
  file "Lo Yithiano", "uno scriba"): sarebbe "uno Yithiano".
- `rooms_ulthar.py`: l'uscita "su" dalla cripta ha alias "s", lo stesso di "sud"
  altrove. Nella cripta c'e' solo quell'uscita, quindi non rompe nulla; in inglese la
  direzione prende "up"/"u" da sola.
- `rooms_cairo.py` e simili: gli alias italiani delle direzioni usano "o" per ovest
  (in inglese "w" arriva da `DIREZIONI`).

## Decisioni e dubbi

- `cthulhu_seguaci.py`, TAME: il messaggio alla stanza ora usa `mapping` (il nome di
  chi addomestica come lo vede ciascuno). Differenza minima rispetto a prima: un
  personaggio mascherato appare con la maschera invece che con la chiave.
- Pronomi inglesi: Zoog e sacerdoti "he", la custode delle uova e la Profonda del
  mercato "she" (l'italiano e' femminile), creature e Mi-Go "it". I seguaci reclutati
  "of their own accord".
- Misure in unita' americane dove l'italiano da' metri ("thirteen feet tall",
  "hundreds of feet"), coerente con l'ambientazione nel Massachusetts.
- Gli alias inglesi dei nomi delle stanze (es. "the cairo bazaar") li aggiunge
  `imposta_inglese` da solo: innocui.
