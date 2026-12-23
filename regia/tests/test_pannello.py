"""Test del pannello contro l'API di regia finta (tests/api_finta.py), senza Evennia.

    cd regia && python3 -B -m unittest discover -s tests
"""
from __future__ import annotations

import asyncio
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
import warnings

from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from api_finta import Stato, crea_api                         # noqa: E402
from pannello import app as modulo_app                        # noqa: E402
from pannello.archivio import Archivio                        # noqa: E402
from pannello.config import Limitatore, hash_password, verifica_password  # noqa: E402

warnings.filterwarnings("ignore", category=web.NotAppKeyWarning)
warnings.filterwarnings("ignore", category=DeprecationWarning)

PASSWORD = "una-password-giusta"
TOKEN = "a" * 64

EVENNIA_FINTO = """#!/bin/sh
echo "$1" >> "$(dirname "$0")/../chiamate.txt"
echo "evennia $1: fatto"
"""


class Base(unittest.IsolatedAsyncioTestCase):
    AVVIO_GIOCO = "diretto"      # i test con systemd (REG-14) hanno i loro systemctl e systemd-run finti

    async def asyncSetUp(self):
        self.tmp = tempfile.mkdtemp(prefix="regia-test-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.gioco = os.path.join(self.tmp, "game")
        os.makedirs(os.path.join(self.gioco, "server", "logs"))
        with open(os.path.join(self.gioco, "server", "logs", "server.log"), "w") as f:
            f.write("2026-12-14 10:00:00 [SS] Server avviato\n2026-12-14 10:00:01 [..] Arkham si sveglia\n")
        self.venv = os.path.join(self.tmp, "venv")
        os.makedirs(os.path.join(self.venv, "bin"))
        ev = os.path.join(self.venv, "bin", "evennia")
        with open(ev, "w") as f:
            f.write(EVENNIA_FINTO)
        os.chmod(ev, 0o755)
        self.token_file = os.path.join(self.tmp, "regia.token")
        with open(self.token_file, "w") as f:
            f.write(TOKEN + "\n")
        self.motore = os.path.join(self.tmp, "motore-cthulhumud")

        self.st = Stato()
        self.api = TestServer(crea_api(TOKEN, self.st))
        await self.api.start_server()
        self.addAsyncCleanup(self.api.close)

        self.dati = os.path.join(self.tmp, "dati")
        os.makedirs(self.dati)
        self.config = os.path.join(self.dati, "config.json")
        with open(self.config, "w") as f:
            json.dump({"admin_utente": "admin", "admin_hash": hash_password(PASSWORD),
                       "gioco_dir": self.gioco, "venv_dir": self.venv, "interruttore_motore": self.motore,
                       "api_porta": self.api.port, "token_file": self.token_file, "tentativi_max": 8,
                       "avvio_gioco": self.AVVIO_GIOCO}, f)
        self.app = modulo_app.crea_app(self.config, compiti=False)
        self.client = TestClient(TestServer(self.app))
        await self.client.start_server()
        self.addAsyncCleanup(self.client.close)

    async def entra(self, password=PASSWORD, **kw):
        return await self.client.post("/api/accesso", json={"utente": "admin", "password": password}, **kw)


class TestAccesso(Base):
    async def test_login_giusto(self):
        r = await self.entra()
        self.assertEqual(r.status, 200)
        token = r.cookies["cthulhumud_regia"].value
        self.assertGreater(len(token), 30)
        cookie = r.headers.get("Set-Cookie", "")
        self.assertIn("cthulhumud_regia=", cookie)
        self.assertIn("HttpOnly", cookie)
        self.assertIn("SameSite=Strict", cookie)
        self.assertNotIn("Secure", cookie)                      # in chiaro, niente Secure
        r = await self.client.get("/api/io")
        self.assertEqual(r.status, 200)
        self.assertEqual((await r.json())["utente"], "admin")
        # la sessione è salvata con l'hash del token, non il token
        with open(os.path.join(self.dati, "sessioni.json")) as f:
            sess = json.load(f)
        self.assertEqual(len(sess), 1)
        self.assertNotIn(token, json.dumps(sess))

    async def test_login_sbagliato(self):
        r = await self.entra("sbagliata")
        self.assertEqual(r.status, 401)
        self.assertEqual((await self.client.get("/api/io")).status, 401)
        r = await self.client.post("/api/accesso", json={"utente": "altro", "password": PASSWORD})
        self.assertEqual(r.status, 401)
        reg = self.app["archivio"].registro()
        self.assertTrue(any(x["azione"] == "accesso" and not x["ok"] for x in reg))

    async def test_cookie_secure_dietro_https(self):
        r = await self.entra(headers={"X-Forwarded-Proto": "https"})
        self.assertIn("Secure", r.headers.get("Set-Cookie", ""))

    async def test_limite_tentativi(self):
        for _ in range(8):
            self.assertEqual((await self.entra("no")).status, 401)
        r = await self.entra()                                   # anche quella giusta, ora, è bloccata
        self.assertEqual(r.status, 429)
        self.assertIn("riprova", (await r.json())["errore"])

    async def test_limite_regge_in_parallelo(self):
        # audit del 15 dicembre 2026 (REG-4): il tentativo si conta prima della verifica
        esiti = await asyncio.gather(*[self.entra(f"no{i}") for i in range(30)])
        codici = [r.status for r in esiti]
        self.assertEqual(codici.count(401), 8)
        self.assertEqual(codici.count(429), 22)

    async def test_limite_per_indirizzo_inoltrato(self):
        for _ in range(8):
            await self.entra("no", headers={"X-Forwarded-For": "203.0.113.5"})
        self.assertEqual((await self.entra(headers={"X-Forwarded-For": "203.0.113.5"})).status, 429)
        # un altro indirizzo (l'ultimo della catena è quello aggiunto da Apache) passa
        r = await self.entra(headers={"X-Forwarded-For": "203.0.113.5, 198.51.100.9"})
        self.assertEqual(r.status, 200)

    async def test_login_vuole_json(self):
        r = await self.client.post("/api/accesso", data={"utente": "admin", "password": PASSWORD})
        self.assertEqual(r.status, 400)

    async def test_uscita(self):
        await self.entra()
        self.assertEqual((await self.client.post("/api/uscita", json={})).status, 200)
        self.assertEqual((await self.client.get("/api/io")).status, 401)

    async def test_rotte_protette(self):
        for p in ("/api/io", "/api/stato", "/api/sessioni", "/api/account", "/api/account/10", "/api/personaggi",
                  "/api/personaggio/100", "/api/stanza/3", "/api/eventi", "/api/statistiche", "/api/regolazioni",
                  "/api/canali", "/api/canale/Pubblico/storia", "/api/ban", "/api/mondo", "/api/posizioni",
                  "/api/log", "/api/telemetria", "/api/registro", "/api/impostazioni", "/api/flusso"):
            r = await self.client.get(p)
            self.assertEqual(r.status, 401, p)
        for p, corpo in (("/api/azione", {"tipo": "annuncio", "it": "x"}), ("/api/gioco", {"azione": "avvia"}),
                         ("/api/impostazioni", {"campionamento_s": 20}),
                         ("/api/impostazioni/password", {"attuale": PASSWORD, "nuova": "x" * 12})):
            r = await self.client.post(p, json=corpo)
            self.assertEqual(r.status, 401, p)
        self.assertEqual(self.st.azioni, [])

    async def test_post_senza_json_rifiutato(self):
        await self.entra()
        r = await self.client.post("/api/azione", data={"tipo": "annuncio", "it": "x"})
        self.assertEqual(r.status, 400)
        self.assertEqual(self.st.azioni, [])

    async def test_intestazioni_di_sicurezza(self):
        r = await self.client.get("/")
        self.assertEqual(r.status, 200)
        self.assertIn("default-src 'self'", r.headers["Content-Security-Policy"])
        self.assertEqual(r.headers["X-Frame-Options"], "DENY")
        self.assertIn("Regia", await r.text())

    async def test_intestazioni_anche_sugli_errori(self):
        # REG-15: le pagine d'errore non passano dal ritorno del gestore
        r = await self.client.get("/inesistente")
        self.assertEqual(r.status, 404)
        self.assertIn("default-src 'self'", r.headers["Content-Security-Policy"])
        self.assertEqual(r.headers["X-Frame-Options"], "DENY")
        self.assertEqual(r.headers["X-Content-Type-Options"], "nosniff")

    async def test_corpo_compresso_rifiutato(self):
        # AGG-4: una bomba deflate non arriva a request.json()
        import zlib
        bomba = zlib.compress(b"{" + b" " * (8 * 1024 * 1024) + b"}")
        r = await self.client.post("/api/accesso", data=bomba, headers={
            "Content-Type": "application/json", "Content-Encoding": "deflate"})
        self.assertEqual(r.status, 415)
        self.assertEqual(r.headers["X-Frame-Options"], "DENY")

    async def test_deflate_malformato_senza_traceback(self):
        # AGG-4 in esercizio: aiohttp rifiuta il corpo prima del pannello, e
        # il traceback non deve finire nel log
        import logging
        with self.assertLogs("aiohttp.server", level="DEBUG") as registro:
            logging.getLogger("aiohttp.server").debug("segnaposto")
            r = await self.client.post("/api/accesso", data=b"x", headers={
                "Content-Type": "application/json", "Content-Encoding": "deflate"})
        self.assertIn(r.status, (400, 415))
        self.assertFalse([x for x in registro.records if x.exc_info], registro.output)

    async def test_json_rotto_da_400(self):
        r = await self.client.post("/api/accesso", data=b"\xff\xfe{", headers={"Content-Type": "application/json"})
        self.assertEqual(r.status, 400)


class TestPassaggi(Base):
    async def asyncSetUp(self):
        await super().asyncSetUp()
        await self.entra()

    async def test_letture(self):
        attesi = {"/api/sessioni": list, "/api/account": list, "/api/account/10": dict, "/api/personaggi": list,
                  "/api/personaggio/100": dict, "/api/stanza/3": dict, "/api/eventi?limite=5": list,
                  "/api/statistiche": dict, "/api/regolazioni": list, "/api/canali": list,
                  "/api/canale/Pubblico/storia?righe=3": list, "/api/ban": dict, "/api/mondo": dict, "/api/posizioni": dict}
        for p, tipo in attesi.items():
            r = await self.client.get(p)
            self.assertEqual(r.status, 200, p)
            self.assertIsInstance(await r.json(), tipo, p)
        self.assertEqual(len((await (await self.client.get("/api/eventi?limite=5")).json())), 5)
        self.assertIn("indirizzi_recenti", await (await self.client.get("/api/account/10")).json())
        self.assertEqual(len((await (await self.client.get("/api/mondo")).json())["stanze"]), 240)

    async def test_eventi_dopo_senza_arrotondare(self):
        # Audit del 15 dicembre 2026 (APP-3): a tre decimali «dopo» si arrotondava per difetto e
        # l'ultimo evento tornava a ogni lettura (la Sentinella dell'app lo rinotificava).
        ts = 4102444800.492232                          # l'ultimo evento (nel 2100), con i decimali di time.time()
        self.st.eventi.append({"ts": ts, "tipo": "nuovo_account", "testo": "Nuovo account: tester3", "dati": {}})
        self.assertEqual(await (await self.client.get(f"/api/eventi?dopo={ts!r}")).json(), [])
        kotlin = "4.102444800492232E9"                  # come lo scrive Kotlin (Double.toString)
        self.assertEqual(float(kotlin), ts)
        self.assertEqual(await (await self.client.get(f"/api/eventi?dopo={kotlin}")).json(), [])
        dopo = await (await self.client.get(f"/api/eventi?dopo={ts - 0.001!r}")).json()
        self.assertEqual([e["testo"] for e in dopo], ["Nuovo account: tester3"])
        self.assertEqual((await self.client.get("/api/eventi?dopo=nan")).status, 200)

    async def test_errori_passano(self):
        r = await self.client.get("/api/stanza/999999")
        self.assertEqual(r.status, 404)
        self.assertEqual((await r.json())["errore"], "stanza inesistente")
        r = await self.client.get("/api/canale/Inesistente/storia")
        self.assertEqual(r.status, 404)
        self.assertEqual((await self.client.get("/api/eventi?limite=abc")).status, 400)

    async def test_token_sbagliato(self):
        with open(self.token_file, "w") as f:
            f.write("b" * 64)
        os.utime(self.token_file, (time.time() + 5, time.time() + 5))
        r = await self.client.get("/api/sessioni")
        self.assertEqual(r.status, 403)

    async def test_api_spenta(self):
        await self.api.close()
        r = await self.client.get("/api/sessioni")
        self.assertEqual(r.status, 503)
        self.assertIn("non risponde", (await r.json())["errore"])

    async def test_azione_e_registro(self):
        r = await self.client.post("/api/azione", json={"tipo": "annuncio", "it": "Ciao", "en": "Hello"},
                                   headers={"X-Forwarded-For": "198.51.100.20"})
        self.assertEqual(r.status, 200)
        self.assertTrue((await r.json())["ok"])
        self.assertEqual(self.st.azioni[-1], {"tipo": "annuncio", "it": "Ciao", "en": "Hello"})
        reg = await (await self.client.get("/api/registro")).json()
        self.assertEqual(reg[0]["azione"], "azione annuncio")
        self.assertEqual(reg[0]["ip"], "198.51.100.20")
        self.assertTrue(reg[0]["ok"])
        self.assertEqual(reg[0]["utente"], "admin")

    async def test_password_mai_nel_registro(self):
        await self.client.post("/api/azione", json={"tipo": "password", "account_id": 10, "nuova": "segretissima"})
        self.assertEqual(self.st.azioni[-1]["nuova"], "segretissima")      # all'API arriva
        reg = self.app["archivio"].registro()
        self.assertEqual(reg[0]["dettagli"]["nuova"], "***")
        with open(os.path.join(self.dati, "archivio.sqlite"), "rb") as f:
            self.assertNotIn(b"segretissima", f.read())

    async def test_comando_con_password_oscurato(self):
        # audit del 15 dicembre 2026 (REG-2): il testo di un comando con una password
        # non resta nel registro del pannello, qualunque sia l'esito
        await self.client.post("/api/azione", json={"tipo": "comando", "testo": "userpassword tizio = Segreto-42x"})
        reg = self.app["archivio"].registro()
        self.assertEqual(reg[0]["dettagli"]["testo"], "userpassword ***")
        with open(os.path.join(self.dati, "archivio.sqlite"), "rb") as f:
            self.assertNotIn(b"Segreto-42x", f.read())

    async def test_azione_rifiutata(self):
        r = await self.client.post("/api/azione", json={"tipo": "comando", "testo": "py 1+1"})
        self.assertEqual(r.status, 403)
        self.assertEqual((await r.json())["errore"], "comando rifiutato")
        self.assertFalse(self.app["archivio"].registro()[0]["ok"])
        r = await self.client.post("/api/azione", json={"tipo": "comando", "testo": "look"})
        self.assertIn("Arkham", (await r.json())["uscita"])

    async def test_azione_non_valida(self):
        for corpo in ({}, {"tipo": "../stato"}, {"tipo": 3}):
            self.assertEqual((await self.client.post("/api/azione", json=corpo)).status, 400)
        self.assertEqual((await self.client.post("/api/azione", data="[1]",
                                                 headers={"Content-Type": "application/json"})).status, 400)

    async def test_tipi_validati(self):
        # Audit del 15 dicembre 2026 (REG-11): infiniti e numeri enormi davano un 500
        for p in ("/api/eventi?limite=inf", "/api/eventi?limite=1e999", "/api/log?righe=inf",
                  "/api/registro?n=1e999", "/api/canale/Pubblico/storia?righe=inf", "/api/eventi?tipo=../x"):
            self.assertEqual((await self.client.get(p)).status, 400, p)
        self.assertEqual((await self.client.post("/api/azione", json={"tipo": ["x"]})).status, 400)

    async def test_eventi_per_tipo(self):
        # Audit del 15 dicembre 2026 (REG-13): il filtro per tipo arriva all'API, che non
        # restituisce più solo gli ultimi eventi di ogni tipo mescolati
        self.st.eventi.append({"ts": time.time(), "tipo": "remort", "testo": "remort raro", "dati": {}})
        ev = await (await self.client.get("/api/eventi?tipo=remort&limite=3000")).json()
        self.assertTrue(ev)
        self.assertEqual({e["tipo"] for e in ev}, {"remort"})

    async def test_una_costruzione_alla_volta(self):
        # Audit del 15 dicembre 2026 (REG-7): un secondo COSTRUISCIMONDO mentre il primo
        # gira (il gioco è fermo) è rifiutato; finito il primo, si può rifare
        self.app["costruzione_in_corso"] = True
        r = await self.client.post("/api/azione", json={"tipo": "costruisci_mondo"})
        self.assertEqual(r.status, 409)
        self.assertFalse([a for a in self.st.azioni if a["tipo"] == "costruisci_mondo"])
        self.app["costruzione_in_corso"] = False
        r = await self.client.post("/api/azione", json={"tipo": "costruisci_mondo"})
        self.assertEqual(r.status, 200)
        self.assertFalse(self.app["costruzione_in_corso"])

    async def test_stato_e_sonda(self):
        s = await (await self.client.get("/api/stato")).json()
        self.assertTrue(s["api_ok"])
        self.assertEqual(s["api"]["sessioni"], 4)
        self.assertFalse(s["motore_spento"])
        self.assertIn("host", s)
        await self.client.post("/api/uscita", json={})
        r = await self.client.get("/api/sonda")                 # pubblica
        self.assertEqual(r.status, 200)
        self.assertEqual(await r.json(), {"ok": True, "connessi": 4})
        await self.api.close()
        self.app["stato"] = None
        self.assertEqual((await self.client.get("/api/sonda")).status, 503)


class TestTelemetria(Base):
    async def test_campioni_e_serie(self):
        await self.entra()
        await modulo_app.aggiorna_stato(self.app)
        v = modulo_app.campiona(self.app)
        self.assertEqual(v["connessi"], 4)
        self.assertEqual(v["conn_it"], 3)
        self.assertEqual(v["mostri"], 12)
        self.assertEqual(v["acceso"], 1)                    # l'API risponde
        s = await (await self.client.get("/api/telemetria?periodo=2h")).json()
        self.assertEqual(s["serie"]["connessi"], [4])
        self.assertEqual(s["serie"]["oggetti"], [1234])
        for p in ("24h", "7g", "30g"):
            s = await (await self.client.get(f"/api/telemetria?periodo={p}")).json()
            self.assertEqual(s["serie"]["connessi"], [4], p)
        self.assertEqual((await self.client.get("/api/telemetria?periodo=1anno")).status, 400)

    def test_compattazione(self):
        a = Archivio(self.tmp)
        ora = 1_800_000_250
        base = ora - 5 * 3600 - (ora - 5 * 3600) % 300
        for k in range(10):                              # 5 minuti di campioni ogni 30 s, 5 ore fa
            a.campione(ts=base + k * 30, connessi=k, cpu_server=10.0, acceso=1)
        for k in range(4):                               # e qualcuno recente
            a.campione(ts=ora - 60 * k, connessi=2, acceso=1)
        a.compatta(ora)
        n_grezzi = a.db.execute("SELECT COUNT(*) FROM campioni").fetchone()[0]
        self.assertEqual(n_grezzi, 4)
        m = a.db.execute("SELECT ts, n, connessi, connessi_max, cpu_server FROM medie").fetchall()
        self.assertEqual(m, [(base, 10, 4.5, 9, 10.0)])
        s = a.serie("24h", ora)
        self.assertEqual(len(s["ts"]), 2)                # la media vecchia e il passo con i campioni recenti
        self.assertEqual(s["serie"]["connessi"][0], 4.5)
        self.assertEqual(s["connessi_max"][0], 9)
        self.assertEqual(a.serie("2h", ora)["serie"]["connessi"], [2, 2, 2, 2])
        # una seconda compattazione dello stesso intervallo unisce, non duplica
        a.campione(ts=base + 299, connessi=15, acceso=1)
        a.compatta(ora)
        m = a.db.execute("SELECT n, connessi, connessi_max FROM medie").fetchall()
        self.assertEqual(m, [(11, (45 + 15) / 11, 15)])
        a.chiudi()


class TestGioco(Base):
    async def asyncSetUp(self):
        await super().asyncSetUp()
        await self.entra()
        self.finto = None

    def accendi(self):
        """Un processo che si fa passare per il Server di Evennia (pidfile + server.py nella riga di comando)."""
        script = os.path.join(self.tmp, "server.py")
        with open(script, "w") as f:
            f.write("import time\ntime.sleep(60)\n")
        self.finto = subprocess.Popen([sys.executable, script])
        self.addCleanup(self.finto.kill)
        # Popen torna un istante prima che /proc mostri la riga di comando del
        # nuovo programma (misurato il 23 dicembre 2026: 42 volte su 400).
        for _ in range(200):
            with open(f"/proc/{self.finto.pid}/cmdline") as f:
                if "server.py" in f.read():
                    break
            time.sleep(0.01)
        with open(os.path.join(self.gioco, "server", "server.pid"), "w") as f:
            f.write(str(self.finto.pid))

    def chiamate(self):
        try:
            with open(os.path.join(self.venv, "chiamate.txt")) as f:
                return f.read().split()
        except OSError:
            return []

    async def aspetta(self):
        for _ in range(100):
            if not self.app["in_corso"]:
                return
            await asyncio.sleep(0.05)
        self.fail("l'operazione non finisce")

    async def test_avvia_e_motore(self):
        with open(self.motore, "w"):
            pass
        r = await self.client.post("/api/gioco", json={"azione": "avvia"})
        self.assertEqual(r.status, 409)
        self.assertIn("motore", (await r.json())["errore"])
        s = await (await self.client.get("/api/stato")).json()
        self.assertTrue(s["motore_spento"])
        os.remove(self.motore)
        r = await self.client.post("/api/gioco", json={"azione": "avvia"})
        self.assertEqual(r.status, 409)                            # l'API risponde: il gioco è acceso
        await self.api.close()                                     # ora il gioco è davvero spento
        await modulo_app.aggiorna_stato(self.app)
        r = await self.client.post("/api/gioco", json={"azione": "avvia"})
        self.assertEqual(r.status, 202)
        await self.aspetta()
        self.assertEqual(self.chiamate(), ["start"])
        self.assertTrue(self.app["ultima_azione"]["ok"])
        self.assertIn("evennia start: fatto", self.app["ultima_azione"]["testo"])

    async def test_reload_con_annuncio(self):
        self.accendi()
        r = await self.client.post("/api/gioco", json={"azione": "avvia"})
        self.assertEqual(r.status, 409)                            # già acceso
        r = await self.client.post("/api/gioco", json={"azione": "reload", "attesa_s": 0})
        self.assertEqual(r.status, 202)
        await self.aspetta()
        self.assertEqual(self.chiamate(), ["reload"])
        ann = [a for a in self.st.azioni if a["tipo"] == "annuncio"]
        self.assertEqual(len(ann), 1)
        self.assertIn("ricaricherà", ann[0]["it"])
        self.assertIn("reload", ann[0]["en"])
        reg = self.app["archivio"].registro()
        self.assertEqual(reg[0]["azione"], "gioco reload")
        self.assertTrue(reg[0]["ok"])

    async def test_ferma_e_annulla(self):
        self.accendi()
        r = await self.client.post("/api/gioco", json={"azione": "ferma", "attesa_s": 60})
        self.assertEqual(r.status, 202)
        self.assertEqual((await self.client.post("/api/gioco", json={"azione": "riavvia"})).status, 409)
        await asyncio.sleep(0.1)
        self.assertEqual((await self.client.post("/api/gioco/annulla", json={})).status, 200)
        await self.aspetta()
        self.assertEqual(self.chiamate(), [])
        self.assertEqual(self.app["ultima_azione"]["testo"], "annullato")
        self.assertIn("annullato", [a for a in self.st.azioni if a["tipo"] == "annuncio"][-1]["it"])

    async def test_attesa_senza_annuncio(self):
        # audit del 15 dicembre 2026 (REG-6): senza annuncio l'attesa vale lo stesso e si annulla
        self.accendi()
        r = await self.client.post("/api/gioco", json={"azione": "reload", "attesa_s": 60, "annuncio": False})
        self.assertEqual(r.status, 202)
        await asyncio.sleep(0.1)
        self.assertEqual((await self.client.post("/api/gioco/annulla", json={})).status, 200)
        await self.aspetta()
        self.assertEqual(self.chiamate(), [])
        self.assertFalse([a for a in self.st.azioni if a["tipo"] == "annuncio"])

    async def test_ferma(self):
        self.accendi()
        r = await self.client.post("/api/gioco", json={"azione": "ferma", "attesa_s": 0, "annuncio": False})
        self.assertEqual(r.status, 202)
        # come nella realta': fermato il gioco, la sua API non risponde piu'. Se
        # restasse accesa, il pannello vedrebbe il gioco acceso e toglierebbe il
        # file (REG-8): il test dipendeva dai tempi, e su Balthasar falliva.
        await self.api.close()
        await self.aspetta()
        self.assertEqual(self.chiamate(), ["stop"])
        self.assertFalse([a for a in self.st.azioni if a["tipo"] == "annuncio"])
        self.assertTrue(os.path.exists(os.path.join(self.dati, "fermato-dal-pannello")))

    async def test_tipi_validati(self):
        # Audit del 15 dicembre 2026 (REG-11): lista, infinito e "false" come testo
        self.accendi()
        for corpo in ({"azione": ["reload"]}, {"azione": "reload", "attesa_s": 1e999},
                      {"azione": "reload", "attesa_s": 0, "annuncio": "false"}):
            r = await self.client.post("/api/gioco", data=json.dumps(corpo), headers={"Content-Type": "application/json"})
            self.assertEqual(r.status, 400, corpo)
        self.assertEqual(self.chiamate(), [])

    async def test_spento(self):
        self.st = None
        await self.api.close()
        r = await self.client.post("/api/gioco", json={"azione": "reload"})
        self.assertEqual(r.status, 409)
        self.assertEqual((await self.client.post("/api/gioco", json={"azione": "esplodi"})).status, 400)

    async def test_processi(self):
        self.accendi()
        p = self.app["gioco"].processi()
        self.assertEqual(p["server"]["pid"], self.finto.pid)
        self.assertGreater(p["server"]["rss"], 0)
        self.assertIsNone(p["portal"])


SYSTEMD_RUN_FINTO = """#!/bin/sh
echo "$@" >> "$(dirname "$0")/../systemd-run.txt"
[ -e "$(dirname "$0")/../systemd-rotto" ] && { echo "Failed to start transient service unit"; exit 1; }
out=/dev/null
for a in "$@"; do case "$a" in StandardOutput=truncate:*) out="${a#StandardOutput=truncate:}";; esac; done
eval "sotto=\\${$#}"
n=$(($# - 1))
eval "evennia=\\${$n}"
"$evennia" "$sotto" > "$out"
"""

SYSTEMCTL_FINTO = """#!/bin/sh
echo "$@" >> "$(dirname "$0")/../systemctl.txt"
"""


class TestGiocoSystemd(TestGioco):
    """Audit del 15 dicembre 2026 (REG-14): avvio e riavvio in un'unità
    systemd utente transitoria, non più come figli del pannello."""

    AVVIO_GIOCO = "auto"

    async def asyncSetUp(self):
        await super().asyncSetUp()
        for nome, testo in (("systemd-run", SYSTEMD_RUN_FINTO), ("systemctl", SYSTEMCTL_FINTO)):
            p = os.path.join(self.venv, "bin", nome)
            with open(p, "w") as f:
                f.write(testo)
            os.chmod(p, 0o755)

    def righe(self, nome):
        try:
            with open(os.path.join(self.venv, nome)) as f:
                return f.read().splitlines()
        except OSError:
            return []

    async def avvia(self):
        await self.api.close()
        await modulo_app.aggiorna_stato(self.app)
        r = await self.client.post("/api/gioco", json={"azione": "avvia"})
        self.assertEqual(r.status, 202)
        await self.aspetta()

    async def test_avvio_nell_unita(self):
        await self.avvia()
        self.assertEqual(self.chiamate(), ["start"])
        run = self.righe("systemd-run.txt")
        self.assertEqual(len(run), 1)
        for atteso in ("--user", "--collect", "--unit=cthulhumud-gioco.service", "Type=forking", "GuessMainPID=no",
                       "ProtectHome=tmpfs", "ProtectSystem=strict", f"BindPaths={self.tmp}", f"ReadWritePaths={self.tmp}",
                       "NoNewPrivileges=yes", "MemoryMax=1G", f"--working-directory={self.gioco}"):
            self.assertIn(atteso, run[0].split(" "), atteso)
        self.assertIn("show-environment", " ".join(self.righe("systemctl.txt")))
        u = self.app["ultima_azione"]
        self.assertTrue(u["ok"])
        self.assertIn("evennia start: fatto", u["testo"])
        self.assertIn("unità systemd utente cthulhumud-gioco.service", u["testo"])

    async def test_riavvio_ferma_e_poi_avvia_nell_unita(self):
        self.accendi()
        r = await self.client.post("/api/gioco", json={"azione": "riavvia", "attesa_s": 0, "annuncio": False})
        self.assertEqual(r.status, 202)
        await self.aspetta()
        self.assertEqual(self.chiamate(), ["stop", "start"])
        self.assertEqual(len(self.righe("systemd-run.txt")), 1)
        self.assertTrue(self.app["ultima_azione"]["ok"])

    async def test_unita_rotta_avvio_diretto(self):
        open(os.path.join(self.venv, "systemd-rotto"), "w").close()
        await self.avvia()
        self.assertEqual(self.chiamate(), ["start"])
        u = self.app["ultima_azione"]
        self.assertTrue(u["ok"])
        self.assertIn("avvio diretto", u["testo"])

    async def test_reload_diretto(self):
        self.accendi()
        r = await self.client.post("/api/gioco", json={"azione": "reload", "attesa_s": 0, "annuncio": False})
        self.assertEqual(r.status, 202)
        await self.aspetta()
        self.assertEqual(self.chiamate(), ["reload"])
        self.assertEqual(self.righe("systemd-run.txt"), [])


class TestLogEFlusso(Base):
    async def asyncSetUp(self):
        await super().asyncSetUp()
        await self.entra()

    async def test_log(self):
        r = await (await self.client.get("/api/log?file=server")).json()
        self.assertEqual(len(r["righe"]), 2)
        with open(os.path.join(self.gioco, "server", "logs", "server.log"), "a") as f:
            f.write("2026-12-14 10:00:02 [EE] Traceback: qualcosa\n")
        self.assertEqual(self.app["code"]["server"].leggi(), ["2026-12-14 10:00:02 [EE] Traceback: qualcosa"])
        r = await (await self.client.get("/api/log?file=server&filtro=traceback")).json()
        self.assertEqual(len(r["righe"]), 1)
        r = await (await self.client.get("/api/log?file=portal")).json()
        self.assertEqual(r["righe"], [])
        self.assertFalse(r["esiste"])
        self.assertEqual((await self.client.get("/api/log?file=../../etc/passwd")).status, 400)

    async def test_rotazione_log(self):
        p = os.path.join(self.gioco, "server", "logs", "server.log")
        coda = self.app["code"]["server"]
        os.rename(p, p + ".1")
        with open(p, "w") as f:
            f.write("nuovo file\n")
        self.assertEqual(coda.leggi(), ["nuovo file"])

    async def test_flusso(self):
        await modulo_app.aggiorna_stato(self.app)
        r = await self.client.get("/api/flusso")
        self.assertEqual(r.status, 200)
        self.assertTrue(r.headers["Content-Type"].startswith("text/event-stream"))

        async def leggi_fino(parola):
            testo = ""
            while parola not in testo:
                riga = await asyncio.wait_for(r.content.readline(), 3)
                testo += riga.decode()
            return testo
        self.assertIn("event: stato", await leggi_fino("event: stato"))
        await asyncio.sleep(0.05)
        modulo_app.diffondi(self.app, "log", {"file": "server", "righe": ["ciao"]})
        t = await leggi_fino("ciao")
        self.assertIn("event: log", t)
        # eventi nuovi dall'API
        self.st.eventi.append({"ts": time.time() + 1, "tipo": "morte", "testo": "Gilman è morto", "dati": {}})
        nuovi = await modulo_app.leggi_eventi(self.app)
        self.assertEqual([e["testo"] for e in nuovi], ["Gilman è morto"])
        self.assertIn("Gilman", await leggi_fino("Gilman"))
        self.assertEqual(await modulo_app.leggi_eventi(self.app), [])       # niente doppioni
        r.close()


class TestImpostazioni(Base):
    async def asyncSetUp(self):
        await super().asyncSetUp()
        await self.entra()

    async def test_impostazioni(self):
        s = await (await self.client.get("/api/impostazioni")).json()
        self.assertEqual(s["campionamento_s"], 30)
        r = await self.client.post("/api/impostazioni", json={"campionamento_s": 20, "attesa_spegnimento_s": 120})
        self.assertEqual(r.status, 200)
        with open(self.config) as f:
            self.assertEqual(json.load(f)["campionamento_s"], 20)
        self.assertEqual((await self.client.post("/api/impostazioni", json={"campionamento_s": 2})).status, 400)
        self.assertEqual(os.stat(self.config).st_mode & 0o777, 0o600)

    async def test_cambio_password(self):
        r = await self.client.post("/api/impostazioni/password", json={"attuale": "no", "nuova": "x" * 12})
        self.assertEqual(r.status, 403)
        r = await self.client.post("/api/impostazioni/password", json={"attuale": PASSWORD, "nuova": "corta"})
        self.assertEqual(r.status, 400)
        r = await self.client.post("/api/impostazioni/password", json={"attuale": PASSWORD, "nuova": "nuova-password-lunga"})
        self.assertEqual(r.status, 200)
        self.assertEqual((await self.client.get("/api/io")).status, 200)          # la mia sessione resta
        await self.client.post("/api/uscita", json={})
        self.assertEqual((await self.entra()).status, 401)
        self.assertEqual((await self.entra("nuova-password-lunga")).status, 200)
        with open(self.config) as f:
            self.assertNotIn("nuova-password-lunga", f.read())

    async def test_pagine_statiche(self):
        for p in ("/", "/css/pannello.css", "/js/comune.js", "/js/grafici.js"):
            self.assertEqual((await self.client.get(p)).status, 200, p)
        self.assertEqual((await self.client.get("/js/../pannello/config.py")).status, 404)


class TestUnita(unittest.TestCase):
    def test_password(self):
        h = hash_password("prova-prova")
        self.assertTrue(h.startswith("scrypt$"))
        self.assertTrue(verifica_password("prova-prova", h))
        self.assertFalse(verifica_password("prova-provA", h))
        self.assertFalse(verifica_password("x", "rotto"))
        self.assertNotEqual(h, hash_password("prova-prova"))                   # sale diverso

    def test_limitatore(self):
        lim = Limitatore(3, 60)
        for _ in range(3):
            self.assertFalse(lim.bloccato("1.2.3.4"))
            lim.errore("1.2.3.4")
        self.assertTrue(lim.bloccato("1.2.3.4"))
        self.assertGreater(lim.attesa("1.2.3.4"), 0)
        self.assertFalse(lim.bloccato("5.6.7.8"))
        lim.azzera("1.2.3.4")
        self.assertFalse(lim.bloccato("1.2.3.4"))

    def test_durate(self):
        self.assertEqual(modulo_app.durata_it(60), "1 minuto")
        self.assertEqual(modulo_app.durata_it(120), "2 minuti")
        self.assertEqual(modulo_app.durata_it(45), "45 secondi")
        self.assertEqual(modulo_app.durata_en(0), "a few moments")


if __name__ == "__main__":
    unittest.main()
