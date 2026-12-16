"""python3 -m pannello --config dati/config.json [--imposta-password]"""
import argparse
import getpass
import logging
import os
import shutil
import sys

from aiohttp import web

from .config import Config, hash_password

QUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def imposta_password(path: str):
    if not os.path.exists(path):
        esempio = os.path.join(QUI, "config.esempio.json")
        os.makedirs(os.path.dirname(os.path.abspath(path)), mode=0o700, exist_ok=True)
        shutil.copyfile(esempio, path)
        os.chmod(path, 0o600)
        print(f"Creato {path} dall'esempio.")
    cfg = Config(path)
    utente = input(f"Nome utente [{cfg['admin_utente']}]: ").strip() or cfg["admin_utente"]
    pw = getpass.getpass("Nuova password (almeno 10 caratteri): ")
    if len(pw) < 10:
        sys.exit("Password troppo corta: nulla è stato cambiato.")
    if pw != getpass.getpass("Ripeti la password: "):
        sys.exit("Le due password sono diverse: nulla è stato cambiato.")
    cfg["admin_utente"] = utente
    cfg["admin_hash"] = hash_password(pw)
    cfg.salva()
    print(f"Fatto: accesso come «{utente}». Riavvia il pannello se è in esecuzione:")
    print("  systemctl --user restart cthulhumud-regia")


def main():
    ap = argparse.ArgumentParser(prog="python3 -m pannello", description="Regia di CthulhuMUD: pannello di amministrazione")
    ap.add_argument("--config", default=os.path.join(QUI, "dati", "config.json"))
    ap.add_argument("--host")
    ap.add_argument("--port", type=int)
    ap.add_argument("--debug", action="store_true")
    ap.add_argument("--imposta-password", action="store_true", help="imposta utente e password dell'admin ed esce")
    a = ap.parse_args()
    logging.basicConfig(level=logging.DEBUG if a.debug else logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    if a.imposta_password:
        imposta_password(a.config)
        return
    if not os.path.exists(a.config):
        sys.exit(f"Manca {a.config}: copia config.esempio.json (o lancia deploy/installa.sh).")

    from .app import crea_app
    os.umask(0o077)
    app = crea_app(a.config)
    cfg = app["cfg"]
    if not cfg["admin_hash"]:
        logging.warning("password del pannello non impostata: python3 -m pannello --imposta-password")
    host, port = a.host or cfg["http_host"], a.port or int(cfg["http_port"])
    web.run_app(app, host=host, port=port, access_log=None, shutdown_timeout=5,
                print=lambda *x: logging.getLogger("pannello").info("regia in ascolto su %s:%s", host, port))


if __name__ == "__main__":
    main()
