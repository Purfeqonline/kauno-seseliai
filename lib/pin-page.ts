/**
 * PIN įvedimo puslapis. Neutralus – nieko nepasako apie tai, kas už jo.
 * Pritaikytas televizoriaus pulteliui: rodyklės + OK, skaičių mygtukai, „Atgal“ trina, žymeklis spaudžia.
 * Veikia ir be JavaScript (paprasta forma).
 */
export function pinPage({ configured, error }: { configured: boolean; error: boolean }): string {
  const keys = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "del", "0", "ok"];
  const label = (k: string) => (k === "del" ? "⌫" : k === "ok" ? "OK" : k);
  const aria = (k: string) => (k === "del" ? "Ištrinti" : k === "ok" ? "Patvirtinti" : k);
  const msg = !configured
    ? "PIN dar nenustatytas."
    : error
      ? "Neteisingas kodas."
      : "";

  return `<!DOCTYPE html>
<html lang="lt">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow, noarchive">
<title>PIN</title>
<style>
@font-face{font-family:Px;src:url(/fonts/pixelify-sans-latin-400-normal.woff2) format("woff2");unicode-range:U+0000-00FF}
@font-face{font-family:Px;src:url(/fonts/pixelify-sans-latin-ext-400-normal.woff2) format("woff2");unicode-range:U+0100-02AF,U+1E00-1EFF,U+2000-206F}
*{box-sizing:border-box}
html,body{height:100%;margin:0}
body{background:radial-gradient(ellipse at 50% 40%,#1a1f24 0%,#0b0d10 60%,#050607 100%);color:#d9d4c7;
  font-family:Px,"Courier New",monospace;display:grid;place-items:center;overflow:hidden}
main{display:grid;justify-items:center;gap:3.2vmin;padding:4vmin}
svg{width:9vmin;height:9vmin;image-rendering:pixelated;opacity:.85}
h1{margin:0;font-weight:400;font-size:4.4vmin;letter-spacing:.04em;color:#e8e2d2}
.dots{display:flex;gap:1.8vmin;min-height:4vmin;align-items:center}
.dots i{width:2.6vmin;height:2.6vmin;background:#e8e2d2;box-shadow:0 0 1.4vmin rgba(232,226,210,.35)}
.dots i.e{background:transparent;border:.35vmin solid #4a4f55;box-shadow:none}
.msg{min-height:3.4vmin;font-size:2.6vmin;color:#c9824e}
.pad{display:grid;grid-template-columns:repeat(3,13vmin);gap:1.6vmin}
.pad button{font:inherit;font-size:5vmin;height:11vmin;color:#e8e2d2;background:#15191d;border:.35vmin solid #2c3237;
  border-radius:0;cursor:pointer;box-shadow:0 .8vmin 0 #07090a}
.pad button:focus,.pad button:hover{outline:none;border-color:#9fc48a;color:#fff;background:#1d2428}
.pad button:active{transform:translateY(.5vmin);box-shadow:0 .3vmin 0 #07090a}
.pad [data-k=ok]{color:#9fc48a}
.pad [data-k=del]{font-size:4vmin}
.shake{animation:sh .35s}
@keyframes sh{25%{transform:translateX(-1.2vmin)}75%{transform:translateX(1.2vmin)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
noscript form{display:flex;gap:1vmin}
noscript input,noscript button{font:inherit;font-size:3vmin;padding:1vmin}
</style>
</head>
<body>
<main id="m">
  <svg viewBox="0 0 16 16" shape-rendering="crispEdges" aria-hidden="true">
    <rect x="5" y="1" width="6" height="1" fill="#8b8f94"/><rect x="4" y="2" width="1" height="5" fill="#8b8f94"/>
    <rect x="11" y="2" width="1" height="5" fill="#8b8f94"/><rect x="2" y="7" width="12" height="8" fill="#6b4a30"/>
    <rect x="2" y="7" width="12" height="1" fill="#8a6342"/><rect x="7" y="9" width="2" height="3" fill="#0b0d10"/>
    <rect x="7" y="10" width="2" height="1" fill="#9fc48a"/>
  </svg>
  <h1>Įveskite PIN kodą</h1>
  <div class="dots" id="d" aria-live="polite"></div>
  <div class="msg" id="g" role="status">${msg}</div>
  <div class="pad" id="p">${keys
    .map((k) => `<button type="button" data-k="${k}" aria-label="${aria(k)}">${label(k)}</button>`)
    .join("")}</div>
  <noscript><form method="post" action="/api/pin"><input name="pin" inputmode="numeric" autocomplete="off" aria-label="PIN"><button>OK</button></form></noscript>
</main>
<script>
{
  const MAX = 12, d = document.getElementById("d"), g = document.getElementById("g"), m = document.getElementById("m");
  const btns = [...document.querySelectorAll(".pad button")];
  let pin = "", busy = false;
  const draw = () => { d.innerHTML = Array.from({ length: Math.max(4, pin.length) }, (_, i) => i < pin.length ? "<i></i>" : '<i class="e"></i>').join(""); };
  const add = (n) => { if (pin.length < MAX) { pin += n; g.textContent = ""; draw(); } };
  const del = () => { pin = pin.slice(0, -1); draw(); };
  const send = async () => {
    if (busy || pin.length < 4) return;
    busy = true; g.textContent = "…";
    try {
      const r = await fetch("/api/pin", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ pin }), credentials: "same-origin" });
      if (r.ok) { location.reload(); return; }
      g.textContent = r.status === 503 ? "PIN dar nenustatytas." : r.status === 429 ? "Per daug bandymų. Palaukite 15 minučių." : "Neteisingas kodas.";
    } catch (e) { g.textContent = "Nepavyko prisijungti. Bandykite dar kartą."; }
    pin = ""; draw(); busy = false;
    m.classList.remove("shake"); void m.offsetWidth; m.classList.add("shake");
  };
  const press = (k) => k === "del" ? del() : k === "ok" ? send() : add(k);
  btns.forEach((b) => b.addEventListener("click", () => press(b.dataset.k)));
  document.addEventListener("keydown", (e) => {
    const c = e.keyCode, i = btns.indexOf(document.activeElement);
    if (c >= 48 && c <= 57) { add(String(c - 48)); e.preventDefault(); return; }
    if (c >= 96 && c <= 105) { add(String(c - 96)); e.preventDefault(); return; }
    if (c === 8 || c === 461 || c === 10009) { del(); e.preventDefault(); return; }
    const move = { 37: -1, 39: 1, 38: -3, 40: 3 }[c];
    if (move) { const n = i < 0 ? 0 : Math.min(btns.length - 1, Math.max(0, i + move)); btns[n].focus(); e.preventDefault(); return; }
    if (c === 13 && i < 0) { send(); e.preventDefault(); }
  });
  draw(); btns[4].focus();
}
</script>
</body>
</html>`;
}
