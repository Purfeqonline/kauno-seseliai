import { NextResponse } from "next/server";
import { allowed, clear } from "../../../lib/riba";
import { configuredPin, COOKIE, MAX_AGE, same, tokenFor } from "../../../lib/gate";

const wait = (ms: number) => new Promise((r) => setTimeout(r, ms));

export async function POST(request: Request) {
  const isJson = (request.headers.get("content-type") ?? "").includes("application/json");
  let pin = "";
  try {
    pin = isJson ? String((await request.json()).pin ?? "") : String((await request.formData()).get("pin") ?? "");
  } catch {}

  const real = configuredPin();
  if (!real) return NextResponse.json({ ok: false, reason: "nenustatytas" }, { status: 503 });

  if (!(await allowed(request))) {
    return isJson
      ? NextResponse.json({ ok: false, reason: "per daug" }, { status: 429, headers: { "retry-after": "900" } })
      : NextResponse.redirect(new URL("/?klaida=1", request.url), 303);
  }

  const ok = /^\d{1,12}$/.test(pin) && same(tokenFor(pin), tokenFor(real));
  if (!ok) {
    await wait(1200); // lėtina spėliojimą
    return isJson
      ? NextResponse.json({ ok: false }, { status: 401 })
      : NextResponse.redirect(new URL("/?klaida=1", request.url), 303);
  }

  await clear(request);
  const res = isJson ? NextResponse.json({ ok: true }) : NextResponse.redirect(new URL("/", request.url), 303);
  res.cookies.set(COOKIE, tokenFor(real), {
    httpOnly: true,
    secure: process.env.NODE_ENV === "production",
    sameSite: "lax",
    path: "/",
    maxAge: MAX_AGE,
  });
  res.headers.set("cache-control", "no-store");
  return res;
}
