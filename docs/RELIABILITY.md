# Reliability — branded domains without Cloudflare Tunnel

**Updated:** 02.12.2026. This document describes what keeps the sites up and what is still a single point of failure.

## Current serving path

Two independent ingress paths:

**A. Checkout + ailegal.legal (Worker → Funnel):**

```
browser
  → Cloudflare edge (TLS)
  → Cloudflare Worker `funnel-proxy` (ailegal.legal, www.ailegal.legal, nidhipati.ailegal.legal)
  → Tailscale Funnel
       8443 → 127.0.0.1:8291  nidhipati checkout (nidhipati-mcp.service)
      10000 → 127.0.0.1:8091  AILegal frontend (ailegal-frontend.service)
```

The Worker also keeps specific redirects on `rta.lat`/`www.rta.lat`: `/audit`, `/data-rescue`,
`/pdf-to-excel`, `/wordpress-fix` → GitHub Pages.

**B. rta.lat + portfolio subdomains (rta Cloudflare Tunnel, active):**

```
rta.lat, www.rta.lat   → rta tunnel → 127.0.0.1:8180
rta.lat/hub, /hub/status → rta tunnel → 127.0.0.1:8193
attest.rta.lat        → rta tunnel → 127.0.0.1:8185
aibiz.rta.lat         → rta tunnel → 127.0.0.1:8098 / 8294 / 54323
karta.rta.lat         → rta tunnel → 127.0.0.1:8295
drift.ailegal.legal   → rta tunnel → 127.0.0.1:8095
pramana.rta.lat       → rta tunnel → 127.0.0.1:8011
```

The broad `rta.lat/*` and `www.rta.lat/*` Worker routes were removed on 02.12 to restore
`/hub` via the tunnel; the specific offer routes remain. The rta tunnel has an active connector.

## What is automated

| Layer | Mechanism |
|---|---|
| Local services | `Restart=always` in systemd units (rta, nidhipati-mcp, ailegal-api, attest, drift, karta-demo, pramana-mcp, aibiz-mcp, aibiz-radar) |
| Funnel config | `site-health.timer` every 5 min checks `tailscale funnel status`; missing ports are re-applied |
| Portfolio subdomains | `site-health.py` checks **10 URLs** (incl. `/hub`, `/hub/status`); restarts the local services; restarts `rta-tunnel` only if it has no connector, at most once per 15 min |
| Origin down | Worker serves a maintenance page with the audit page, direct USDC address and the Robokassa link (including for `/pay/*`); no redirect loop |
| Monitoring | `site-health.py` logs to `/tmp/opencode/site-health.log`; Telegram alert via `shared/alert.sh` only on state change |
| Worker recovery | `infra/deploy-worker.sh` redeploys the script and routes from `infra/funnel-proxy.js` |

Old `public-health.timer` is disabled: it restarted xray and the Cloudflare tunnel every 5 minutes and made the incident worse.

## Known single points of failure

1. **This machine / Tailscale.** If the host or tailnet is down, the checkout/ailegal.legal (Tailscale Funnel) and rta.lat/subdomains (rta tunnel) are down. The Worker still serves the maintenance page for ailegal/nidhipati, but the apps are offline; rta.lat has no Worker fallback now.
2. **Cloudflare account / Worker.** If the Worker is deleted or the token is lost, ailegal.legal and the checkout fail; rta.lat and the portfolio subdomains still work through the rta tunnel. The GitHub Pages audit page remains reachable.
3. **Cloudflare edge.** Out of our control.
4. **The Worker token** (`CLOUDFLARE_API_TOKEN_WORKERS`) is in `~/.env`; rotate it if leaked and update the env. The deploy script reads it from there.

## Permanent options (recommended order)

1. **VPS with cloudflared** (or Caddy + Let's Encrypt): run the same services or a reverse proxy to them; point DNS at the VPS. Removes the dependency on this machine and on Tailscale.
2. **Second origin**: a second machine/Tailscale Funnel; Worker failover between two origins.
3. **Fix the Cloudflare Tunnel path** (network egress or the tunnel account) and keep the Worker as a fallback.

## Recovery commands

```bash
# Funnel ports
sudo tailscale funnel --bg --https=443 8180
sudo tailscale funnel --bg --https=8443 8291
sudo tailscale funnel --bg --https=10000 8091
tailscale funnel status

# Local services
systemctl --user restart rta.service nidhipati-mcp.service ailegal-api.service
systemctl --user restart attest.service drift.service karta-demo.service pramana-mcp.service aibiz-mcp.service aibiz-radar.service
sudo systemctl restart ailegal-frontend.service

# Tunnel (subdomains) — only if `tunnel info` has no CONNECTOR
cloudflared tunnel info e2102149-673e-4c11-8162-67ddc84083f4
systemctl --user restart rta-tunnel.service

# Worker
bash /media/Sruti/iamthat/work/sales/agent-trust/infra/deploy-worker.sh

# Health
python3 /home/iamthat/Документы/opencode/tools/infra/site-health.py
journalctl --user -u site-health.service -n 50 --no-pager
```
