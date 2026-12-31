import { createHash, randomBytes, randomInt } from "node:crypto";
import { same } from "./gate";
import { cmd } from "./store";

/**
 * „Mandarinų mafijos“ kambarys telefonams: vienas Redis hash „nm:KODAS“, išsitrina po 16 val.
 * Laukai: n – vardai (JSON), p0…p7 – ką mato kiekvienas telefonas, s0…s7 – telefono rakto maiša, a0…a7 – atsakymas, m0…m7 – misijos žyma.
 * Telefonas gauna TIK savo lauką, todėl kitų vaidmenų jame nėra net pažiūrėjus į tinklo užklausas.
 */
const ABC = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
export const TTL = 16 * 3600;
export const MAX = 8;
export const key = (k: string) => `nm:${k}`;
export const goodCode = (k: unknown): k is string => typeof k === "string" && /^[A-Z2-9]{6}$/.test(k);
export const newCode = () => Array.from({ length: 6 }, () => ABC[randomInt(ABC.length)]).join("");
export const newToken = () => randomBytes(18).toString("base64url");
export const hash = (t: string) => createHash("sha256").update("nm|" + t).digest("base64url");
export const seatOk = (stored: unknown, token: string) => typeof stored === "string" && !!stored && same(stored, hash(token));
export const int = (v: unknown, lo: number, hi: number): number | null => (Number.isInteger(v) && (v as number) >= lo && (v as number) <= hi ? (v as number) : null);

export const hmget = (k: string, f: string[]) => cmd(["HMGET", key(k), ...f]) as Promise<(string | null)[]>;
export const put = (k: string, o: Record<string, string>) => cmd(["HSET", key(k), ...Object.entries(o).flat()]);
export const putNew = async (k: string, f: string, v: string) => Number(await cmd(["HSETNX", key(k), f, v])) === 1;
export const drop = (k: string, ...f: string[]) => cmd(["HDEL", key(k), ...f]);
export const keep = (k: string) => cmd(["EXPIRE", key(k), TTL]);

/** Užklausos kūnas su dydžio riba. */
export async function body(request: Request, max: number): Promise<Record<string, unknown> | null> {
  const t = await request.text();
  if (t.length > max) return null;
  try { const o = JSON.parse(t); return o && typeof o === "object" && !Array.isArray(o) ? o : null; } catch { return null; }
}
