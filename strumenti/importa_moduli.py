#!/usr/bin/env python3
"""Importa moduli del gioco con Django ed Evennia pronti, senza avviare il server.

Uso (dalla cartella game/):
    ../venv/bin/python ../strumenti/importa_moduli.py world.spells commands.cthulhu_bank
    ../venv/bin/python ../strumenti/importa_moduli.py --tutti

Serve a scoprire errori che py_compile non vede: nomi sbagliati negli import,
T() chiamato male al caricamento di un dizionario, segnaposto rotti.
Con --tutti importa ogni modulo di world/, commands/, typeclasses/ e server/conf/.
Usa il database della cartella game/ corrente solo in lettura.
"""
import importlib
import os
import pkgutil
import sys
import traceback

sys.path.insert(0, os.getcwd())
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "server.conf.settings")
import django  # noqa: E402

django.setup()
import evennia  # noqa: E402

evennia._init()

moduli = sys.argv[1:]
if "--tutti" in moduli:
    moduli = []
    for pacchetto in ("world", "commands", "typeclasses", "server.conf"):
        p = importlib.import_module(pacchetto)
        moduli += [f"{pacchetto}.{m.name}" for m in pkgutil.iter_modules(p.__path__)]
errori = 0
for nome in moduli:
    try:
        importlib.import_module(nome)
        print(f"ok      {nome}")
    except Exception:
        errori += 1
        print(f"ERRORE  {nome}")
        traceback.print_exc()
sys.exit(1 if errori else 0)
