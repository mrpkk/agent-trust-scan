// Cloudflare Worker: custom domains -> Tailscale Funnel.
// Fallback: if the origin is down, serve a maintenance page with a working payment path.

const USDC = "0xefCD6886f73064ea9EcbaA4741Ef1309A0885C59";
const RUB = "https://auth.robokassa.ru/Merchant/Index.aspx?MerchantLogin=ailegal&OutSum=16525.00&InvId=0&Description=Agent+Spend+Audit&SignatureValue=10cc2c4f6ca015ff21a6cf06b8539b2c&SuccessURL=https%3A%2F%2Fmrpkk.github.io%2Fagent-trust-scan%2Faudit%2F%3Fpaid%3D1&FailURL=https%3A%2F%2Fmrpkk.github.io%2Fagent-trust-scan%2Faudit%2F%3Ffailed%3D1";
const AUDIT = "https://mrpkk.github.io/agent-trust-scan/audit/";
const MAINT = `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Temporary maintenance</title><style>body{margin:0;background:#0d1117;color:#e6edf3;font:16px/1.6 system-ui,sans-serif}main{max-width:760px;margin:0 auto;padding:48px 20px}a{color:#d4a24e}code{background:#161b22;padding:2px 6px;border-radius:6px;word-break:break-all}</style></head><body><main><h1>Temporary maintenance</h1><p>The app is restarting. Payments still work:</p><ul><li><a href="${AUDIT}">Audit page + direct USDC ($199)</a></li><li><a href="${RUB}">RU card — 16 525 ₽</a></li></ul><p>USDC on Base: <code>${USDC}</code></p><p>Email the tx hash to <a href="mailto:maxim.pkk@gmail.com?subject=Agent%20Spend%20Audit">maxim.pkk@gmail.com</a> — we reply within one business day.</p></main></body></html>`;

addEventListener("fetch", (event) => event.respondWith(handle(event.request)));

async function handle(request) {
  const u = new URL(request.url);
  const h = u.hostname;
  if ((h === "rta.lat" || h === "www.rta.lat") && (u.pathname === "/audit" || u.pathname.startsWith("/audit/"))) {
    return Response.redirect("https://mrpkk.github.io/agent-trust-scan/audit/", 302);
  }
  const offer = u.pathname.match(/^\/(data-rescue|pdf-to-excel|wordpress-fix)(?:\/.*)?$/);
  if ((h === "rta.lat" || h === "www.rta.lat") && offer) {
    return Response.redirect(`https://mrpkk.github.io/agent-trust-scan/offers/${offer[1]}/`, 302);
  }
  if (h === "nidhipati.ailegal.legal" && u.pathname.startsWith("/pay/card")) {
    return Response.redirect(AUDIT, 302);
  }
  let base = "https://nova.taild3bb42.ts.net";
  if (h === "nidhipati.ailegal.legal") base = "https://nova.taild3bb42.ts.net:8443";
  else if (h === "ailegal.legal" || h === "www.ailegal.legal") base = "https://nova.taild3bb42.ts.net:10000";
  const target = new URL(u.pathname + u.search, base);
  try {
    const r = await fetch(new Request(target, request));
    if (r.status < 500) return r;
  } catch (e) {
    // fall through
  }
  return new Response(MAINT, { status: 200, headers: { "content-type": "text/html; charset=utf-8" } });
}
