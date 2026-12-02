# Reliability — branded domains without Cloudflare Tunnel

**Updated:** 02.12.2026. This document describes what keeps the sites up and what is still a single point of failure.

## Current serving path

Two independent ingress paths:

**A. Main sites + checkout (Worker → Funnel):**

```
browser
  → Cloudflare edge (TLS for rta.lat / ailegal.legal)
  → Cloudflare Worker `funnel-proxy` (routes by hostname)
  → Tailscale Funnel
       443  → 127.0.0.1:8180  ṚTA (rta.service)
       8443 → 127.0.0.1:8291  nidhipati checkout (nidhipati-mcp.service)
      10000 → 127.0.0.1:8091  AILegal frontend (ailegal-frontend.service)
```

**B. Portfolio subdomains (Cloudflare Tunnel, recovered 02.12):**

```
attest.rta.lat        → rta tunnel → 127.0.0.1:8185
aibiz.rta.lat         → rta tunnel → 127.0.0.1:8098 / 8294 / 54323
karta.rta.lat         → rta tunnel → 127.0.0.1:8295
drift.ailegal.legal   → rta tunnel → 127.0.0.1:8095
pramana.rta.lat       → rta tunnel → 127.0.0.1:8011
```

The Cloudflare Tunnel (`rta`, `e210…`) has an active connector again. The ailegal tunnel (`ed4acc95…`) is inactive; the `ailegal.legal` and `nidhipati` hostnames are served by path A.

## What is automated

| Layer | Mechanism |
|---|---|
| Local services | `Restart=always` in systemd units (rta, nidhipati-mcp, ailegal-api, attest, drift, karta-demo, pramana-mcp, aibiz-mcp, aibiz-radar) |
| Funnel config | `site-health.timer` every 5 min checks `tailscale funnel status`; missing ports are re-applied |
| Portfolio subdomains | `site-health.py` checks 8 URLs; restarts the local services; restarts `rta-tunnel` only if it has no connector, at most once per 15 min |
| Origin down | Worker serves a maintenance page with the audit page, direct USDC address and the Robokassa link (including for `/pay/*`); no redirect loop |
| Monitoring | `site-health.py` logs to `/tmp/opencode/site-health.log`; Telegram alert via `shared/alert.sh` only on state change |
| Worker recovery | `infra/deploy-worker.sh` redeploys the script and routes from `infra/funnel-proxy.js` |

Old `public-health.timer` is disabled: it restarted xray and the Cloudflare tunnel every 5 minutes and made the incident worse.

## Known single points of failure

1. **This machine / Tailscale.** If the host or tailnet is down, the Funnel is down. The Worker then serves the maintenance page, but the apps are offline. The portfolio subdomains also depend on this host and on the rta tunnel.
2. **Cloudflare account / Worker.** If the Worker is deleted or the token is lost, the branded domains fail. The GitHub Pages audit page remains reachable. The subdomains would still work through the rta tunnel.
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
