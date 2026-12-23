"""Un'API di regia finta, come da contratto (regia/PROGETTO.md, parte A), per i test e le prove dal vivo.

Nei test: `crea_api(token)` restituisce l'applicazione aiohttp.
Dal vivo:  python3 tests/api_finta.py --porta 4899 --token-file /percorso/token
           (crea il token se manca e genera qualche evento ogni tanto).
"""
from __future__ import annotations

import argparse
import asyncio
import hmac
import json
import os
import random
import secrets
import time

from aiohttp import web

QUI = os.path.dirname(os.path.abspath(__file__))
ORA0 = int(time.time())


def _mondo():
    with open(os.path.join(QUI, "dati", "mondo.json"), encoding="utf-8") as f:
        return json.load(f)


class Stato:
    """Il 'mondo vivo' finto."""

    def __init__(self):
        self.mondo = _mondo()
        self.stanze = {s["id"]: s for s in self.mondo["stanze"]}
        ids = sorted(self.stanze)
        self.azioni: list[dict] = []
        self.wizlock = False
        self.razze = ["Umano", "Umano", "Profondo", "Ghoul", "Umano", "Mi-Go"]
        self.prof = ["Investigatore", "Professore", "Medico", "Giornalista", "Occultista", "Detective"]
        nomi = ["Armitage", "Wilmarth", "Carter", "Pickman", "Whateley", "Olmstead", "Dyer", "Peaslee", "Gilman", "Marsh"]
        self.account = []
        self.personaggi = []
        for i, n in enumerate(nomi):
            aid, pid = 10 + i, 100 + i
            lingua = "en" if i % 3 == 2 else "it"
            self.account.append({"id": aid, "nome": n.lower(), "email": f"{n.lower()}@miskatonic.edu" if i % 2 else None,
                                 "creato": ORA0 - 86400 * (40 - i * 3), "ultimo_accesso": ORA0 - 3600 * i,
                                 "lingua": lingua, "permessi": ["Developer"] if i == 0 else (["Builder"] if i == 1 else ["Player"]),
                                 "superuser": i == 0, "bannato": i == 9, "connesso": i < 4,
                                 "personaggi": [{"id": pid, "nome": n}]})
            hpm = 40 + i * 12
            self.personaggi.append({
                "id": pid, "nome": n, "account": n.lower(), "account_id": aid, "connesso": i < 4,
                "stanza_id": ids[(i * 17) % len(ids)], "stanza": "", "livello": 1 + i * 3,
                "razza": self.razze[i % len(self.razze)], "professione": self.prof[i % len(self.prof)],
                "hp": hpm - i * 3, "hp_max": hpm, "mana": 20 + i, "mana_max": 30 + i, "mv": 80, "mv_max": 100,
                "sanita": 70 - i * 4, "sanita_max": 99, "xp": 1500 * i + 200, "oro": 37 * i, "banca": 400 * i,
                "remort": 1 if i == 0 else 0, "allineamento": 350 - i * 90, "congelato": False,
                "in_combattimento": i == 2, "lingua": lingua})
        for p in self.personaggi:
            p["stanza"] = self.stanze[p["stanza_id"]]["nome"]
        self.eventi = [{"ts": ORA0 - 3600 * k, "tipo": t, "testo": f"Evento di prova {k} ({t})", "dati": {}}
                       for k, t in zip(range(20, 0, -1), ["accesso", "uscita", "morte", "livello", "uccisione"] * 4)]
        self.regolazioni = [
            {"chiave": "esperienza.moltiplicatore", "gruppo": "Esperienza", "nome": "Moltiplicatore dell'esperienza",
             "descrizione": "Moltiplica tutta l'esperienza assegnata.", "tipo": "float", "min": 0.1, "max": 10,
             "predefinito": 1.0, "valore": 1.0},
            {"chiave": "esperienza.XP_BASE_PER_LIVELLO", "gruppo": "Esperienza", "nome": "XP base per livello",
             "descrizione": "Esperienza richiesta per il primo livello.", "tipo": "int", "min": 100, "max": 10000,
             "predefinito": 1000, "valore": 1000},
            {"chiave": "mostri.PROBABILITA_MOVIMENTO", "gruppo": "Mostri", "nome": "Probabilità di movimento",
             "descrizione": "Probabilità che un mostro si sposti a ogni battito.", "tipo": "percento", "min": 0, "max": 100,
             "predefinito": 15, "valore": 25},
            {"chiave": "pk.attivo", "gruppo": "PK", "nome": "PK libero",
             "descrizione": "Consente il PK fuori dalle missioni.", "tipo": "bool", "min": None, "max": None,
             "predefinito": False, "valore": False},
        ]
        self.canali = [{"nome": "Pubblico", "alias": ["pub"], "descrizione": "Il canale di tutti", "iscritti": 8,
                        "silenziati": [], "banditi": []},
                       {"nome": "Staff", "alias": ["st"], "descrizione": "Solo staff", "iscritti": 2,
                        "silenziati": [], "banditi": []}]
        self.ban = {"account": ["marsh"], "indirizzi": ["203.0.113.7"]}
        self.mostri = [{"id": 5000 + k, "nome": f"Ghoul {k}", "stanza_id": ids[(k * 31) % len(ids)], "livello": 3 + k,
                        "hp": 30, "hp_max": 40, "aggressivo": k % 2 == 0} for k in range(12)]

    def stato(self):
        conn = [p for p in self.personaggi if p["connesso"]]
        return {"avviato": ORA0 - 7200, "ora": int(time.time()), "versione_evennia": "6.1.0", "commit": "abc1234",
                "wizlock": self.wizlock, "sessioni": len(conn), "account": len(self.account),
                "personaggi": len(self.personaggi), "stanze": len(self.stanze),
                "uscite": sum(len(s["uscite"]) for s in self.stanze.values()), "npc": 57,
                "mostri_vivi": len(self.mostri), "oggetti": 1234,
                "lingue": {"it": sum(a["lingua"] == "it" for a in self.account), "en": sum(a["lingua"] == "en" for a in self.account)},
                "connessi_lingue": {"it": sum(p["lingua"] == "it" for p in conn), "en": sum(p["lingua"] == "en" for p in conn)},
                "script": [{"chiave": "battito_mostri", "intervallo": 10, "prossimo_s": 4, "attivo": True, "ripetizioni": 0},
                           {"chiave": "meteo", "intervallo": 300, "prossimo_s": None, "attivo": False, "ripetizioni": 0},
                           {"chiave": "interessi_banca", "intervallo": 86400, "prossimo_s": 40000, "attivo": True, "ripetizioni": 0}],
                "ora_di_gioco": "21:30", "luna": "piena",
                "meteo": "Arkham neve, Il Cairo sereno, Dreamlands nebbia",
                "invasione": "La marea nera: ondata 2 di 3, 3 creature rimaste"}

    def sessioni(self):
        out = []
        for k, p in enumerate(q for q in self.personaggi if q["connesso"]):
            out.append({"sessid": k + 1, "account": p["account"], "account_id": p["account_id"], "personaggio": p["nome"],
                        "personaggio_id": p["id"], "stanza_id": p["stanza_id"], "stanza": p["stanza"],
                        "area": self.stanze[p["stanza_id"]]["area"], "protocollo": "websocket" if k % 2 else "telnet",
                        "client": "Mudlet" if k % 2 == 0 else None, "indirizzo": f"192.0.2.{10 + k}",
                        "lingua": p["lingua"], "connesso_da": int(time.time()) - 600 * (k + 1), "inattivo_s": 30 * k})
        return out

    def statistiche(self):
        def conta(chiave):
            d = {}
            for p in self.personaggi:
                d[p[chiave]] = d.get(p[chiave], 0) + 1
            return d
        cl = sorted(self.personaggi, key=lambda p: -p["livello"])
        aree = {}
        for s in self.stanze.values():
            aree[s["area"] or "(nessuna)"] = aree.get(s["area"] or "(nessuna)", 0) + 1
        return {"account": {"totale": len(self.account), "per_lingua": {"it": 7, "en": 3}, "nuovi_7g": 2, "nuovi_30g": 6, "attivi_7g": 5},
                "personaggi": {"totale": len(self.personaggi), "per_razza": conta("razza"), "per_professione": conta("professione"),
                               "per_livello": {"1-5": 2, "6-10": 2, "11-20": 3, "21-30": 3}, "remort": 1},
                "economia": {"oro_in_tasca": sum(p["oro"] for p in self.personaggi), "oro_in_banca": sum(p["banca"] for p in self.personaggi),
                             "piu_ricchi": [{"nome": p["nome"], "oro": p["oro"] + p["banca"]} for p in cl[:5]]},
                "classifiche": {"livello": [{"nome": p["nome"], "valore": p["livello"]} for p in cl[:5]],
                                "xp": [{"nome": p["nome"], "valore": p["xp"]} for p in cl[:5]],
                                "uccisioni": [{"nome": "Carter", "valore": 51}, {"nome": "Pickman", "valore": 33}],
                                "morti": [{"nome": "Gilman", "valore": 9}]},
                "eventi": {"morti_7g": 4, "livelli_7g": 11, "accessi_7g": 63, "uccisioni_mostri_7g": 120, "pk_7g": 1},
                "mostri": {"vivi": len(self.mostri), "per_specie": {"Ghoul": 7, "Profondo": 3, "Shoggoth": 1, "Mi-Go": 1}},
                "mondo": {"stanze_per_area": aree}}

    def stanza(self, sid):
        s = self.stanze.get(sid)
        if not s:
            return None
        cont = [{"id": p["id"], "nome": p["nome"], "tipo": "giocatore"} for p in self.personaggi if p["stanza_id"] == sid and p["connesso"]]
        cont += [{"id": m["id"], "nome": m["nome"], "tipo": "mostro"} for m in self.mostri if m["stanza_id"] == sid]
        return {"id": sid, "nome": s["nome"], "nome_en": s["nome_en"], "area": s["area"], "desc": s["desc"],
                "desc_en": s["desc_en"], "uscite": s["uscite"], "contenuto": cont, "buio": False}

    def posizioni(self):
        return {"ora": int(time.time()),
                "giocatori": [{"personaggio_id": p["id"], "nome": p["nome"], "account": p["account"], "stanza_id": p["stanza_id"],
                               "lingua": p["lingua"], "livello": p["livello"], "hp": p["hp"], "hp_max": p["hp_max"],
                               "in_combattimento": p["in_combattimento"], "inattivo_s": 12}
                              for p in self.personaggi if p["connesso"]],
                "mostri": self.mostri, "npc": [{"id": 7000, "nome": "Bibliotecario", "stanza_id": 45, "ruolo": "negoziante"}]}

    def azione(self, d):
        tipo = d.get("tipo")
        self.azioni.append(d)
        self.eventi.append({"ts": time.time(), "tipo": "admin", "testo": f"Regia: {tipo}", "dati": {}})
        if tipo == "comando":
            t = str(d.get("testo", "")).strip()
            if t.split(" ")[0].lower() in ("py", "@py", "!", "shutdown", "@shutdown", "reset", "@reset", "batchcode", "@batchcode"):
                return 403, {"errore": "comando rifiutato"}
            return 200, {"ok": True, "testo": "eseguito", "uscita": f"Hai scritto: {t}\nTutto tace ad Arkham."}
        if tipo == "wizlock":
            self.wizlock = bool(d.get("attivo"))
        if tipo == "regolazione":
            for r in self.regolazioni:
                if r["chiave"] == d.get("chiave"):
                    r["valore"] = d.get("valore")
                    return 200, {"ok": True, "testo": f"{r['nome']} = {r['valore']}"}
            return 404, {"errore": "regolazione sconosciuta"}
        if tipo == "ripristina_regolazione":
            for r in self.regolazioni:
                if r["chiave"] == d.get("chiave"):
                    r["valore"] = r["predefinito"]
                    return 200, {"ok": True, "testo": f"{r['nome']} ripristinata"}
            return 404, {"errore": "regolazione sconosciuta"}
        if tipo == "costruisci_mondo":
            return 200, {"ok": True, "testo": "COSTRUISCIMONDO completato", "riepilogo": "240 stanze, 512 uscite, 0 errori"}
        if tipo == "congela":
            for p in self.personaggi:
                if p["id"] == d.get("personaggio_id"):
                    p["congelato"] = True
        if tipo == "teletrasporta":
            for p in self.personaggi:
                if p["id"] == d.get("personaggio_id") and d.get("stanza_id") in self.stanze:
                    p["stanza_id"] = d["stanza_id"]
                    p["stanza"] = self.stanze[d["stanza_id"]]["nome"]
        if tipo not in ("annuncio", "messaggio", "espelli", "congela", "scongela", "banna", "sbanna", "teletrasporta",
                        "ristora", "wizlock", "permesso", "password", "lingua", "riarma_script",
                        "canale_silenzia", "canale_riabilita", "canale_annuncio"):
            return 400, {"errore": f"azione sconosciuta: {tipo}"}
        return 200, {"ok": True, "testo": f"{tipo}: fatto"}


def crea_api(token: str, stato: Stato | None = None) -> web.Application:
    st = stato or Stato()
    app = web.Application()
    app["st"] = st

    @web.middleware
    async def controllo(request, handler):
        if not hmac.compare_digest(request.headers.get("X-Regia-Token", ""), token):
            return web.json_response({"errore": "token non valido"}, status=403)
        return await handler(request)
    app.middlewares.append(controllo)

    def j(d, status=200):
        return web.json_response(d, status=status, dumps=lambda o: json.dumps(o, ensure_ascii=False))

    async def stanza(r):
        s = st.stanza(int(r.match_info["id"]))
        return j(s) if s else j({"errore": "stanza inesistente"}, 404)

    async def personaggio(r):
        for p in st.personaggi:
            if p["id"] == int(r.match_info["id"]):
                return j({**p, "attributi": {"forza": 14, "intelligenza": 17, "saggezza": 12, "destrezza": 11, "costituzione": 13},
                          "abilita": [{"id": 1, "nome": "Biblioteconomia", "valore": 60}, {"id": 2, "nome": "Pistola", "valore": 45}],
                          "incantesimi": ["Segno di Voor"], "inventario": [{"id": 900, "nome": "Lanterna"}],
                          "equipaggiamento": {"mano destra": "Revolver .38"}, "effetti": ["benedetto"], "seguaci": [],
                          "clan": None, "divinita": "Nodens", "creato": ORA0 - 86400 * 10})
        return j({"errore": "personaggio inesistente"}, 404)

    async def account1(r):
        for a in st.account:
            if a["id"] == int(r.match_info["id"]):
                return j({**a, "indirizzi_recenti": ["192.0.2.10", "198.51.100.4"]})
        return j({"errore": "account inesistente"}, 404)

    async def eventi(r):
        dopo = float(r.query.get("dopo", 0))
        lim = int(r.query.get("limite", 100))
        tipo = r.query.get("tipo")
        return j([e for e in st.eventi if e["ts"] > dopo and (not tipo or e["tipo"] == tipo)][-lim:])

    async def storia(r):
        if r.match_info["nome"] not in [c["nome"] for c in st.canali]:
            return j({"errore": "canale inesistente"}, 404)
        return j([{"ts": int(time.time()) - 60 * k, "testo": f"[{r.match_info['nome']}] Carter: messaggio {k}"} for k in range(5, 0, -1)])

    async def azione(r):
        try:
            d = await r.json()
        except ValueError:
            return j({"errore": "JSON non valido"}, 400)
        stc, out = st.azione(d)
        return j(out, stc)

    app.router.add_get("/stato", lambda r: _a(j(st.stato())))
    app.router.add_get("/sessioni", lambda r: _a(j(st.sessioni())))
    app.router.add_get("/account", lambda r: _a(j(st.account)))
    app.router.add_get("/account/{id:\\d+}", account1)
    app.router.add_get("/personaggi", lambda r: _a(j(st.personaggi)))
    app.router.add_get("/personaggio/{id:\\d+}", personaggio)
    app.router.add_get("/mondo", lambda r: _a(j(st.mondo)))
    app.router.add_get("/posizioni", lambda r: _a(j(st.posizioni())))
    app.router.add_get("/stanza/{id:\\d+}", stanza)
    app.router.add_get("/eventi", eventi)
    app.router.add_get("/statistiche", lambda r: _a(j(st.statistiche())))
    app.router.add_get("/regolazioni", lambda r: _a(j(st.regolazioni)))
    app.router.add_get("/canali", lambda r: _a(j(st.canali)))
    app.router.add_get("/canale/{nome}/storia", storia)
    app.router.add_get("/ban", lambda r: _a(j(st.ban)))
    app.router.add_post("/azione", azione)
    return app


async def _a(x):
    return x


async def _vita(app):
    """Dal vivo: ogni tanto un evento e qualcuno che si sposta."""
    st: Stato = app["st"]
    tipi = ["accesso", "uscita", "morte", "uccisione", "livello", "pk"]
    while True:
        await asyncio.sleep(7)
        t = random.choice(tipi)
        chi = random.choice(st.personaggi)
        st.eventi.append({"ts": time.time(), "tipo": t, "testo": f"{chi['nome']}: {t}", "dati": {"personaggio": chi["nome"]}})
        for p in st.personaggi:
            if p["connesso"] and random.random() < 0.4:
                ids = [u["verso"] for u in st.stanze[p["stanza_id"]]["uscite"] if u["verso"] in st.stanze]
                if ids:
                    p["stanza_id"] = random.choice(ids)
                    p["stanza"] = st.stanze[p["stanza_id"]]["nome"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--porta", type=int, default=4899)
    ap.add_argument("--token-file", required=True)
    a = ap.parse_args()
    if not os.path.exists(a.token_file):
        with open(a.token_file, "w") as f:
            f.write(secrets.token_hex(32))
        os.chmod(a.token_file, 0o600)
    with open(a.token_file) as f:
        token = f.read().strip()
    app = crea_api(token)

    async def avvio(app):
        app["vita"] = asyncio.create_task(_vita(app))
    app.on_startup.append(avvio)
    web.run_app(app, host="127.0.0.1", port=a.porta)


if __name__ == "__main__":
    main()
