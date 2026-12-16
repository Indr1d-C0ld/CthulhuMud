"""Client dell'API di regia che gira dentro Evennia (http su 127.0.0.1 + token)."""
from __future__ import annotations

import asyncio
import json
import os

import aiohttp


class ErroreApi(Exception):
    """L'API ha risposto con un errore (stato 4xx/5xx) o non risponde affatto (stato 503)."""

    def __init__(self, testo: str, stato: int = 503):
        super().__init__(testo)
        self.testo = testo
        self.stato = stato


class ClienteApi:
    def __init__(self, cfg):
        self.cfg = cfg
        self._sessione: aiohttp.ClientSession | None = None
        self._token = ("", None)      # (token, mtime del file)

    @property
    def base(self) -> str:
        return f"http://{self.cfg['api_host']}:{int(self.cfg['api_porta'])}"

    def token(self) -> str:
        """Il token si rilegge quando il file cambia (l'API lo crea al primo avvio)."""
        path = self.cfg.percorso("token_file")
        try:
            mt = os.stat(path).st_mtime
        except OSError:
            raise ErroreApi(f"manca il file del token dell'API ({path}): il gioco è mai partito con l'API di regia?")
        if self._token[1] != mt:
            try:
                with open(path, encoding="utf-8") as f:
                    self._token = (f.read().strip(), mt)
            except OSError as e:
                raise ErroreApi(f"non riesco a leggere il token dell'API: {e}")
        return self._token[0]

    def _sess(self) -> aiohttp.ClientSession:
        if self._sessione is None or self._sessione.closed:
            self._sessione = aiohttp.ClientSession(json_serialize=lambda o: json.dumps(o, ensure_ascii=False))
        return self._sessione

    async def chiama(self, metodo: str, percorso: str, corpo=None, timeout: float | None = None):
        """Chiama l'API e restituisce il JSON decodificato; solleva ErroreApi."""
        if not percorso.startswith("/"):
            percorso = "/" + percorso
        intest = {"X-Regia-Token": self.token(), "Accept": "application/json"}
        t = aiohttp.ClientTimeout(total=timeout or float(self.cfg["api_timeout_s"]))
        try:
            async with self._sess().request(metodo.upper(), self.base + percorso, json=corpo,
                                            headers=intest, timeout=t) as r:
                testo = await r.text()
                try:
                    dati = json.loads(testo) if testo else None
                except ValueError:
                    dati = None
                if r.status >= 400:
                    msg = dati.get("errore") if isinstance(dati, dict) else None
                    if r.status == 403 and not msg:
                        msg = "token dell'API rifiutato"
                    raise ErroreApi(msg or f"l'API ha risposto {r.status}", r.status)
                if dati is None and testo:
                    raise ErroreApi("l'API ha risposto con dati non validi", 502)
                return dati
        except ErroreApi:
            raise
        except asyncio.TimeoutError:
            raise ErroreApi("l'API di regia non ha risposto in tempo", 504)
        except aiohttp.ClientError:
            raise ErroreApi("l'API di regia non risponde (il gioco è spento?)", 503)

    async def chiudi(self):
        if self._sessione is not None and not self._sessione.closed:
            await self._sessione.close()
