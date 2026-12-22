#!/usr/bin/env bash
# Manda i commit di main da Melchior a Balthasar, direttamente via ssh.
# Dal 22 dicembre 2026 il repo privato su GitHub non c'e' piu': questo script
# prende il posto di `git push` + `git pull`.
#
#   bash strumenti/invia_balthasar.sh
#
# I commit arrivano su Balthasar nel ramo d'appoggio `da-melchior`; main avanza
# solo se la storia e' lineare (--ff-only), altrimenti ci si ferma e non cambia
# nulla. Il database vivo e' skip-worktree: git non lo sovrascrive. Lo script
# non ricarica niente: alla fine dice che cosa e' cambiato e che cosa serve.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
HOST=${BALTHASAR_HOST:-balthasar}
DIR=Claude/balthasar-cthulhumud

[ "$(git branch --show-current)" = main ] || { echo "!! non sei su main" >&2; exit 1; }
[ -z "$(git status --porcelain)" ] || echo "attenzione: ci sono modifiche senza commit, che non partono"
prima=$(ssh "$HOST" "git -C $DIR rev-parse main")
git push -q --force "$HOST:$DIR" main:refs/heads/da-melchior
ssh "$HOST" "git -C $DIR merge --ff-only -q da-melchior && git -C $DIR branch -q -d da-melchior"
dopo=$(ssh "$HOST" "git -C $DIR rev-parse main")
[ "$dopo" = "$(git rev-parse main)" ] || { echo "!! Balthasar e' a $dopo, diverso da Melchior" >&2; exit 1; }
[ "$prima" != "$dopo" ] || { echo "gia' allineati a ${dopo:0:7}"; exit 0; }
echo "Balthasar: ${prima:0:7} -> ${dopo:0:7}"
file=$(git diff --name-only "$prima" "$dopo")
git diff --shortstat "$prima" "$dopo"
c() { grep -qE "$1" <<<"$file"; }
c '^game/requirements'                        && echo "  serve: installare il lock e il riavvio completo (sudo)"
c '^game/server/conf/(telnet|settings)\.py'   && echo "  forse serve il riavvio completo (sudo), se cambia il Portal"
c '^game/.*\.py$'                             && echo "  serve: evennia reload"
c '^game/web/static/'                         && echo "  serve: evennia collectstatic --noinput"
c '^regia/(pannello|static)/'                 && echo "  serve: systemctl --user restart cthulhumud-regia"
c '^regia/requirements'                       && echo "  serve: bash regia/deploy/installa.sh"
c '^deploy/'                                  && echo "  serve: gli install.sh in deploy/ (sudo)"
exit 0
