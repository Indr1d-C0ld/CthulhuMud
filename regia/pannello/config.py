"""Configurazione, password, limitatore dei tentativi."""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import secrets
import time

PREDEFINITI = {
    # il pannello
    "http_host": "127.0.0.1",
    "http_port": 8106,
    "admin_utente": "admin",
    "admin_hash": "",
    "durata_sessione_h": 12,
    "tentativi_max": 8,             # tentativi falliti per indirizzo...
    "tentativi_finestra_s": 600,    # ...in questa finestra, poi blocco
    # il gioco
    "gioco_dir": "~/Claude/balthasar-cthulhumud/game",
    "venv_dir": "~/Claude/balthasar-cthulhumud/venv",
    "interruttore_motore": "/var/lib/balthasar/interruttori/motore/cthulhumud",
    # Come si avvia il gioco (audit del 15 dicembre 2026, REG-14): "systemd"
    # in un'unità utente transitoria tutta sua (systemd-run --user), isolata
    # come deploy/systemd/cthulhumud.service; "diretto" come figlio del
    # pannello (il vecchio modo); "auto" = systemd se il gestore utente
    # risponde, se no diretto.
    "avvio_gioco": "auto",
    "unita_gioco": "cthulhumud-gioco",
    # Proprietà di isolamento dell'unità ("Chiave=valore"); null = quelle di
    # cthulhumud.service, con la cartella del progetto (quella che contiene
    # gioco_dir) come unica parte visibile e scrivibile di /home.
    "unita_gioco_proprieta": None,
    # l'API di regia dentro Evennia
    "api_host": "127.0.0.1",
    "api_porta": 4010,
    "token_file": "~/Claude/balthasar-cthulhumud/game/server/regia.token",
    "api_timeout_s": 15,
    # comportamento
    "campionamento_s": 30,
    "attesa_spegnimento_s": 60,
    "log_righe": 3000,
}

# Impostazioni modificabili dalla pagina Impostazioni: (minimo, massimo)
MODIFICABILI = {
    "campionamento_s": (10, 600),
    "attesa_spegnimento_s": (0, 900),
}


class Config(dict):
    """config.json del pannello: valori predefiniti + file (0600: contiene l'hash della password).

    I percorsi relativi si intendono rispetto alla cartella del file di
    configurazione, che è anche la cartella dei dati (archivio, sessioni).
    """

    def __init__(self, path: str):
        super().__init__(PREDEFINITI)
        self.path = os.path.abspath(path)
        self.base = os.path.dirname(self.path)
        if os.path.exists(self.path):
            with open(self.path, encoding="utf-8") as f:
                self.update(json.load(f))
        os.makedirs(self.base, mode=0o700, exist_ok=True)

    @property
    def dati_dir(self) -> str:
        return self.base

    def percorso(self, chiave: str) -> str:
        p = os.path.expanduser(str(self[chiave]))
        return p if os.path.isabs(p) else os.path.normpath(os.path.join(self.base, p))

    def salva(self):
        scrivi_json(self.path, dict(self), modo=0o600)


def scrivi_json(path: str, dati, modo: int | None = None):
    """Scrittura atomica (file temporaneo + rename)."""
    tmp = f"{path}.tmp{os.getpid()}"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(dati, f, ensure_ascii=False, indent=2)
        f.write("\n")
    if modo is not None:
        os.chmod(tmp, modo)
    elif os.path.exists(path):
        os.chmod(tmp, os.stat(path).st_mode & 0o777)
    os.replace(tmp, path)


# ------------------------------------------------------------------------------------------- password
_SCRYPT = {"n": 2 ** 14, "r": 8, "p": 1, "dklen": 32}


def hash_password(pw: str) -> str:
    sale = secrets.token_bytes(16)
    h = hashlib.scrypt(pw.encode(), salt=sale, **_SCRYPT)
    return f"scrypt${sale.hex()}${h.hex()}"


def verifica_password(pw: str, memorizzato: str) -> bool:
    try:
        tipo, sale, h = memorizzato.split("$")
        if tipo != "scrypt":
            return False
        calc = hashlib.scrypt(pw.encode(), salt=bytes.fromhex(sale), **_SCRYPT)
        return hmac.compare_digest(calc.hex(), h)
    except Exception:
        return False


class Limitatore:
    """Al massimo `tentativi` errori per indirizzo in `finestra` secondi."""

    def __init__(self, tentativi: int = 8, finestra: int = 600):
        self.tentativi, self.finestra = tentativi, finestra
        self.errori: dict[str, list[float]] = {}

    def _pulisci(self, ip: str, ora: float):
        self.errori[ip] = [t for t in self.errori.get(ip, []) if ora - t < self.finestra]
        if not self.errori[ip]:
            del self.errori[ip]

    def bloccato(self, ip: str) -> bool:
        self._pulisci(ip, time.time())
        return len(self.errori.get(ip, [])) >= self.tentativi

    def attesa(self, ip: str) -> int:
        """Secondi prima che l'indirizzo possa riprovare."""
        e = self.errori.get(ip, [])
        return max(0, int(self.finestra - (time.time() - e[0]))) if e else 0

    def errore(self, ip: str):
        self.errori.setdefault(ip, []).append(time.time())

    def azzera(self, ip: str):
        self.errori.pop(ip, None)
