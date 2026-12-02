#!/usr/bin/env bash
# Deploy the Cloudflare Worker that serves the branded domains via Tailscale Funnel.
# Token: CLOUDFLARE_API_TOKEN_WORKERS in ~/.env (Workers Scripts/Routes Edit).
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
TOKEN="${CLOUDFLARE_API_TOKEN_WORKERS:-}"
if [ -z "$TOKEN" ]; then
  TOKEN="$(grep -m1 '^CLOUDFLARE_API_TOKEN_WORKERS=' "$HOME/.env" | cut -d= -f2- | tr -d '"')"
fi
ACC="145db0277470980b355bb5855fd319a4"
Z_RTA="0f5d6c53defc67463f3e69b9e5514bdc"
Z_AILEGAL="d36e54d4097a2944c2f9357e11d83378"

resp="$(curl -sS -X PUT -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/javascript' \
  --data-binary "@$DIR/funnel-proxy.js" \
  "https://api.cloudflare.com/client/v4/accounts/$ACC/workers/scripts/funnel-proxy")"
echo "script: $(echo "$resp" | jq -r 'if .success then "ok" else (.errors[0].message // "error") end')"

while IFS='|' read -r zone pattern; do
  [ -z "$zone" ] && continue
  out="$(curl -sS -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    --data "{\"pattern\":\"$pattern\",\"script\":\"funnel-proxy\"}" \
    "https://api.cloudflare.com/client/v4/zones/$zone/workers/routes")"
  echo "$pattern: $(echo "$out" | jq -r 'if .success then "ok" else (.errors[0].message // "error") end')"
done <<EOF
$Z_RTA|rta.lat/*
$Z_RTA|www.rta.lat/*
$Z_AILEGAL|ailegal.legal/*
$Z_AILEGAL|www.ailegal.legal/*
$Z_AILEGAL|nidhipati.ailegal.legal/*
EOF
