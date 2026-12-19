import { NextResponse, type NextRequest } from "next/server";

/**
 * Žaidimo klaidų žurnalas. Kelias saugomas PIN (proxy.ts), todėl rašyti gali tik žaidėjai.
 * Įrašai patenka į Vercel „Logs“ su žyme [KS-KLAIDA] – juos galima peržiūrėti projekto žurnale.
 */
export async function POST(request: NextRequest) {
  let body: unknown = null;
  try {
    body = await request.json();
  } catch {
    return new NextResponse(null, { status: 400 });
  }
  const b = (body ?? {}) as Record<string, unknown>;
  const cut = (v: unknown, n: number) => String(v ?? "").slice(0, n);
  console.warn(
    "[KS-KLAIDA]",
    JSON.stringify({
      m: cut(b.m, 300),
      ekranas: cut(b.s, 60),
      byla: cut(b.c, 20),
      versija: cut(b.v, 20),
      ua: cut(request.headers.get("user-agent"), 160),
    }),
  );
  return new NextResponse(null, { status: 204 });
}
