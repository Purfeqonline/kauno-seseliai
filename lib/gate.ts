import { createHash, timingSafeEqual } from "node:crypto";

/** Slapukas, kurį gauna įrenginys, įvedęs teisingą PIN. */
export const COOKIE = "ks_raktas";
export const MAX_AGE = 60 * 60 * 24 * 365; // metai – televizoriuje PIN reikės įvesti tik kartą

/** PIN laikomas tik Vercel aplinkos kintamajame GAME_PIN (4–12 skaitmenų). */
export function configuredPin(): string | null {
  const pin = process.env.GAME_PIN?.trim();
  return pin && /^\d{4,12}$/.test(pin) ? pin : null;
}

/** Slapuko reikšmė gaunama iš PIN – pakeitus PIN, visi įrenginiai turės jį įvesti iš naujo. */
export function tokenFor(pin: string): string {
  return createHash("sha256")
    .update(`kauno-seseliai|${pin}|${process.env.GAME_SECRET ?? ""}`)
    .digest("base64url");
}

export function same(a: string, b: string): boolean {
  const x = Buffer.from(a), y = Buffer.from(b);
  return x.length === y.length && timingSafeEqual(x, y);
}

export function hasAccess(cookie: string | undefined): boolean {
  const pin = configuredPin();
  return !!pin && !!cookie && same(cookie, tokenFor(pin));
}
