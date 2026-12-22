#!/usr/bin/env python3
"""Esporta la versione pubblica del progetto (Indr1d-C0ld/CthulhuMud).

Audit del 15 dicembre 2026 (SIS-9): il repo pubblico era fermo al 23
settembre. Questo script prende l'ultimo commit del repo privato
(`git archive HEAD`, quindi solo cio' che e' versionato) e ne fa una copia
pubblicabile:

- toglie segreti, database, corpus di ricerca, dati della regia, APK e i
  rapporti d'analisi (descrivono nei dettagli l'infrastruttura di Balthasar);
- trasforma i due README nella versione pubblica: niente sezioni sul backup
  e sul database reale, intestazione da progetto open source;
- cerca nella copia segreti e indirizzi: se trova qualcosa si ferma.

Uso:
    python3 strumenti/esporta_pubblico.py <cartella di destinazione>

La destinazione viene svuotata (tranne .git) e riempita. Il commit e il push
nel repo pubblico si fanno a mano, dopo aver guardato il risultato.
"""

import fnmatch
import io
import ipaddress
import os
import re
import shutil
import subprocess
import sys
import tarfile

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Percorsi (relativi alla radice del repo) che non escono mai.
ESCLUSI = [
    "research/*",                       # mirror di cthulhumud.com: non e' nostro, non si ridistribuisce
    "*.db3", "*.db3-*", "*.sqlite", "*.sqlite-*",
    "game/server/conf/secret_settings.py",
    "game/server/regia.token",
    "regia/dati/*",
    "app-android/dist/*.apk",
    "ANALISI_*.md",
    "docs/comunicazione/2026-12-22-elenchi-mud/*",  # iscrizioni e messaggi ancora da inviare
]

# Cartelle e file che, se mai finissero nel repo privato, non devono uscire.
ESCLUSI_SEMPRE = [
    "*.keystore", "*.jks", "keystore.env", "*.pem", "*.key", ".env", "*/.env",
]

# Le sezioni dei README che riguardano solo il backup privato.
SEZIONI_PRIVATE = {
    "README.md": ["## Cosa contiene il backup, e cosa no", "### A. Ripristino del database esistente",
                  "## Quanto serve ancora il database", "## Verificare l'integrità di una copia"],
    "README.en.md": ["## What the backup holds, and what it doesn't", "### A. Restoring the existing database",
                     "## How much the database is still needed", "## Checking the integrity of a copy"],
}

INTESTAZIONE = {
    "README.md": ("## Indice", '''<p align="center">
  <img src="game/web/static/website/images/banner_cthulhumud.webp" alt="CthulhuMud Redux: il gioco di ruolo online basato sui miti di Cthulhu" width="100%">
</p>

<h1 align="center">CthulhuMud ITA Redux</h1>

<p align="center">
  <b>Il porting italiano, open source, dello storico MUD lovecraftiano CthulhuMUD</b><br>
  ricostruito da zero sul motore Evennia, giocabile in italiano e in inglese
</p>

<p align="center">
  🇮🇹 Italiano · 🇬🇧 <a href="README.en.md">English version</a>
</p>

{BADGE}

> [!NOTE]
> **Questa è la versione pubblica del progetto**: tutto il codice del gioco, del sito, del pannello di regia e dell'app Android, il Codex e il pacchetto Mudlet. Non contiene i segreti, il database del gioco in esercizio e il corpus di ricerca (un mirror della documentazione di cthulhumud.com, che non è nostro). Si aggiorna con `strumenti/esporta_pubblico.py` dal repository privato di lavoro.
>
> Si gioca su `timrouter.dns.army`, porta 8889 (telnet), o dal browser su [timrouter.dns.army/cthulhumud](https://timrouter.dns.army/cthulhumud/).
>
> Il client multipiattaforma [Arkham](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet) è disponibile per Windows, Linux, macOS e Android. [Scarica il client](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet/releases/latest).

'''),
    "README.en.md": ("## Contents", '''<p align="center">
  <img src="game/web/static/website/images/banner_cthulhumud.webp" alt="CthulhuMud Redux: the online role-playing game based on the Cthulhu Mythos" width="100%">
</p>

<h1 align="center">CthulhuMud ITA Redux</h1>

<p align="center">
  <b>The open-source Italian port of the classic Lovecraftian MUD CthulhuMUD</b><br>
  rebuilt from scratch on the Evennia engine, playable in Italian and in English
</p>

<p align="center">
  🇮🇹 <a href="README.md">Versione italiana</a> · 🇬🇧 English
</p>

{BADGE}

> [!NOTE]
> **This is the public version of the project**: all the code of the game, the website, the control-room panel and the Android app, the Codex and the Mudlet package. It does not contain the secrets, the database of the live game or the research corpus (a mirror of cthulhumud.com's documentation, which is not ours). It is updated with `strumenti/esporta_pubblico.py` from the private working repository.
>
> Play at `timrouter.dns.army`, port 8889 (telnet), or in the browser at [timrouter.dns.army/cthulhumud](https://timrouter.dns.army/cthulhumud/?lang=en).
>
> [Arkham](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet) is a cross-platform client for Windows, Linux, macOS and Android. [Download the client](https://github.com/Indr1d-C0ld/CthulhuMUD-Mudlet/releases/latest).

'''),
}

# Frasi dei README da riscrivere per chi parte da un clone pubblico, senza
# database: la sola strada e' ricostruire il mondo dal codice.
SOSTITUZIONI = {
    "README.md": [
        # le schede per gli elenchi di MUD restano private (vedi ESCLUSI)
        ("note del diario della landing, post per X e schede per gli elenchi di MUD, con le immagini",
         "note del diario della landing e post per X, con le immagini"),
        ("Le strade sono due, verificate entrambe il 13 dicembre 2026 su un ambiente di prova con Evennia 6.1.0, Django 6.0.11, Twisted 24.11.0 e Python 3.13.5.",
         "Da un clone di questo repository il mondo si ricostruisce dal codice, con tutti i suoi abitanti. Provato il 13 dicembre 2026 su un ambiente di prova con Evennia 6.1.0, Django 6.0.11 e Python 3.13.5."),
        ("### B. Ripartenza pulita\n\nRicostruisce il mondo dal codice; si perde solo lo stato di gioco.\n\n```bash\ncd game\n",
         "### Prima partenza\n\nPrima si crea `secret_settings.py` dal modello e ci si mette una `SECRET_KEY` lunga e casuale; poi si crea il database.\n\n```bash\ncd game\ncp server/conf/secret_settings.esempio.py server/conf/secret_settings.py   # poi metti una SECRET_KEY tua\nmkdir -p server/logs\n"),
    ],
    "README.en.md": [
        ("landing logbook notes, X posts and MUD directory entries, with their images",
         "landing logbook notes and X posts, with their images"),
        ("There are two ways, both verified on 13 December 2026 on a test environment with Evennia 6.1.0, Django 6.0.11, Twisted 24.11.0 and Python 3.13.5.",
         "From a clone of this repository the world is rebuilt from the code, with all its inhabitants. Tested on 13 December 2026 on a test environment with Evennia 6.1.0, Django 6.0.11 and Python 3.13.5."),
        ("### B. Clean restart\n\nRebuilds the world from the code; only the game state is lost.\n\n```bash\ncd game\n",
         "### First start\n\nFirst create `secret_settings.py` from the template and put a long random `SECRET_KEY` in it; then create the database.\n\n```bash\ncd game\ncp server/conf/secret_settings.esempio.py server/conf/secret_settings.py   # then set your own SECRET_KEY\nmkdir -p server/logs\n"),
    ],
}

# Righe dei README che parlano di cose che nel repo pubblico non ci sono.
RIGHE_DA_TOGLIERE = [
    re.compile(r"^\s*[│├└─ ]*research/"),
    re.compile(r"^\s*[│├└─ ]*ANALISI_\d"),
    re.compile(r"^\s*[│├└─ ]*└── evennia\.db3|^\s*[│├└─ ]*├── evennia\.db3"),
    re.compile(r'alt="(Repository privato|Private repository)"'),
]

SECRETI = [
    (re.compile(r"""SECRET_KEY\s*=\s*['"](?!cambiami-change-me)[^'"]{16,}['"]"""), "SECRET_KEY vera"),
    (re.compile(r"""EMAIL_HOST_PASSWORD\s*=\s*['"][^'"]+['"]"""), "password SMTP"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "chiave privata"),
    (re.compile(r"xkeysib-[0-9a-f]{20,}"), "chiave Brevo"),
    (re.compile(r"xsmtpsib-[0-9a-f]{20,}"), "chiave SMTP Brevo"),
    (re.compile(r"gh[pousr]_[A-Za-z0-9]{30,}"), "token GitHub"),
    (re.compile(r"AKIA[0-9A-Z]{16}"), "chiave AWS"),
    (re.compile(r"""REGIA_KEYSTORE_PASSWORD\s*=\s*\S+|REGIA_KEY_PASSWORD\s*=\s*\S+"""), "password della chiave dell'app"),
    (re.compile(r'"password_hash"\s*:'), "hash della password del pannello"),
]
# Dati personali (email, nomi d'account) da cercare: stanno in un file FUORI
# dal repo, perche' scriverli qui li pubblicherebbe. Un modello per riga.
FILE_PRIVATI = os.path.expanduser("~/.config/cthulhumud-esporta/privati.txt")


def modelli_privati():
    if not os.path.exists(FILE_PRIVATI):
        print(f"attenzione: manca {FILE_PRIVATI}, i dati personali non vengono cercati")
        return []
    righe = [r.strip() for r in open(FILE_PRIVATI, encoding="utf-8") if r.strip() and not r.startswith("#")]
    return [(re.compile(re.escape(r), re.I), "dato personale (da privati.txt)") for r in righe]


GITIGNORE_PUBBLICO = """
# --- repo pubblico (strumenti/esporta_pubblico.py) ---
# Segreti, database e corpus non entrano mai, nemmeno da un clone di lavoro.
game/server/conf/secret_settings.py
*.db3
*.db3-*
research/
regia/dati/
*.keystore
keystore.env
"""

PRIVATI = []
IPV4 = re.compile(r"(?<![\d.])(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})(?![\d.])")
# Indirizzi pubblici che possono comparire: documentazione e servizi noti.
IP_AMMESSI = {
    "134.233.2.111", "134.233.0.0",     # esempi dell'aiuto di BAN, ereditati da Evennia
    "1.2.3.4", "5.6.7.8",               # indirizzi inventati nei test del pannello
    "172.32.0.1",                       # test dell'app: verifica che NON sia un indirizzo privato
}


def escluso(percorso):
    for modello in ESCLUSI + ESCLUSI_SEMPRE:
        if fnmatch.fnmatch(percorso, modello) or fnmatch.fnmatch(os.path.basename(percorso), modello):
            return True
    return False


def estrai(destinazione):
    archivio = subprocess.run(["git", "-C", RADICE, "archive", "--format=tar", "HEAD"],
                              check=True, capture_output=True).stdout
    usciti, tolti = [], []
    with tarfile.open(fileobj=io.BytesIO(archivio)) as tar:
        for membro in tar.getmembers():
            if not membro.isfile():
                continue
            if escluso(membro.name):
                tolti.append(membro.name)
                continue
            percorso = os.path.join(destinazione, membro.name)
            os.makedirs(os.path.dirname(percorso), exist_ok=True)
            with tar.extractfile(membro) as sorgente, open(percorso, "wb") as f:
                shutil.copyfileobj(sorgente, f)
            os.chmod(percorso, membro.mode & 0o777)
            usciti.append(membro.name)
    return usciti, tolti


def togli_sezione(testo, titolo):
    """Toglie la sezione che comincia con `titolo` fino al prossimo titolo
    dello stesso livello o superiore."""
    livello = len(titolo) - len(titolo.lstrip("#"))
    righe = testo.split("\n")
    try:
        inizio = righe.index(titolo)
    except ValueError:
        raise SystemExit(f"!! nel README manca la sezione «{titolo}»: aggiorna esporta_pubblico.py")
    fine = len(righe)
    for i in range(inizio + 1, len(righe)):
        m = re.match(r"^(#+) ", righe[i])
        if m and len(m.group(1)) <= livello:
            fine = i
            break
    return "\n".join(righe[:inizio] + righe[fine:])


def ancora(titolo):
    """L'ancora che GitHub genera per un titolo."""
    t = titolo.lstrip("#").strip().lower()
    t = re.sub(r"[^\w\- ]", "", t)
    return t.replace(" ", "-")


def readme_pubblico(nome, testo):
    fine_intestazione, intestazione = INTESTAZIONE[nome]
    i = testo.index(fine_intestazione)
    badge = re.search(r'<p align="center">\s*<img alt="Evennia.*?</p>', testo, re.S).group(0)
    testo = intestazione.replace("{BADGE}", badge) + testo[i:]
    for titolo in SEZIONI_PRIVATE[nome]:
        testo = togli_sezione(testo, titolo)
        # e la sua voce nell'indice
        testo = re.sub(r"^- \[[^\]]*\]\(#" + re.escape(ancora(titolo)) + r"\)\n", "", testo, flags=re.M)
    for vecchio, nuovo in SOSTITUZIONI[nome]:
        if testo.count(vecchio) != 1:
            raise SystemExit(f"!! nel {nome} non trovo (una volta sola): {vecchio[:60]}... aggiorna esporta_pubblico.py")
        testo = testo.replace(vecchio, nuovo)
    righe = [r for r in testo.split("\n") if not any(m.search(r) for m in RIGHE_DA_TOGLIERE)]
    return "\n".join(righe)


def link_ai_rapporti(testo):
    """I rapporti d'analisi e il corpus di ricerca restano nel repo privato: i
    collegamenti diventano testo."""
    return re.sub(r"\[([^\]]+)\]\((?:\.\./)*(?:ANALISI_|research/)[^)]+\)", r"\1", testo)


def controlla(destinazione):
    problemi = []
    for cartella, _, file in os.walk(destinazione):
        if "/.git" in cartella + "/":
            continue
        for nome in file:
            percorso = os.path.join(cartella, nome)
            relativo = os.path.relpath(percorso, destinazione)
            try:
                testo = open(percorso, encoding="utf-8").read()
            except (UnicodeDecodeError, OSError):
                continue
            for modello, cosa in SECRETI + PRIVATI:
                if modello.search(testo):
                    problemi.append(f"{relativo}: {cosa}")
            for ip in set(IPV4.findall(testo)):
                try:
                    indirizzo = ipaddress.ip_address(ip)
                except ValueError:
                    continue
                if indirizzo.is_global and ip not in IP_AMMESSI:
                    problemi.append(f"{relativo}: indirizzo pubblico {ip}")
    return problemi


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    destinazione = os.path.abspath(sys.argv[1])
    if os.path.commonpath([destinazione, RADICE]) == RADICE:
        raise SystemExit("!! la destinazione non puo' stare dentro il repo privato")
    os.makedirs(destinazione, exist_ok=True)
    for voce in os.listdir(destinazione):
        if voce == ".git":
            continue
        percorso = os.path.join(destinazione, voce)
        shutil.rmtree(percorso) if os.path.isdir(percorso) and not os.path.islink(percorso) else os.remove(percorso)

    usciti, tolti = estrai(destinazione)
    for nome in ("README.md", "README.en.md"):
        p = os.path.join(destinazione, nome)
        with open(p, encoding="utf-8") as f:
            testo = readme_pubblico(nome, f.read())
        with open(p, "w", encoding="utf-8") as f:
            f.write(testo)
    for cartella, _, file in os.walk(destinazione):
        if "/.git" in cartella + "/":
            continue
        for nome in file:
            if nome.endswith(".md"):
                p = os.path.join(cartella, nome)
                with open(p, encoding="utf-8") as f:
                    testo = f.read()
                nuovo = link_ai_rapporti(testo)
                if nuovo != testo:
                    with open(p, "w", encoding="utf-8") as f:
                        f.write(nuovo)

    global PRIVATI
    PRIVATI = modelli_privati()
    with open(os.path.join(destinazione, ".gitignore"), "a", encoding="utf-8") as f:
        f.write(GITIGNORE_PUBBLICO)
    problemi = controlla(destinazione)
    print(f"file esportati: {len(usciti)}; tolti: {len(tolti)}")
    cartelle_tolte = sorted({t.split("/")[0] if "/" in t else t for t in tolti})
    print("tolti (per cartella o nome):", ", ".join(cartelle_tolte))
    if problemi:
        print("!! da controllare prima di pubblicare:")
        for p in problemi:
            print("   ", p)
        raise SystemExit(1)
    print("controllo dei segreti: nulla da segnalare")


if __name__ == "__main__":
    main()
