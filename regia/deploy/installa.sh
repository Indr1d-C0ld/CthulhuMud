#!/bin/bash
# Installa o aggiorna la Regia di CthulhuMUD su Balthasar come servizio UTENTE, senza sudo.
#   bash ~/Claude/balthasar-cthulhumud/regia/deploy/installa.sh
# Non tocca il gioco. La conf di Apache è a parte (installa-apache.sh, con sudo).
set -euo pipefail
QUI="$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd)"
UNITA="$HOME/.config/systemd/user/cthulhumud-regia.service"
CONFIG="$QUI/dati/config.json"
VENV="$QUI/venv"
PY="$VENV/bin/python"

echo "== venv del pannello =="
# Audit del 15 dicembre 2026 (AGG-3): il pannello gira in un venv suo, con le
# versioni e gli hash di regia/requirements.txt (aiohttp 3.14), non piu' con
# i pacchetti Debian python3-aiohttp/python3-psutil (aiohttp 3.11, CVE aperte).
# L'interprete resta quello di Debian (/usr/bin/python3), aggiornato da apt.
if command -v uv >/dev/null; then
    [ -x "$PY" ] || uv venv -q --python /usr/bin/python3 "$VENV"
    uv pip sync -q --python "$PY" --require-hashes "$QUI/requirements.txt"
else
    # revisione della tornata 6: un venv lasciato a meta' (python3-venv mancante)
    # ha bin/python ma non pip; si ricrea invece di fermarsi a ogni nuovo tentativo
    if [ -x "$PY" ] && ! "$PY" -m pip --version >/dev/null 2>&1; then rm -rf "$VENV"; fi
    [ -x "$PY" ] || /usr/bin/python3 -m venv "$VENV" \
        || { rm -rf "$VENV"; echo "!! serve uv oppure il pacchetto python3-venv (apt)" >&2; exit 1; }
    "$PY" -m pip install -q --require-hashes -r "$QUI/requirements.txt"
fi
"$PY" -c 'import aiohttp, psutil; print("   aiohttp", aiohttp.__version__, "- psutil", psutil.__version__)'

echo "== controlli =="
[ "$(loginctl show-user "$USER" -p Linger --value 2>/dev/null)" = yes ] \
    || echo "   attenzione: linger non attivo, i servizi utente si fermano all'uscita (sudo loginctl enable-linger $USER)"

echo "== dati e configurazione =="
mkdir -p "$QUI/dati"
chmod 700 "$QUI/dati"
if [ ! -f "$CONFIG" ]; then
    install -m 600 "$QUI/config.esempio.json" "$CONFIG"
    echo "   creato dati/config.json dall'esempio"
else
    chmod 600 "$CONFIG"
    echo "   dati/config.json esistente: lasciato com'è"
fi
TOKEN=$(python3 -c "import json,os; print(os.path.expanduser(json.load(open('$CONFIG'))['token_file']))")
[ -r "$TOKEN" ] || echo "   attenzione: manca il token dell'API ($TOKEN); lo crea il gioco al primo avvio con l'API di regia"

echo "== test =="
(cd "$QUI" && "$PY" -B -W ignore -m unittest discover -s tests -q) || { echo "!! test falliti" >&2; exit 1; }

echo "== servizio utente =="
mkdir -p "$(dirname "$UNITA")"
install -m 644 "$QUI/deploy/cthulhumud-regia.service" "$UNITA"
systemctl --user daemon-reload
systemctl --user enable cthulhumud-regia.service >/dev/null
systemctl --user restart cthulhumud-regia.service
sleep 2
systemctl --user is-active cthulhumud-regia.service
PORTA=$(python3 -c "import json; print(json.load(open('$CONFIG')).get('http_port', 8106))")
codice=$(curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:$PORTA/api/sonda" || true)
echo "   sonda su 127.0.0.1:$PORTA: HTTP $codice (200 = il gioco risponde, 503 = no)"

if ! python3 -c "import json,sys; sys.exit(0 if json.load(open('$CONFIG')).get('admin_hash') else 1)"; then
    echo
    echo "Imposta utente e password del pannello:"
    echo "  cd $QUI && venv/bin/python -m pannello --config dati/config.json --imposta-password && systemctl --user restart cthulhumud-regia"
fi
[ -e /etc/apache2/conf-enabled/cthulhumud-regia.conf ] \
    || echo "Apache (una volta, con sudo): sudo bash $QUI/deploy/installa-apache.sh"
