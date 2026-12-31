import type { NextConfig } from "next";

const config: NextConfig = {
  poweredByHeader: false,
  async rewrites() {
    // Žaidimas – statinis public/index.html
    return { beforeFiles: [{ source: "/", destination: "/index.html" }, { source: "/m", destination: "/m/index.html" }, { source: "/nm", destination: "/nm/index.html" }, { source: "/t", destination: "/t/index.html" }, { source: "/telefonas", destination: "/telefonas/index.html" }, { source: "/telefonas/", destination: "/telefonas/index.html" }] };
  },
  async headers() {
    return [
      {
        source: "/:path*",
        headers: [
          { key: "X-Robots-Tag", value: "noindex, nofollow, noarchive, nosnippet" },
          { key: "Referrer-Policy", value: "no-referrer" },
          { key: "X-Content-Type-Options", value: "nosniff" },
          { key: "Permissions-Policy", value: "camera=(), microphone=(), geolocation=(), payment=(), usb=()" },
          { key: "X-Frame-Options", value: "SAMEORIGIN" },
          { key: "Content-Security-Policy", value: "frame-ancestors 'self'" },
        ],
      },
      { source: "/nm", headers: [{ key: "Cache-Control", value: "private, no-cache" }] },
      { source: "/t", headers: [{ key: "Cache-Control", value: "no-cache" }] },
      { source: "/sw.js", headers: [{ key: "Cache-Control", value: "no-cache" }, { key: "Service-Worker-Allowed", value: "/" }] },
    ];
  },
};

export default config;
