# Note della sottosessione `staff`

Ramo: `claude/traduzione-staff-855046`, cavato da `inglese` (f1db953).

## File tradotti

| File | T() | Controllo (anche `--soglia 1`) |
|---|---|---|
| `game/commands/cthulhu_building.py` | 88 | tutto a zero |
| `game/commands/cthulhu_building_advanced.py` | 270 | tutto a zero |
| `game/commands/cthulhu_staff.py` | 70 | tutto a zero |
| `game/commands/cthulhu_admin.py` | 59 | tutto a zero |
| `game/world/staff.py` | 4 | tutto a zero |
| `game/world/costruisci_mondo.py` | 48 | 2 DA TRADURRE voluti, in `allinea_lingua()` (vedi sotto) |
| `game/server/conf/at_server_startstop.py` | 0 | niente da tradurre: solo log del server |
| `game/server/conf/at_initial_setup.py` | 0 | niente da tradurre: la funzione è vuota |

Tutti i comandi hanno `help_en`. Per quelli che vengono da Evennia
(building, admin) l'inglese è l'originale di Evennia 6.1, adattato a ciò
che dice l'italiano di oggi. Per i comandi di CthulhuMUD (HOLYLIGHT,
RESTORE, FREEZE...) i termini vengono dagli `helps/*.txt` della fonte.

## Costruire in due lingue: la sintassi

**Nome inglese fra parentesi quadre**, subito dopo quello italiano. Vale
in `create`, `dig` (stanza e uscite), `open` (uscite), `tunnel` (stanza)
e `name`:

```
dig cucina[kitchen];cuc = nord, dispensa[pantry];disp
open navata[nave];nav, sagrestia[sacristy] = #123
create spada[sword];lama
tunnel n = casa di mike[Mike's house]
name lanterna = lanterna rotta[broken lantern];rotta
```

- Il nome fra quadre va in `db.nome_en` e diventa un alias, con
  `world.lingua.imposta_inglese`.
- Le direzioni (nord, su, fuori...) prendono il loro nome inglese da
  sole: lo fa `typeclasses/exits.py`.
- Ho scelto le parentesi quadre perché `ObjManipCommand` di Evennia usa
  già `;` (alias), `:` (typeclass), `/` (attributi), `,` (più oggetti) e
  `=`.

**Lo switch `/en`**:

- `desc/en [<obj> =] <descrizione inglese>` scrive `db.desc_en`.
- `desc/en <obj> =`, senza testo, toglie `desc_en`: torna a valere la
  descrizione italiana.
- `desc/edit/en <obj>` apre l'editor su `desc_en`. L'attributo modificato
  si ricorda in `caller.db.evmenu_target_attr`, che si toglie all'uscita.
- `name/en <obj> = <nome inglese>[;alias;alias]` imposta `nome_en` e gli
  alias inglesi, che **prendono il posto** di quelli inglesi dati prima.
- `name/en <obj> =`, senza nome, toglie `nome_en` e gli alias inglesi.

**Con `@set`** l'aiuto ricorda che ogni attributo testuale ha il suo
gemello `_en` (`set here/desc_en = ...`). Per il nome conviene `name/en`:
`set obj/nome_en` non aggiunge l'alias.

**TUNNEL** ora accetta anche le abbreviazioni inglesi: `sw w nw u/up d/down
in out`, oltre a quelle italiane `so o no su giu de fu`. `n ne e se s`
sono uguali nelle due lingue, e `o` resta ovest. La stanza creata senza
nome si chiama "Un luogo qualsiasi", in inglese "Some place".

## Termini nuovi (italiano → inglese)

| Italiano | Inglese | Dove |
|---|---|---|
| congelare / scongelare, congelato | freeze / unfreeze, frozen | FREEZE |
| incarnato | incarnate | INCARNATE, SWITCH |
| attivo / disattivo (stato di un interruttore) | on / off | HOLYLIGHT, WIZINVIS, CLOAK, WIZLOCK, NEWLOCK, PERMAPK |
| emettere, emesso | emit, emitted | EMIT |
| Immortale | Immortal | staff |
| nome inglese | English name | costruzione |
| V / F (booleani di examine) | T / F | examine |
| N/D | N/A | examine, scripts |
| intervallo / prossimo / ripet. | intval / next / rept | colonne di scripts, come in Evennia |
| `<senza nome>` | `<unnamed>` | spawn |
| un luogo qualsiasi | some place | tunnel |
| infrastruttura / topologia / popolamento / script globali | infrastructure / topology / population / global scripts | COSTRUISCIMONDO/elenco |
| hub newbie | newbie hubs | descrizioni delle fasi |
| NPC di ambientazione | ambient NPCs | descrizioni delle fasi |
| scenografia | scenery | descrizioni delle fasi |
| ufficio taglie | bounty office | descrizioni delle fasi |
| mostri erranti | wandering monsters | descrizioni delle fasi |
| terapeuti della sanità mentale | sanity therapists | descrizioni delle fasi |

## Decisioni

- **Messaggi a chi non ha dato il comando** (restore, advance, freeze,
  slay, peace, incarnate, goto, bamfin/bamfout predefiniti, boot,
  userpassword, perm, teleport/tonone): partono come `T` verso `obj.msg`,
  `session.msg` o `msg_contents`, così ciascuno li legge nella sua lingua.
- **Testi scritti dallo staff** (il testo di EMIT e WALL, il motivo del
  BOOT, BAMFIN/BAMFOUT personalizzati): restano come li ha scritti.
- **WALL**: non usa più `SESSION_HANDLER.announce_all()`, che scrive dritto
  al portal e salta `ServerSession.data_out`. Così l'annuncio usciva nella
  lingua di chi lo lancia. Ora c'è un ciclo `sessione.data_out(text=...)`
  su ogni sessione, anche prima del login.
- **Conferme** (destroy, ban, scripts, spawn): in inglese il prompt
  mostra `[yes]/no` o `[Y]/N`. Le risposte si leggevano già anche come
  yes/y/n/no: la logica non è cambiata.
- **COSTRUISCIMONDO**:
  - le descrizioni delle fasi nelle liste sono diventate `T(...)` sul
    posto; moduli, funzioni e ordine non sono cambiati;
  - le stampe della console (`verboso=True`) restano italiane, marcate
    `# non tradurre`;
  - quello che arriva allo staff (`costruiscimondo`, `/elenco`) è
    tradotto;
  - le due descrizioni che compone `allinea_lingua()` ("nomi e alias
    inglesi delle uscite-direzione", "inglese di world.X") le traduce,
    al momento di mostrarle, la nuova `testo_fase()`.
- **Testo italiano riscritto, stesso risultato a schermo**: in
  `@tag/search` il modello "Trovat%s … oggett%s" è diventato due frasi
  intere ("Trovato … oggetto" / "Trovati … oggetti"), perché in inglese il
  plurale si fa diversamente. In `@typeclass` e `@cpattr` alcune f-string
  spezzate sono state riunite.
- **Aiuto italiano ampliato** (righe nuove, nessuna riga cambiata):
  `create`, `desc`, `dig`, `tunnel`, `name`, `open` e `set` spiegano come
  si dà l'inglese.

## Per il referente

1. **`allinea_lingua()` di `costruisci_mondo.py`** (non l'ho toccata):
   - il controllo vi segnala 2 DA TRADURRE: le righe con "nomi e alias
     inglesi delle uscite-direzione" e `f"inglese di world.{info.name}"`.
     Basta un `# non tradurre` su quelle due righe: la traduzione a video
     la fa già `testo_fase()`;
   - **difetto**: un modulo che non si importa aggiunge a `esito["errori"]`
     una tupla di tre elementi `(modulo, "import", errore)`, mentre i
     consumatori spacchettavano `for etichetta, err in esito["errori"]`.
     Al primo modulo rotto la stampa finale e il comando
     `costruiscimondo` sarebbero andati in ValueError. Ho reso tolleranti
     i due consumatori, che sono miei (`errore[0]`, `errore[-1]`). Va
     bene anche uniformare la tupla in `allinea_lingua()`.
2. **ADVANCE** compone i messaggi di `sale_di_livello()`
   (`world/esperienza.py`, incarico `personaggio`) con `unisci`: escono
   tradotti solo se quella funzione restituisce `T`.
3. **Difetti di codice ereditati da Evennia**, non toccati:
   - in `@copy`, "C'e' stato un errore copiando %s." non riceve mai il
     nome dell'oggetto;
   - in `@spawn`, `_update_existing_objects` usa `n_updated` indefinito
     se `batch_update` solleva un'eccezione.

   Corretto invece, perché rompeva il comando: `_search_by_object_type`
   (examine/script, examine/channel) andava in KeyError su `{objtype}`.

## Errori dell'italiano notati (non corretti)

- FREEZE (`cthulhu_staff.py`): «congelato/a da uno Immortale» → «da un
  Immortale».
- Docstring di RESTORE: «300o livello» → «300° livello».
- Docstring di TUNNEL: elenca le direzioni `n,ne,e,se,s,sw,w,nw`, `u,d`,
  `i,o`, ma il codice accettava `so o no su giu de fu`.
  - Ora funzionano anche `sw w nw u d`.
  - `i` non funziona.
  - `o` vuol dire ovest, non fuori.

  L'`help_en` elenca le direzioni giuste.

## Come è stato verificato

- `strumenti/controlla_traduzioni.py`, anche con `--soglia 1`: numeri
  nella tabella in cima.
- `importa_moduli.py` senza errori per tutti gli otto moduli.
- Prova dei comandi con `EvenniaCommandTest`, su un database di prova in
  memoria, senza server. Lo script è fuori dal repository e non è
  committato.
  - In italiano e in inglese (lingua attiva) sono stati provati 58
    comandi o varianti fra building avanzato, staff e admin: nessuna
    eccezione, e le uscite sono nella lingua giusta.
  - Per `dig`, `open`, `create`, `tunnel`, `desc/en`, `name/en` è stato
    verificato che `nome_en`, `desc_en` e gli alias inglesi finiscano
    negli oggetti, e che le uscite-direzione prendano north/east/west.
- Non provato dal vivo: la consegna destinatario per destinatario (i
  messaggi T ad altri giocatori, WALL alle sessioni). Va verificata con
  il server avviato, dopo l'unione.
