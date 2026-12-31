import { NextResponse, type NextRequest } from "next/server";
import { body, drop, goodCode, hmget, int, keep, MAX, newCode, put, putNew } from "../../../../lib/kambarys";
import { storeReady } from "../../../../lib/store";

/** Televizoriaus pusė (už PIN – žr. proxy.ts): kuria kambarį, siunčia ekranus telefonams, pasiima atsakymus. */
const out = (o: object, status = 200) => NextResponse.json(o, { status, headers: { "cache-control": "no-store" } });
const I = Array.from({ length: MAX }, (_, i) => i);
const names = (v: unknown) => (Array.isArray(v) && v.length >= 3 && v.length <= MAX ? v.map((x) => String(x).slice(0, 14)) : null);

export async function GET(request: NextRequest) {
  if (!storeReady()) return out({ ok: false }, 503);
  const k = request.nextUrl.searchParams.get("k");
  if (!goodCode(k)) return out({ ok: false }, 400);
  const r = await hmget(k, ["n", ...I.map((i) => "s" + i), ...I.map((i) => "a" + i), ...I.map((i) => "m" + i)]);
  if (!r[0]) return out({ ok: false }, 404);
  const j = (x: string | null) => (x ? JSON.parse(x) : null);
  return out({ ok: true, s: I.filter((i) => r[1 + i]), a: I.map((i) => j(r[1 + MAX + i])), m: I.map((i) => j(r[1 + 2 * MAX + i])) });
}

export async function POST(request: NextRequest) {
  if (!storeReady()) return out({ ok: false }, 503);
  const b = await body(request, 40000);
  if (!b) return out({ ok: false }, 400);
  if (b.a === "new") {
    const n = names(b.n);
    if (!n) return out({ ok: false }, 400);
    for (let t = 0; t < 5; t++) {
      const k = newCode();
      if (await putNew(k, "n", JSON.stringify(n))) { await keep(k); return out({ ok: true, k }); }
    }
    return out({ ok: false }, 500);
  }
  if (!goodCode(b.k) || !(await hmget(b.k, ["n"]))[0]) return out({ ok: false }, 404);
  if (b.a === "put" && Array.isArray(b.p)) {
    const o: Record<string, string> = {};
    b.p.slice(0, MAX).forEach((v, i) => { const s = JSON.stringify(v ?? {}); if (s.length < 5000) o["p" + i] = s; });
    if (Object.keys(o).length) { await put(b.k, o); await keep(b.k); }
    return out({ ok: true });
  }
  const i = int(b.i, 0, MAX - 1);
  if (b.a === "free" && i !== null) { await drop(b.k, "s" + i, "a" + i, "m" + i); return out({ ok: true }); }
  return out({ ok: false }, 400);
}
