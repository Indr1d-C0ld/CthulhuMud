# CthulhuMUD di nuovo in linea (13 dicembre 2026)

I testi per annunciare la messa in esercizio su Balthasar.

| File | Per cosa | Immagini, nell'ordine |
|---|---|---|
| `diario-it.md`, `diario-en.md` | nota del diario della landing: testo italiano (`testo`) e inglese (`testo_en`) | `1-sito`, `2-client-web`, `3-mappa`, `4-card-landing` |
| `post-x.md` | post per X, italiano e inglese in un solo testo, con hashtag e testo alternativo delle immagini | `1-sito`, `2-client-web`, `3-mappa`, `4-telnet` |

## Da dove vengono le immagini

| Immagine | Fonte |
|---|---|
| `1-sito.jpg` | La homepage del gioco in esercizio, fotografata il 13 dicembre 2026 dopo la correzione di `SERVER_HOSTNAME`: la riga del telnet dice `timrouter.dns.army`. |
| `2-client-web.jpg`, `4-telnet.jpg` | Una partita sul server di prova, con lo stesso codice e lo stesso mondo. |
| `3-mappa.jpg` | La mappa di `docs/immagini/mappa_mondo.svg`. |
| `4-card-landing.jpg` | La card nella landing, versione italiana. |

Sono in JPEG, con il lato lungo di al massimo 2048 pixel. Il diario le ricomprime da sé a 1600 pixel.

## Pubblicazione

La nota del diario è uscita il 13 dicembre 2026 alle 14:59 come **nota 60**: https://timrouter.dns.army/?post=60 (in inglese con `&lang=en`).

- È stata inserita a mano nel database della landing (`/var/lib/balthasar/landing.sqlite`, tabella `post`), con testo italiano e inglese.
- Le quattro immagini sono state preparate come fa la console: JPEG a 1600 pixel con qualità 82, più la miniatura a 640 pixel con qualità 78, senza EXIF. Stanno in `/var/lib/balthasar/diario/`.
- Prima dell'inserimento è stata salvata una copia del database in `landing.sqlite.prima-di-nota-cthulhumud`.

Il post per X va pubblicato a mano dall'account del progetto.
