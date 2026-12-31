# Privatus projektas

Namų žaidimas, pasiekiamas tik su PIN kodu. Diegiama per Vercel (Next.js – tik PIN apsauga, pats žaidimas statinis).

**Įspėjimas:** neatidarinėk `bylos.pak` ir `tools/prompts/` turinio – ten scenarijai su atsakymais.

## Diegimas (Vercel)

1. Vercel → Add New → Project → importuok šią repozitoriją (Framework: Next.js, nustatymų keisti nereikia).
2. Settings → Environment Variables: `GAME_PIN` = 6–8 skaitmenų kodas (pakeitus – Redeploy; visi įrenginiai turės įvesti iš naujo).
3. Settings → Domains: pridėk `d.pivor.lt`, o Hostinger DNS zonoje sukurk Vercel nurodytą CNAME įrašą `d`.

Be `GAME_PIN` svetainė lieka visiškai užrakinta.

## Kaip veikia apsauga

`proxy.ts` tikrina kiekvieną užklausą serveryje: be teisingo PIN slapuko neatiduodamas joks failas
(nei puslapis, nei paveikslėliai, nei bylų duomenys) – tik PIN įvedimo langas. Neteisingas bandymas
pristabdomas 1,2 s; riba – 8 bandymai iš vieno adreso per 15 min. ir 80 iš viso per valandą (`lib/riba.ts`). Slapukas galioja metus, todėl televizoriuje PIN reikia įvesti kartą.

## Kūrimas

```bash
npm install
npm run bylos:unpack   # išpakuoja scenarijus redagavimui (git'e ignoruojami)
npm run validate       # ar visas bylas įmanoma išspręsti
npm run bylos:pack     # po pakeitimų – užkoduoja atgal į bylos.pak
GAME_PIN=123456 npm run dev
npm run pdf            # spausdinami dokumentai -> out/ (reikia Playwright ir išpakuotų bylų)
```

- `zaidimas/` – žaidimo šaltinis (variklis, dizainas, šriftai, paveikslėliai; `img/print` – spausdinimui).
- `tools/build.js` – sudeda žaidimą į `public/` su užkoduotomis bylomis (vyksta per `npm run build`).
- `tools/gen*.py` – paveikslėlių generavimas per Runware (`RUNWARE_API_KEY` tik aplinkos kintamajame).
- `tools/genaudio.py`, `tools/genvoice.py` – muzika, garsai ir balso įrašai per Runware; `tools/mkvideo.py` – telefonų vaizdo įrašai į `zaidimas/media/`.
- `zaidimas/qr.js` – QR kodų generatorius; `zaidimas/m/` – telefono puslapis skaitmeniniams įkalčiams (`/m?k=...`, saugomas tuo pačiu PIN).

## Vaizdų raiška ir žemėlapis
- `tools/pikseliai/` – pikseliniai originalai (scenos 688×384, portretai 442×592, žmonės, daiktų pakeitimai). `zaidimas/img/{s,z,o,pc}` iš jų padaro `python3 tools/raiska.py s|z|o|pc` (scenos 960×540, portretai 700×938). Keičiant vaizdą – keisti originalą, tada paleisti `raiska.py`.
- Žemėlapis – visas Kaunas su vietų vaizdų kortelėmis (`vMiestas`; vaizdus ir vietas sugeneruoja `tools/miestas.py`), iš jo – miesto dalys iš arti (`vDalis`; durų vietos `dalys` faile assets.js). Senasis atlasas su lapais – `tools/dev/atlasas/`.
- Vietos atsiranda tik sužinojus apie jas: vietos laukai `when` (sąlyga) ir `kodel` (paaiškinimas pranešime ir lentelėje).
- Fono garsai be pasikartojančių stuksenimų: `tools/fonai.py`; patikra – `tools/dev/test/fonas.py`.
- Testai: `tools/dev/test/zemelapis.py`, `garsai.py`, `zmones.py`, `isvyksta.py`, `robotas.py`.

## Mandarinų mafija (/nm) ir svečių telefonai (/t)
Atskiras naujametinis žaidimas, su bylomis nesusijęs. Telefonai nebūtini. Televizorius sukuria kambarį (`app/api/nm/tv`, už PIN), svečiai prisijungia be PIN su kambario kodu (`app/api/nm/tel`) ir gauna tik savo ekraną. Reikia Upstash saugyklos.
