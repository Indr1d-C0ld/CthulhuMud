#!/bin/bash
# Compila il Codex inglese di CthulhuMud in PDF, a partire dai capitoli
# markdown di codex/en/capitoli/ (tutti quelli presenti, in ordine di nome).
# Stessa toolchain e stesso foglio di stile del Codex italiano
# (codex/build.sh): pandoc (md -> HTML standalone, con indice) + weasyprint
# (HTML -> PDF).
# Produce codex/codex_cthulhumud_en.pdf e ne mette una copia nel sito,
# in game/web/static/website/codex/.
# Audit del 15 dicembre 2026 (DOC-16): il frontespizio dice «<date>
# edition» (WeasyPrint 70 non porta nei metadati del PDF il tag dcterms.created);
# la data e' quella di oggi, o
# quella in CODEX_DATA (AAAA-MM-GG), come in codex/build.sh.
# Uso: bash codex/en/build.sh
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"

# Audit del 15 dicembre 2026 (AGG-10): le versioni degli strumenti sono
# fissate, con gli hash, in codex/requirements.txt: pandoc 3.9 (dentro
# pypandoc-binary 1.17) e WeasyPrint 70.0, quelle che hanno fatto i PDF
# versionati. Venv usa e getta, dalla radice del repo:
#   uv venv -p 3.13 /tmp/venv-codex
#   uv pip sync --python /tmp/venv-codex/bin/python --require-hashes codex/requirements.txt
#   P=$(dirname "$(find /tmp/venv-codex -name pandoc -type f | head -1)")
#   PATH=$P:/tmp/venv-codex/bin:$PATH CODEX_DATA=AAAA-MM-GG bash codex/en/build.sh
# Con altre versioni (per esempio i pacchetti di Debian) l'impaginazione puo'
# cambiare: lo script lo dice e prosegue.
command -v pandoc >/dev/null && command -v weasyprint >/dev/null \
    || { echo "mancano pandoc o weasyprint: vedi codex/requirements.txt" >&2; exit 1; }
VERSIONI="$(pandoc --version | head -1), $(weasyprint --version)"
echo "$VERSIONI"
[ "$VERSIONI" = "pandoc 3.9, WeasyPrint version 70.0" ] \
    || echo "attenzione: versioni diverse da codex/requirements.txt (pandoc 3.9, WeasyPrint 70.0)" >&2

CAPITOLI=$(ls capitoli/*.md | sort)
PDF=../codex_cthulhumud_en.pdf
SITO=../../game/web/static/website/codex

DATA=${CODEX_DATA:-$(date +%F)}
[[ $DATA =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]] || { echo "CODEX_DATA non valida: $DATA (serve AAAA-MM-GG)" >&2; exit 1; }
MONTHS=(January February March April May June July August September October November December)
EDITION="$((10#${DATA:8:2})) ${MONTHS[$((10#${DATA:5:2} - 1))]} ${DATA:0:4} edition"
sed "s|@EDIZIONE@|$EDITION|" frontespizio.html > frontespizio.datato.html
trap 'rm -f frontespizio.datato.html documento.html' EXIT

pandoc $CAPITOLI \
    --from=markdown+smart \
    --standalone \
    --toc --toc-depth=3 \
    --css=../stile_stampa.css \
    --include-before-body=frontespizio.datato.html \
    --metadata title="The CthulhuMud Codex" \
    --metadata lang=en \
    --variable header-includes="<meta name=\"dcterms.created\" content=\"${DATA}T12:00:00\">" \
    -o documento.html

weasyprint documento.html "$PDF"

mkdir -p "$SITO"
cp "$PDF" "$SITO/"

echo "Fatto: codex/codex_cthulhumud_en.pdf, $EDITION (copia in game/web/static/website/codex/)"
