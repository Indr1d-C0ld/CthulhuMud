"""Archivio SQLite del pannello: telemetria e registro delle azioni dell'admin.

Telemetria: i campioni grezzi (uno ogni 30 s) restano per 2 ore; più vecchi,
si compattano in medie di 5 minuti (con il picco dei connessi), che restano
per 30 giorni. Le serie per 24 ore, 7 e 30 giorni si calcolano dalle medie,
raggruppate in passi più larghi.
"""
from __future__ import annotations

import json
import os
import sqlite3
import threading
import time

COLONNE = ("acceso", "connessi", "conn_it", "conn_en", "mostri", "oggetti",
           "cpu_server", "rss_server", "cpu_portal", "rss_portal",
           "cpu_host", "mem_host", "carico")

GREZZI_S = 2 * 3600          # piena risoluzione
MEDIA_S = 300                # ampiezza delle medie salvate
MEDIE_GIORNI = 31
REGISTRO_GIORNI = 365

PERIODI = {                  # periodo: (secondi, passo dei punti; 0 = campioni grezzi)
    "2h": (2 * 3600, 0),
    "24h": (24 * 3600, 300),
    "7g": (7 * 86400, 1800),
    "30g": (30 * 86400, 7200),
}

_def = ", ".join(f"{c} REAL" for c in COLONNE)
SCHEMA = f"""
CREATE TABLE IF NOT EXISTS campioni (ts INTEGER PRIMARY KEY, {_def});
CREATE TABLE IF NOT EXISTS medie (ts INTEGER PRIMARY KEY, n INTEGER, connessi_max REAL, {_def});
CREATE TABLE IF NOT EXISTS registro (ts INTEGER, utente TEXT, ip TEXT, azione TEXT, dettagli TEXT, ok INTEGER, esito TEXT);
CREATE INDEX IF NOT EXISTS i_registro ON registro(ts);
"""

# campi da non scrivere mai nel registro
_SEGRETI = {"password", "nuova", "attuale", "token"}


def _oscura(d):
    if isinstance(d, dict):
        return {k: ("***" if k in _SEGRETI else _oscura(v)) for k, v in d.items()}
    if isinstance(d, list):
        return [_oscura(v) for v in d]
    return d


class Archivio:
    def __init__(self, dati_dir: str):
        self.path = os.path.join(dati_dir, "archivio.sqlite")
        self._lock = threading.Lock()
        self.db = sqlite3.connect(self.path, isolation_level=None, check_same_thread=False)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA synchronous=NORMAL")
        self.db.executescript(SCHEMA)
        try:
            os.chmod(self.path, 0o600)
        except OSError:
            pass

    def chiudi(self):
        with self._lock:
            self.db.close()

    # ----------------------------------------------------------------------------------- registro
    def registra(self, utente: str | None, ip: str | None, azione: str, dettagli=None, ok: bool = True, esito: str = ""):
        with self._lock:
            self.db.execute("INSERT INTO registro VALUES (?,?,?,?,?,?,?)",
                            (int(time.time()), utente or "-", ip or "-", azione,
                             json.dumps(_oscura(dettagli or {}), ensure_ascii=False), 1 if ok else 0, (esito or "")[:2000]))

    def registro(self, n: int = 200, cerca: str = "") -> list[dict]:
        q, par = "SELECT ts, utente, ip, azione, dettagli, ok, esito FROM registro", []
        if cerca:
            q += " WHERE azione LIKE ? OR dettagli LIKE ? OR esito LIKE ? OR ip LIKE ?"
            par = [f"%{cerca}%"] * 4
        q += " ORDER BY ts DESC, rowid DESC LIMIT ?"
        with self._lock:
            righe = self.db.execute(q, (*par, max(1, min(n, 5000)))).fetchall()
        return [{"ts": r[0], "utente": r[1], "ip": r[2], "azione": r[3], "dettagli": json.loads(r[4] or "{}"),
                 "ok": bool(r[5]), "esito": r[6]} for r in righe]

    # ----------------------------------------------------------------------------------- telemetria
    def campione(self, ts: int | None = None, **valori):
        ts = int(ts or time.time())
        with self._lock:
            self.db.execute(f"INSERT OR REPLACE INTO campioni (ts, {', '.join(COLONNE)}) VALUES (?{', ?' * len(COLONNE)})",
                            (ts, *[valori.get(c) for c in COLONNE]))

    def compatta(self, ora: int | None = None):
        """Sposta nelle medie di 5 minuti i campioni più vecchi di 2 ore; pulisce medie e registro vecchi."""
        ora = int(ora or time.time())
        limite = (ora - GREZZI_S) // MEDIA_S * MEDIA_S          # solo intervalli completi
        medie = ", ".join(f"AVG({c})" for c in COLONNE)
        agg = ", ".join(f"{c} = (COALESCE({c} * n, 0) + COALESCE(excluded.{c} * excluded.n, 0)) / "
                        f"NULLIF((CASE WHEN {c} IS NULL THEN 0 ELSE n END) + "
                        f"(CASE WHEN excluded.{c} IS NULL THEN 0 ELSE excluded.n END), 0)" for c in COLONNE)
        with self._lock:
            self.db.execute("BEGIN")
            try:
                self.db.execute(
                    f"INSERT INTO medie (ts, n, connessi_max, {', '.join(COLONNE)}) "
                    f"SELECT (ts / {MEDIA_S}) * {MEDIA_S} AS b, COUNT(*), MAX(connessi), {medie} "
                    f"FROM campioni WHERE ts < ? GROUP BY b "
                    f"ON CONFLICT(ts) DO UPDATE SET {agg}, n = n + excluded.n, "
                    f"connessi_max = MAX(COALESCE(connessi_max, 0), COALESCE(excluded.connessi_max, 0))",
                    (limite,))
                self.db.execute("DELETE FROM campioni WHERE ts < ?", (limite,))
                self.db.execute("DELETE FROM medie WHERE ts < ?", (ora - MEDIE_GIORNI * 86400,))
                self.db.execute("DELETE FROM registro WHERE ts < ?", (ora - REGISTRO_GIORNI * 86400,))
                self.db.execute("COMMIT")
            except Exception:
                self.db.execute("ROLLBACK")
                raise

    def serie(self, periodo: str = "2h", ora: int | None = None) -> dict:
        """{"periodo", "passo", "ts": [...], "serie": {colonna: [...]}, "connessi_max": [...]}."""
        if periodo not in PERIODI:
            raise ValueError("periodo sconosciuto")
        ora = int(ora or time.time())
        durata, passo = PERIODI[periodo]
        da = ora - durata
        cols = ", ".join(COLONNE)
        with self._lock:
            if passo == 0:
                righe = self.db.execute(f"SELECT ts, connessi, {cols} FROM campioni WHERE ts >= ? ORDER BY ts", (da,)).fetchall()
            else:
                pesate = ", ".join(f"SUM({c} * n) / NULLIF(SUM(CASE WHEN {c} IS NULL THEN 0 ELSE n END), 0)" for c in COLONNE)
                righe = self.db.execute(
                    f"SELECT (ts / {passo}) * {passo} AS b, MAX(cmax), {pesate} FROM ("
                    f"  SELECT ts, n, connessi_max AS cmax, {cols} FROM medie WHERE ts >= ?"
                    f"  UNION ALL SELECT ts, 1, connessi, {cols} FROM campioni WHERE ts >= ?"
                    f") GROUP BY b ORDER BY b", (da, da)).fetchall()
        out = {"periodo": periodo, "passo": passo or None, "da": da, "a": ora,
               "ts": [r[0] for r in righe], "connessi_max": [r[1] for r in righe], "serie": {}}
        for i, c in enumerate(COLONNE):
            out["serie"][c] = [None if r[i + 2] is None else round(r[i + 2], 3) for r in righe]
        return out

    def ultimo_campione(self) -> dict | None:
        with self._lock:
            r = self.db.execute(f"SELECT ts, {', '.join(COLONNE)} FROM campioni ORDER BY ts DESC LIMIT 1").fetchone()
        return None if r is None else {"ts": r[0], **{c: r[i + 1] for i, c in enumerate(COLONNE)}}
