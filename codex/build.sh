#!/bin/bash
# Compila il Codex di CthulhuMud in PDF a partire dai capitoli markdown.
# Toolchain: pandoc (md -> HTML standalone, con indice) + weasyprint
# (HTML -> PDF), scelta al posto di LaTeX per gestire senza problemi i
# caratteri Unicode generati nei capitoli (frecce, simboli, emoji) e per
# un controllo piu' preciso via CSS sulle interruzioni di pagina (tabelle
# mai spezzate a meta').
# Produce codex/codex_cthulhumud.pdf e ne mette una copia nel sito, in
# game/web/static/website/codex/, come fa codex/en/build.sh per l'inglese.
#
# Audit del 15 dicembre 2026 (DOC-16): prima questo script non copiava il
# PDF nel sito (bastava ricompilare solo l'italiano perche' il sito
# scaricasse quello vecchio) e lasciava documento.html; e i PDF non
# portavano una data. Ora il frontespizio dice «Edizione del <data>». Il tag
# dcterms.created va nell'HTML, ma WeasyPrint 70 non lo porta nei metadati del PDF. La data e' quella di
# oggi, o quella data in CODEX_DATA (AAAA-MM-GG) per rifare un'edizione:
#   CODEX_DATA=2026-12-16 bash codex/build.sh
# Uso: bash codex/build.sh
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"

# Audit del 15 dicembre 2026 (AGG-10): le versioni degli strumenti sono
# fissate, con gli hash, in codex/requirements.txt: pandoc 3.9 (dentro
# pypandoc-binary 1.17) e WeasyPrint 70.0, quelle che hanno fatto i PDF
# versionati. Venv usa e getta, dalla radice del repo:
#   uv venv -p 3.13 /tmp/venv-codex
#   uv pip sync --python /tmp/venv-codex/bin/python --require-hashes codex/requirements.txt
#   P=$(dirname "$(find /tmp/venv-codex -name pandoc -type f | head -1)")
#   PATH=$P:/tmp/venv-codex/bin:$PATH CODEX_DATA=AAAA-MM-GG bash codex/build.sh
# Con altre versioni (per esempio i pacchetti di Debian) l'impaginazione puo'
# cambiare: lo script lo dice e prosegue.
command -v pandoc >/dev/null && command -v weasyprint >/dev/null \
    || { echo "mancano pandoc o weasyprint: vedi codex/requirements.txt" >&2; exit 1; }
VERSIONI="$(pandoc --version | head -1), $(weasyprint --version)"
echo "$VERSIONI"
[ "$VERSIONI" = "pandoc 3.9, WeasyPrint version 70.0" ] \
    || echo "attenzione: versioni diverse da codex/requirements.txt (pandoc 3.9, WeasyPrint 70.0)" >&2

CAPITOLI=$(ls capitoli/*.md | sort)
PDF=codex_cthulhumud.pdf
SITO=../game/web/static/website/codex

DATA=${CODEX_DATA:-$(date +%F)}
[[ $DATA =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]] || { echo "CODEX_DATA non valida: $DATA (serve AAAA-MM-GG)" >&2; exit 1; }
MESI=(gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre)
EDIZIONE="Edizione del $((10#${DATA:8:2})) ${MESI[$((10#${DATA:5:2} - 1))]} ${DATA:0:4}"
sed "s|@EDIZIONE@|$EDIZIONE|" frontespizio.html > frontespizio.datato.html
trap 'rm -f frontespizio.datato.html documento.html' EXIT

pandoc $CAPITOLI \
    --from=markdown+smart \
    --standalone \
    --toc --toc-depth=3 \
    --css=stile_stampa.css \
    --include-before-body=frontespizio.datato.html \
    --metadata title="Il Codex di CthulhuMud" \
    --metadata lang=it \
    --variable header-includes="<meta name=\"dcterms.created\" content=\"${DATA}T12:00:00\">" \
    -o documento.html

weasyprint documento.html "$PDF"

mkdir -p "$SITO"
cp "$PDF" "$SITO/"

echo "Fatto: codex/$PDF, $EDIZIONE (copia in game/web/static/website/codex/)"
