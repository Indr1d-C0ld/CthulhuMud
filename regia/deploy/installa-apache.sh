#!/bin/bash
# Pubblica la Regia di CthulhuMUD con Apache sotto /cthulhumud-admin/. Su Balthasar, una volta:
#   sudo bash ~/Claude/balthasar-cthulhumud/regia/deploy/installa-apache.sh
# Se la configurazione non passa il controllo, la conf viene tolta e Apache non viene ricaricato.
set -euo pipefail
QUI="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
[ "$(id -u)" -eq 0 ] || { echo "Serve sudo: sudo bash $0" >&2; exit 1; }

install -m 644 "$QUI/cthulhumud-regia.conf" /etc/apache2/conf-available/cthulhumud-regia.conf
a2enmod -q proxy proxy_http headers >/dev/null
a2enconf -q cthulhumud-regia >/dev/null
if ! apache2ctl configtest; then
    echo "!! configurazione di Apache non valida: tolgo cthulhumud-regia e non ricarico nulla" >&2
    a2disconf -q cthulhumud-regia >/dev/null || true
    exit 1
fi
systemctl reload apache2
echo "Fatto: https://<indirizzo di Balthasar>/cthulhumud-admin/"
