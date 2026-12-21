import { NextResponse, type NextRequest } from "next/server";
import { hdel, hgetall, hset, storeReady } from "../../../lib/store";

/**
 * Atsarginė žaidimo progreso kopija (PIN saugo proxy.ts).
 *  GET            → { items: [{ dev, ts, prog, label, info }] } – kopijų sąrašas be duomenų
 *  GET ?dev=…     → { data } – viena kopija
 *  POST { dev, prog, label, data } → įrašo šio įrenginio kopiją
 * Jei naujas progresas staiga daug mažesnis (pvz., pradėta iš naujo), ankstesnė kopija paliekama kaip „<dev>:senas“.
 */
const KEY = "ks:progresas";
type Item = { ts: number; prog: number; label: string; info: string; data: unknown };
const nostore = { headers: { "cache-control": "no-store" } };

export async function GET(request: NextRequest) {
  if (!storeReady()) return NextResponse.json({ ok: false }, { status: 503, ...nostore });
  const all = await hgetall(KEY);
  const dev = request.nextUrl.searchParams.get("dev");
  if (dev) {
    if (!all[dev]) return NextResponse.json({ ok: false }, { status: 404, ...nostore });
    return NextResponse.json({ data: (JSON.parse(all[dev]) as Item).data }, nostore);
  }
  const items = Object.entries(all).map(([d, raw]) => { const x = JSON.parse(raw) as Item; return { dev: d, ts: x.ts, prog: x.prog, label: x.label, info: x.info }; });
  return NextResponse.json({ ok: true, items }, nostore);
}

export async function POST(request: NextRequest) {
  const raw = await request.text();
  if (raw.length > 900_000) return NextResponse.json({ ok: false }, { status: 413 });
  let b: Record<string, unknown>;
  try { b = JSON.parse(raw) as Record<string, unknown>; } catch { return NextResponse.json({ ok: false }, { status: 400 }); }
  const dev = String(b.dev ?? ""), data = b.data as { cases?: Record<string, unknown>; solved?: Record<string, unknown> } | undefined;
  if (!/^[a-z0-9]{4,16}$/.test(dev) || !data || typeof data !== "object" || typeof data.cases !== "object") return NextResponse.json({ ok: false }, { status: 400 });
  if (!storeReady()) return NextResponse.json({ ok: false }, { status: 503 });
  const prog = Number(b.prog) || 0;
  const solved = Object.keys(data.solved ?? {}).length;
  const item: Item = { ts: Date.now(), prog, label: String(b.label ?? "").slice(0, 30), info: `išspręsta bylų: ${solved}`, data };
  const all = await hgetall(KEY);
  const old = all[dev] ? (JSON.parse(all[dev]) as Item) : null;
  if (old && old.prog > 20 && prog < old.prog * 0.6) await hset(KEY, `${dev}:senas`, all[dev]);
  await hset(KEY, dev, JSON.stringify(item));
  // ne daugiau kaip 8 kopijos: seniausios ištrinamos
  const rest = Object.entries(all).filter(([d]) => d !== dev).map(([d, r]) => [d, (JSON.parse(r) as Item).ts] as const).sort((x, y) => y[1] - x[1]);
  for (const [d] of rest.slice(7)) await hdel(KEY, d);
  return NextResponse.json({ ok: true, ts: item.ts });
}
