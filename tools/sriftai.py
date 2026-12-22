#!/usr/bin/env python3
"""Šriftai žaidimui: latin + latin-ext suliejami į vieną failą (kitaip Chrome „ū“ brūkšnelį piešia iš kito failo ir jis nuslysta),
meniu šriftas – „Jersey 15“ (OFL), padidintas, kad tiktų senieji dydžiai. Spausdinimas lieka su senaisiais failais (fonts-spauda.css)."""
import os, sys, tempfile
from fontTools.ttLib import TTFont
from fontTools import merge
Z = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/zaidimas/fonts/'; J = sys.argv[1] if len(sys.argv) > 1 else None
L = [('Courier Prime', 'courier-prime', 400, 'normal'), ('Courier Prime', 'courier-prime', 700, 'normal'), ('Playfair Display', 'playfair-display', 700, 'normal'), ('Playfair Display', 'playfair-display', 900, 'normal'), ('Playfair Display', 'playfair-display', 400, 'italic'),
     ('IBM Plex Sans', 'ibm-plex-sans', 400, 'normal'), ('IBM Plex Sans', 'ibm-plex-sans', 600, 'normal'), ('IBM Plex Sans', 'ibm-plex-sans', 700, 'normal'), ('Caveat', 'caveat', 500, 'normal'), ('Caveat', 'caveat', 700, 'normal')]
def join(a, b, out, scale=1):
    fs = []
    for i, p in enumerate((a, b)):
        f = TTFont(p); f.flavor = None
        for t in ('DSIG', 'STAT', 'meta', 'gasp', 'BASE') + (('GSUB',) if i else ()):
            if t in f: del f[t]
        q = tempfile.mktemp('.ttf'); f.save(q); fs.append(q)
    m = merge.Merger().merge(fs)
    if scale != 1:
        u = m['head'].unitsPerEm; m['head'].unitsPerEm = round(u / scale); h, o = m['hhea'], m['OS/2']
        for x, k in ((h, 'ascent'), (h, 'descent'), (o, 'sTypoAscender'), (o, 'sTypoDescender'), (o, 'usWinAscent'), (o, 'usWinDescent')): setattr(x, k, round(getattr(x, k) / scale))
    m.flavor = 'woff2'; m.save(out); c = m.getBestCmap(); miss = [x for x in 'ąčęėįšųūžĄČĘĖĮŠŲŪŽ„“–°·…' if ord(x) not in c]; print(os.path.basename(out), os.path.getsize(out) // 1000, 'KB', 'trūksta:', miss)
css = ['/* Sugeneruota: tools/sriftai.py – po vieną failą šriftui, kad lietuviškos raidės (ypač „ū“) būtų piešiamos teisingai */']
for fam, s, w, st in L:
    o = f'{s}-{w}{"i" if st == "italic" else ""}.woff2'; join(f'{Z}{s}-latin-{w}-{st}.woff2', f'{Z}{s}-latin-ext-{w}-{st}.woff2', Z + o); css.append(f"@font-face{{font-family:'{fam}';font-style:{st};font-weight:{w};font-display:swap;src:url(fonts/{o}) format('woff2')}}")
join(f'{J}/files/jersey-15-latin-400-normal.woff2', f'{J}/files/jersey-15-latin-ext-400-normal.woff2', Z + 'jersey-15.woff2', 1.28)
css.append("@font-face{font-family:'Kauno pikselis';font-style:normal;font-weight:400 900;font-display:swap;src:url(fonts/jersey-15.woff2) format('woff2')}")
open(Z + '../fonts.css', 'w').write('\n'.join(css) + '\n')
