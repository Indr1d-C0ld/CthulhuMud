#!/bin/bash
# Build di rilascio di Regia CthulhuMUD: ridotta con R8, allineata e firmata.
#   ./compila.sh        ->  dist/RegiaCthulhuMUD-Android-<versione>.apk
# La chiave di firma sta FUORI dal repository, in ~/.config/regia-cthulhumud-android/:
# regia-cthulhumud.keystore (alias regia-cthulhumud) e keystore.env con le password, leggibili
# solo dal proprietario. Va conservata: senza, gli aggiornamenti non si installano sopra l'app
# già presente sul telefono.
set -euo pipefail
cd "$(dirname "$0")"
. ~/Android/env.sh
KEYDIR=~/.config/regia-cthulhumud-android
[ -f "$KEYDIR/regia-cthulhumud.keystore" ] && [ -f "$KEYDIR/keystore.env" ] || { echo "manca la chiave di firma in $KEYDIR (vedi README.md)"; exit 1; }
VER=$(grep -o 'versionName = "[^"]*"' app/build.gradle.kts | cut -d'"' -f2)
CODICE=$(grep -o 'versionCode = [0-9]*' app/build.gradle.kts | grep -o '[0-9]*$')
# Audit del 15 dicembre 2026 (APP-21): build-tools fissati (prima «i più recenti» installati, che
# cambiavano da una macchina all'altra) e versionCode che deve crescere rispetto agli APK già in dist/,
# altrimenti il telefono rifiuta l'aggiornamento.
BT="$ANDROID_HOME/build-tools/37.0.0"
[ -x "$BT/apksigner" ] || { echo "mancano i build-tools 37.0.0 (sdkmanager \"build-tools;37.0.0\")"; exit 1; }
for vecchio in dist/RegiaCthulhuMUD-Android-*.apk; do
  [ -e "$vecchio" ] || continue
  [ "$vecchio" = "dist/RegiaCthulhuMUD-Android-$VER.apk" ] && continue
  c=$("$BT/aapt2" dump badging "$vecchio" 2>/dev/null | grep -o "versionCode='[0-9]*'" | grep -o '[0-9]*')
  [ -n "$c" ] && [ "$CODICE" -le "$c" ] && { echo "versionCode $CODICE non è più alto di quello di $vecchio ($c)"; exit 1; }
done
set -a; . "$KEYDIR/keystore.env"; set +a
./gradlew --no-daemon -q assembleRelease
./gradlew --stop >/dev/null 2>&1 || true
mkdir -p dist
"$BT/zipalign" -f -p 4 app/build/outputs/apk/release/app-release-unsigned.apk dist/allineato.apk
"$BT/apksigner" sign --ks "$KEYDIR/regia-cthulhumud.keystore" --ks-key-alias regia-cthulhumud \
  --ks-pass env:REGIA_KEYSTORE_PASSWORD --key-pass env:REGIA_KEY_PASSWORD \
  --out "dist/RegiaCthulhuMUD-Android-$VER.apk" dist/allineato.apk
rm -f dist/allineato.apk "dist/RegiaCthulhuMUD-Android-$VER.apk.idsig"
# la verifica mostra anche il certificato: dev'essere sempre lo stesso, da una versione all'altra
"$BT/apksigner" verify --print-certs "dist/RegiaCthulhuMUD-Android-$VER.apk" | grep -E 'certificate (DN|SHA-256 digest)'
echo "firmato: dist/RegiaCthulhuMUD-Android-$VER.apk (versionCode $CODICE)"
sha256sum "dist/RegiaCthulhuMUD-Android-$VER.apk"
