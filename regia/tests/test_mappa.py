"""Test della mappa (parte C): layout e rotte.

Lancio: ``cd regia && python -B -m unittest tests.test_mappa`` (con -v si
vedono le misure: direzioni rispettate, tempi, collegamenti sopra stanze).
"""

import asyncio
import copy
import json
import random
import sys
import tempfile
import time
import unittest
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI.parent))

from pannello import mappa  # noqa: E402

MONDO = json.loads((QUI / "dati" / "mondo.json").read_text(encoding="utf-8"))

try:
    import aiohttp  # noqa: F401
    from aiohttp import web
    from aiohttp.test_utils import TestClient, TestServer
except ImportError:  # pragma: no cover
    web = None


def _layout():
    return mappa.calcola_layout(copy.deepcopy(MONDO))


class TestLayout(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layout = _layout()
        cls.esito = mappa.controlla(cls.layout, MONDO)

    def test_tutte_le_stanze_una_volta(self):
        e = self.esito
        self.assertEqual(e["stanze"], len(MONDO["stanze"]))
        self.assertEqual(e["disposte"], e["stanze"])
        self.assertEqual(e["mancanti"], [])
        self.assertEqual(e["doppie"], [])
        self.assertEqual(self.layout["stanze_totali"], len(MONDO["stanze"]))
        self.assertEqual(sum(len(a["stanze"]) for a in self.layout["aree"]), len(MONDO["stanze"]))

    def test_nessuna_sovrapposizione(self):
        self.assertEqual(self.esito["sovrapposizioni"], [])
        for a in self.layout["aree"]:
            celle = [(s["x"], s["y"], s["z"]) for s in a["stanze"]]
            self.assertEqual(len(celle), len(set(celle)), a["id"])
            for s in a["stanze"]:
                self.assertTrue(0 <= s["x"] < a["larghezza"] and 0 <= s["y"] < a["altezza"])
                self.assertIn(s["z"], a["livelli"])

    def test_direzioni_rispettate(self):
        e = self.esito
        quota = e["rispettate"] / e["direzioni"]
        print(f"\n  direzioni rispettate: {e['rispettate']}/{e['direzioni']} ({quota:.1%});"
              f" non rispettate: {len(e['non_rispettate'])}")
        for da, nome, a in e["non_rispettate"]:
            print(f"    {da} --{nome}--> {a}")
        # I dati di un MUD non sono sempre coerenti: alcune direzioni si
        # contraddicono fra loro (es. Arkham, Via Water e Via Jenkin Nord).
        self.assertGreaterEqual(quota, 0.95)

    def test_collegamenti_non_coprono_stanze(self):
        """Nessun collegamento diritto passa sopra una stanza. Fanno eccezione
        le direzioni contraddette, che la mappa disegna curve."""
        contraddette = {tuple(sorted((da, a))) for da, _, a in self.esito["non_rispettate"]}
        coperti, curvi = [], []
        for a in self.layout["aree"]:
            pos = {s["id"]: (s["x"], s["y"], s["z"]) for s in a["stanze"]}
            occ = {}
            for p in pos.values():
                occ.setdefault(p[2], set()).add(p[:2])
            for c in a["collegamenti"]:
                pa, pb = pos[c["da"]], pos[c["a"]]
                if pa[2] != pb[2]:
                    continue
                sotto = mappa._celle_attraversate(pa[:2], pb[:2]) & occ[pa[2]]
                if sotto:
                    k = tuple(sorted((c["da"], c["a"])))
                    (curvi if k in contraddette else coperti).append((a["id"], c["da"], c["a"]))
        print(f"\n  collegamenti diritti sopra una stanza: {len(coperti)} {coperti};"
              f" direzioni contraddette (curve) sopra una stanza: {len(curvi)} {curvi}")
        self.assertEqual(coperti, [])

    def test_determinismo(self):
        un_altro = _layout()
        self.assertEqual(json.dumps(self.layout, sort_keys=True),
                         json.dumps(un_altro, sort_keys=True))
        # Anche con le stanze in un altro ordine.
        mescolato = copy.deepcopy(MONDO)
        random.Random(7).shuffle(mescolato["stanze"])
        self.assertEqual(json.dumps(self.layout, sort_keys=True),
                         json.dumps(mappa.calcola_layout(mescolato), sort_keys=True))

    def test_tempo(self):
        t = time.perf_counter()
        mappa.calcola_layout(MONDO)
        dt = time.perf_counter() - t
        print(f"\n  calcola_layout su {len(MONDO['stanze'])} stanze: {dt * 1000:.0f} ms")
        self.assertLess(dt, 1.0)

    def test_formato(self):
        L = self.layout
        ids_aree = {a["id"] for a in L["aree"]}
        self.assertEqual(L["generato"], MONDO["generato"])
        for c in L["continenti"]:
            self.assertTrue(set(c["aree"]) <= ids_aree)
        self.assertEqual(sorted(i for c in L["continenti"] for i in c["aree"]), sorted(ids_aree))
        for p in L["panorama"]:
            self.assertIn(p["da"], ids_aree)
            self.assertIn(p["a"], ids_aree)
            self.assertGreater(p["n"], 0)
        for a in L["aree"]:
            for chiave in ("id", "nome", "stanze", "collegamenti", "uscite_esterne"):
                self.assertIn(chiave, a)
            ids = {s["id"] for s in a["stanze"]}
            for s in a["stanze"]:
                self.assertIn(s["tipo"], ("via", "edificio", "stanza"))
                for chiave in ("id", "x", "y", "z", "nome", "nome_en"):
                    self.assertIn(chiave, s)
            for c in a["collegamenti"]:
                self.assertIn(c["da"], ids)
                self.assertIn(c["a"], ids)
                self.assertIn(c["tipo"], ("direzione", "nome", "verticale"))
                self.assertIsInstance(c["chiuso"], bool)
            for u in a["uscite_esterne"]:
                self.assertIn(u["da"], ids)
                self.assertNotIn(u["a"], ids)
                self.assertIn(u["area_a"], ids_aree)
                self.assertNotEqual(u["area_a"], a["id"])

    def test_aree_della_mappa(self):
        per_id = {a["id"]: a for a in self.layout["aree"]}
        area_di = {s["id"]: a["id"] for a in self.layout["aree"] for s in a["stanze"]}
        # Arkham: vie, luoghi ed edifici insieme, più i luoghi di partenza vicini.
        self.assertIn("arkham", per_id)
        tipi = [s["tipo"] for s in per_id["arkham"]["stanze"]]
        self.assertGreaterEqual(tipi.count("edificio"), 72)
        self.assertGreaterEqual(tipi.count("via"), 30)
        self.assertEqual(area_di[164], "arkham")   # Via Church Ovest
        self.assertEqual(area_di[274], "arkham")   # Ingresso della Miskatonic
        self.assertEqual(area_di[3], "arkham")     # Sala Comune (partenza)
        self.assertEqual(area_di[13], "ulthar_room")   # Fontana del Tempio di Ulthar
        self.assertEqual(area_di[18], "zoogvillage_room")
        self.assertEqual(area_di[15], "dreamlands_overworld")  # Dylath-Leen
        self.assertEqual(area_di[1721], "hub_alieno_room")
        # Nessuna area "partenza": le stanze si sono sciolte nelle vicine.
        self.assertFalse(any("start" in a for a in per_id))
        partenze = [s for a in self.layout["aree"] for s in a["stanze"] if s["partenza"]]
        self.assertEqual(len(partenze), 21)
        # Continenti.
        cont = {a["id"]: a["continente"] for a in self.layout["aree"]}
        self.assertEqual(cont["arkham"], "veglia")
        self.assertEqual(cont["cairo_room"], "veglia")
        self.assertEqual(cont["ulthar_room"], "sogno")
        self.assertEqual(cont["dreamlands_overworld"], "sogno")
        self.assertEqual(cont["hub_alieno_room"], "oltre")
        # Il Bazaar del Cairo ha l'Armeria di Abdul accanto.
        cairo = {s["id"]: s for s in per_id["cairo_room"]["stanze"]}
        b, ar = cairo[590], cairo[633]
        self.assertLessEqual(max(abs(b["x"] - ar["x"]), abs(b["y"] - ar["y"])), 2)

    def test_satelliti_vicini(self):
        """Gli edifici stanno vicino alla via da cui si entra."""
        lontani = []
        for a in self.layout["aree"]:
            pos = {s["id"]: s for s in a["stanze"]}
            for c in a["collegamenti"]:
                if c["tipo"] != "nome" or pos[c["da"]]["z"] != pos[c["a"]]["z"]:
                    continue
                p, q = pos[c["da"]], pos[c["a"]]
                d = max(abs(p["x"] - q["x"]), abs(p["y"] - q["y"]))
                if d > 3:
                    lontani.append((c["da"], c["a"], d))
        print(f"\n  collegamenti con nome lunghi più di 3 celle: {lontani}")
        self.assertLessEqual(len(lontani), 3)

    def test_mondo_minimo(self):
        self.assertEqual(mappa.calcola_layout({"aree": [], "stanze": []})["aree"], [])
        L = mappa.calcola_layout({"generato": 1, "aree": [], "stanze": [
            {"id": 1, "nome": "A", "area": None, "uscite": [
                {"nome": "nord", "verso": 2}, {"nome": "nord", "verso": 3}]},
            {"id": 2, "nome": "B", "area": None, "uscite": [{"nome": "sud", "verso": 1}]},
            {"id": 3, "nome": "C", "area": None, "uscite": []},
        ]})
        esito = mappa.controlla(L, {"stanze": [{"id": i} for i in (1, 2, 3)]})
        self.assertEqual(esito["sovrapposizioni"], [])
        self.assertEqual(esito["disposte"], 3)


@unittest.skipIf(web is None, "aiohttp non installato")
class TestRotte(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.chiamate = []
        self.spenta = False
        self.mondo = copy.deepcopy(MONDO)
        self.cartella = tempfile.TemporaryDirectory()
        self.file_cache = Path(self.cartella.name) / "mappa_mondo.json"

        async def chiama_api(metodo, percorso, corpo=None):
            self.chiamate.append(percorso)
            if self.spenta:
                raise ConnectionRefusedError("API spenta")
            if percorso == "/mondo":
                return self.mondo
            if percorso == "/posizioni":
                return {"ora": 1, "giocatori": [{"personaggio_id": 9, "stanza_id": 164}],
                        "mostri": [], "npc": []}
            return {"errore": "sconosciuto"}

        self.app = web.Application()
        self.stato = mappa.registra_rotte(self.app, chiama_api, file_cache=self.file_cache,
                                          durata_cache=0)
        self.client = TestClient(TestServer(self.app))
        await self.client.start_server()

    async def asyncTearDown(self):
        await self.client.close()
        self.cartella.cleanup()

    async def test_mappa_e_cache(self):
        r = await self.client.get("/api/mappa")
        self.assertEqual(r.status, 200)
        dati = await r.json()
        self.assertTrue(dati["dal_vivo"])
        self.assertEqual(dati["stanze_totali"], len(MONDO["stanze"]))
        self.assertTrue(self.file_cache.is_file())
        primo = self.stato["layout"]
        # Stessa firma: il layout non si ricalcola.
        await self.client.get("/api/mappa")
        self.assertIs(self.stato["layout"], primo)
        # Una stanza in più: si ricalcola.
        self.mondo["stanze"].append({"id": 99999, "nome": "Nuova", "area": "cairo_room",
                                     "uscite": [], "npc": 0, "oggetti": 0})
        dati = await (await self.client.get("/api/mappa")).json()
        self.assertIsNot(self.stato["layout"], primo)
        self.assertEqual(dati["stanze_totali"], len(MONDO["stanze"]) + 1)

    async def test_api_spenta(self):
        await self.client.get("/api/mappa")          # salva la copia
        self.spenta = True
        r = await self.client.get("/api/posizioni")
        self.assertEqual(r.status, 503)
        self.assertIn("errore", await r.json())
        r = await self.client.get("/api/mappa")       # resta quella in memoria
        self.assertEqual(r.status, 200)
        dati = await r.json()
        self.assertFalse(dati["dal_vivo"])
        self.assertIn("avviso", dati)

    async def test_api_spenta_dopo_riavvio(self):
        await self.client.get("/api/mappa")
        self.spenta = True
        # Un pannello nuovo, a gioco spento: la mappa viene dalla copia su file.
        app = web.Application()

        async def spenta(metodo, percorso, corpo=None):
            raise OSError("spenta")

        mappa.registra_rotte(app, spenta, file_cache=self.file_cache)
        async with TestClient(TestServer(app)) as c:
            r = await c.get("/api/mappa")
            self.assertEqual(r.status, 200)
            self.assertFalse((await r.json())["dal_vivo"])
        # Senza copia: 503.
        app = web.Application()
        mappa.registra_rotte(app, spenta, file_cache=Path(self.cartella.name) / "manca.json")
        async with TestClient(TestServer(app)) as c:
            r = await c.get("/api/mappa")
            self.assertEqual(r.status, 503)

    async def test_posizioni(self):
        r = await self.client.get("/api/posizioni")
        self.assertEqual(r.status, 200)
        self.assertEqual((await r.json())["giocatori"][0]["stanza_id"], 164)

    async def test_forme_di_risposta(self):
        async def a_coppia(metodo, percorso, corpo=None):
            return (502, {"errore": "giù"}) if percorso == "/posizioni" else (200, MONDO)

        app = web.Application()
        mappa.registra_rotte(app, a_coppia, file_cache=None)
        async with TestClient(TestServer(app)) as c:
            self.assertEqual((await c.get("/api/mappa")).status, 200)
            r = await c.get("/api/posizioni")
            self.assertEqual(r.status, 503)
            self.assertEqual((await r.json())["errore"], "giù")


if __name__ == "__main__":
    unittest.main()
