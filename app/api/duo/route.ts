import { NextResponse, type NextRequest } from "next/server";
import { hgetall, hset, storeReady } from "../../../lib/store";

/**
 * Pastabos telefone (PIN saugo proxy.ts): televizorius įrašo dabartinės scenos pastebėjimus, telefonas juos pasiima.
 * POST { t, r, s, k }  ·  GET ?v=a → { ts, t, r, x, y } (vienas telefonas – abi pastabos)  ·  GET ?v=s|k → { ts, t, r, x } (du telefonai)
 */
const KEY = "ks:duo";
const cut = (v: unknown, n: number) => String(v ?? "").slice(0, n);

export async function GET(request: NextRequest) {
  const h = { headers: { "cache-control": "no-store" } };
  if (!storeReady()) return NextResponse.json({ ok: false }, { status: 503, ...h });
  const q = request.nextUrl.searchParams.get("v");
  const v = q === "k" ? "k" : "s";
  const raw = (await hgetall(KEY)).now;
  if (!raw) return NextResponse.json({ ts: 0 }, h);
  const d = JSON.parse(raw) as Record<string, string | number>;
  return NextResponse.json({ ts: d.ts, t: d.t, r: d.r, x: d[v], ...(q === "a" ? { y: d.k } : {}) }, h);
}

export async function POST(request: NextRequest) {
  let b: Record<string, unknown> = {};
  try { b = (await request.json()) as Record<string, unknown>; } catch { return NextResponse.json({ ok: false }, { status: 400 }); }
  if (!storeReady()) return NextResponse.json({ ok: false }, { status: 503 });
  await hset(KEY, "now", JSON.stringify({ ts: Date.now(), t: cut(b.t, 80), r: cut(b.r, 20), s: cut(b.s, 240), k: cut(b.k, 240) }));
  return NextResponse.json({ ok: true });
}
