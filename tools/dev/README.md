# Pagalbiniai įrankiai (kūrimui, ne žaidimui)

- `fg/` – priekinio plano kaukės (grid.py – pikselių tinklelis, mk.py – kaukė iš daugiakampių → zaidimas/img/fg/*.png)
- `audit/` – vokų auditas (ar lapai duoda naujos informacijos ir neatkeliauja per vėlai): `node audit/audit.js [c1]`
- `asr/` – balsų patikra atpažinimu (Whisper turbo ONNX; modelis: sherpa-onnx-whisper-turbo iš github.com/k2-fsa/sherpa-onnx releases)
- `test/` – naršyklės testai (Playwright + Chrome): scenų nuotraukos (t_aud.py), žemėlapis (t_map.py) ir kt. Paleidžiama su `python3 -m http.server 8766 -d public`
- `assets/` – žemėlapio geometrija (map2: Kauno seniūnijos iš seporaitis/lt-geojson), sprite'ų žalio fono šalinimas (sprites/key.py), mirksėjimo kompozicija (blink/)

Generavimo žaliava ir užklausų skriptai – šakoje `zaliava` (ne main).
