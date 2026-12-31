import { NextResponse, type NextRequest } from "next/server";
import { body, goodCode, hash, hmget, int, MAX, newToken, put, putNew, seatOk } from "../../../../lib/kambarys";
import { misses } from "../../../../lib/riba";
import { storeReady } from "../../../../lib/store";

/**
 * Svečių telefonai (be PIN): reikia kambario kodo iš televizoriaus, o prisijungus – savo rakto.
 * GET ?k → vardai ir laisvos vietos · GET ?k&i&t → tik šio telefono ekranas · POST join / atsakymas / misija.
 */
const out = (o: object, status = 200) => NextResponse.json(o, { status, headers: { "cache-control": "no-store" } });
const I = Array.from({ length: MAX }, (_, i) => i);
const tok = (v: unknown): v is string => typeof v === "string" && /^[A-Za-z0-9_-]{24}$/.test(v);

export async function GET(request: NextRequest) {
  if (!storeReady()) return out({ ok: false }, 503);
  const q = request.nextUrl.searchParams, k = q.get("k"), t = q.get("t");
  if (!goodCode(k)) return out({ ok: false }, 400);
  if (t !== null) {
    const i = int(Number(q.get("i") ?? "x"), 0, MAX - 1);
    if (i === null || !tok(t)) return out({ ok: false }, 400);
    const [s, p] = await hmget(k, ["s" + i, "p" + i]);
    if (!seatOk(s, t)) return out({ ok: false }, 403);
    return out({ ok: true, p: p ? JSON.parse(p) : null });
  }
  if (await misses(request, false)) return out({ ok: false }, 429);
  const r = await hmget(k, ["n", ...I.map((i) => "s" + i)]);
  if (!r[0]) { await misses(request, true); return out({ ok: false }, 404); }
  const n = JSON.parse(r[0]) as string[];
  return out({ ok: true, n, u: n.map((_, i) => !!r[1 + i]) });
}

export async function POST(request: NextRequest) {
  if (!storeReady()) return out({ ok: false }, 503);
  const b = await body(request, 600);
  const i = int(b?.i, 0, MAX - 1);
  if (!b || !goodCode(b.k) || i === null) return out({ ok: false }, 400);
  if (b.a === "join") {
    if (await misses(request, false)) return out({ ok: false }, 429);
    const [n] = await hmget(b.k, ["n"]);
    if (!n) { await misses(request, true); return out({ ok: false }, 404); }
    if (i >= (JSON.parse(n) as string[]).length) return out({ ok: false }, 400);
    const t = newToken();
    return (await putNew(b.k, "s" + i, hash(t))) ? out({ ok: true, t }) : out({ ok: false }, 409);
  }
  if (!tok(b.t) || !seatOk((await hmget(b.k, ["s" + i]))[0], b.t)) return out({ ok: false }, 403);
  const q = int(b.q, 0, 1e9), v = int(b.v, 0, 20);
  if (q === null || v === null) return out({ ok: false }, 400);
  if (b.a === "ans") { await put(b.k, { ["a" + i]: JSON.stringify({ q, v }) }); return out({ ok: true }); }
  if (b.a === "mis") { await put(b.k, { ["m" + i]: JSON.stringify({ q, v }) }); return out({ ok: true }); }
  return out({ ok: false }, 400);
}
