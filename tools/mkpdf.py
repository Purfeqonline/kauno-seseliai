# PDF dokumentai spausdinimui (reikia: pip install playwright && playwright install chromium; ir išpakuotų bylų).
from playwright.sync_api import sync_playwright
import sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
outdir = os.path.join(ROOT, 'out'); thumbs = os.path.join(outdir, 'puslapiai'); os.makedirs(thumbs, exist_ok=True); os.makedirs(outdir, exist_ok=True)
parts = sys.argv[1:] or ['setup', 'c0', 'c1', 'c2', 'c3', 'c4', 'cut']
names = {'setup': 'KaunoSeseliai_Paruosimas.pdf', 'c0': 'KaunoSeseliai_Byla0_Bandomoji.pdf', 'c1': 'KaunoSeseliai_Byla1.pdf', 'c2': 'KaunoSeseliai_Byla2.pdf', 'c3': 'KaunoSeseliai_Byla3.pdf', 'c4': 'KaunoSeseliai_Byla4.pdf', 'cut': 'KaunoSeseliai_Karpymui_Bylos2-4.pdf'}
def split(part, pdf, envs):
    """Kiekvienam vokui – atskiras PDF (out/spausdinimui/BylaN/), kad spausdinant nereikėtų žiūrėti į lapus."""
    from pypdf import PdfReader, PdfWriter
    if None in envs: print('  ! lapai be voko:', [i + 1 for i, e in enumerate(envs) if e is None]); return
    r = PdfReader(pdf); assert len(r.pages) == len(envs), (len(r.pages), len(envs))
    folder = names[part].replace('KaunoSeseliai_', '').replace('.pdf', '').replace('_Bandomoji', '')
    d = os.path.join(outdir, 'spausdinimui', folder); os.makedirs(d, exist_ok=True)
    for f in os.listdir(d): os.remove(os.path.join(d, f))
    order = list(dict.fromkeys(envs))
    for k, e in enumerate(order, 1):
        w = PdfWriter(); idx = [i for i, x in enumerate(envs) if x == e]
        for i in idx: w.add_page(r.pages[i])
        w.add_metadata({'/Title': f'Vokas {e}'})
        w.write(os.path.join(d, f'{folder}_Vokas_{e}_{len(idx)}_lap.pdf'))
    print('  vokai:', ', '.join(f'{e} ({envs.count(e)})' for e in order))

with sync_playwright() as p:
    b = p.chromium.launch(args=['--allow-file-access-from-files'])
    pg = b.new_page(viewport={'width': 900, 'height': 1200})
    for part in parts:
        pg.goto(f'file://{ROOT}/zaidimas/print.html?part={part}')
        pg.evaluate('window.__ready')
        pg.wait_for_timeout(500)
        n = pg.evaluate("document.querySelectorAll('.page').length")
        # overflow check: content taller than page
        over = pg.evaluate("""[...document.querySelectorAll('.page')].map((p,i)=>{const r=p.getBoundingClientRect(); let mx=0; p.querySelectorAll('*').forEach(el=>{if(el.closest('.sv')||el.closest('.df'))return; const b=el.getBoundingClientRect(); if(b.height>0) mx=Math.max(mx,b.bottom-r.top)}); return mx>1123-26?[i+1,Math.round(mx)]:null}).filter(Boolean)""")
        envs = pg.evaluate(r"""[...document.querySelectorAll('.page')].map(p=>{const f=p.querySelector('.df'); const m=f&&f.textContent.match(/(Vokas|Vokelis)\s+(\S+)\s+·\s+(lapas|viršelis)/i); if(!m) return null; if(/vokelis/i.test(m[1])){ for(const c of GAME.cases){ const e=c.envelopes.find(x=>x.id===m[2]); if(e&&e.in) return e.in; } } return m[2];})""")
        pg.emulate_media(media='print')  # ankstesnės dalies 'screen' režimas kitaip patamsintų PDF
        pg.pdf(path=f'{outdir}/{names[part]}', format='A4', print_background=True, margin={'top': '0', 'bottom': '0', 'left': '0', 'right': '0'})
        # thumbnails
        pg.set_viewport_size({'width': 794, 'height': 1123})
        pg.emulate_media(media='print')
        shots = []
        for i in range(n):
            el = pg.query_selector_all('.page')[i]
            path = f'{thumbs}/{part}_{i+1:02d}.png'; el.screenshot(path=path); shots.append(path)
        pg.emulate_media(media='screen')
        print(part, 'pages', n, 'overflow', over)
        if part not in ('setup', 'cut'): split(part, f'{outdir}/{names[part]}', envs)
    b.close()
