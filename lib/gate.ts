import { createHmac, timingSafeEqual } from "node:crypto";

/** Slapukas, kurį gauna įrenginys, įvedęs teisingą PIN. */
export const COOKIE = "ks_raktas";
export const MAX_AGE = 60 * 60 * 24 * 365; // metai – televizoriuje PIN reikės įvesti tik kartą

/** PIN laikomas tik Vercel aplinkos kintamajame GAME_PIN (4–12 skaitmenų). */
export function configuredPin(): string | null {
  const pin = process.env.GAME_PIN?.trim();
  return pin && /^\d{4,12}$/.test(pin) ? pin : null;
}

/**
 * Slapto rakto dalis, kurios nėra repozitorijoje. Be jos slapuką būtų galima atspėti perrenkant PIN kodus
 * (formulė vieša), apeinant PIN bandymų ribą. Atskiro nustatymo nereikia: jei GAME_SECRET nėra, imamas saugyklos raktas.
 */
const secret = () => process.env.GAME_SECRET || process.env.KV_REST_API_TOKEN || process.env.UPSTASH_REDIS_REST_TOKEN || "";

/** Slapuko reikšmė gaunama iš PIN ir slapto rakto – pakeitus bet kurį, visi įrenginiai turės PIN įvesti iš naujo. */
export function tokenFor(pin: string): string {
  return createHmac("sha256", `kauno-seseliai|${secret()}`).update(pin).digest("base64url");
}

export function same(a: string, b: string): boolean {
  const x = Buffer.from(a), y = Buffer.from(b);
  return x.length === y.length && timingSafeEqual(x, y);
}

export function hasAccess(cookie: string | undefined): boolean {
  const pin = configuredPin();
  return !!pin && !!cookie && same(cookie, tokenFor(pin));
}
