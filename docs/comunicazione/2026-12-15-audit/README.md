# CthulhuMUD sotto la lente: l'audit (15 dicembre 2026)

I testi per raccontare l'audit globale di CthulhuMUD (ANALISI_2026-12-15.md) e le correzioni del bordo pubblico, portate in esercizio lo stesso giorno.

| File | Per cosa | Immagini, nell'ordine |
|---|---|---|
| `diario-it.md`, `diario-en.md` | nota del diario della landing: testo italiano (`testo`) e inglese (`testo_en`) | `1-prima-dopo`, `2-porta-telnet`, `3-ban`, `4-codex` |
| `post-x.md` | post per X, italiano e inglese in un solo testo, con hashtag e testo alternativo | le stesse quattro |

Il diario è pubblico: i testi raccontano le difese ormai attive e restano generici sulle voci dell'audit ancora aperte, che stanno solo nel rapporto di questo repository privato.

Le immagini, in JPEG con il lato lungo di 2048 pixel:

1. `1-prima-dopo`: le misure del collaudo, sul server di prova di Melchior, con il codice di prima e con quello corretto (§ 6 del rapporto).
2. `2-porta-telnet`: le risposte vere del gioco in esercizio su Balthasar dopo l'aggiornamento: la nona connessione dallo stesso indirizzo respinta, una connessione senza login chiusa dopo tre minuti. La schermata d'ingresso è accorciata.
3. `3-ban`: le uscite del server di prova: un ban per nome dal telnet e, nello stesso istante, il client web del giocatore che viene chiuso. La tabella dei ban è un estratto, senza la colonna della data.
4. `4-codex`: la riga di BAN nei due Codex ricompilati, a pagina 126 in italiano e 123 in inglese.

## Pubblicazione

- Nota del diario: pubblicata il 15 dicembre 2026 come **nota 73**, https://timrouter.dns.army/?post=73 (in inglese con `&lang=en`). Copia del database prima dell'inserimento: `landing.sqlite.prima-di-nota-audit-cthulhumud`. Testo inglese anche in `strumenti/traduzioni/diario-en.json` del repo della landing (`ffdce3a`).
- Post per X: da pubblicare a mano dall'account del progetto.
