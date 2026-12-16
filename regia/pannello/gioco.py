"""Il gioco visto da fuori: processi di Evennia, comandi `evennia`, interruttore motore, log."""
from __future__ import annotations

import asyncio
import collections
import logging
import os
import shutil

try:
    import psutil
except ImportError:          # il pannello funziona anche senza (niente CPU/RAM)
    psutil = None

AZIONI_EVENNIA = {"avvia": "start", "ferma": "stop", "reload": "reload", "riavvia": "reboot"}

log = logging.getLogger("regia")

# Audit del 15 dicembre 2026 (REG-14). `evennia start` lanciato dal pannello
# demonizzava Portal e Server dentro il cgroup del pannello, con i suoi
# namespace e le sue restrizioni: lo stesso gioco girava in due contenitori
# diversi a seconda di chi l'aveva acceso, e non si poteva isolare il
# pannello senza isolare (o rompere) anche il gioco. Ora il pannello chiede
# al gestore systemd dell'utente un'unità transitoria tutta per il gioco: il
# processo nasce da systemd, non dal pannello, e non eredita nulla.
#
# Type=forking con GuessMainPID=no: il lanciatore `evennia start` esce dopo
# aver acceso il gioco, e l'unità resta attiva finché nel suo cgroup c'è un
# processo (Portal e Server, anche attraverso i reload); quando il gioco si
# ferma l'unità si chiude da sola e --collect la toglie. Indovinare il
# processo principale sarebbe sbagliato: se systemd scegliesse il Server,
# un reload (il Server esce e il Portal ne avvia un altro) fermerebbe l'unità
# e ucciderebbe anche il Portal.
PROPRIETA_UNITA = ("Type=forking", "GuessMainPID=no", "TimeoutStartSec=240", "TimeoutStopSec=60")


def isolamento_predefinito(radice: str) -> list[str]:
    """Le restrizioni di deploy/systemd/cthulhumud.service (SIS-7): il gioco
    vede in /home solo la cartella del progetto e scrive solo lì."""
    return ["LimitNOFILE=8192", "MemoryHigh=768M", "MemoryMax=1G",
            "NoNewPrivileges=yes", "PrivateTmp=yes", "ProtectSystem=strict", "ProtectHome=tmpfs",
            f"BindPaths={radice}", f"ReadWritePaths={radice}",
            "ProtectKernelTunables=yes", "ProtectKernelModules=yes", "ProtectControlGroups=yes",
            "RestrictSUIDSGID=yes", "UMask=0027"]


class Gioco:
    def __init__(self, cfg):
        self.cfg = cfg
        self._proc: dict[str, object] = {}      # nome -> psutil.Process (cpu_percent vuole lo stesso oggetto)

    # ----------------------------------------------------------------------------------- percorsi
    @property
    def dir(self) -> str:
        return self.cfg.percorso("gioco_dir")

    def file_log(self, nome: str) -> str:
        return os.path.join(self.dir, "server", "logs", f"{nome}.log")

    def motore_spento(self) -> bool:
        """L'interruttore motore di Balthasar: se il file c'è, il gioco è spento di proposito."""
        p = self.cfg.get("interruttore_motore")
        return bool(p) and os.path.exists(os.path.expanduser(p))

    # ----------------------------------------------------------------------------------- processi
    def _da_pidfile(self, nome: str):
        try:
            with open(os.path.join(self.dir, "server", f"{nome}.pid")) as f:
                pid = int(f.read().strip())
            p = psutil.Process(pid)
            cmd = " ".join(p.cmdline())
            if "twistd" in cmd or f"{nome}.py" in cmd:
                return p
        except (OSError, ValueError, psutil.Error):
            pass
        return None

    def _cerca(self, nome: str):
        """Senza pidfile: un processo twistd con .../evennia/server/[portal/]<nome>.py e la cartella del gioco come cwd."""
        segno = os.path.join("server", "portal", "portal.py") if nome == "portal" else os.path.join("evennia", "server", "server.py")
        for p in psutil.process_iter(["cmdline", "cwd"]):
            try:
                cmd = " ".join(p.info["cmdline"] or [])
                if segno in cmd and (p.info["cwd"] or "").startswith(self.dir):
                    return p
            except psutil.Error:
                continue
        return None

    def processo(self, nome: str):
        if psutil is None:
            return None
        vecchio = self._proc.get(nome)
        if vecchio is not None:
            try:
                if vecchio.is_running() and vecchio.status() != psutil.STATUS_ZOMBIE:
                    return vecchio
            except psutil.Error:
                pass
        p = self._da_pidfile(nome) or self._cerca(nome)
        if p is not None:
            try:
                p.cpu_percent(None)               # la prima lettura è sempre 0
            except psutil.Error:
                p = None
        self._proc[nome] = p
        return p

    def processi(self) -> dict:
        """{"server": {...} o None, "portal": {...} o None} con pid, CPU %, RAM (MiB), avvio."""
        out = {}
        for nome in ("server", "portal"):
            p = self.processo(nome)
            if p is None:
                out[nome] = None
                continue
            try:
                with p.oneshot():
                    out[nome] = {"pid": p.pid, "cpu": round(p.cpu_percent(None), 1),
                                 "rss": round(p.memory_info().rss / 2 ** 20, 1), "avviato": int(p.create_time())}
            except psutil.Error:
                self._proc[nome] = None
                out[nome] = None
        return out

    # ----------------------------------------------------------------------------------- comandi
    def ambiente(self) -> dict:
        env = dict(os.environ)
        venv = self.cfg.percorso("venv_dir")
        env["PATH"] = os.path.join(venv, "bin") + os.pathsep + env.get("PATH", "/usr/bin:/bin")
        env["VIRTUAL_ENV"] = venv
        env.pop("PYTHONHOME", None)
        env["PYTHONUNBUFFERED"] = "1"
        return env

    def comando_evennia(self) -> str:
        p = os.path.join(self.cfg.percorso("venv_dir"), "bin", "evennia")
        if os.path.exists(p):
            return p
        return shutil.which("evennia", path=self.ambiente().get("PATH")) or "evennia"

    async def _lancia(self, argv: list[str], timeout: float, env=None, cwd=None) -> tuple[int, str]:
        """Lancia un comando senza shell; (codice, uscita). 127: non si avvia; 124: timeout."""
        try:
            proc = await asyncio.create_subprocess_exec(
                *argv, cwd=cwd or self.dir, env=env or self.ambiente(),
                stdin=asyncio.subprocess.DEVNULL, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT,
                start_new_session=True)
        except OSError as e:
            return 127, f"non riesco a lanciare {os.path.basename(argv[0])}: {e}"
        try:
            out, _ = await asyncio.wait_for(proc.communicate(), timeout)
        except asyncio.TimeoutError:
            proc.kill()
            await proc.wait()
            return 124, f"{os.path.basename(argv[0])} {' '.join(argv[1:2])}: nessuna risposta dopo {timeout:.0f} s"
        return proc.returncode or 0, out.decode("utf-8", "replace").strip()

    async def usa_systemd(self) -> bool:
        """Vero se il gioco va avviato in un'unità systemd utente (REG-14)."""
        modo = str(self.cfg.get("avvio_gioco", "auto")).lower()
        if modo == "diretto" or not shutil.which("systemd-run", path=self.ambiente().get("PATH")):
            return False
        if modo == "systemd":
            return True
        rc, _ = await self._lancia(["systemctl", "--user", "show-environment"], 10)
        return rc == 0

    def nome_unita(self) -> str:
        return f"{self.cfg.get('unita_gioco') or 'cthulhumud-gioco'}.service"

    async def _avvia_in_unita(self, timeout: float) -> tuple[int, str]:
        """`evennia start` in un'unità transitoria del gestore utente."""
        unita = self.nome_unita()
        # Il gioco qui è spento (il pannello l'ha controllato): un'unità
        # rimasta attiva conterrebbe solo resti, e una fallita va azzerata,
        # se no il nome non si può riusare.
        await self._lancia(["systemctl", "--user", "stop", unita], 70)
        await self._lancia(["systemctl", "--user", "reset-failed", unita], 10)
        env = self.ambiente()
        evennia = self.comando_evennia()
        uscita = os.path.join(self.cfg.dati_dir, "avvio-gioco.log")
        proprieta = self.cfg.get("unita_gioco_proprieta")
        if proprieta is None:
            proprieta = isolamento_predefinito(os.path.dirname(self.dir.rstrip(os.sep)))
        argv = ["systemd-run", "--user", "--quiet", "--collect", f"--unit={unita}",
                "--description=CthulhuMUD (avviato dalla regia)", f"--working-directory={self.dir}"]
        for chiave in ("PATH", "VIRTUAL_ENV", "PYTHONUNBUFFERED"):
            argv.append(f"--setenv={chiave}={env[chiave]}")
        # Niente ExecStop: systemd lo eseguirebbe anche quando il gioco si
        # ferma da sé (cgroup vuoto), con `evennia stop` a vuoto. Se si
        # ferma l'unità, Portal e Server ricevono SIGTERM e chiudono.
        for p in list(PROPRIETA_UNITA) + [str(x) for x in proprieta] + [
                f"StandardOutput=truncate:{uscita}", "StandardError=inherit"]:
            argv += ["-p", p]
        argv += [evennia, "start"]
        rc, out = await self._lancia(argv, timeout, env=env)
        try:
            with open(uscita, encoding="utf-8", errors="replace") as f:
                testo = f.read().strip()
        except OSError:
            testo = ""
        return rc, "\n".join(t for t in (testo, out) if t)

    async def evennia(self, azione: str, timeout: float = 240) -> tuple[int, str]:
        """Lancia `evennia start|stop|reload|reboot` nella cartella del gioco; (codice, uscita).

        Avvio e riavvio passano, se si può, da un'unità systemd utente
        (REG-14): il riavvio diventa `evennia stop` e poi l'avvio
        nell'unità. Se l'unità non parte (per esempio senza namespace utente)
        si avvia direttamente, come prima, e l'uscita lo dice."""
        sotto = AZIONI_EVENNIA[azione]
        try:
            if azione in ("avvia", "riavvia") and await self.usa_systemd():
                testi = []
                if azione == "riavvia":
                    rc, out = await self._lancia([self.comando_evennia(), "stop"], timeout)
                    testi.append(out)
                    if rc != 0:
                        return rc, "\n".join(testi)
                rc, out = await self._avvia_in_unita(timeout)
                testi.append(out)
                if rc == 0:
                    testi.append(f"(gioco avviato nell'unità systemd utente {self.nome_unita()})")
                    return 0, "\n".join(t for t in testi if t)
                if rc == 124:
                    # Revisione della tornata 6: scaduto il tempo del pannello, l'unità può essere
                    # ancora in avvio (il suo TimeoutStartSec continua): un avvio diretto adesso
                    # si contenderebbe porte e processi con quello. Niente ripiego.
                    testi.append(f"(l'unità {self.nome_unita()} non ha finito di partire entro {timeout:.0f} s: "
                                 f"controlla con systemctl --user status {self.nome_unita()})")
                    return rc, "\n".join(t for t in testi if t)
                log.warning("avvio nell'unità %s non riuscito (%s): avvio diretto", self.nome_unita(), rc)
                testi.append(f"(avvio nell'unità {self.nome_unita()} non riuscito, codice {rc}: avvio diretto)")
                rc, out = await self._lancia([self.comando_evennia(), "start"], timeout)
                testi.append(out)
                return rc, "\n".join(t for t in testi if t)
            return await self._lancia([self.comando_evennia(), sotto], timeout)
        finally:
            self._proc.clear()


def risorse_host() -> dict:
    """CPU, memoria, carico e disco della macchina."""
    out = {"carico": list(os.getloadavg()), "cpu_n": os.cpu_count()}
    if psutil is not None:
        vm = psutil.virtual_memory()
        out.update(cpu=psutil.cpu_percent(None), mem=vm.percent, mem_usata=vm.total - vm.available, mem_totale=vm.total)
        try:
            out["disco"] = psutil.disk_usage(os.path.expanduser("~")).percent
        except OSError:
            out["disco"] = None
        try:
            out["avvio_macchina"] = int(psutil.boot_time())
        except Exception:
            pass
    return out


class Coda:
    """Coda di un file di log: le ultime righe in memoria e le nuove a ogni `leggi()`.

    Regge la rotazione (il file cambia inode o si accorcia) e i file che non
    esistono ancora.
    """

    def __init__(self, path: str, nome: str, righe: int = 3000):
        self.path, self.nome = path, nome
        self.righe: collections.deque[str] = collections.deque(maxlen=righe)
        self._f = None
        self._ino = None
        self._resto = ""
        self._apri(iniziale=True)
        if self._f is not None:
            self._consuma()                       # lo storico recente, senza annunciarlo come nuovo

    def _apri(self, iniziale: bool = False):
        try:
            f = open(self.path, "rb")
        except OSError:
            self._f = None
            return
        st = os.fstat(f.fileno())
        if iniziale:                              # solo la coda del file, non tutto
            f.seek(max(0, st.st_size - 256 * 1024))
            if f.tell():
                f.readline()
        self._f, self._ino = f, st.st_ino

    def leggi(self) -> list[str]:
        if self._f is None:
            self._apri()
            if self._f is None:
                return []
        nuove = self._consuma()
        try:
            st = os.stat(self.path)
            if st.st_ino != self._ino or st.st_size < self._f.tell():
                self._f.close()
                self._apri()
                if self._f is not None:
                    nuove += self._consuma()
        except OSError:
            pass
        return nuove

    def _consuma(self) -> list[str]:
        dati = self._f.read(4 * 1024 * 1024)
        if not dati:
            return []
        testo = self._resto + dati.decode("utf-8", "replace")
        parti = testo.split("\n")
        self._resto = parti.pop()
        nuove = [p.rstrip("\r") for p in parti if p.strip()]
        self.righe.extend(nuove)
        return nuove

    def chiudi(self):
        if self._f is not None:
            self._f.close()
            self._f = None
