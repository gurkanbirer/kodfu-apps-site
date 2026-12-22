#!/usr/bin/env bash
# Publish the Kodfu app sites to kodfu-box. Runbook: docs/deployment.md.
#   deploy/deploy.sh [app ...]        new release of each app folder from the committed HEAD (default: all)
#   deploy/deploy.sh nginx [app ...]  install/refresh the vhosts (default all; `nginx fareback` touches only FareBack's),
#                                     nginx -t && reload, restores on failure. Once FAREBACK_HOST is fareback.co.uk this
#                                     installs fareback.co.uk and turns fareback.kodfu.com into a 301 to it
#   deploy/deploy.sh rollback <app>   point that app's `current` at its previous release
#   deploy/deploy.sh check            curl every host (status + TLS)
# Build first (python3 tools/build.py) and commit: a release is what is committed, never the working tree.
set -euo pipefail
cd "$(dirname "$0")/.."
TARGET="${TARGET:-kodfu-box}"
BASE=/srv/kodfu-apps-site
APPS=(sparkwise bluebell hivis tickover fareback burnerwise)
# FareBack's host comes from the one setting in tools/build.py (FAREBACK_HOST; the environment overrides it).
FAREBACK_HOST="${FAREBACK_HOST:-$(sed -n 's/^FAREBACK_HOST = os.environ.get("FAREBACK_HOST", "\(.*\)")$/\1/p' tools/build.py)}"
[ -n "$FAREBACK_HOST" ] || { echo "FAREBACK_HOST not found in tools/build.py"; exit 2; }
host() { case "$1" in sparkwise) echo sparkwiseapp.co.uk ;; fareback) echo "$FAREBACK_HOST" ;; *) echo "$1.kodfu.com" ;; esac; }
# vhost name -> source file. After the switch to fareback.co.uk, fareback.kodfu.com becomes a 301 to the new domain.
vhosts() {   # vhosts [app ...] (default: all)
  local apps=("$@"); [ ${#apps[@]} -gt 0 ] || apps=("${APPS[@]}")
  for a in "${apps[@]}"; do h="$(host "$a")"; echo "$h deploy/nginx/$h.conf"
    if [ "$a" = fareback ] && [ "$FAREBACK_HOST" != fareback.kodfu.com ]; then echo "fareback.kodfu.com deploy/nginx/fareback.kodfu.com.redirect.conf"; fi
  done
}

release() {
  local app="$1" rel
  [ -d "$app" ] || { echo "no folder $app"; exit 2; }
  if ! git diff --quiet HEAD -- "$app" src tools || [ -n "$(git ls-files --others --exclude-standard -- "$app" src tools)" ]; then
    echo "warning: uncommitted changes in $app/, src/ or tools/ are NOT shipped (release = committed HEAD)"
  fi
  rel="$(date -u +%Y%m%d-%H%M%S)-$(git rev-parse --short=12 HEAD)"
  out="$(git archive HEAD "$app" | ssh "$TARGET" "set -e; d=$BASE/$app; p=\$(readlink \$d/current || true); mkdir -p \$d/releases/$rel; tar -x -C \$d/releases/$rel --strip-components=1; \
    rm -f \$d/releases/$rel/README.md; chown -R root:root \$d/releases/$rel; chmod -R a+rX $BASE; \
    ln -sfn \$d/releases/$rel \$d/current.new; mv -Tf \$d/current.new \$d/current; \
    ls -1dt \$d/releases/* | tail -n +6 | xargs -r rm -rf; echo \"previous \$p\"; echo \"$app: released $rel\"")"
  echo "$out" | grep -v '^previous '
  # IndexNow (Sparkwise only; docs/deployment.md "IndexNow"): send the pages whose content changed since the previous
  # release. Never fails or holds up a deploy: one request with a 10 s timeout, every error printed and ignored.
  if [ "$app" = sparkwise ]; then
    prevsha="$(echo "$out" | sed -n 's/^previous .*-\([0-9a-f]\{12\}\)$/\1/p')"
    git cat-file -e "${prevsha:-none}^{commit}" 2>/dev/null || prevsha=""
    python3 tools/indexnow.py "$prevsha" HEAD || true
  fi
}

case "${1:-all}" in
  all) for a in "${APPS[@]}"; do release "$a"; done ;;
  sparkwise|bluebell|hivis|tickover|fareback|burnerwise) for a in "$@"; do release "$a"; done ;;
  nginx)
    shift; VH="$(vhosts "$@")"; NAMES="$(echo "$VH" | awk '{print $1}' | tr '\n' ' ')"
    while read -r h f; do
      [ -f "$f" ] || { echo "missing $f"; exit 2; }
      ssh "$TARGET" "set -e; f=/etc/nginx/sites-available/$h; [ -f \$f ] && cp \$f /root/kodfu-apps-$h.vhost.bak || rm -f /root/kodfu-apps-$h.vhost.bak; cat > \$f.new" < "$f"
    done <<< "$VH"
    ssh "$TARGET" "set -e; for h in $NAMES; do f=/etc/nginx/sites-available/\$h; mv \$f.new \$f; ln -sfn \$f /etc/nginx/sites-enabled/\$h; done; \
      if nginx -t 2>/tmp/kodfu-apps-nginx-t.log; then nginx -s reload; echo 'nginx ok, reloaded'; \
      else cat /tmp/kodfu-apps-nginx-t.log; for h in $NAMES; do f=/etc/nginx/sites-available/\$h; \
        if [ -f /root/kodfu-apps-\$h.vhost.bak ]; then cp /root/kodfu-apps-\$h.vhost.bak \$f; else rm -f /etc/nginx/sites-enabled/\$h \$f; fi; done; nginx -t && echo restored; exit 1; fi"
    ;;
  rollback)
    a="${2:?usage: $0 rollback <app>}"
    ssh "$TARGET" "set -e; d=$BASE/$a; prev=\$(ls -1dt \$d/releases/* | sed -n 2p); ln -sfn \$prev \$d/current.new; mv -Tf \$d/current.new \$d/current; echo now \$prev"
    ;;
  check)
    for a in "${APPS[@]}"; do h="$(host "$a")"
      for p in / /privacy/ /terms/ /sitemap.xml /robots.txt; do
        curl -sS -o /dev/null -w "%{http_code} ssl_verify=%{ssl_verify_result} https://$h$p\n" "https://$h$p"
      done
    done
    curl -sS -o /dev/null -w "%{http_code} -> %{redirect_url}  https://www.sparkwiseapp.co.uk/\n" https://www.sparkwiseapp.co.uk/
    curl -sS -o /dev/null -w "%{http_code} -> %{redirect_url}  https://sparkwiseapp.co.uk/ecs-health-and-safety-test-questions/\n" https://sparkwiseapp.co.uk/ecs-health-and-safety-test-questions/
    # Sparkwise AM2 (docs/deployment.md "Sparkwise AM2"): its page never names Kodfu, and every button on it leads somewhere that answers 200
    am2="$(curl -sS https://sparkwiseapp.co.uk/am2-practical/)"
    echo "$(curl -sS -o /dev/null -w '%{http_code}' https://sparkwiseapp.co.uk/am2-practical/) https://sparkwiseapp.co.uk/am2-practical/ (names Kodfu: $(echo "$am2" | grep -ci kodfu || true) lines, must be 0)"
    for u in https://am2.sparkwiseapp.co.uk/ "https://play.google.com/store/apps/details?id=uk.co.sparkwiseapp.am2"; do
      if echo "$am2" | grep -qF "href=\"$u"; then echo "$(curl -sS -o /dev/null -w '%{http_code}' "$u" || true) $u (a button on the page, must be 200)"; else echo "  - $u (no button on the page)"; fi
    done
    echo "AM2 browser shop $(curl -sS https://am2.sparkwiseapp.co.uk/api/shop | grep -o '"sale_enabled":[a-z]*' || true); the page says \"cannot be bought yet\": $(echo "$am2" | grep -c 'Full access cannot be bought yet' || true) (true goes with 0, false with 1 until Google Play sells)"
    curl -sS -o /dev/null -w "%{http_code} -> %{redirect_url}  https://$FAREBACK_HOST/guide/\n" "https://$FAREBACK_HOST/guide/"
    if [ "$FAREBACK_HOST" != fareback.kodfu.com ]; then
      curl -sS -o /dev/null -w "%{http_code} -> %{redirect_url}  https://www.$FAREBACK_HOST/\n" "https://www.$FAREBACK_HOST/"
      curl -sS -o /dev/null -w "%{http_code} -> %{redirect_url}  https://fareback.kodfu.com/privacy/\n" https://fareback.kodfu.com/privacy/
    fi
    python3 tools/linkcheck.py fareback --live | tail -3
    ;;
  *) echo "usage: $0 [all|<app> ...|nginx|rollback <app>|check]"; exit 2 ;;
esac
