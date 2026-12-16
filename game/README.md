# game/ — CthulhuMud ITA Redux

*Italiano più sotto · English below.*

## Italiano

Questa è la cartella di gioco di [Evennia](https://www.evennia.com/) 6.1.0 per
**CthulhuMud ITA Redux**, il porting di CthulhuMUD giocabile in italiano e in
inglese. Il README completo del progetto è [`../README.md`](../README.md)
(in inglese [`../README.en.md`](../README.en.md)).

- `commands/`: i comandi del gioco, dello staff e del building;
- `typeclasses/`: personaggi, PNG, stanze, uscite, oggetti, script;
- `world/`: regole, registri e costruzione del mondo (`costruisci_mondo.py`);
- `web/`: il sito e il client web, in due lingue;
- `server/conf/`: impostazioni (`settings.py`; `secret_settings.py` ha i
  segreti, ed è il motivo per cui il repo resta privato), MSSP, telnet, hook
  di avvio;
- `tests/`: i test automatici (`evennia test --settings settings.py tests`).

Avvio, da questa cartella e con il venv del gioco:

    evennia migrate      # solo la prima volta, su un database nuovo
    evennia start

Porte in esercizio su Balthasar: telnet **8889**; sito **4001** e websocket
**4002** solo su `127.0.0.1`, esposti da Apache sotto `/cthulhumud/` (vedi
[«Porte»](../README.md#porte) nel README). Il mondo si ricostruisce dal codice
con il comando di staff `COSTRUISCIMONDO`.

## English

This is the [Evennia](https://www.evennia.com/) 6.1.0 game folder of
**CthulhuMud ITA Redux**, the CthulhuMUD port playable in Italian and in
English. The full project README is [`../README.en.md`](../README.en.md)
(Italian: [`../README.md`](../README.md)).

- `commands/`: game, staff and building commands;
- `typeclasses/`: characters, NPCs, rooms, exits, objects, scripts;
- `world/`: rules, registries and world building (`costruisci_mondo.py`);
- `web/`: the website and the web client, in both languages;
- `server/conf/`: settings (`settings.py`; `secret_settings.py` holds the
  secrets, which is why the repository stays private), MSSP, telnet, startup
  hooks;
- `tests/`: the automated tests (`evennia test --settings settings.py tests`).

To start it, from this folder and with the game's venv:

    evennia migrate      # first time only, on a new database
    evennia start

Ports in production on Balthasar: telnet **8889**; website **4001** and
websocket **4002** on `127.0.0.1` only, published by Apache under
`/cthulhumud/` (see ["Ports"](../README.en.md#ports) in the README). The world
is rebuilt from code with the staff command `COSTRUISCIMONDO`.
