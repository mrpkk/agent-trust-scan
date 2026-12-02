# Reliability — branded domains without Cloudflare Tunnel

**Updated:** 02.12.2026. This document describes what keeps the sites up and what is still a single point of failure.

## Current serving path

```
browser
  → Cloudflare edge (TLS for rta.lat / ailegal.legal)
  → Cloudflare Worker `funnel-proxy` (routes by hostname)
  → Tailscale Funnel
       443  → 127.0.0.1:8180  ṚTA (rta.service)
       8443 → 127.0.0.1:8291  nidhipati checkout (nidhipati-mcp.service)
      10000 → 127.0.0.1:8091  AILegal frontend (ailegal-frontend.service)
```

The Cloudflare Tunnel (`rta-tunnel`, `ailegal-tunnel-fix`) is **not** in this path. It stopped registering after the network/account incident on 02.12; the Worker bypasses it.

## What is automated

| Layer | Mechanism |
|---|---|
| Local services | `Restart=always` in systemd units (rta, nidhipati-mcp, ailegal-api) |
| Funnel config | `site-health.timer` every 5 min checks `tailscale funnel status`; missing ports are re-applied |
| Local service crash | `site-health.py` restarts `rta`, `nidhipati-mcp`, `ailegal-api`, `ailegal-frontend` |
| Origin down | Worker serves a maintenance page with the audit page, direct USDC address and the Robokassa link (including for `/pay/*`); no redirect loop |
| Monitoring | `site-health.py` logs to `/tmp/opencode/site-health.log`; Telegram alert via `shared/alert.sh` only on state change |
| Worker recovery | `infra/deploy-worker.sh` redeploys the script and routes from `infra/funnel-proxy.js` |

Old `public-health.timer` is disabled: it restarted xray and the Cloudflare tunnel every 5 minutes and made the incident worse.

## Known single points of failure

1. **This machine / Tailscale.** If the host or tailnet is down, the Funnel is down. The Worker then serves the maintenance page, but the apps are offline.
2. **Cloudflare account / Worker.** If the Worker is deleted or the token is lost, the branded domains fail. The GitHub Pages audit page remains reachable.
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
sudo systemctl restart ailegal-frontend.service

# Worker
bash /media/Sruti/iamthat/work/sales/agent-trust/infra/deploy-worker.sh

# Health
python3 /home/iamthat/Документы/opencode/tools/infra/site-health.py
journalctl --user -u site-health.service -n 50 --no-pager
```
