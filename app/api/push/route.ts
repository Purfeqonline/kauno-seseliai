import { NextResponse, after, type NextRequest } from "next/server";

export const maxDuration = 45;
import { createHash } from "node:crypto";
import { sendPush, vapidPublicKey, type Sub } from "../../../lib/webpush";
import { hdel, hgetall, hset, storeReady } from "../../../lib/store";

/**
 * Telefono pranešimai (PIN saugo proxy.ts).
 *  GET                       → { key, ready }  – VAPID viešas raktas ir ar paruošta saugykla
 *  POST { sub }              → užregistruoja telefoną
 *  POST { send: {title,body,url,tag} } → išsiunčia visiems užregistruotiems telefonams
 *  POST { off: endpoint }    → atjungia telefoną
 */
const KEY = "ks:subs";
const idOf = (endpoint: string) => createHash("sha256").update(endpoint).digest("base64url").slice(0, 16);

export async function GET() {
  return NextResponse.json({ key: vapidPublicKey(), ready: storeReady() }, { headers: { "cache-control": "no-store" } });
}

export async function POST(request: NextRequest) {
  let b: Record<string, unknown> = {};
  try { b = (await request.json()) as Record<string, unknown>; } catch { return NextResponse.json({ ok: false }, { status: 400 }); }
  if (!storeReady()) return NextResponse.json({ ok: false, reason: "nėra saugyklos" }, { status: 503 });

  if (b.sub) {
    const s = b.sub as Sub;
    if (!s?.endpoint || !/^https:\/\//.test(s.endpoint) || !s.keys?.p256dh || !s.keys?.auth) return NextResponse.json({ ok: false }, { status: 400 });
    await hset(KEY, idOf(s.endpoint), JSON.stringify({ endpoint: s.endpoint, keys: { p256dh: s.keys.p256dh, auth: s.keys.auth } }));
    return NextResponse.json({ ok: true });
  }
  if (typeof b.off === "string") { await hdel(KEY, idOf(b.off)); return NextResponse.json({ ok: true }); }

  if (b.send && typeof b.delay === "number" && b.delay > 0) {
    // atidėtas bandymas: atsakome iškart, o pranešimą siunčiame po kelių sekundžių (telefono programėlė jau gali būti uždaryta)
    const delay = Math.min(30, Math.max(1, b.delay)) * 1000, send = b.send;
    after(async () => { await new Promise((ok) => setTimeout(ok, delay)); await deliver(send as Record<string, unknown>); });
    return NextResponse.json({ ok: true, delayed: delay / 1000 });
  }
  if (b.send) return NextResponse.json({ ok: true, ...(await deliver(b.send as Record<string, unknown>)) });
  return NextResponse.json({ ok: false }, { status: 400 });
}

async function deliver(m: Record<string, unknown>) {
    const data = {
      title: String(m.title ?? "Kauno šešėliai").slice(0, 80),
      body: String(m.body ?? "").slice(0, 240),
      url: String(m.url ?? "/").slice(0, 300).replace(/^(?!\/)/, "/"),
      tag: String(m.tag ?? "ks").slice(0, 40),
    };
    const all = await hgetall(KEY);
    let sent = 0;
    for (const [id, raw] of Object.entries(all)) {
      try {
        const st = await sendPush(JSON.parse(raw) as Sub, data);
        if (st === 404 || st === 410) await hdel(KEY, id); else if (st < 300) sent++;
        else console.warn("[KS-PUSH]", st);
      } catch (e) { console.warn("[KS-PUSH]", (e as Error).message); }
    }
    return { sent, phones: Object.keys(all).length };
}
