# Note della sottosessione `magia`

Ramo: `claude/traduzione-magia-e951b1` (cavato da `inglese`, f1db953).

## Come è fatta la traduzione

- **Incantesimi** (`world/spells.py`): `nome` e `descrizione` di tutte le 235
  voci sono `T(it, en)`. Il nome inglese è l'**originale** (chiave del
  dizionario, controllata su `research/site_corpus/helps/allspells.txt`).
- **Ricerca per nome**: `world.spells.trova_incantesimo(testo)` accetta l'id
  (`shocking_grasp`), l'id con gli spazi, il nome italiano e il nome inglese,
  senza badare a maiuscole, apici, spazi e trattini bassi.
  `nome_incantesimo(id)` restituisce il T.
- **Effetti** (`world/magic.py`): gli effetti si risolvono in un `delay`, fuori
  dal comando, dove la lingua attiva è l'italiano. Per questo ogni messaggio
  arriva ai destinatari come T, e ognuno lo legge nella sua lingua.
  - I nomi nei testi usano `N(obj)`.
  - I colori `magia()`, `onirico()` e `pericolo()` sono ridefiniti in
    `magic.py` con `+`: la f-string di `world.colori.colora` appiattirebbe il T.
  - `_annuncia(caster, T(...), **mapping)` manda un messaggio colorato alla
    stanza con il mapping.
- **Oggetti, creature e varchi creati dagli incantesimi**: si creano con
  `_crea(typeclass, T(nome), location)`. La chiave resta l'italiano;
  `imposta_inglese` mette il nome inglese in `db.nome_en` e negli alias.
  Le descrizioni si salvano con `imposta_bilingue(obj, "desc", T(...))`.
- **Messaggi salvati negli script**: `applica_stato`, `rendi_invisibile`,
  `applica_danno_periodico`, `applica_cura_periodica` (`world/effetti.py`) e
  `applica_buff_temporaneo` (`world/sottorazze.py`) accettano un T come
  `messaggio_scadenza`, `messaggio_tick` e `messaggio_fine`. Lo salvano come
  attributi gemelli (`messaggio_scadenza` e `messaggio_scadenza_en`, ecc.).
- **Maschera** (MASK SELF, INCOGNITO): oltre a `db.maschera` ora si salva
  `db.maschera_en`.
- **Marchi** (BRAND): in `db.marchio` resta la chiave italiana
  ("Fiamma"...). Per mostrarla si usa `world.magic.nome_marchio(v)` o
  `MARCHI[v]`.
- **Prova di fumo**, senza server: tutti i 235 effetti di `_EFFETTI` chiamati
  con oggetti finti; ogni messaggio inviato è un T e si rende in tutte e due le
  lingue senza errori.

## Termini nuovi (italiano → inglese), da valutare per il glossario

| Italiano | Inglese | Note |
|---|---|---|
| Lancio degli Incantesimi | Spell Casting | skill |
| Maestria nei Rituali | Ritual Mastery | skill |
| lanciatore | caster | |
| tiro salvezza | saving roll | come in helps/spell_casting.txt |
| canalizzare | channel | |
| affaticato | fatigued | stato dopo un'interruzione |
| marchio (di un'arma), marchiare | brand | Fiamma/Gelo/Acido/Fulmine → Flame/Frost/Acid/Lightning |
| Antico (staff) | Immortal | come nelle pagine originali (Mortalize) |
| Orrore Cacciatore | Hunting Horror | |
| Guardiano degli Antichi | Elder Watcher | creatura di ELDER WATCHER |
| varco arcano | arcane gate | uscite create da Gate/Portal |
| punti Fama | Fame points | |
| allineamento | alignment | |
| pieta' (verso la divinita') | piety | WORSHIP/SACRIFICE |
| non-morto | undead | |
| ammaliare (vampiri) | mesmerize | |
| forma animale / umana | animal / human form | Licantropi |
| discendente / gruppo / potere (Lich) | scion / dynasty / power | da helps/lineage.txt |
| sangue / casata (Vampiri) | blood / house | da helps/lineage.txt |
| progenie / branco / lumen (Licantropi) | progeny / kin / lumen | da helps/lineage.txt |
| fasi lunari | new, waxing crescent, first quarter, waxing gibbous, full, waning gibbous, last quarter, waning crescent | |
| invitato/a, membro, membro del consiglio, leader | invited, member, council member, leader | gradi delle societa' |
| Loggia Massonica di Arkham | Arkham Masonic Lodge | societa' (nomi originali) |
| Ordine Esoterico di Dagon | Esoteric Order of Dagon | |
| Squarciatori del Velo | Renders of the Veil | |
| Arcanuum di Ulthar | Ulthar Arcanuum | |
| Guerrieri della Luce | Warriors of Light | |
| Cabal Du Quixotic | Cabal Du Quixotic | invariato |
| Biblioteca Yithiana | the Yithian Library | l'italiano qui non dice "Grande" |
| bambola voodoo, ciocca di capelli | voodoo doll, lock of hair | |
| cristallo focus | focus crystal | alias "focus crystal", "crystal" |
| Colui-che-e'-la-Porta | He-Who-Is-the-Gate | Yog-Sothoth |
| Capra Nera dei Boschi dai Mille Cuccioli | Black Goat of the Woods with a Thousand Young | Shub-Niggurath |

**Nomi degli incantesimi**: valgono quelli dell'originale anche dove
l'ortografia non è americana o sembra un errore. *Colour Spray*,
*Summon Familier*, *Invis*/*Mass Invis*/*Detect Invis*, *Armor of Ygolonac*,
*Protection Evil*/*Protection Good*, *Magical Duel*, *Mental Shield*,
*Curse of the Hunter*, *Animate Weapon* (it. "Anima Arma"). Dove l'italiano
aggiunge "(incantesimo)" per distinguerlo da una skill omonima, l'inglese ha
"(spell)": *Strength (spell)*, *Poison (spell)*, *Refresh (spell)*.
Nelle descrizioni si scrivono "color" e "familiar".

## Modifiche necessarie in file di altri incarichi

Le ho segnalate alla sottosessione `sistema`, che ha risposto di averle
fatte o di averle in corso sul suo ramo (punti 1–5). Al momento dell'unione
vanno controllate.

1. `world/colori.py` (`sistema`): `colora()` usa una f-string e appiattisce i
   T. Correzione: `return colore + testo + RESET`. `magic.py` non ne dipende
   più, ma gli altri moduli sì.
2. `typeclasses/scripts.py` (`sistema`):
   - `StatoScadenzaScript`, `EffettoPeriodicoScript` e
     `SottorazzaBuffExpireScript` devono leggere i messaggi con
     `attributo_T(self, "messaggio_scadenza")`, `attributo_T(self, "messaggio_tick")`
     (poi `.format(danno=...)`) e `attributo_T(self, "messaggio_fine")`, invece
     di `self.db.messaggio_*`.
   - Finché non cambia, quei messaggi escono in italiano.
3. `commands/cthulhu.py` (`sistema`):
   - `_trova_incantesimo_per_nome` va sostituita con
     `world.spells.trova_incantesimo`.
   - SPELLS, SPELL e CAST compongono righe con f-string attorno a
     `SPELLS[...]["nome"]` e `["descrizione"]` (ora T): servono
     `T(...).format(...)`.
4. `typeclasses/characters.py:357` (`sistema`): la maschera va mostrata con
   `desc_per(self, lingua_di(looker), "maschera")`.
5. `typeclasses/characters.py:378` (`sistema`): il messaggio passato a
   `interrompi_lancio` va avvolto in `T(...)`.
6. `world/mosse_speciali.py` (`personaggio`) e `commands/cthulhu_dream.py`
   (`altri_mondi`) chiamano `applica_stato(..., "messaggio")`: basta passare un
   T.
7. `world/skills.py` (`personaggio`): `nome_skill()` è usata nei messaggi di
   `lancia_incantesimo`. Se resta una str, il nome della skill esce
   nell'italiano. Lo stesso per `world/races.py:nome_razza` e
   `world/pk.py:messaggio_intoccabile` (`sistema`), usati come valori.
8. `commands/cthulhu_clan.py:160-171`, `_trova` (`comunicazione`):
   - `SOCIETA[...]["nome"]` ora e' un T;
   - per accettare tutte e due le lingue va confrontato con `.per("it")` e
     `.per("en")`; `.lower()` da' solo la lingua attiva.
9. `typeclasses/characters.py:579-580` (`sistema`): la riga di SCORE con
   divinita' e pieta' non e' tradotta.

## Altre decisioni

- **Messaggi alla stanza** (sottorazze, voodoo, culti):
  - usano `msg_contents(T(...), mapping={...})`: ogni destinatario vede il nome
    nella sua lingua e con le sue regole di visibilita';
  - effetto collaterale: dove prima il testo usava `caller.key`, ora vale anche
    la maschera (per esempio WERE GROWL in forma animale);
  - eccezione: i due messaggi di WERE CHANGE usano `N(caller)` (il nome vero),
    perche' la maschera viene impostata subito prima.
- **Fase lunare**: `fase_lunare()` restituisce un T; `luna_piena()` confronta
  `.per("it")`.
- **Maschera dei Licantropi**:
  - si salva con `imposta_bilingue`; quella predefinita e' "una bestia
    selvaggia" / "a savage beast";
  - se la scrive il giocatore, vale per tutte e due le lingue;
  - `maschera_en` si toglie al ritorno in forma umana.
- **Cristalli focus**:
  - `world/focus_crystal.py` ha ora `allinea_inglese()`, che COSTRUISCIMONDO
    trova da solo, per i cristalli gia' nel mondo e negli inventari;
  - anche `popola_cristalli_focus` allinea quelli che ritrova.
- **Input in inglese**:
  - i nomi delle divinita' sono uguali nelle due lingue;
  - i sottocomandi erano gia' inglesi;
  - gli incantesimi passano da `trova_incantesimo`.

## Errori dell'italiano notati (non corretti)

- worship.py, docstring del modulo: "literalmente" (solo per chi sviluppa).
- cthulhu_sottorazze.py, VAMPIRE ENHANCE: il messaggio dice "Forza e
  saggezza crescono", ma il buff alza solo `bonus_colpire`. E' un difetto di
  logica, non di lingua.

- spells.py, acid_rain: dice "vedi Controlla Meteo", ma l'incantesimo si chiama
  "Controllo del Tempo".
- spells.py, infravision: "incluso quella provocata" → "inclusa".
- spells.py, personalize_weapon: "Imbue un'arma" (meglio "Infonde"); in
  magic.py anche "Imbui {bersaglio}".
- spells.py, cure_critical e heal: dicono "punti ferita", il glossario
  "punti vita".
- spells.py, magical_campfire: periodo spezzato ("...vi si riposa accanto, a
  differenza del comando CAMP funziona...").

## Dubbi

- L'esempio di animate_weapon ("un pugnale forgiato da Carter") presuppone che
  la ricerca globale trovi anche i nomi inglesi. La ricerca è nel motore.
- `_effetto_locate_object` cerca solo nelle chiavi italiane (`db_key__icontains`).
  Chi gioca in inglese trova gli oggetti solo se scrive il nome italiano. Per
  cercare anche `nome_en` servirebbe una query sugli attributi: l'ho lasciato
  com'è.
