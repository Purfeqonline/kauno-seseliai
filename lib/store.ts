/**
 * Maža nuolatinė saugykla telefonų prenumeratoms: Upstash Redis per REST (be paketų).
 * Vercel → Storage → Upstash for Redis → Connect: aplinkos kintamieji atsiranda patys
 * (KV_REST_API_URL + KV_REST_API_TOKEN arba UPSTASH_REDIS_REST_URL + UPSTASH_REDIS_REST_TOKEN).
 */
const URL_ = () => process.env.KV_REST_API_URL ?? process.env.UPSTASH_REDIS_REST_URL ?? "";
const TOKEN = () => process.env.KV_REST_API_TOKEN ?? process.env.UPSTASH_REDIS_REST_TOKEN ?? "";

export const storeReady = () => !!URL_() && !!TOKEN();

export async function cmd(args: (string | number)[]): Promise<unknown> {
  const r = await fetch(URL_(), {
    method: "POST",
    headers: { authorization: `Bearer ${TOKEN()}`, "content-type": "application/json" },
    body: JSON.stringify(args),
    cache: "no-store",
  });
  if (!r.ok) throw new Error(`Saugykla: HTTP ${r.status}`);
  return ((await r.json()) as { result: unknown }).result;
}

export const hset = (key: string, field: string, value: string) => cmd(["HSET", key, field, value]);
/** Skaitiklis, kuris pats išsitrina po `sec` sekundžių. Grąžina naują reikšmę (atominis – lygiagretūs bandymai jo neapeina). */
export async function count(key: string, sec: number): Promise<number> {
  const n = Number(await cmd(["INCR", key]));
  if (n === 1) await cmd(["EXPIRE", key, sec]);
  return n;
}
export const del = (key: string) => cmd(["DEL", key]);
export const decr = (key: string) => cmd(["DECR", key]);
export const hdel = (key: string, field: string) => cmd(["HDEL", key, field]);
export async function hgetall(key: string): Promise<Record<string, string>> {
  const a = ((await cmd(["HGETALL", key])) as string[]) ?? [];
  const o: Record<string, string> = {};
  for (let i = 0; i + 1 < a.length; i += 2) o[a[i]] = a[i + 1];
  return o;
}
