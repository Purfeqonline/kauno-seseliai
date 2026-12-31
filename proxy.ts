import { NextResponse, type NextRequest } from "next/server";
import { configuredPin, COOKIE, hasAccess } from "./lib/gate";
import { pinPage } from "./lib/pin-page";

/**
 * Visa svetainė (žaidimas, paveikslėliai, bylų duomenys) atiduodama tik su teisingu PIN slapuku.
 * Be jo – tik PIN įvedimo puslapis. Proxy veikia serveryje prieš bet kurį failą, todėl
 * nuorodos į paveikslėlius ar data.js be PIN taip pat neveikia.
 */
const OPEN = (p: string) =>
  p === "/api/pin" || p === "/robots.txt" || p.startsWith("/fonts/pixelify-sans-") ||
  p === "/t" || p.startsWith("/t/") || p === "/api/nm/tel" || // svečių telefonai: reikia kambario kodo (app/api/nm/tel)
  p === "/sw.js" || p === "/manifest.webmanifest" || p.startsWith("/img/app/");

export function proxy(request: NextRequest) {
  const { pathname } = request.nextUrl;
  if (OPEN(pathname) || hasAccess(request.cookies.get(COOKIE)?.value)) return NextResponse.next();

  const headers = {
    "cache-control": "no-store",
    "x-robots-tag": "noindex, nofollow, noarchive, nosnippet",
  };
  const wantsPage =
    pathname === "/" || pathname.endsWith(".html") || (request.headers.get("accept") ?? "").includes("text/html");
  if (!wantsPage) return new NextResponse("Nėra prieigos.", { status: 401, headers });

  const error = request.nextUrl.searchParams.get("klaida") === "1";
  return new NextResponse(pinPage({ configured: !!configuredPin(), error }), {
    status: 401,
    headers: { ...headers, "content-type": "text/html; charset=utf-8" },
  });
}
