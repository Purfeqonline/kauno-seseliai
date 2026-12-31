import { createHash } from "node:crypto";
import { cmd, count, decr, del, storeReady } from "./store";

/**
 * PIN bandymų riba: 8 iš vieno adreso per 15 min. ir 80 iš viso per valandą.
 * Skaičiuojama PRIEŠ tikrinant PIN, todėl daug užklausų vienu metu ribos neapeina.
 * Jau prisijungusių įrenginių (televizoriaus) riba neliečia – jie PIN nebeįvedinėja.
 */
const IP_MAX = 8, IP_SEC = 15 * 60, ALL_MAX = 80, ALL_SEC = 60 * 60;
const mem = new Map<string, { n: number; t: number }>(); // atsarga, jei saugykla neatsako

function local(key: string, sec: number): number {
  const now = Date.now(), o = mem.get(key);
  if (mem.size > 5000) mem.clear();
  if (!o || now > o.t) { mem.set(key, { n: 1, t: now + sec * 1000 }); return 1; }
  return ++o.n;
}

const keyOf = (request: Request) => {
  const ip = request.headers.get("x-real-ip") ?? request.headers.get("x-forwarded-for")?.split(",")[0].trim() ?? "?";
  return "ks:pin:" + createHash("sha256").update(ip).digest("base64url").slice(0, 16);
};

export async function allowed(request: Request): Promise<boolean> {
  const k = keyOf(request);
  const m = local(k, IP_SEC);
  if (m > IP_MAX) return false;
  if (!storeReady()) return local("ks:pin:visi", ALL_SEC) <= ALL_MAX;
  try {
    if ((await count(k, IP_SEC)) > IP_MAX) return false;
    return (await count("ks:pin:visi", ALL_SEC)) <= ALL_MAX;
  } catch { return true; } // saugykla neveikia – lieka vietinė riba ir uždelsimas
}

/** Teisingas PIN: šio adreso skaitiklis nunulinamas. */
export async function clear(request: Request): Promise<void> {
  const k = keyOf(request);
  mem.delete(k);
  if (storeReady()) try { await del(k); await decr("ks:pin:visi"); } catch { /* nesvarbu */ }
}

/** Kambario kodo spėliojimas telefonuose: 25 klaidingi kodai iš vieno adreso per 10 min. (visi svečiai dažnai tame pačiame „Wi-Fi“). */
export async function misses(request: Request, add: boolean): Promise<boolean> {
  const k = keyOf(request).replace("ks:pin:", "nm:klaida:"), now = Date.now(), o = mem.get(k);
  if (add) {
    local(k, 600);
    if (storeReady()) try { await count(k, 600); } catch { /* lieka vietinė riba */ }
    return false;
  }
  if (o && now < o.t && o.n >= 25) return true;
  if (!storeReady()) return false;
  try { return Number((await cmd(["GET", k])) ?? 0) >= 25; } catch { return false; }
}
