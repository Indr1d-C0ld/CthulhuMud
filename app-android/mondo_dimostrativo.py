#!/usr/bin/env python3
"""Prepara il mondo della modalità dimostrativa dell'app.

Prende il mondo dei test del pannello (regia/tests/dati/mondo.json, estratto dal gioco vero) e
ci calcola la disposizione della mappa con lo stesso codice del pannello (regia/pannello/mappa.py),
così la carta dell'app in dimostrazione è quella di Arkham vera. Giocatori, account, mostri e numeri
della dimostrazione restano inventati (Dimostrazione.kt).

    python3 app-android/mondo_dimostrativo.py
    -> app-android/app/src/main/res/raw/mondo_dimostrativo.json
"""
import json
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
REGIA = os.path.join(os.path.dirname(QUI), "regia")
sys.path.insert(0, REGIA)

from pannello.mappa import calcola_layout  # noqa: E402

with open(os.path.join(REGIA, "tests", "dati", "mondo.json"), encoding="utf-8") as f:
    mondo = json.load(f)

layout = calcola_layout(mondo)
stanze = {str(s["id"]): {"nome": s.get("nome"), "nome_en": s.get("nome_en"), "area": s.get("area"),
                         "desc": s.get("desc") or "", "desc_en": s.get("desc_en"),
                         "uscite": s.get("uscite") or []}
          for s in mondo["stanze"]}
uscita = os.path.join(QUI, "app", "src", "main", "res", "raw", "mondo_dimostrativo.json")
with open(uscita, "w", encoding="utf-8") as f:
    json.dump({"layout": layout, "aree": mondo.get("aree") or [], "stanze": stanze}, f,
              ensure_ascii=False, separators=(",", ":"))
print(f"{uscita}: {len(stanze)} stanze, {len(layout['aree'])} aree, {os.path.getsize(uscita) // 1024} KB")
