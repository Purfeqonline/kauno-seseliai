import { createECDH, createHmac, createCipheriv, createPrivateKey, randomBytes, sign, createHash } from "node:crypto";

/**
 * Web Push be papildomų paketų: VAPID (RFC 8292) + turinio šifravimas aes128gcm (RFC 8291).
 * VAPID raktas išvedamas iš GAME_SECRET (arba GAME_PIN), todėl atskirų raktų Vercel'yje nustatinėti nereikia.
 */
const b64u = (b: Buffer) => b.toString("base64url");
const hmac = (key: Buffer, data: Buffer) => createHmac("sha256", key).update(data).digest();

function vapidKeys() {
  const seed = `${process.env.VAPID_SEED ?? process.env.GAME_SECRET ?? ""}|${process.env.GAME_PIN ?? ""}|kauno-seseliai-vapid`;
  const d = createHash("sha256").update(seed).digest();
  const ecdh = createECDH("prime256v1");
  ecdh.setPrivateKey(d);
  const pub = ecdh.getPublicKey(); // 65 baitai, nesuspausta forma
  const jwk = { kty: "EC", crv: "P-256", d: b64u(d), x: b64u(pub.subarray(1, 33)), y: b64u(pub.subarray(33, 65)) };
  return { pub, key: createPrivateKey({ key: jwk, format: "jwk" }) };
}

export function vapidPublicKey(): string {
  return b64u(vapidKeys().pub);
}

function vapidAuth(endpoint: string): string {
  const { pub, key } = vapidKeys();
  const aud = new URL(endpoint).origin;
  const head = b64u(Buffer.from(JSON.stringify({ typ: "JWT", alg: "ES256" })));
  const body = b64u(Buffer.from(JSON.stringify({ aud, exp: Math.floor(Date.now() / 1000) + 12 * 3600, sub: "mailto:noreply@pivor.lt" })));
  const sig = sign("sha256", Buffer.from(`${head}.${body}`), { key, dsaEncoding: "ieee-p1363" });
  return `vapid t=${head}.${body}.${b64u(sig)}, k=${b64u(pub)}`;
}

export type Sub = { endpoint: string; keys: { p256dh: string; auth: string } };

/** Užšifruoja pranešimo turinį gavėjui (aes128gcm). Grąžina visą HTTP kūną. */
export function encrypt(sub: Sub, payload: Buffer, salt = randomBytes(16), eph = createECDH("prime256v1")): Buffer {
  const ua = Buffer.from(sub.keys.p256dh, "base64url");
  const auth = Buffer.from(sub.keys.auth, "base64url");
  if (!eph.getPublicKey) throw new Error("ECDH");
  try { eph.getPrivateKey(); } catch { eph.generateKeys(); }
  const as = eph.getPublicKey();
  const secret = eph.computeSecret(ua);
  const prkKey = hmac(auth, secret);
  const ikm = hmac(prkKey, Buffer.concat([Buffer.from("WebPush: info\0"), ua, as, Buffer.from([1])]));
  const prk = hmac(salt, ikm);
  const cek = hmac(prk, Buffer.concat([Buffer.from("Content-Encoding: aes128gcm\0"), Buffer.from([1])])).subarray(0, 16);
  const nonce = hmac(prk, Buffer.concat([Buffer.from("Content-Encoding: nonce\0"), Buffer.from([1])])).subarray(0, 12);
  const c = createCipheriv("aes-128-gcm", cek, nonce);
  const ct = Buffer.concat([c.update(Buffer.concat([payload, Buffer.from([2])])), c.final(), c.getAuthTag()]);
  const rs = Buffer.alloc(4); rs.writeUInt32BE(4096);
  return Buffer.concat([salt, rs, Buffer.from([as.length]), as, ct]);
}

/** Išsiunčia vieną pranešimą. Grąžina HTTP būseną (404/410 – prenumerata nebegalioja). */
export async function sendPush(sub: Sub, data: object): Promise<number> {
  const body = encrypt(sub, Buffer.from(JSON.stringify(data)));
  const r = await fetch(sub.endpoint, {
    method: "POST",
    headers: {
      authorization: vapidAuth(sub.endpoint),
      "content-encoding": "aes128gcm",
      "content-type": "application/octet-stream",
      ttl: "86400",
      urgency: "high",
    },
    body: new Uint8Array(body),
  });
  return r.status;
}
