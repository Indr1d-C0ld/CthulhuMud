# Iniziare a Giocare

## Connettersi

CthulhuMud si gioca tramite un client telnet (o tramite il client web integrato, se disponibile sul server a cui ti connetti). Alla connessione viene mostrata la schermata di benvenuto, che spiega i due comandi fondamentali:

```
connect <nomeutente> <password>
```

per accedere a un account già esistente, oppure

```
create <nomeutente> <password>
```

per crearne uno nuovo. Se il nome utente o la password contengono spazi, vanno racchiusi tra virgolette doppie.

Con `create` entri subito: non serve riscrivere nome e password (`connect` è per le volte successive). Da lì **`gioca`** è tutto quello che serve per cominciare: se non hai ancora un personaggio te ne prepara uno, un investigatore alla Miskatonic University di Arkham, e ti mette in gioco; `gioca <nome>` gli dà il nome che vuoi. Chi preferisce scegliere tutto usa `charcreate`.

Prima di entrare con un personaggio sei in stato **OOC** (Out Of Character, fuori dal personaggio): da qui puoi creare un nuovo personaggio con `charcreate`, eliminarne uno con `chardelete <nome>`, oppure entrare in gioco con uno già esistente tramite `ic <nome>` (o semplicemente `ic` per riprendere l'ultimo personaggio usato). Un account può gestire più personaggi. Un personaggio di cui non hai finito la creazione compare nell'elenco con la nota «creazione da finire»: non si può giocare finché non la completi con `charcreate`. Nel mezzo di un combattimento non puoi uscire dal personaggio (`ooc`), passare a un altro né eliminarlo: prima devi fuggire (`flee`).

## Scegliere la lingua

CthulhuMud si gioca in **italiano** o in **inglese**, sullo stesso server e nello stesso mondo: altri giocatori possono leggere gli stessi avvenimenti nell'altra lingua. La lingua è un'impostazione dell'**account** e vale per tutti i suoi personaggi.

- Alla schermata d'ingresso, prima di entrare, `LINGUA ITALIANO` mostra il gioco in italiano e `LANGUAGE ENGLISH` in inglese. La scelta diventa la lingua dell'account, sia che tu lo crei in quel momento (`create`) sia che tu entri con uno che hai già (`connect`). Se non scegli nulla, l'account tiene la lingua che ha.
- In gioco, `LINGUA` da sola mostra la lingua in uso; `LINGUA ITALIANO` o `LINGUA INGLESE` la cambiano, subito.

I comandi funzionano in tutte e due le lingue, qualunque lingua si sia scelta. Il Codex esiste anche in inglese: *The CthulhuMud Codex*, nella stessa pagina della guida.

## Creare un personaggio

Il comando `charcreate` avvia un menu guidato a più passaggi, che si può interrompere e riprendere in qualsiasi momento richiamando di nuovo `charcreate`. La prima schermata offre anche **Gioca subito**, che fa la stessa cosa di `gioca`: professione a caso fra le cinque della Miskatonic, attributi già pronti, nome plausibile. Altrimenti ti vengono proposte tre modalità:

- **Guidata**: scegli tu, passo per passo, prima la razza e poi la professione di partenza (le professioni disponibili sono filtrate in base alla razza scelta, dato che non tutte le combinazioni razza/professione hanno senso narrativo).
- **Preimpostato**: scegli tra una serie di personaggi già pronti, uno per ogni professione di partenza disponibile — un modo rapido per iniziare subito senza passare per ogni scelta.
- **Casuale**: razza, professione, attributi e nome vengono tirati a caso per te. Se il risultato non ti convince puoi rigenerare tutto da capo quante volte vuoi, prima di accettarlo definitivamente.

In tutti e tre i casi, alla fine del processo ti viene sempre proposto un nome per il personaggio: puoi accettare quello suggerito o sceglierne uno tu. Il nome deve avere da 3 a 20 lettere dell'alfabeto latino (le accentate vanno bene, cifre, spazi e trattini no), non può essere uno dei nomi riservati allo staff e al sistema (`admin`, `staff`, `sistema`, `immortale`, i nomi dei canali e simili, anche scritti con accenti o con cifre al posto delle lettere), e non deve essere già preso — e "già preso" non significa soltanto da un altro giocatore: **non puoi chiamarti come un personaggio non giocante già esistente nel mondo**. Se scegli, per dire, il nome del gioielliere di Arkham, il gioco te lo rifiuterà con un messaggio dedicato. La ragione è concreta: in un mondo testuale ci si riferisce alle persone per nome, e due abitanti omonimi renderebbero ambiguo ogni `look`, `kill` o `give` rivolto a quel nome. Vale anche per i nomi proposti dalla modalità casuale, che vengono verificati con lo stesso criterio prima di esserti offerti.

La **professione di partenza** determina non solo il punto di partenza nel mondo (ogni professione ha una propria stanza/area di respawn e, in molti casi, una propria stanza MORGUE dove finiscono i tuoi cadaveri) ma anche l'insieme iniziale di skill allenabili. Cambiare professione più avanti nel gioco resta comunque sempre possibile (vedi il capitolo *Il Personaggio* per il comando PROF).

Al termine della creazione il personaggio parte con un piccolo pacchetto di risorse iniziali (HP, mana, movimento, qualche punto Practice/Train) pronto per essere allenato da subito.

## I primi comandi utili

Una volta in gioco, alcuni comandi ti torneranno utili da subito:

- `look` — mostra di nuovo la stanza in cui ti trovi.
- `score` — la tua scheda personaggio completa (attributi, HP/mana/movimento, sanity, valuta locale, eventuale divinità/pietà se già scelta una fede, eventuale sottorazza).
- `help` (`aiuto`) — finché il personaggio è sotto il livello 5, una pagina breve con i primi passi; poi l'indice degli argomenti, che si vede sempre con `help all` (`aiuto tutto`).
- `ask <chi> [argomento]` (`chiedi`) — parla con un personaggio del gioco.
- `notebook` (`taccuino`) — gli indizi dell'indagine in corso e il prossimo passo.
- `help <comando>` — l'aiuto specifico su un comando.
- `who` (`chi`) — chi altro è connesso in questo momento.
- `quit` (`esci`) — esce dalla sessione corrente (o da tutte le sessioni, a seconda della sintassi usata).

I capitoli successivi di questo Codex approfondiscono ogni sistema di gioco nel dettaglio: razze e sottorazze, professioni e progressione delle skill, magia, combattimento, economia, comunicazione e i luoghi del mondo.

## La prima indagine: Il caso Harlow

Chi comincia alla Miskatonic University trova il Dr. Armitage in sala comune: `CHIEDI ARMITAGE` apre **Il caso Harlow**. Uno studente manca da tre notti e qualcosa fischia sotto l'università. L'indagine insegna giocando i comandi di tutti i giorni (muoversi, guardare i dettagli di una stanza, parlare, usare una luce, combattere) e il `TACCUINO` dice in ogni momento che cosa fare dopo.

- Dura una quindicina di minuti e si può interrompere quando si vuole.
- Ha **due finali**, che dipendono da come si affronta l'ultima scena.
- Il premio è 100 punti esperienza (il primo livello), 60 monete d'oro, 2 practice e un'impresa (n. 20001).
- La può giocare chiunque raggiunga l'università, una volta sola per personaggio. Ogni giocatore ha la propria.

È un contenuto originale di questo porting: non viene dal CthulhuMUD di partenza.

**La protezione dei primi passi.** Sotto il livello 3 i mostri non attaccano per primi. Se sei tu ad attaccarli si difendono, quindi `VALUTA` (`CONSIDER`) prima di `ATTACCA`.

## Le indagini di Arkham

Il caso Harlow ti prende per mano; le altre indagini no. Si risolvono ragionando, e gli indizi si trovano in qualunque ordine.

| Comando | A che cosa serve |
|---|---|
| `GUARDA <cosa>`, `CHIEDI <chi> <argomento>` | trovare gli indizi; le parole in evidenza sono quelle che rispondono |
| `TACCUINO` | rileggere indizi e deduzioni |
| `COLLEGA <indizio> <indizio>` (`COMBINE`) | unire due indizi: se il nesso c'è, nasce una deduzione |
| `SCEGLI` (`CHOOSE`) | decidere il finale, nel luogo giusto e quando hai capito abbastanza |
| `TACCUINO AIUTO` (`NOTEBOOK HINT`) | un suggerimento, se ti sei fermato |

Un nesso sbagliato costa un punto di sanità (una volta sola per coppia, e mai sotto i 30 punti). Le abilità aprono qualche scorciatoia, ma nessuna è obbligatoria.

**Il necrologio di domani** comincia all'Osservatore di Arkham, in via College Est: `CHIEDI GIORNALISTA`. Quattro persone sono morte il giorno dopo che il giornale aveva ricevuto il loro necrologio, e il quinto porta il tuo nome.

- Non si combatte: va bene per qualunque personaggio, anche al livello 0.
- Ha **tre finali**. Uno richiede di scoprire un nome che il gioco non ti dirà.
- Il premio è 300 punti esperienza, 150 monete d'oro, 3 practice e un'impresa (n. 20002), una volta sola per personaggio.

**La frequenza morta** comincia a Radio WHPL, in viale Peabody Nord: `CHIEDI SPEAKER`. La stazione spegne a mezzanotte, ma alle tre trasmette lo stesso, con la voce di Wanda Kowalski, la tecnica di notte, morta cadendo dal tetto.

- È un delitto con quattro sospettati, e **il colpevole non è lo stesso per tutti**: cambia da giocatore a giocatore, e le prove con lui. Il nome che ti dà un amico può essere sbagliato per te.
- `COLLEGA` serve anche a confrontare una prova con un sospettato: `COLLEGA CENERE ATTORE`. Da sola una prova non basta mai.
- Puoi chiedere la confessione (`CHIEDI <chi> CONFESSIONE`) a **uno solo** dei quattro. Se sbagli, un finale si chiude per sempre.
- Ha **quattro finali**, e anche accusare la persona sbagliata è uno di questi.
- Il premio è 400 punti esperienza, 200 monete d'oro, 4 practice e un'impresa (n. 20003), una volta sola per personaggio.

**Il dormiente** comincia alla Casa di Riposo di Arkham, in via Derby Est: `CHIEDI INFERMIERA`. Nella stanza nove un uomo dorme da trentacinque anni e non è invecchiato di un giorno. Stamattina aveva le occhiaie.

- La casa ha **due lati**. Nella stanza nove, `SOGNA` ti porta sempre nell'altro: senza tiri, senza incubi e senza mostri. `SVEGLIATI` ti riporta ai piedi del letto.
- Ogni nesso unisce **un indizio da sveglio e uno trovato in sogno**. Se due indizi vengono dalla stessa parte, il gioco te lo dice.
- A caso chiuso, chi vive lì cambia: tu lo vedi com'è finita la tua storia, un altro giocatore com'è finita la sua.
- Ha **quattro finali**. Tre sono in vista; il quarto è una parola che qualcuno, in città, ti ha quasi detto.
- Il premio è 400 punti esperienza, 200 monete d'oro, 4 practice e un'impresa (n. 20004), una volta sola per personaggio.

A `CHIEDI` rispondono anche gli altri abitanti degli edifici di Arkham: il loro mestiere, le voci che girano, qualche consiglio.

## I comandi si scrivono in italiano

Ogni comando del gioco si può scrivere **sia in italiano sia in inglese**:
sono lo stesso comando. `GUARDA` e `LOOK` fanno la stessa cosa, come
`ABBRACCIA` e `HUG`, `ATTACCA` e `KILL`, `SCHEDA` e `SCORE`.

Valgono anche per i comandi dell'account, quelli che si usano fuori dal
personaggio: `CHI` (`WHO`), `ESCI` (`QUIT`), `SCRIVI` (`PAGE`),
`GIOCA` (`IC`), `FUORIPERSONAGGIO` (`OOC`), `CREAPERSONAGGIO`
(`CHARCREATE`), `ELIMINAPERSONAGGIO` (`CHARDELETE`), `SESSIONI`,
`OPZIONI`, `COLORI`, `STILE`, `CAMBIAPASSWORD`, `CANALE`, `AIUTO`
(`HELP`), `LINGUA` (`LANGUAGE`).

I nomi inglesi vengono dalla fonte originale e restano validi per sempre:
chi li conosce già non deve reimpararli, chi comincia adesso non deve
impararli affatto.

### Il prontuario

Quasi centocinquanta comandi (lo staff ne ha altri) più duecento social
sono tanti, e la pagina di
aiuto di uno alla volta non aiuta a farsene un'idea d'insieme. Per quello
c'è il prontuario:

| comando | cosa mostra |
|---|---|
| `comandi` | le categorie disponibili |
| `comandi <categoria>` | tutti i comandi di quella categoria, con descrizione |
| `comandi tutto` | l'elenco completo |
| `comandi cerca <parola>` | cerca fra nomi e descrizioni |

Per ogni comando il prontuario mostra il nome italiano, quello inglese
fra parentesi e una riga di descrizione. `PRONTUARIO` funziona come
sinonimo di `COMANDI`.

Resta valido `HELP <nome>` per l'aiuto completo di un singolo comando: il
prontuario dà la mappa, HELP dà il dettaglio.

### I social

I duecentoquattro social hanno anch'essi un nome italiano: `SORRIDI`,
`INCHINATI`, `PERNACCHIA`, `SBADIGLIA`, `ABBRACCIA`. Non compaiono nel
prontuario — sarebbero più numerosi di tutto il resto messo insieme — e
si consultano con `HELP`.

## Giocare con un client grafico: la mappa automatica

CthulhuMUD Redux si gioca benissimo con un semplice telnet, ma con un
client grafico la mappa si disegna mentre cammini e quattro barre (Vita,
Mana, Movimento e Sanità mentale) restano sempre aggiornate.

### Arkham, il client consigliato

**Arkham** è il client fatto apposta per questo gioco, per PC (costruito su
[Mudlet](https://www.mudlet.org/)) e per Android. Oltre a mappa e barre ti
riporta da solo nei luoghi già visitati, tiene un taccuino con note e
preferiti e apre la mappa anche senza rete.

| | |
|---|---|
| scaricare l'ultima versione | [github.com/Indr1d-C0ld/CthulhuMUD-Mudlet/releases/latest](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet/releases/latest) |
| manuale per Windows | [PC · Windows x64 portatile](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet#pc--windows-x64-portatile) |
| manuale per Linux | [PC · Avvio su Linux](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet#pc--avvio-su-linux) |
| macOS, o un Mudlet già installato | [Usare un altro Mudlet](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet#usare-un-altro-mudlet) |
| manuale per Android | [Android](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet#android) |
| comandi del client | [Comandi locali](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet#comandi-locali) |
| repository | [github.com/Indr1d-C0ld/CthulhuMUD-Mudlet](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet) |

Arkham si collega via Telnet in chiaro: scegli una password che non usi
altrove.

### Dal browser

Anche il client web del sito ha la mappa, le barre e i pulsanti per le
uscite e i comandi più usati, comodi sul telefono. La mappa resta nella
memoria di quel browser. Un tocco su una stanza vicina ti ci porta; i
percorsi guidati, le note e la mappa senza rete sono solo in Arkham.

### Il pacchetto semplice per Mudlet

Chi vuole solo la mappa e le barre nel proprio Mudlet può importare il
pacchetto che si trova in `client/mudlet/` nel repository del gioco. Non va
usato nello stesso profilo di Arkham: i due mappatori si ostacolano.

1. **Toolbox → Package Manager → Install**, e scegli
   `CthulhuMudRedux.xml`.
2. Riconnettiti. Deve comparire la riga *"CthulhuMUD Redux: pacchetto
   attivo"*.
3. Scrivi `mappa` per aprire la finestra della mappa.

Il GMCP in Mudlet 5 è acceso di serie: non c'è nulla da abilitare. La
prova che funzioni è immediata — se dopo il collegamento vedi i valori di
Vita e Mana nel pannello laterale, i dati stanno già arrivando.

### I comandi del pacchetto

| comando | cosa fa |
|---|---|
| `mappa` | apre (o riaggancia) la finestra della mappa |
| `mappadiag` | diagnostica: dice cosa arriva e dove si è inceppato |
| `barre on` | barre di stato in fondo, **con la Sanità mentale** |
| `barre off` | le nasconde (impostazione di partenza) |

Maiuscole e minuscole sono uguali: `MAPPA` funziona come `mappa`. In
inglese gli stessi comandi sono `map`, `mapdiag` e `bars on`/`bars off`.

Le barre in fondo sono spente di serie perché il pannello laterale di
Mudlet mostra già Vita, Mana e Movimento, e delle barre in basso
coprirebbero l'ultima riga di testo. Restano disponibili per un motivo
solo: il pannello laterale non conosce la Sanità mentale.

### Cosa fa

Il server manda fuori banda due pacchetti: la stanza corrente a ogni
spostamento (numero, nome, area, uscite e lingua) e i valori vitali al collegamento
e a ogni variazione. Il pacchetto li traduce in una mappa che si costruisce
da sola e in quattro barre — Vita, Mana, Movimento e Sanità mentale.

### Perché una parte della mappa resta storta

Nel mondo di CthulhuMUD circa un terzo delle uscite (200 su 518) ha un
**nome proprio** (`tribunale`, `navata`) invece di una direzione
cardinale, e 154 stanze su 252 hanno solo uscite cardinali, contando
anche `dentro` e `fuori`.
È una caratteristica del MUD originale, che questo porting ha conservato.

Mudlet sa disporre sulla griglia solo le direzioni cardinali. Il server
manda perciò le uscite **divise in due gruppi**, e il pacchetto le tratta
di conseguenza: le cardinali vanno sulla griglia, quelle con nome proprio
diventano collegamenti speciali — cliccabili e utilizzabili per lo
speedwalk, ma senza una posizione geometrica.

In pratica le vie di Arkham e il relitto dello U-29 vengono disegnati
ordinatamente, mentre gli interni degli edifici pendono di lato. Le stanze
si possono trascinare a mano dove si preferisce: Mudlet salva la posizione.

Un collegamento viene tracciato solo quando **entrambe** le stanze sono
già state visitate: finché non hai messo piede nella destinazione,
l'uscita esiste nel gioco ma non ancora sulla mappa.
