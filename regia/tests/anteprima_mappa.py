"""Anteprima della mappa senza il pannello vero (parte C, solo per prove).

Serve ``regia/static/`` e una pagina di prova, con un'API finta costruita da
``tests/dati/mondo.json``: ``/api/mappa`` (dalle rotte vere di
``pannello/mappa.py``), ``/api/posizioni`` (giocatori e mostri finti che si
spostano ogni 5 secondi), ``/api/stanza/<id>`` e ``/api/azione``
(teletrasporta e messaggio, sui giocatori finti).

    cd regia && python -m tests.anteprima_mappa [--porta 8197] [--spento]

Poi ``http://127.0.0.1:8197/`` (con ``#arkham``, ``#cairo_room``... per
aprire un'area, ``?stanza=164`` per una stanza). Con ``--spento`` l'API di
regia "non risponde": la mappa viene dalla copia salvata, senza dati vivi.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
import tempfile
import time
from pathlib import Path

from aiohttp import web

QUI = Path(__file__).resolve().parent
REGIA = QUI.parent
sys.path.insert(0, str(REGIA))

from pannello import mappa  # noqa: E402

MONDO = json.loads((QUI / "dati" / "mondo.json").read_text(encoding="utf-8"))
STANZE = {s["id"]: s for s in MONDO["stanze"]}
AREE = {a["id"]: a for a in MONDO["aree"]}

GIOCATORI = [
    # nome, account, lingua, livello, stanza di partenza
    ("Armitage", "henry", "it", 18, 164),
    ("Wilmarth", "albert", "en", 11, 144),
    ("Lavinia", "lavinia", "it", 6, 176),
    ("Carter", "randolph", "en", 24, 568),
    ("Nahum", "nahum", "it", 3, 13),
    ("Asenath", "asenath", "en", 15, 1721),
    ("Zadok", "zadok", "it", 9, 590),
    ("Gilman", "walter", "en", 7, 79),
    ("Peaslee", "nathaniel", "it", 12, 1771),
    ("Danforth", "danforth", "it", 4, 274),
]
MOSTRI = ["Ghoul", "Profondo", "Mi-Go", "Byakhee", "Gatto di Saturno", "Zoog",
          "Shoggoth minore", "Cane di Tindalos", "Ratto gigante", "Cultista"]
RUOLI = ["bottegaio", "guardia", "cittadino", "sacerdote", "mercante"]


class Simulazione:
    """Giocatori e mostri che si muovono, un passo ogni 5 secondi."""

    def __init__(self):
        self.giocatori = [{
            "personaggio_id": 9000 + i, "nome": n, "account": acc, "lingua": l,
            "livello": liv, "stanza_id": st, "hp": 40 + liv * 9, "hp_max": 40 + liv * 9,
            "in_combattimento": False, "inattivo_s": 0,
        } for i, (n, acc, l, liv, st) in enumerate(GIOCATORI)]
        rnd = random.Random(29)
        candidate = sorted(r for r in STANZE if STANZE[r]["area"] not in (None, "start_room"))
        self.mostri = [{
            "id": 7000 + i, "nome": rnd.choice(MOSTRI), "stanza_id": rnd.choice(candidate),
            "livello": rnd.randint(1, 30), "hp": 0, "hp_max": 0, "aggressivo": rnd.random() < 0.4,
        } for i in range(34)]
        for m in self.mostri:
            m["hp_max"] = 20 + m["livello"] * 8
            m["hp"] = m["hp_max"]
        self.npc = []
        k = 0
        for r in sorted(STANZE):
            for j in range(STANZE[r].get("npc") or 0):
                k += 1
                self.npc.append({"id": 5000 + k, "nome": f"PNG {k}", "stanza_id": r,
                                 "ruolo": RUOLI[k % len(RUOLI)]})
        self.passo = None
        self.fermi: dict[int, int] = {}

    def vicini(self, r):
        return sorted({u["verso"] for u in STANZE[r]["uscite"] if u["verso"] in STANZE})

    def avanza(self):
        passo = int(time.time() // 5)
        if self.passo is None:
            self.passo = passo
            return
        while self.passo < passo:
            self.passo += 1
            rnd = random.Random(self.passo)
            for g in self.giocatori:
                if self.fermi.get(g["personaggio_id"], 0) > self.passo:
                    continue
                if rnd.random() < 0.55 and self.vicini(g["stanza_id"]):
                    g["stanza_id"] = rnd.choice(self.vicini(g["stanza_id"]))
                g["in_combattimento"] = rnd.random() < 0.18
                if g["in_combattimento"]:
                    g["hp"] = max(1, g["hp"] - rnd.randint(5, 30))
                else:
                    g["hp"] = min(g["hp_max"], g["hp"] + rnd.randint(4, 15))
                g["inattivo_s"] = 0 if rnd.random() < 0.7 else g["inattivo_s"] + 5
            for m in self.mostri:
                if rnd.random() < 0.25 and self.vicini(m["stanza_id"]):
                    dest = rnd.choice(self.vicini(m["stanza_id"]))
                    if STANZE[dest]["area"] == STANZE[m["stanza_id"]]["area"]:
                        m["stanza_id"] = dest

    def posizioni(self):
        self.avanza()
        return {"ora": time.time(), "giocatori": [dict(g) for g in self.giocatori],
                "mostri": [dict(m) for m in self.mostri], "npc": [dict(n) for n in self.npc]}

    def stanza(self, rid):
        s = STANZE[rid]
        contenuto = [{"id": g["personaggio_id"], "nome": g["nome"], "tipo": "giocatore"}
                     for g in self.giocatori if g["stanza_id"] == rid]
        contenuto += [{"id": n["id"], "nome": n["nome"], "tipo": "npc"} for n in self.npc if n["stanza_id"] == rid]
        contenuto += [{"id": m["id"], "nome": m["nome"], "tipo": "mostro"} for m in self.mostri if m["stanza_id"] == rid]
        contenuto += [{"id": 3000 + i, "nome": f"oggetto {i + 1}", "tipo": "oggetto"} for i in range(s.get("oggetti") or 0)]
        return {"id": rid, "nome": s["nome"], "nome_en": s.get("nome_en"), "area": s.get("area"),
                "desc": s.get("desc"), "desc_en": s.get("desc_en"), "uscite": s["uscite"],
                "contenuto": contenuto, "buio": False}


def crea_app(spento: bool = False) -> web.Application:
    sim = Simulazione()

    @web.middleware
    async def senza_cache(request, handler):
        # Nell'anteprima si modificano js e css di continuo: niente cache.
        risposta = await handler(request)
        risposta.headers["Cache-Control"] = "no-store"
        return risposta

    app = web.Application(middlewares=[senza_cache])

    async def chiama_api(metodo, percorso, corpo=None):
        if spento:
            raise ConnectionRefusedError("API di regia spenta (anteprima --spento)")
        if percorso == "/mondo":
            return MONDO
        if percorso == "/posizioni":
            return sim.posizioni()
        raise ValueError(percorso)

    cache = None
    if spento:
        # Una copia "salvata" di /mondo, come quella che il pannello vero
        # scrive in regia/dati/ quando il gioco risponde.
        cartella = Path(tempfile.mkdtemp(prefix="anteprima-mappa-"))
        cache = cartella / "mappa_mondo.json"
        cache.write_text(json.dumps(MONDO), encoding="utf-8")
    mappa.registra_rotte(app, chiama_api, file_cache=cache)

    async def stanza(request):
        if spento:
            return web.json_response({"errore": "API spenta"}, status=503)
        rid = int(request.match_info["id"])
        if rid not in STANZE:
            return web.json_response({"errore": "stanza inesistente"}, status=404)
        return web.json_response(sim.stanza(rid))

    async def azione(request):
        if spento:
            return web.json_response({"errore": "API spenta"}, status=503)
        corpo = await request.json()
        tipo = corpo.get("tipo")
        g = next((g for g in sim.giocatori if g["personaggio_id"] == corpo.get("personaggio_id")), None)
        if tipo == "teletrasporta":
            if not g or corpo.get("stanza_id") not in STANZE:
                return web.json_response({"errore": "giocatore o stanza inesistente"}, status=400)
            g["stanza_id"] = corpo["stanza_id"]
            sim.fermi[g["personaggio_id"]] = (sim.passo or 0) + 6
            return web.json_response({"ok": True, "testo": f"{g['nome']} teletrasportato in {STANZE[g['stanza_id']]['nome']}."})
        if tipo == "messaggio":
            if not g or not corpo.get("it"):
                return web.json_response({"errore": "manca il giocatore o il testo"}, status=400)
            print(f"[messaggio a {g['nome']}] it={corpo.get('it')!r} en={corpo.get('en')!r}")
            return web.json_response({"ok": True, "testo": f"Messaggio consegnato a {g['nome']}."})
        return web.json_response({"errore": f"azione non prevista nell'anteprima: {tipo}"}, status=400)

    async def pagina(request):
        return web.FileResponse(QUI / "anteprima_mappa.html")

    app.router.add_get("/api/stanza/{id}", stanza)
    app.router.add_post("/api/azione", azione)
    app.router.add_get("/", pagina)
    app.router.add_static("/static/", REGIA / "static")
    return app


def main():
    p = argparse.ArgumentParser(description="Anteprima della mappa di regia con un'API finta")
    p.add_argument("--porta", type=int, default=8197)
    p.add_argument("--spento", action="store_true", help="API di regia spenta")
    a = p.parse_args()
    web.run_app(crea_app(a.spento), host="127.0.0.1", port=a.porta)


if __name__ == "__main__":
    main()
