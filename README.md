<p align="center">
  <img src="game/web/static/website/images/banner_cthulhumud.webp" alt="CthulhuMud Redux: il gioco di ruolo online basato sui miti di Cthulhu" width="100%">
</p>

<h1 align="center">CthulhuMud ITA Redux</h1>

<p align="center">
  <b>Il porting italiano, open source, dello storico MUD lovecraftiano CthulhuMUD</b><br>
  ricostruito da zero sul motore Evennia, giocabile in italiano e in inglese
</p>

<p align="center">
  🇮🇹 Italiano · 🇬🇧 <a href="README.en.md">English version</a>
</p>

<p align="center">
  <img alt="Evennia 6.1.0" src="https://img.shields.io/badge/Evennia-6.1.0-4b8bbe?style=for-the-badge">
  <img alt="Python 3.13" src="https://img.shields.io/badge/Python-3.13-3776ab?style=for-the-badge&logo=python&logoColor=white">
  <img alt="Django 6.0" src="https://img.shields.io/badge/Django-6.0-0c4b33?style=for-the-badge&logo=django&logoColor=white">
  <img alt="Licenza GPL-3.0" src="https://img.shields.io/badge/licenza-GPL--3.0-blue?style=for-the-badge">
  <br>
  <img alt="Lingue: italiano e inglese" src="https://img.shields.io/badge/lingue-italiano%20%C2%B7%20English-009246?style=flat-square">
  <img alt="Telnet sulla porta 8889" src="https://img.shields.io/badge/telnet-8889-555?style=flat-square">
  <img alt="Client web" src="https://img.shields.io/badge/client-web%20%2B%20telnet-6f42c1?style=flat-square">
  <img alt="GMCP per Mudlet" src="https://img.shields.io/badge/GMCP-Mudlet-e05d44?style=flat-square">
  <img alt="Mondo ricostruibile dal codice" src="https://img.shields.io/badge/mondo-ricostruibile%20dal%20codice-2ea44f?style=flat-square">
  <img alt="In esercizio su Balthasar" src="https://img.shields.io/badge/in%20esercizio-Balthasar-2ea44f?style=flat-square">
  <img alt="Pannello di regia" src="https://img.shields.io/badge/regia-%2Fcthulhumud--admin-8a6d3b?style=flat-square">
  <img alt="App Android" src="https://img.shields.io/badge/app-Android-3ddc84?style=flat-square&logo=android&logoColor=white">
</p>

> [!NOTE]
> **Questa è la versione pubblica del progetto**: tutto il codice del gioco, del sito, del pannello di regia e dell'app Android, il Codex e il pacchetto Mudlet. Non contiene i segreti, il database del gioco in esercizio e il corpus di ricerca (un mirror della documentazione di cthulhumud.com, che non è nostro). Si aggiorna con `strumenti/esporta_pubblico.py` dal repository privato di lavoro.
>
> Si gioca su `timrouter.dns.army`, porta 8889 (telnet), o dal browser su [timrouter.dns.army/cthulhumud](https://timrouter.dns.army/cthulhumud/).
>
> Il client multipiattaforma [Arkham](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet) è disponibile per Windows, Linux, macOS e Android. [Scarica il client](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet/releases/latest).

## Indice

- [Che cos'è](#che-cosè)
- [Due lingue](#due-lingue)
- [Cominciare in un minuto](#cominciare-in-un-minuto)
- [Le indagini di Arkham](#le-indagini-di-arkham)
- [Il mondo vivo](#il-mondo-vivo)
- [Il gioco in cifre](#il-gioco-in-cifre)
- [Come si presenta](#come-si-presenta)
- [Il mondo](#il-mondo)
- [I sistemi di gioco](#i-sistemi-di-gioco)
- [Il Codex](#il-codex)
- [Giocare con Arkham, dal browser o con Mudlet](#giocare-con-arkham-dal-browser-o-con-mudlet)
- [Struttura del repository](#struttura-del-repository)
- [Ripristino e re-inizializzazione](#ripristino-e-re-inizializzazione)
- [In esercizio su Balthasar](#in-esercizio-su-balthasar)
- [La regia](#la-regia)
- [L'app Android della regia](#lapp-android-della-regia)
- [Stato, audit e difetti noti](#stato-audit-e-difetti-noti)
- [Cronologia](#cronologia)
- [Licenza e crediti](#licenza-e-crediti)

## Che cos'è

*CthulhuMud ITA Redux* è un MUD: un gioco di ruolo testuale e multigiocatore, ambientato negli anni '20 dei Miti di H. P. Lovecraft. È il porting integrale, in italiano, dello storico [CthulhuMUD](https://www.cthulhumud.com/) in lingua inglese, un MUD derivato da Merc 2.1 attraverso ROM 2.3 e SunderMud 1.0.

Non contiene una sola riga del codice originale. È stato scritto da zero in Python sul motore [Evennia](https://www.evennia.com/), studiando in modo esaustivo la documentazione pubblica del sito originale: 1040 pagine fra help file, guide e manuali per gli Immortali. Ogni regola nel codice e nel manuale è etichettata in uno di due modi:

- **confermata dalla fonte**, con il riferimento al file del corpus da cui viene;
- **scelta di design del porting**, quando la fonte tace su un dettaglio necessario per rendere giocabile la meccanica.

Si gioca via telnet su `timrouter.dns.army`, porta 8889, con il nostro client **[Arkham](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet/releases/latest)** per PC e Android (è il modo consigliato: [manuale](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet#readme)), oppure dal browser su [timrouter.dns.army/cthulhumud](https://timrouter.dns.army/cthulhumud/). In tutti e due la mappa si disegna da sola. Ogni comando si può scrivere sia in italiano sia in inglese: `GUARDA` e `LOOK`, `ATTACCA` e `KILL`, `SCHEDA` e `SCORE` sono lo stesso comando, e così anche fuori dal personaggio: `CHI` e `WHO`, `ESCI` e `QUIT`, `GIOCA` e `IC`.

## Due lingue

Dal dicembre 2026 si gioca anche in **inglese**: ogni giocatore sceglie la sua lingua, sullo stesso server e nello stesso mondo. Alla schermata d'ingresso `LANGUAGE ENGLISH` o `LINGUA ITALIANO`; la scelta diventa la lingua dell'account, sia quando lo si crea sia quando ci si collega. In gioco `LINGUA` mostra e cambia la scelta, che vale per l'account e per tutti i suoi personaggi. Il sito ha il selettore *Italiano · English* in alto a destra (e `?lang=en` negli indirizzi), il client web si apre nella lingua del sito, il pacchetto Mudlet parla la lingua del giocatore e c'è il Codex in inglese.

L'italiano resta la lingua di partenza: ogni testo ha l'inglese accanto, nello stesso punto del codice. Le regole della traduzione sono in [TRADUZIONE.md](TRADUZIONE.md), il glossario in [traduzione/glossario.md](traduzione/glossario.md). Il README in inglese è [README.en.md](README.en.md).

![La stessa scena vista nello stesso momento da un giocatore in inglese e da uno in italiano](docs/comunicazione/2026-12-14-due-lingue/immagini/3-stessa-scena-due-lingue.jpg)

<sub>La stessa scena nella Sala Comune della Miskatonic, vista nello stesso momento da Ellery, che gioca in inglese, e da Bruno, che gioca in italiano: anche il Dr. Armitage risponde a ciascuno nella sua lingua.</sub>

Nel codice ci sono **8.601 testi bilingui** (`T(italiano, inglese)`), nessuno rimasto solo in italiano secondo lo strumento di controllo [`strumenti/controlla_traduzioni.py`](strumenti/controlla_traduzioni.py); stanze, uscite, oggetti e PNG hanno nome e descrizione inglesi negli attributi `nome_en` e `desc_en`.

## Cominciare in un minuto

1. **`create <nome> <password>`**: l'account nasce e si entra subito, senza riscrivere nulla.
2. **`gioca`**: un investigatore già pronto alla Miskatonic University di Arkham ([`game/world/gioca_subito.py`](game/world/gioca_subito.py)). Chi vuole scegliere razza, professione e nome usa `charcreate`.
3. **`chiedi armitage`**: comincia **Il caso Harlow** ([`game/world/caso_harlow.py`](game/world/caso_harlow.py)), un'indagine guidata di circa quindici minuti che insegna il gioco giocando. Quattro stanze, due testimoni, cinque indizi, una creatura e **due finali**; `taccuino` ricorda gli indizi e il prossimo passo.

Per chi comincia ci sono anche una pagina d'aiuto breve (`aiuto`; l'indice completo è `aiuto tutto`) e una protezione: sotto il livello 3 i mostri non attaccano per primi (si regola dalla regia). Lo scontro finale è tarato su un personaggio di livello 0: con dadi a seme fisso si vince 58 volte su 60.

## Le indagini di Arkham

Dopo il caso Harlow, che insegna, ci sono le indagini vere: si risolvono ragionando, senza che il gioco dica ogni volta il passo successivo. Il motore ([`game/world/indagini/`](game/world/indagini/)) è comune a tutti i casi.

- **`guarda`** e **`chiedi`** raccolgono gli indizi, in qualunque ordine, dai luoghi e dai personaggi della città.
- **`taccuino`** li conserva. **`collega <indizio> <indizio>`** (`combine`) ne ricava una deduzione, se il nesso c'è; un nesso sbagliato costa un punto di sanità.
- **`scegli`** (`choose`) decide il finale, nel luogo giusto e quando si è capito abbastanza.
- **`taccuino aiuto`** dà un suggerimento a chi si è fermato. Le abilità aprono scorciatoie, ma nessuna è obbligatoria e non si combatte.

Il primo caso è **Il necrologio di domani**: all'Osservatore di Arkham arrivano necrologi di persone ancora vive, e l'ultimo porta il nome di chi gioca. Dodici indizi, quattro deduzioni, tre luoghi nuovi e **tre finali**. Si comincia con `chiedi giornalista`, in redazione. Premio: 300 punti esperienza, 150 monete d'oro, 3 practice e un'impresa. È un contenuto originale di questo porting.

Il secondo è **La frequenza morta**: Radio WHPL spegne a mezzanotte, ma alle tre di notte trasmette lo stesso, con la voce della tecnica morta tre settimane prima. Quattro persone avevano un motivo per ucciderla, e **il colpevole cambia da giocatore a giocatore**: lo estrae il gioco all'apertura del caso, e con lui cambiano le prove. Tredici indizi, cinque deduzioni, due luoghi nuovi e **quattro finali**; una sola confessione da chiedere, e a chi la chiedi conta. Si comincia con `chiedi speaker`, a Radio WHPL. Premio: 400 punti esperienza, 200 monete d'oro, 4 practice e un'impresa. Anche questo è un contenuto originale.

Il terzo è **Il dormiente**: nella stanza nove della Casa di Riposo un uomo dorme da trentacinque anni senza invecchiare, e una mattina ha le occhiaie. La casa ha **due lati, quello sveglio e quello sognato**: in fondo al letto `sogna` porta nell'altro, senza tiri e senza incubi, e `svegliati` riporta indietro; ogni deduzione unisce un indizio di quassù e uno di laggiù. Tredici indizi, cinque deduzioni, quattro luoghi nuovi con quattro personaggi che esistono solo lì, e **quattro finali**, uno dei quali è una parola da trovare. Si comincia con `chiedi infermiera`, alla Casa di Riposo di via Derby Est. Il premio è lo stesso del secondo caso. Originale anche questo.

Rispondono a `chiedi` anche i 33 abitanti fissi degli edifici di Arkham, dall'archivista al custode del cimitero: ognuno ha il suo mestiere, le sue voci e qualche consiglio.

## Il mondo vivo

Dal 23 dicembre 2026 ad Arkham succede qualcosa anche quando non si gioca.

- **Il cielo cambia** ([`game/world/meteo.py`](game/world/meteo.py)). Arkham, Il Cairo e le Dreamlands hanno ognuno il suo clima, solo all'aperto e con le stagioni del calendario vero: a Natale ad Arkham nevica. La descrizione della stanza ha una riga in più, diversa di giorno e di notte, e un avviso arriva quando il tempo cambia. `meteo` lo dice quando serve.
- **Serve a qualcosa.** Controllo del Tempo agisce sull'area intera; Richiamo del Fulmine e Pioggia Acida chiedono l'aperto e il maltempo, come nella fonte; i Licantropi si ricaricano solo sotto la luna.
- **Esce un giornale**, *L'Osservatore di Arkham* ([`game/world/giornale.py`](game/world/giornale.py)): un numero al giorno, alle sei del mattino (ora italiana). La cronaca è vera (morti, cacce, indagini chiuse, nuovi arrivi delle ventiquattr'ore prima), con il tempo e gli orari della luna piena; il resto è inventato e cambia ogni giorno. In gioco si legge con `notizie`, sul sito alla voce *Giornale*, nelle due lingue. Sul sito, che è pubblico, **i nomi dei personaggi non compaiono**; chi uccide un altro giocatore non è mai nominato, e i finali delle indagini non si raccontano.
- **Il sabato sera qualcosa invade** ([`game/world/invasione.py`](game/world/invasione.py)): alle 21, ora italiana, ogni settimana in un'area diversa fra Arkham, Il Cairo e le Dreamlands. Sei temi, tre ondate, un capo. **Si affronta anche da soli**: quante creature arrivano, e quanto sono forti, dipende da chi c'è. Restano all'aperto, gli abitanti non vengono toccati, e se il tempo scade nessuno perde nulla. Il giornale la annuncia dal venerdì e la domenica racconta com'è andata; `invasione` dice dove si combatte, o quando sarà la prossima.
- **Chi perde la ragione vede cose che non ci sono** ([`game/world/allucinazioni.py`](game/world/allucinazioni.py)): sotto 30 di sanità arrivano suoni, voci e presenze che vede solo quel giocatore, più spesso sotto 10. Non tolgono nulla, e uscite, mappa, barre e indagini dicono sempre il vero.
- **`avvisi`** (`notify`) spegne o riaccende gli avvisi del tempo, del giornale e delle invasioni.

<p align="center">
  <img src="docs/immagini/giornale.png" alt="Un numero dell'Osservatore di Arkham sul sito: cronaca, cielo, lettere e annunci" width="80%">
  <br><sub>L'Osservatore di Arkham sul sito, dal server di prova.</sub>
</p>

<p align="center">
  <img src="docs/immagini/invasione.png" alt="La marea nera nel client web: dove sono le creature, e uno scontro in Via Water sotto la neve" width="80%">
  <br><sub>La marea nera, un'invasione del sabato, dal server di prova.</sub>
</p>

## Il gioco in cifre

| | | | |
|---:|:---|---:|:---|
| **253** | stanze | **518** | uscite |
| **222** | PNG nel mondo in esercizio | **12** | tipi di mostri nel bestiario |
| **6** | razze giocabili | **3** | sottorazze permanenti (Lich, Vampiro, Licantropo) |
| **16** | professioni di partenza | **39** | professioni avanzate |
| **289** | skill | **235** | incantesimi |
| **204** | social | **410** | comandi (social compresi) |
| **6** | società segrete | **20** | missioni, più 20 imprese |
| **≈ 77.000** | righe di Python, test esclusi (81.000 con la regia) | **164 + 159** | pagine di Codex, in italiano e in inglese |
| **8.601** | testi bilingui | **55** | regolazioni del gioco dal pannello di regia |

Le razze sono Umani, Profondi, Mi-Go, Shoggoth, Yithiani e Zoog. Fra le società ci sono la Loggia Massonica di Arkham, l'Ordine Esoterico di Dagon e i Guerrieri della Luce.

## Come si presenta

<p align="center">
  <img src="docs/immagini/sito.png" alt="La homepage del sito di gioco" width="88%">
  <br><sub>Il sito di gioco: registrazione, elenco dei personaggi, canali, guida, giornale e client web.</sub>
</p>

<table>
  <tr>
    <td width="50%" valign="top">
      <img src="docs/immagini/sessione_telnet.svg" alt="Una sessione di gioco via telnet">
      <p align="center"><sub>Via telnet: si entra in gioco, si esce dalla Sala Comune della Miskatonic University, si consulta la scheda.</sub></p>
    </td>
    <td width="50%" valign="top">
      <img src="docs/immagini/client_web.png" alt="Il client web con mappa, barre di stato, uscite e comandi da toccare">
      <p align="center"><sub>Il client web, senza installare nulla: mappa, barre e pulsanti, con i collegamenti ad Arkham in cima.</sub></p>
    </td>
  </tr>
</table>

Le immagini vengono da partite vere su un server di prova: il telnet è del 13 dicembre 2026, sito e client web del 22, il giornale del 23.

## Il mondo

<p align="center">
  <img src="docs/immagini/mappa_mondo.svg" alt="Mappa delle aree: il mondo della veglia e le Dreamlands" width="94%">
</p>

Il mondo è diviso in due metà, la veglia e il sogno, che si toccano in un punto solo: la Grande Biblioteca degli Yithiani.

- **Il mondo della veglia** (209 stanze, contando le 10 della Grande Biblioteca) ruota intorno ad **Arkham**: 36 vie e 72 edifici, dalla Miskatonic University al Commissariato. Ne fanno parte anche il **relitto dello U-29** sommerso, **il Cairo** con il suo Bazaar e la Sfinge, e le **aree non umane**: la città sommersa di Y'ha-nthlei, la Nave Madre dei Mi-Go e Yuggoth.
- **Le Dreamlands** (43 stanze) si raggiungono sognando, con il comando `DREAM`. Contengono **Ulthar**, il **Villaggio degli Zoog**, il Riformatorio e l'Ufficio Taglie di **Dylath-Leen** e i sentieri che li collegano. Due stanze si raggiungono solo seguendo l'indagine *Il dormiente*.
- **La Grande Biblioteca** degli Yithiani (10 stanze, già contate nella veglia) è un'area a sé: ci nasce chi gioca uno Yithiano, e da lì un varco porta a piedi al Crocevia delle Dreamlands. Per le regole del sogno (`DREAM`, `WAKE`) è nel mondo della veglia.

Ogni professione di partenza ha la propria stanza di **recall**, di **respawn** e, quasi sempre, un proprio **obitorio**. I "luoghi di partenza" della mappa sono questi, più le quattro stanze del caso Harlow, le tre del *Necrologio di domani*, le due della *Frequenza morta* e le due sveglie del *Dormiente*.

Circa un terzo delle uscite (200 su 518) ha un nome proprio (`tribunale`, `navata`) invece di una direzione, come nel MUD originale; 154 stanze su 252 hanno solo uscite cardinali, contando anche `dentro` e `fuori`. Le cifre sono quelle del mondo ricostruito da zero.

## I sistemi di gioco

Quello che segue è l'elenco dei sistemi implementati. Ognuno è descritto per esteso nel [Codex](#il-codex), con le fonti.

<details>
<summary><b>Personaggio e progressione</b></summary>

- `GIOCA` per cominciare subito, oppure creazione del personaggio guidata, preimpostata (16 personaggi pronti) o casuale. Non si può prendere il nome di un PNG esistente.
- Sette attributi, razze con difficoltà consigliata, professioni di partenza filtrate per razza.
- Professioni avanzate con condizioni d'accesso e imprese (*deed*) richieste, cambio di professione con `PROF`.
- Skill allenabili con `PRACTICE`, `LEARN`, `TRAIN` e `DEBATE`, livelli, perdita di XP alla morte, `REMORT`.
- Sottorazze permanenti con pool di risorse proprie: sangue per i Vampiri, potere per i Lich, lumen per i Licantropi.

</details>

<details>
<summary><b>Magia</b></summary>

- 235 incantesimi, dalle cure alla negromanzia, dai portali alla magia del caos.
- `CAST` e `RITUAL`, costo in mana, lancio non istantaneo con canalizzazione e interruzione.
- Portali, evocazioni, maledizioni, protezioni, metamorfosi, cristalli focus, bambole voodoo.
- Incantesimi che dipendono dal cielo: Controllo del Tempo, Richiamo del Fulmine, Pioggia Acida.

</details>

<details>
<summary><b>Combattimento e pericoli</b></summary>

- Round di combattimento, `WIMPY`, `FLEE`, mosse speciali (`DISARM`, `BASH`, `KICK`…), munizioni.
- Uccisioni fra giocatori con `KILL` e `MURDER`, taglie, protezione dei principianti, modalità `PERMAPK`.
- **Sanità mentale vera**: l'orrore la consuma e, quando scende, il personaggio compie azioni non comandate. Si recupera con la terapia o con la skill Psychology.
- Fame e sete, cadaveri che si decompongono, obitori.
- Mostri con bestiario, aggressività, inseguimento di chi fugge, movimento autonomo e ripopolamento.

</details>

<details>
<summary><b>Economia, società e gruppo</b></summary>

- Cinque valute regionali: Dollari, Oro, Corone, Rame e Yuggos.
- Negozi con orari, alberghi, banca con interessi, armadietti, forgiatura di armi e armature su incudine.
- Società segrete con ranghi e fondazione di clan, culto delle divinità con pietà, gruppi e seguaci con `ORDER`.
- Missioni dell'Ufficio Taglie, imprese e quest, con un'indagine guidata per chi comincia.

</details>

<details>
<summary><b>Comunicazione e interfaccia</b></summary>

- Canali di gioco, `TELL`, social (204), ignore, chat prima del login.
- Interfaccia interamente in italiano o in inglese, a scelta del giocatore, compresa la traduzione italiana di Evennia completata a mano (in origine era al 24%).
- Prontuario dei comandi, help in gioco, GMCP (`Room.Info`, `Char.Vitals`) per i client MUD.
- Orologio di gioco con il ritmo di Merc: un giorno di gioco ogni 30 minuti reali. Luna con un ciclo di 28 giorni di gioco, circa cinque ore e mezza reali.
- `METEO`, `NOTIZIE` e `AVVISI`: il tempo, il giornale quotidiano e quali avvisi ricevere.

</details>

<details>
<summary><b>Strumenti di staff</b></summary>

- Building completo tradotto: `@dig`, `@open`, `@create`, `@set`, `@lock`…
- `FREEZE`, `BOOT`, `BAN`, `WIZLOCK`, `SLAY`, `RESTORE`, `SWITCH`, `PEACE`.
- `COSTRUISCIMONDO` per ricostruire o verificare l'intero mondo dal codice.

</details>

## Il Codex

<p align="center">
  <img src="docs/immagini/codex.png" alt="Copertina, indice e capitolo sulle razze del Codex" width="94%">
</p>

Il [Codex di CthulhuMud](codex/codex_cthulhumud.pdf) è il manuale completo del gioco, 160 pagine in PDF. I sorgenti Markdown sono in [`codex/capitoli/`](codex/capitoli):

| Capitolo | Contenuto |
|---|---|
| [Introduzione](codex/capitoli/00_introduzione.md) | che cos'è il porting e come leggerlo |
| [Iniziare a giocare](codex/capitoli/01_iniziare.md) | connessione, creazione del personaggio, primi comandi, Mudlet |
| [Il Personaggio](codex/capitoli/02_personaggio.md) | razze, attributi, sottorazze, professioni, skill |
| [Magia e Incantesimi](codex/capitoli/03_magia.md) | lancio, mana, tiro salvezza, tutti gli incantesimi |
| [Combattimento, Sopravvivenza e Pericoli](codex/capitoli/04_combattimento.md) | combattimento, PK, sanità mentale, morte |
| [Economia, Società e Gruppo](codex/capitoli/05_economia_societa.md) | valute, negozi, banca, società, gruppi |
| [Il Mondo e i Suoi Luoghi](codex/capitoli/06_mondo_luoghi.md) | le aree, una per una |
| [Comunicazione, Fede e Poteri Speciali](codex/capitoli/07_comunicazione_speciali.md) | canali, divinità, poteri |
| [Appendice per lo staff](codex/capitoli/08_staff_building.md) | comandi di staff e di building |

Per ricompilarlo servono pandoc 3.9 e WeasyPrint 70.0, le versioni che hanno fatto i PDF: sono fissate con gli hash in [`codex/requirements.txt`](codex/requirements.txt) (pandoc arriva dentro `pypandoc-binary`). In un venv usa e getta, dalla radice del repo:

```bash
uv venv -p 3.13 /tmp/venv-codex
uv pip sync --python /tmp/venv-codex/bin/python --require-hashes codex/requirements.txt
P=$(dirname "$(find /tmp/venv-codex -name pandoc -type f | head -1)")
PATH=$P:/tmp/venv-codex/bin:$PATH bash codex/build.sh      # e codex/en/build.sh per l'inglese
```

Gli script scrivono le versioni che usano e avvisano se non sono quelle del lock; copiano il PDF anche negli statici del sito (poi `evennia collectstatic`). `CODEX_DATA=AAAA-MM-GG` davanti al comando rifà un'edizione con la sua data.

## Giocare con Arkham, dal browser o con Mudlet

### Arkham per PC e Android

È il client consigliato, in primo piano nella home del sito, nel client web e nel Codex. Gli indirizzi usati dal sito stanno in un punto solo, `ARKHAM` in [`game/web/lingua_web.py`](game/web/lingua_web.py).

[Arkham](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet) usa i messaggi GMCP del gioco per disegnare la mappa, aggiornare i quattro indicatori e guidarti fra le stanze visitate. Il taccuino permette di ritrovare un luogo cercando nelle note.

Nelle [release di Arkham](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet/releases/latest) trovi lo **ZIP portatile Windows x64** con Mudlet incluso (estrai tutto e avvia `Arkham.cmd`), il client Linux, il pacchetto per Mudlet su macOS, Windows e Linux e l’APK Android. I manuali sono nel suo repository: [Windows](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet#pc--windows-x64-portatile), [Linux](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet#pc--avvio-su-linux), [macOS e altri Mudlet](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet#usare-un-altro-mudlet), [Android](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet#android), [mappa](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet#pc--mappa-e-movimento), [comandi](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet#comandi-locali). Il collegamento Telnet è in chiaro, usa una password dedicata.

Se usi Arkham, tieni il pacchetto qui sotto in un profilo separato per evitare conflitti fra i due mapper.

### Il client web

Chi gioca dal browser ha accanto al testo la mappa, le quattro barre, le uscite e i comandi più usati da toccare. Sul telefono le barre stanno in alto, i pulsanti in basso e la mappa si apre sopra il testo.

<p align="center">
  <img src="docs/immagini/client_web_telefono.png" alt="Il client web sul telefono: il testo con le uscite da toccare, e la mappa aperta" width="60%">
</p>

- La mappa segue le regole di Arkham (il voto dei vicini, le 36 vie al loro posto) e resta nella memoria del browser. Un tocco su una stanza vicina ti ci porta. Percorsi guidati, taccuino e atlante offline restano solo in Arkham, i cui collegamenti sono in cima al pannello.
- Il plugin è [`cthulhu_pannello.js`](game/web/static/webclient/js/plugins/cthulhu_pannello.js), con lo stile in [`cthulhu_pannello.css`](game/web/static/webclient/css/cthulhu_pannello.css). Quando si collega manda `client_grafico`: solo da quel momento il gioco gli spedisce `Room.Info` e `Char.Vitals` ([`game/world/gmcp.py`](game/world/gmcp.py)). Una pagina vecchia rimasta nella memoria del browser non li riceve, e non stampa errori.
- Le barre, anche quelle di Arkham e Mudlet, ora si aggiornano dopo ogni comando e a ogni tick di rigenerazione, se qualcosa è cambiato. Prima si muovevano solo con un passo o una ferita.

### Pacchetto Mudlet incluso in questo repository

Il pacchetto in [`client/mudlet/`](client/mudlet) aggiunge a [Mudlet](https://www.mudlet.org/) una mappa che si disegna da sola mentre si cammina e quattro barre di stato: Vita, Mana, Movimento e Sanità mentale.

1. In Mudlet: **Toolbox → Package Manager → Install**, poi scegli `CthulhuMudRedux.xml`.
2. Riconnettiti: deve comparire la riga *"CthulhuMUD Redux: pacchetto attivo"*.
3. Scrivi `mappa` per aprire la finestra della mappa (maiuscole e minuscole sono uguali: va bene anche `MAPPA`).

| Comando | Cosa fa |
|---|---|
| `mappa` | apre o riaggancia la finestra della mappa |
| `mappadiag` | diagnostica: dice cosa arriva e dove si è inceppato |
| `barre on` / `barre off` | mostra o nasconde le barre in basso, Sanità mentale compresa |

In inglese gli stessi comandi sono `map`, `mapdiag` e `bars on`/`bars off`. Il pacchetto parla la lingua del giocatore, che il server gli manda con ogni stanza (campo `lingua` di `Room.Info`); con un server più vecchio la ricava dai comandi `LINGUA`/`LANGUAGE` e dagli alias usati. La mappa regge il cambio di lingua senza sdoppiare aree e uscite, e una stanza nuova non finisce mai sopra un'altra della stessa area (prima succedeva con `fuori` dopo un accesso in un interno).

Versione di Mudlet: va bene la 4 o la 5, consigliata l'ultima (5.1.2, novembre 2026). Il pacchetto usa solo funzioni di vecchia data dell'API della mappa, GMCP e le barre di Geyser; se manca `openMapWidget` (Mudlet più vecchi) apre la mappa nel pannello agganciato. È provato con il banco di prova qui sotto, non ancora dal vivo con la 5.1.2.

Il server manda le uscite in due gruppi: le cardinali finiscono sulla griglia, quelle con nome proprio diventano collegamenti speciali cliccabili. [`prova_mapper.lua`](client/mudlet/prova_mapper.lua) è un banco di prova che fa girare il mappatore fuori da Mudlet, con pacchetti `Room.Info` veri.

## Struttura del repository

```
game/                         il gioco (cartella di gioco di Evennia)
├── commands/                 49 moduli di comandi: gioco, staff, building, social
├── typeclasses/              personaggi, PNG, stanze, oggetti, script
├── tests/                    test automatici (evennia test) e tabella dei permessi
├── requirements.in           dipendenze dirette; requirements.txt e' il lock con gli hash
├── requirements-override.txt Twisted 26.10 sopra il vincolo twisted<25 di Evennia 6.1.0
├── world/                    113 moduli: regole, registri, costruzione del mondo
│   ├── lingua.py             le due lingue: T(italiano, inglese), lingua dell'account
│   ├── ban.py                i ban: una regola sola per BAN, regia e ogni via d'accesso
│   ├── regia/                API interna del pannello di regia, eventi, regolazioni
│   ├── costruisci_mondo.py   punto d'ingresso unico per ricostruire il mondo
│   ├── verifica_mondo.py     controlli di coerenza (costruiscimondo/verifica)
│   ├── gioca_subito.py       un personaggio pronto con un comando solo
│   ├── caso_harlow.py        l'indagine guidata di chi comincia
│   ├── indagini/             il motore delle indagini, i casi e le voci della gente di Arkham
│   ├── meteo.py              il tempo atmosferico, i climi e la luce della luna
│   ├── giornale*.py          L'Osservatore di Arkham: composizione e testi
│   ├── invasione*.py         l'invasione del sabato sera: ondate, forza, premi e testi
│   ├── allucinazioni.py      che cosa vede chi ha poca sanità
│   ├── avvisi.py             gli avvisi che ognuno sceglie di ricevere
│   ├── grazia.py             il tempo di grazia quando cade la linea in combattimento
│   ├── insegnanti.py         chi insegna che cosa, e fino a quale livello
│   ├── rooms_*.py            topologia delle aree
│   ├── popola_*.py           PNG, mostri, negozi, scenografia
│   ├── spells.py, magic.py   incantesimi e loro effetti
│   ├── skills.py             skill e gruppi di skill
│   └── professions_*.py      professioni di partenza e avanzate
├── server/
│   ├── conf/                 settings, secret_settings, hook di avvio, inputfunc,
│   │                         telnet.py (difese della porta telnet)
├── web/                      sito e client web, template tradotti, accesso.py (login del sito);
│                             static/vendor/: jQuery, Bootstrap, GoldenLayout, favico.js in locale;
│                             static/webclient/: lingua, mappa, barre e pulsanti del client web
└── locale/it/                traduzione italiana di Evennia (.po e .mo)
codex/                        il manuale: capitoli Markdown, PDF, build.sh, requirements.txt (pandoc, WeasyPrint)
└── en/                       il Codex in inglese
regia/                        il pannello di regia (aiohttp, venv suo): codice, pagine, mappa, test, deploy, lock
app-android/                  l'app Android Regia CthulhuMUD, con l'APK firmato in dist/
client/mudlet/                pacchetto Mudlet e banco di prova del mappatore
deploy/
├── systemd/                  servizio, watchdog e timer, con install.sh
└── apache/                   proxy HTTPS su /cthulhumud/, con install.sh
docs/immagini/                le immagini di questo README
docs/comunicazione/           note del diario della landing e post per X, con le immagini
traduzione/                   la traduzione inglese: glossario, incarichi, note
strumenti/                    controllo delle traduzioni e import dei moduli
TRADUZIONE.md                 le regole della traduzione
README.en.md                  questo README in inglese
```

## Ripristino e re-inizializzazione

Da un clone di questo repository il mondo si ricostruisce dal codice, con tutti i suoi abitanti. Provato il 13 dicembre 2026 su un ambiente di prova con Evennia 6.1.0, Django 6.0.11 e Python 3.13.5.

### Ambiente comune

```bash
uv venv -p 3.13 venv          # oppure: python3 -m venv venv
source venv/bin/activate
uv pip sync --require-hashes game/requirements.txt     # oppure: pip install --no-deps --require-hashes -r game/requirements.txt
```

### Prima partenza

Prima si crea `secret_settings.py` dal modello e ci si mette una `SECRET_KEY` lunga e casuale; poi si crea il database.

```bash
cd game
cp server/conf/secret_settings.esempio.py server/conf/secret_settings.py   # poi metti una SECRET_KEY tua
mkdir -p server/logs
evennia migrate
evennia collectstatic --noinput
EVENNIA_SUPERUSER_USERNAME=admin \
EVENNIA_SUPERUSER_PASSWORD='<password>' \
evennia start
```

Poi, in gioco, con l'account `admin`:

```
ic admin
costruiscimondo/elenco     elenca le fasi senza eseguirle
costruiscimondo            costruisce il mondo e avvia gli script globali
```

`COSTRUISCIMONDO` è idempotente: rilanciato su un mondo già costruito non crea nulla e conferma *"Nulla da creare: il mondo e' allineato al codice."*

> [!TIP]
> Il mondo ricostruito è più aggiornato di quello in esercizio. Nel database reale 70 mostri su 79 sono nati prima che il bestiario prevedesse il tipo di orrore e la sensibilità alla luna, e ne sono privi. Nel mondo ricostruito li hanno tutti.

## In esercizio su Balthasar

Dal 13 dicembre 2026 il gioco gira su Balthasar, ripartito dal database di questo backup e allineato al codice con `COSTRUISCIMONDO`.

| | |
|---|---|
| **Sito e client web** | [https://timrouter.dns.army/cthulhumud/](https://timrouter.dns.army/cthulhumud/), tramite Apache in HTTPS |
| **Telnet** | `timrouter.dns.army`, porta 8889 (inoltrata dal Fritz!Box) |
| **Cartella** | `~/Claude/balthasar-cthulhumud`: copia di questo repository, con il venv in `venv/` |
| **Avvio** | `cthulhumud.service`, più `cthulhumud-watchdog.timer` che ogni 5 minuti lo rilancia se è caduto |
| **Landing** | card "CthulhuMUD", con le leve chiudi, spegni e riavvia; card riservata "CthulhuMUD · Regia" |
| **Regia** | [https://timrouter.dns.army/cthulhumud-admin/](https://timrouter.dns.army/cthulhumud-admin/), solo per l'admin (vedi [La regia](#la-regia)) |
| **Backup** | notturno, in `/var/backups/balthasar/cthulhumud/` (14 istantanee) |

### Porte

| Porta | Servizio | Ascolto |
|---:|---|---|
| 8889 | telnet | `::`, cioè IPv4 e IPv6; al massimo 8 connessioni per indirizzo, chiuse se non fanno il login entro 3 minuti |
| 4001 | sito web | solo `127.0.0.1`: dal pubblico ci arriva soltanto Apache |
| 4002 | websocket del client web | solo `127.0.0.1`, inoltrato da Apache su `/cthulhumud/ws` |
| 4005 / 4006 | porte interne Portal↔Server | `127.0.0.1` |
| 4010 | API interna della regia (token) | solo `127.0.0.1`, dentro il processo Server |
| 8106 | pannello della regia | solo `127.0.0.1`, inoltrato da Apache su `/cthulhumud-admin/` |

Sito e websocket ascoltano solo in locale perché Apache li espone in HTTPS, e perché l'interruttore "porta" della landing vive nel vhost di Apache. Aperte in rete, le porte 4001 e 4002 lo scavalcherebbero.

### Gestione quotidiana

```bash
servizio stato cthulhumud     # com'e' messo
servizio chiudi cthulhumud    # chiude sito e client web; il telnet resta aperto
servizio spegni cthulhumud    # ferma davvero il gioco: il watchdog non lo riaccende
servizio accendi cthulhumud   # lo riaccende
```

Il watchdog ha un `ExecCondition` sull'interruttore `/var/lib/balthasar/interruttori/motore/cthulhumud` e sul segnale `regia/dati/fermato-dal-pannello`: a gioco spento di proposito, dalla landing o dal pannello, non lo rilancia.

### L'indice dei giochi Evennia

Dal 22 dicembre 2026 il gioco si presenta all'[Evennia Game Index](http://games.evennia.com/), l'elenco pubblico dei giochi fatti con Evennia. Testi e indirizzi stanno in `GAME_INDEX_LISTING`, in [`settings.py`](game/server/conf/settings.py), ma l'invio parte solo se esiste il file `game/server/indice-evennia.attivo`, che è fuori da git: così una copia del codice non si iscrive a nome nostro. Si accende e si spegne senza sudo, da `game/`:

```bash
touch server/indice-evennia.attivo && ../venv/bin/evennia reload   # acceso
rm server/indice-evennia.attivo && ../venv/bin/evennia reload      # spento
```

All'avvio e poi ogni mezz'ora partono, su http in chiaro: i testi, l'indirizzo email di contatto (che l'indice non pubblica), il numero di account collegati e totali, le versioni di Evennia, Python e Django e il sistema operativo.

### Aggiornare il codice

Il repository privato non sta più su GitHub (dal 22 dicembre 2026): la storia completa è su Melchior e su Balthasar, e i commit passano direttamente via ssh. Da Melchior:

```bash
bash strumenti/invia_balthasar.sh
```

Lo script fa avanzare `main` su Balthasar solo se la storia è lineare, poi dice che cosa serve. Se è cambiato il gioco, su Balthasar:

```bash
cd ~/Claude/balthasar-cthulhumud/game && ../venv/bin/evennia reload
```

Se sono cambiati file in `regia/`: `systemctl --user restart cthulhumud-regia` (il gioco non si ferma). Se è cambiato `regia/requirements.txt`, o il venv del pannello non c'è ancora: `bash regia/deploy/installa.sh`, che lo crea o lo allinea al lock, lancia i test e riavvia il servizio (niente `sudo`).

`evennia reload` riavvia solo il processo Server. Se cambiano il Portal (per esempio [`game/server/conf/telnet.py`](game/server/conf/telnet.py) o le impostazioni del telnet) serve un riavvio completo, che chiude anche le connessioni dei giocatori: `sudo systemctl restart cthulhumud`. Non `evennia restart` da shell: il gioco ripartirebbe fuori dall'unità, senza isolamento né limiti. Va bene invece «Riavvia» nel pannello di regia: dal 16 dicembre 2026 il pannello riaccende il gioco in un'unità systemd utente tutta sua, `cthulhumud-gioco`, con le stesse restrizioni (vedi [`regia/LEGGIMI.md`](regia/LEGGIMI.md)). Se cambiano le unità in `deploy/systemd/`, prima `sudo bash deploy/systemd/install.sh`. Se cambiano gli statici (per esempio i PDF del Codex), `../venv/bin/evennia collectstatic --noinput`. Se cambia `game/requirements.txt`, prima `uv pip sync --python ../venv/bin/python --require-hashes requirements.txt` (vedi sotto, «Dipendenze e test»).

Il database vivo, `game/server/evennia.db3`, è nel repo come istantanea storica e non si aggiorna più. Su Balthasar git non deve toccarlo: `git update-index --skip-worktree game/server/evennia.db3` (già fatto), così un aggiornamento che lo cambiasse si fermerebbe invece di sovrascrivere la partita. Non usare `git checkout .`, `git stash` o `git reset --hard` in quella cartella. I file segreti sono `600` (`secret_settings.py`, i database) e la cartella del progetto è `750`.

### Dipendenze e test

Le versioni delle librerie sono fissate, con i loro hash, in [`game/requirements.txt`](game/requirements.txt): 46 pacchetti, e un'installazione nuova prende esattamente quelli. Le dipendenze dirette stanno in [`game/requirements.in`](game/requirements.in) (oggi solo `evennia==6.1.0`).

**Twisted 26.10.** Evennia 6.1.0 dichiara `twisted<25`, ma Twisted 24.11 ha un difetto della porta telnet che fa esaurire la memoria al Portal (CVE-2026-115778) e altri otto avvisi. Dal 16 dicembre 2026 il lock installa Twisted 26.10.0 scavalcando quel vincolo, con [`game/requirements-override.txt`](game/requirements-override.txt); tutti gli altri pacchetti sono rimasti alle versioni di prima. È provato con la suite completa e su un'istanza dal vivo: telnet con GMCP, client web, sito con l'accesso, `reload` e riavvio completo, API e pannello di regia, e le tre difese della porta telnet. La difesa del gioco sulla subnegoziazione ([`game/server/conf/telnet.py`](game/server/conf/telnet.py)) resta: protegge un'installazione fatta senza il lock e scrive l'indirizzo nel registro di sicurezza. Con pip il lock si installa con `--no-deps` (pip rifiuterebbe il conflitto dichiarato da Evennia; `pip check` lo segnala, ed è atteso); `uv pip sync` lo installa così com'è. Quando una Evennia nuova accetterà Twisted 26, l'override si toglie (a monte: la PR evennia/evennia#4011).

Per aggiornare una libreria si cambia `requirements.in` (o l'override) e si rigenera il lock. uv tiene le versioni già scritte nel lock, quindi cambia solo quello che serve:

```bash
cd game && uv pip compile requirements.in --python-version 3.13 --generate-hashes \
    --override requirements-override.txt -o requirements.txt
```

Il pannello di regia ha il suo lock, [`regia/requirements.txt`](regia/requirements.txt) (aiohttp 3.14.5 e psutil 7.2.2, da [`regia/requirements.in`](regia/requirements.in)), e un venv suo in `regia/venv`, creato da `regia/deploy/installa.sh`: non usa più i pacchetti Debian `python3-aiohttp` (3.11, con CVE ancora aperte) e `python3-psutil`. Gli strumenti del Codex hanno [`codex/requirements.txt`](codex/requirements.txt) (vedi «Il Codex»).

Sito e client web non caricano più nulla da fuori: jQuery 3.8.0, Bootstrap 4.6.2 (con Popper), GoldenLayout 1.5.8 e favico.js 0.3.10 stanno in [`game/web/static/vendor/`](game/web/static/vendor/), presi da npm con l'integrità verificata e caricati con l'hash (`integrity`); i caratteri del client web non vengono più da Google Fonts. Versioni, fonti e hash in [`VERSIONI.txt`](game/web/static/vendor/VERSIONI.txt). Restano sulle stesse serie principali: Bootstrap 5 e jQuery 4 cambiano classi e attributi di tutti i template e del client web di Evennia.

Prima di mettere in esercizio un aggiornamento (di Evennia, Django, Twisted o di qualunque libreria) e dopo ogni modifica importante si lanciano i test automatici, da `game/` (servono fra sei e otto minuti; la cartella `server/logs/` deve esistere):

```bash
../venv/bin/evennia test --settings settings.py tests
```

I test ([`game/tests/`](game/tests/), 442) usano un database di prova che creano e cancellano da soli: il database vero non viene toccato. Coprono:

- gli agganci del gioco dentro Evennia: due lingue, salvataggi, funzioni d'ingresso, nomi interni;
- la matrice dei permessi di 439 comandi per cinque ruoli, confrontata con [`game/tests/permessi_attesi.json`](game/tests/permessi_attesi.json), e la gerarchia dello staff;
- le difese del bordo pubblico: testo dei giocatori, ban, chat, nomi, canali, `pose`;
- il catalogo della magia e un lancio di ogni incantesimo;
- gli spostamenti che non sono un passo (fuga, morte, teletrasporti, sogno): la stanza d'arrivo si vede una volta sola, dopo il testo che li racconta;
- combattimento, sottorazze, sonno, fame e sete, porte, missioni, clan, forgiatura, banca e oro;
- le regole PK, il cambio di valuta, i filtri e le regolazioni della regia;
- l'ingresso nel gioco e il caso Harlow, con i due finali e la difficoltà dello scontro;
- le indagini: i casi giocati per intero nelle due lingue, tutti i finali, gli aiuti, le porte, le parole in evidenza che devono sempre rispondere; per *La frequenza morta*, tutti e quattro i colpevoli, trovati leggendo soltanto il taccuino; per *Il dormiente*, la discesa nel sogno, il risveglio e quello che ognuno vede a storia finita;
- il mondo vivo: climi, stanze all'aperto, incantesimi del cielo, luce della luna, e il giornale, che sul sito non deve mai contenere il nome di un personaggio;
- le allucinazioni, che vede solo chi le ha e che non tolgono nulla, e l'invasione del sabato: calendario, ondate, forza secondo chi c'è, premi, luoghi sicuri;
- la coerenza del mondo e il controllo delle traduzioni;
- mappa e barre del client web, e i collegamenti ad Arkham nella home;
- le dipendenze: la Twisted del lock, la difesa telnet con Twisted 24.11 e 26.10, i lock del pannello e del Codex, le librerie del sito con il loro hash, nessuna chiamata deprecata di Python.

Un difetto noto e non ancora corretto si può documentare con un test segnato `@unittest.expectedFailure`: quando il difetto sarà corretto diventerà un «successo inatteso», e il segno andrà tolto (è successo con MAG-1 e MAG-13 nella terza tornata). Se un lock cambia di proposito, la tabella dei permessi si rigenera con `CTHULHU_AGGIORNA_PERMESSI=1` davanti al comando dei test.

Sul mondo in esercizio, `costruiscimondo/verifica` controlla in sola lettura stanze senza inglese, uscite senza ritorno, PNG senza stanza e voci di negozio incomplete.

### Installare da zero

I due script vanno eseguiti con `sudo`, una volta sola:

```bash
sudo bash deploy/systemd/install.sh   # servizio all'avvio + watchdog ogni 5 minuti
sudo bash deploy/apache/install.sh    # proxy nel vhost HTTPS esistente
```

Lo script di Apache salva prima una copia del vhost. Se `configtest` fallisce, la rimette a posto da solo e non ricarica nulla.

> [!IMPORTANT]
> Alcuni parametri del deployment sono scritti nel codice. Se cambiano, vanno aggiornati **insieme**:
>
> - il percorso `/home/randolph/Claude/balthasar-cthulhumud` e l'utente `randolph` nelle unit systemd;
> - il nome pubblico `timrouter.dns.army` in `CSRF_TRUSTED_ORIGINS`, in `WEBSOCKET_CLIENT_URL`, in `HOSTNAME` e `WEBSITE` di `mssp.py` (quello che leggono gli elenchi dei MUD) e nel proxy Apache;
> - le porte in `settings.py` e nel proxy.

Le notifiche email allo staff per i nuovi account passano dal relay SMTP Brevo, in un thread a parte con un timeout di 15 secondi. Le credenziali vanno solo in `secret_settings.py`; se la password è vuota, l'invio viene saltato senza bloccare la registrazione.

## La regia

Dal 14 dicembre 2026 CthulhuMUD ha un pannello di amministrazione, come gli altri server di gioco di Balthasar: [https://timrouter.dns.army/cthulhumud-admin/](https://timrouter.dns.army/cthulhumud-admin/), riservato all'admin, con il suo login. Il progetto è in [`regia/PROGETTO.md`](regia/PROGETTO.md), l'uso e l'installazione in [`regia/LEGGIMI.md`](regia/LEGGIMI.md).

![La mappa di Arkham nel pannello di regia, con due giocatori di prova](docs/comunicazione/2026-12-14-regia/immagini/1-mappa-arkham.jpg)

| Sezione | Cosa fa |
|---|---|
| Panoramica | stato del gioco, con il tempo nelle tre aree e l'invasione in corso o la prossima; avvio, reload, riavvio e spegnimento con avviso ai giocatori nelle due lingue; connessi; risorse; battito degli script globali |
| Giocatori | sessioni, account e personaggi con scheda completa; messaggi, teletrasporto, ristoro, congelamento, espulsione, ban, permessi, password, lingua |
| Mappa | le 253 stanze area per area, come una carta d'archivio, con i giocatori dal vivo, mostri e PNG; clic su una stanza per dettagli e teletrasporto |
| Statistiche | account, personaggi per razza, professione, livello e lingua, economia, classifiche, eventi della settimana, mostri per specie |
| Telemetria | connessi, CPU e RAM di server e portal, carico di Balthasar: 2 ore, 24 ore, 7 e 30 giorni |
| Console | log dal vivo di server e portal; comandi di staff (rifiutati quelli che eseguono codice, come `py`) |
| Moderazione | canali con la loro storia, silenzia e riabilita, annunci sui canali; ban di account e indirizzi |
| Regolazioni | 55 costanti del gioco (esperienza, mostri, invasione del sabato, PK, magia, sanità, economia, remort, chat prima del login...) che valgono subito, senza riavviare |
| Mondo, Eventi, Impostazioni | script globali e `COSTRUISCIMONDO`; registro degli eventi del gioco e delle azioni della regia; password del pannello |

Come è fatto:

- **dentro il gioco**, `game/world/regia/`: un'API JSON avviata nel processo Server (`server_services_plugins.py`), solo su `127.0.0.1:4010`, protetta da un token in `game/server/regia.token`; il registro degli eventi (`game/server/regia_eventi.sqlite`) e le regolazioni, salvate nel database di Evennia;
- **fuori dal gioco**, `regia/`: il pannello (Python, aiohttp e psutil in un venv suo, `regia/venv`, dal lock `regia/requirements.txt`), servizio utente `cthulhumud-regia` su `127.0.0.1:8106`, con login (password solo come hash scrypt in `regia/dati/config.json`, fuori da git), sessioni, limite ai tentativi, archivio della telemetria e avvio/arresto del gioco con `evennia`;
- **Apache** pubblica il pannello sotto `/cthulhumud-admin/` (`regia/deploy/`): in https da ovunque, in http solo dalla rete di casa e dalla VPN; da fuori una richiesta in http va su https.

Per aggiornarlo dopo l'invio da Melchior: `systemctl --user restart cthulhumud-regia` (il gioco va ricaricato a parte, con `evennia reload`, se cambia `game/`).

Dal telefono c'è l'app Android nativa **Regia CthulhuMUD** (Kotlin e Jetpack Compose, con la mappa disegnata dall'app, notifiche e modalità dimostrativa): sorgenti, sicurezza e compilazione in [`app-android/README.md`](app-android/README.md); l'APK si scarica dal FileGator di Balthasar, cartella `APKs`.

## L'app Android della regia

**Regia CthulhuMUD** è l'app Android nativa del pannello di regia (Kotlin e Jetpack Compose, sullo stampo di *Regia Zomboid* e *Regia Minecraft*): parla con lo stesso pannello, con lo stesso accesso, e non apre nessun servizio nuovo. Sorgenti, sicurezza e compilazione in [`app-android/README.md`](app-android/README.md).

<p align="center">
  <img src="app-android/docs/a-panoramica.png" width="24%" alt="Panoramica: gioco acceso, avvio e spegnimento, connessi con la loro lingua">
  <img src="app-android/docs/b-mappa.png" width="24%" alt="Mappa di Arkham con i giocatori dal vivo">
  <img src="app-android/docs/c-personaggio.png" width="24%" alt="Scheda di un personaggio con le azioni dell'amministrazione">
  <img src="app-android/docs/d-regolazioni.png" width="24%" alt="Regolazioni del gioco, gruppo Esperienza">
</p>

<sub>Immagini della modalità dimostrativa: mondo vero del gioco, giocatori inventati.</sub>

- **Cosa fa:** panoramica dal vivo con avvio, reload e spegnimento; mappa di tutte le stanze con zoom a due dita e teletrasporto; giocatori, account e personaggi con le azioni; console, moderazione, regolazioni, statistiche, telemetria, eventi, mondo. Ogni azione che cambia qualcosa chiede conferma.
- **Sicurezza:** password, sessione e cronologia dei comandi cifrate con una chiave del Keystore di Android, schermate non catturabili, backup dell'app disattivati, in chiaro solo gli indirizzi di Balthasar.
- **Notifiche:** ogni 15 minuti, se il gioco si ferma o riparte, se entra qualcuno, per gli eventi importanti e se la regia non risponde; senza rifare l'accesso a ogni giro.
- **Distribuzione:** l'APK firmato è nel repository (`app-android/dist/RegiaCthulhuMUD-Android-1.0.2.apk`) e sul FileGator di Balthasar, cartella `APKs`. La chiave di firma sta fuori dal repository, su Melchior, in `~/.config/regia-cthulhumud-android/`: va conservata, altrimenti gli aggiornamenti non si installano sopra l'app già presente.

## Stato, audit e difetti noti

Il codice è passato da quattro audit successivi. L'ultimo, del 13 dicembre 2026, ha unito una lettura completa del codice a una prova dal vivo: il mondo è stato ricostruito da un database vuoto e confrontato con quello in esercizio.

> [!WARNING]
> **Audit globale del 15 dicembre 2026.** Dieci revisori, ognuno con un server di prova su Melchior, hanno passato al vaglio gioco, due lingue, regia, app Android, sito, Codex, deploy e dipendenze: **199 voci**, di cui 147 difetti (1 critico e 26 alti), 39 miglioramenti e 13 aggiornamenti. Le più urgenti sono **corrette lo stesso giorno** (vedi sotto): quelle del bordo pubblico e quelle dei vantaggi indebiti (furti fra giocatori, denaro, mana ed XP dal nulla, protezioni PK aggirate). Il giorno dopo sono state chiuse anche la gerarchia dello staff (nessuna scalata da Builder o da Admin ai poteri del Developer) e le voci più serie di regia e app. Fra il 16 e il 17 dicembre sono state chiuse anche le voci minori, in sei tornate: sicurezza residua; test automatici e file di lock; difetti del gioco; due lingue e documentazione; app Android 1.0.2; dipendenze e residui. Restano fuori solo due scelte: il repo pubblico (SIS-9) e il pannello pubblicato anche in http (REG-10). Restano anche alcune scelte di gioco elencate nel rapporto. Rapporto completo, con prove, file e righe e correzioni proposte: ANALISI_2026-12-15.md.

**Corretti il 15 dicembre 2026**, dopo l'audit, riprovati su un server di prova e poi sul gioco in esercizio (§ 6 del rapporto):

- la porta telnet si difende da sola ([`game/server/conf/telnet.py`](game/server/conf/telnet.py)): una subnegoziazione oltre 4096 byte chiude la connessione (difetto di Twisted 24.11, CVE-2026-115778, che faceva esaurire la memoria al Portal), al massimo 8 connessioni per indirizzo, e chi non fa il login entro 3 minuti viene chiuso; le unità systemd hanno `LimitNOFILE=8192` e un tetto di memoria di 1 GB;
- un `pose` con una larghezza enorme bloccava il gioco per tutti: i messaggi di stanza ora si compongono senza usare il testo dei giocatori come formato;
- il login del sito ha lo stesso limite ai tentativi del telnet, i ban e il registro di sicurezza ([`game/web/accesso.py`](game/web/accesso.py));
- i ban funzionano davvero ([`game/world/ban.py`](game/world/ban.py)): per nome anche con il motivo, per indirizzo anche sul telnet dual-stack, con reti CIDR e IPv6, su telnet, client web e sito, e chiudono subito le sessioni connesse. Le regole sono le stesse per il comando BAN e per la regia.

**Corretti subito dopo** i vantaggi indebiti e i danni ai giocatori (§ 7 del rapporto, 40 prove superate):

- un punto d'ingresso unico per le azioni ostili volontarie (`world.pk.aggredisci`): mosse speciali, morso, voodoo, poteri delle sottorazze e incantesimi seguono le regole di KILL, i seguaci e gli evocati quelle di chi li controlla, e chi non è collegato non è un bersaglio; le mosse speciali chiedono la skill e se ne fa una per round;
- niente più furti: GET fruga solo nei cadaveri, Varco Dimensionale non porta più dentro un altro personaggio;
- niente più denaro, mana, XP e livelli dal nulla: `EXCHANGE 0`, Falò Magico, Drena Vitalità sul seme, evocati da uccidere in ciclo (ora al massimo tre, senza esperienza), XP di gruppo sul membro più forte, cambi di professione che moltiplicavano il livello;
- i potenziamenti non si sommano più ai rinnovi, le Benedizioni elementali dimezzano il danno invece di annullarlo, e la riduzione complessiva si ferma al 75%;
- i PNG non spariscono più: dopo una possessione restano nel mondo, quelli d'ambientazione uccisi tornano, e le guardie protette esistono anche in un mondo ricostruito.

**Corretta il 16 dicembre 2026** la gerarchia dello staff (§ 8 del rapporto): le chiavi dei prototipi che danno poteri (`exec`, `permissions`, `locks`) e il menu OLC sono dei Developer; FORCE e USERPASSWORD valgono solo su chi ha un grado inferiore; i comandi forzati finiscono nel registro di sicurezza senza password; la console della regia rifiuta anche `force`, `service` e SPAWN con `exec`.

**Corrette il 16 dicembre 2026** anche le voci su regia e app (§ 9 del rapporto): niente password nei registri del pannello, un limite ai tentativi d'accesso che regge le richieste in parallelo, regolazioni solo con numeri finiti, attese che valgono anche senza avviso ai giocatori, il file che ferma il watchdog tolto quando il gioco torna acceso, e l'app Android 1.0.1, che con una password cambiata torna alla schermata d'accesso invece di ritentare a raffica.

**Voci minori, prima tornata** (§ 10 del rapporto, 16 dicembre 2026, in esercizio lo stesso pomeriggio), la sicurezza residua:

- il testo dei giocatori si ripulisce in un punto solo ([`game/server/conf/inputfuncs.py`](game/server/conf/inputfuncs.py)): niente più link MXP nascosti che facevano eseguire comandi a chi cliccava, righe di sistema falsificate con `|/`, sequenze ESC che cancellavano lo schermo degli altri. I colori restano;
- CHAT prima del login ha i limiti per indirizzo e un tetto per tutti gli ospiti, i canali un limite di frequenza; creare canali spetta allo staff;
- i nomi dei personaggi hanno da 3 a 20 lettere latine, senza alfabeti misti né nomi riservati;
- il sito ha cookie suoi, `Secure` e limitati a `/cthulhumud/`, le intestazioni di sicurezza e un elenco di host ammessi; le sessioni scadute si cancellano ogni giorno;
- la regia non cambia il grado del superutente, chiede conferma per Developer e chiude le sessioni quando cambia una password; il pannello non risponde più 500 ai corpi compressi;
- le unità systemd del gioco sono isolate: vedono solo la cartella del progetto e non acquisiscono privilegi.

**Voci minori, seconda tornata** (§ 11 del rapporto, 16 dicembre 2026, in esercizio lo stesso pomeriggio): test automatici e file di lock. 50 test in [`game/tests/`](game/tests/) (agganci a Evennia, matrice dei permessi, difese del bordo pubblico, magia, PK, economia, regia, mondo, traduzioni), un `requirements.txt` con gli hash identico a quello che gira su Balthasar, gli agganci a Evennia contati all'avvio con un errore nel log se ne manca uno, `costruiscimondo/verifica` per il mondo in esercizio, e Visione e Teletrasporto che scelgono la stanza in SQL invece di caricarle tutte. Vedi «Dipendenze e test».

**Voci minori, terza tornata** (§ 12 del rapporto, 16 dicembre 2026, in esercizio la sera stessa): i 51 difetti medi e bassi del gioco.

- **Combattimento:**
  - niente più fughe gratuite con QUIT, DREAM e WAKE;
  - FOLLOW porta con sé solo chi cammina insieme, mai gli scollegati;
  - chi muore da scollegato non resta in piedi nella stanza;
  - chi dorme non cammina né combatte;
  - GROWL, MESMERIZE e MAJESTY hanno un costo e lasciano stare istruttori e mercanti;
  - BESTOW, EMBRACE e WERE BITE chiedono il consenso;
  - le porte funzionano dai due lati (nel mondo ce ne sono quattro, dalla tornata 7);
  - i mostri tornano nella loro zona e non vedono gli invisibili.
- **Magia:**
  - gli incantesimi dal nome italiano con l'apostrofo si lanciano;
  - gli ostili su oggetti e senza bersaglio sono rifiutati prima di spendere mana;
  - niente incantesimi da addormentati;
  - al massimo tre ammaliati;
  - le stanze private e quelle fuori portata (Dreamlands, Biblioteca Yithiana) sono escluse da Teletrasporto e Visione;
  - AFFECTS è in inglese per chi gioca in inglese.
- **Economia:**
  - le missioni si chiedono all'Ufficio Taglie e ripuliscono il mondo alla fine;
  - DEBATE e PROF CHANGE hanno i controlli che mancavano;
  - i clan hanno inviti da accettare e il passaggio di consegne;
  - il Sacerdote di Thanatos si raggiunge;
  - QUEST LIST elenca le quest;
  - la forgiatura sceglie il materiale.
- **Decisioni di gioco**, ognuna regolabile dalla regia:
  - 50 oro alla nascita e oro dai mostri;
  - interessi al massimo di 10 oro al giorno, e niente interessi dopo 30 giorni d'assenza;
  - fame e sete possono uccidere;
  - protezione newbie dal livello 0 al 14, e il newbie non aggredisce gli altri giocatori.

Gli errori dei comandi non mostrano più il traceback ai giocatori.

**Voci minori, quarta tornata** (§ 13 del rapporto, 16 dicembre 2026, in esercizio la sera stessa): due lingue e documentazione.

- **Due lingue:**
  - la lingua di chi gioca in inglese non resta più attiva per gli altri dopo un accesso dal client web o via GMCP;
  - i testi di Evennia rimasti in italiano (descrizioni predefinite, avvisi, motivi di scollegamento) sono bilingui;
  - un testo aggiunto a una lista salvata non si smonta più;
  - fuori dal personaggio l'aiuto è quello del gioco, e i comandi dell'account hanno un nome italiano;
  - l'alias `ooc` di gossip non ruba più il comando OOC;
  - l'aiuto del sito ha categorie uniche ed è tutto nella lingua scelta;
  - dagli aiuti di 43 comandi sono sparite le note da sviluppatore, e l'inglese è rivisto.
- **Documentazione:**
  - cifre del README e delle Dreamlands corrette, mappa compresa;
  - il prontuario elenca tutti i comandi, e `LODGE` e `COMMANDS` hanno la chiave inglese;
  - il pacchetto Mudlet accetta maiuscole e minuscole, e FUORI e DENTRO non sovrappongono più le stanze;
  - le vie di Arkham arrivano a Mudlet con la loro area, e i valori MSSP tornano col gioco;
  - le pagine dei canali sono nelle due lingue, e un canale riservato dà 404 invece di 500;
  - nel Codex non ci sono più percorsi vecchi, e i PDF portano la data dell'edizione.

**Voci minori, sesta tornata** (§ 15 del rapporto, 16-17 dicembre 2026, in esercizio la notte stessa): dipendenze e residui.

- **Dipendenze** (vedi «Dipendenze e test»):
  - Twisted 26.10 al posto della 24.11, con la difesa della porta telnet che resta;
  - il pannello di regia in un venv suo, con aiohttp 3.14.5;
  - sito e client web senza script né caratteri da server esterni;
  - un lock anche per gli strumenti del Codex.
- **Account:**
  - non si entra più in gioco con un personaggio a metà creazione;
  - SLAY, FREEZE, FORCE e REMORT rifiutano stanze e uscite;
  - GOTO non tradisce lo staff invisibile;
  - OOC, IC su un altro personaggio e CHARDELETE non servono più a fuggire da un combattimento.
- **Regia:**
  - la mappa a freddo passa da 4 secondi a 5 centesimi;
  - una sola costruzione del mondo alla volta;
  - controllo dei tipi nelle azioni;
  - le azioni di staff fatte in gioco finiscono nel registro;
  - il gioco avviato dal pannello gira in un'unità isolata sua.

**Le scelte di gioco** (§ 16 del rapporto, 17 dicembre 2026), decise dall'utente e applicate nella tornata 7, in esercizio dal 19 dicembre:

- le otto professioni avanzate che chiedevano skill oltre il massimo sono raggiungibili: Charles Browning insegna le armi fino a 85, il sacerdote di Ulthar la teologia, il Maestro Atal l'occultismo fino a 95;
- i 50 oro iniziali li ricevono una volta anche i personaggi nati prima del 16 dicembre;
- quattro porte senza chiavi (Miskatonic, Sinagoga, Macelleria Barlow, Wingham), che si aprono e chiudono e si riaprono da sole dopo cinque minuti;
- chi dorme per un incantesimo ha gli stessi limiti di chi dorme con SLEEP;
- il Morso di Lupo è un'offerta da accettare con `were accept`;
- nelle Dreamlands e nella Biblioteca Yithiana non si arriva con ancore, Varco ed Evocazione: nel sogno si entra solo sognando;
- se cade la linea in combattimento, il personaggio resta 30 secondi e continua a battersi; chi si ricollega lo riprende con IC (`TEMPO_DI_GRAZIA_SECONDI`, regolabile dalla regia). Fuori dal combattimento la caduta della linea fa uscire subito, come prima.

**Le scelte minori** (22 dicembre 2026), decise dall'utente, in esercizio dallo stesso giorno:

- nel tempo di grazia nemmeno i mostri aprono uno scontro nuovo, e lo spegnimento del server non dà grazia: il combattimento si chiude e il personaggio esce subito;
- uno Yithiano può ancorare la Biblioteca Yithiana e tornarci con Parola di Richiamo, ma non aprirci un Portale;
- `LOOK` segna le porte chiuse, e la regia regola dopo quanto si riaprono (`SECONDI_PORTA_CHIUSA`, 5 minuti).

**In esercizio dal 13 dicembre 2026** su Balthasar, con tutte le correzioni qui sotto. Il collaudo in esercizio ha toccato:

- il sito e il client web pubblici;
- il telnet dall'indirizzo pubblico;
- l'avvio sotto systemd e il watchdog;
- chiusura e spegnimento dalla landing;
- una copia di prova del backup notturno.

Resta da provare solo il telnet via IPv6 dall'esterno.

**Corretti il 13 dicembre 2026**, e riprovati sul server di prova:

- `COSTRUISCIMONDO` non avviava gli script globali;
- `FREEZE` non congelava il giocatore;
- dalla seconda Benedizione in poi il bonus diventava permanente;
- nella creazione del personaggio, tornando da Casuale a Guidata, si sommavano due professioni;
- il client web stampava `Error or Unhandled event` a ogni spostamento, perché riceveva i pacchetti GMCP destinati a Mudlet.

**Corretti nella seconda tornata, lo stesso giorno**, cioè tutti i difetti rimasti aperti dall'analisi:

- morti non gestite e doppia morte;
- regole sulle uccisioni fra giocatori applicate anche a incantesimi ostili e ad area, Lich, voodoo e morso dei vampiri;
- Ammaliare limitato ai PNG;
- effetti temporanei che ora sopravvivono ai riavvii;
- bonus di livello non più ripetibili morendo;
- cacciatori che non seguono più i teletrasporti;
- tetto a RECRUIT;
- BOOT, EMIT, SWITCH e CLAN INVITE;
- limiti alla chat prima del login;
- WIZLOCK su ogni via d'accesso;
- email fuori dal thread del gioco;
- niente personaggi nel Limbo;
- sette difetti minori: oggetti rotti, armi fantasma, porte chiuse, cristalli, IGNORE, armadietto e corriere.

`COSTRUISCIMONDO` ora riallinea anche i mostri nati prima dei campi più recenti del bestiario. Ogni correzione è stata collaudata su un server di prova: 20 controlli automatici e una serie di prove dal vivo con sessioni vere, tutti superati. Il dettaglio, con file e righe, è in ANALISI_2026-12-13.md.

## Cronologia

| Data | Tappa |
|---|---|
| 11 settembre 2026 | Nasce la cartella di gioco su Evennia |
| 12 settembre 2026 | Scansione esaustiva del sito originale: 1040 pagine (`research/REPORT.md`) |
| 14 settembre 2026 | Primo backup privato integrale; il Codex arriva sulla pagina `/help/` |
| 15 settembre 2026 | systemd e watchdog, telnet su IPv6, sito in HTTPS dietro Apache, notifiche email |
| 15-16 settembre 2026 | Le quattro aree non umane: costruite, popolate, con ripopolamento automatico |
| 16 settembre 2026 | `COSTRUISCIMONDO`: il mondo diventa ricostruibile dal codice |
| 22 settembre 2026 | Interfaccia in italiano, prontuario, GMCP e pacchetto Mudlet |
| 23 settembre 2026 | Audit totale: ogni comando e ogni incantesimo eseguiti dal vivo, otto difetti corretti |
| 13 dicembre 2026 | Analisi completa, ricostruzione da zero verificata e correzione di tutti i difetti trovati |
| 13 dicembre 2026 | Messa in esercizio su Balthasar: sito, client web e telnet pubblici, watchdog, backup notturno e card nella landing |
| 14 dicembre 2026 | Due lingue: tutto il gioco, il sito e il Codex anche in inglese, a scelta di ogni giocatore |
| 14 dicembre 2026 | La regia: pannello di amministrazione con mappa dal vivo, statistiche, telemetria e regolazioni |
| 15 dicembre 2026 | L'app Android *Regia CthulhuMUD*; Codex aggiornati in tutte e due le lingue con la scelta della lingua e la regia |
| 15 dicembre 2026 | Audit globale con dieci server di prova: 199 voci (ANALISI_2026-12-15.md) |
| 15 dicembre 2026 | Corrette le cinque voci più urgenti dell'audit: difese della porta telnet, `pose` che bloccava il gioco, limite ai tentativi sul sito, ban che funzionano ovunque |
| 15 dicembre 2026 | Corretti i vantaggi indebiti dell'audit: furti, denaro, mana ed XP dal nulla, potenziamenti senza tetto, regole PK in un punto solo, PNG che sparivano |
| 16 dicembre 2026 | Corretta la gerarchia dello staff: niente più scalate da Builder o da Admin ai poteri del Developer |
| 16 dicembre 2026 | Corrette regia e app: password fuori dai registri, limite ai tentativi in parallelo, regolazioni finite, attese e watchdog; app Android 1.0.1 |
| 23 dicembre 2026 | [Nota 174 del diario](https://timrouter.dns.army/?post=174): le allucinazioni e l'invasione del sabato |
| 23 dicembre 2026 | Il mondo vivo, seconda tornata: le allucinazioni di chi perde la ragione e l'invasione del sabato sera, annunciata dal giornale (in esercizio la notte stessa) |
| 23 dicembre 2026 | [Nota 169 del diario](https://timrouter.dns.army/?post=169): *L'Osservatore di Arkham* e il tempo che cambia |
| 23 dicembre 2026 | Il mondo vivo, prima tornata: tempo atmosferico, luce della luna e *L'Osservatore di Arkham*, in gioco e sul sito (in esercizio la sera stessa) |
| 23 dicembre 2026 | Fuga, morte, Teletrasporto, Varco Dimensionale, Parola di Richiamo, `goto` e `yithabduct` mostrano la stanza d'arrivo una volta sola (in esercizio la sera stessa) |
| 23 dicembre 2026 | Cinque incantesimi del sogno (Vera Dormienza, Sogno Ricorrente, Risveglio Brusco, Sonno Incantato, Sonno Maledetto) mostrano la stanza d'arrivo una volta sola (in esercizio la sera stessa) |
| 23 dicembre 2026 | [Nota 160 del diario](https://timrouter.dns.army/?post=160): *Il dormiente* |
| 23 dicembre 2026 | Le indagini di Arkham: il terzo caso, *Il dormiente*, da risolvere un po' da svegli e un po' in sogno; `sogna` e `svegliati` non mostrano più due volte la stanza d'arrivo (in esercizio il giorno stesso) |
| 23 dicembre 2026 | [Nota 157 del diario](https://timrouter.dns.army/?post=157): *La frequenza morta* |
| 23 dicembre 2026 | Le indagini di Arkham: il secondo caso, *La frequenza morta*, con un colpevole diverso da giocatore a giocatore (in esercizio la notte stessa) |
| 22 dicembre 2026 | Il repository privato lascia GitHub: il codice passa da Melchior a Balthasar via ssh ([`strumenti/invia_balthasar.sh`](strumenti/invia_balthasar.sh)) |
| 22 dicembre 2026 | Le scelte minori: tempo di grazia, ancore degli Yithiani, porte chiuse in `LOOK` |
| 22 dicembre 2026 | [Nota 99 del diario](https://timrouter.dns.army/?post=99): il client Arkham (1.0.0 verificata con il gioco di oggi) e i ritocchi |
| 22 dicembre 2026 | La porta d'ingresso: `create` entra subito, `gioca`, aiuto per chi comincia, home con anteprime per i link, e l'indagine guidata *Il caso Harlow* (in esercizio la sera stessa) |
| 22 dicembre 2026 | [Nota 109 del diario](https://timrouter.dns.army/?post=109): il caso Harlow e i tre comandi per cominciare |
| 22 dicembre 2026 | Il gioco nell'[indice dei giochi Evennia](http://games.evennia.com/); la home cita e collega il CthulhuMUD originale, da cui il progetto è indipendente |
| 22 dicembre 2026 | Database in modalità WAL: meno scritture sull'SSD e nessun rischio di rovinarlo se manca la corrente; le copie a gioco acceso si fanno solo con `.backup` |
| 22 dicembre 2026 | [Nota 130 del diario](https://timrouter.dns.army/?post=130): le indagini di Arkham e *Il necrologio di domani* |
| 22 dicembre 2026 | Le indagini di Arkham: motore comune, `collega` e `scegli`, 33 abitanti che rispondono a `chiedi`, e il primo caso, *Il necrologio di domani* (in esercizio la sera stessa) |
| 22 dicembre 2026 | [Nota 120 del diario](https://timrouter.dns.army/?post=120): la mappa nel browser e Arkham in primo piano |
| 22 dicembre 2026 | Arkham in primo piano nella home, con download, versioni e manuali; mappa, barre e pulsanti anche nel client web (in esercizio la sera stessa) |
| 22 dicembre 2026 | L'audit è concluso: [nota 83 del diario](https://timrouter.dns.army/?post=83) e post per X |
| 17 dicembre 2026 | Le scelte di gioco: insegnanti per le otto professioni avanzate, 50 oro anche ai vecchi personaggi, quattro porte, sonno magico, Morso di Lupo da accettare, niente ancore nel sogno, tempo di grazia di 30 secondi quando cade la linea in combattimento |
| 17 dicembre 2026 | Voci minori, sesta tornata: Twisted 26.10, pannello in un venv suo con aiohttp 3.14.5, sito senza script esterni, lock del Codex; residui di account e regia |
| 16 dicembre 2026 | App Android 1.0.2 (in esercizio la sera stessa): le altre voci dell'audit sull'app (APP-2…APP-26), toolchain aggiornata (Gradle 9.9.4, AGP 9.5.3, Kotlin 2.5.0, targetSdk 37) |
| 16 dicembre 2026 | Voci minori, quarta tornata: due lingue (lingua attiva, testi di Evennia, aiuto fuori dal personaggio e del sito, comandi d'account in italiano), README, prontuario, Mudlet, GMCP, MSSP e Codex datato |
| 16 dicembre 2026 | Voci minori, terza tornata: 51 difetti di combattimento, magia ed economia; oro iniziale e dai mostri, interessi con tetto, fame e sete che uccidono, newbie dal livello 0 |
| 16 dicembre 2026 | Voci minori, seconda tornata: 50 test automatici, file di lock delle dipendenze con gli hash, `costruiscimondo/verifica` |
| 16 dicembre 2026 | Voci minori, prima tornata: testo dei giocatori ripulito, limiti a chat e canali, nomi, cookie e intestazioni del sito, regia, unità systemd isolate |

## Licenza e crediti

Il codice del porting è distribuito sotto **GNU GPL v3**: vedi [LICENSE](LICENSE).

- **CthulhuMUD**, il MUD originale in lingua inglese, e la sua documentazione pubblica appartengono ai rispettivi autori. Da qui vengono le regole, non il codice. Il mirror in `research/` serve solo come riferimento di studio e non va redistribuito.
- **[Evennia](https://www.evennia.com/)** è il motore su cui il gioco è costruito.
- I **Miti di Cthulhu** nascono dall'opera di H. P. Lovecraft.
