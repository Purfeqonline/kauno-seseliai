#!/usr/bin/env python3
"""Fono pašalinimas per Runware (imageBackgroundRemoval). Naudojimas: genrmbg.py modelis išvesties_aplankas failas.png ...
Raktas – tik RUNWARE_API_KEY aplinkos kintamajame. Išlaidos rašomos į ledger.json, CAP – kaip gen.py."""
import sys, os, json, uuid, base64
from concurrent.futures import ThreadPoolExecutor
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import gen, genaudio as GA

def rmbg(model, src, out):
    if gen.spent() > gen.CAP: print('CAP reached'); return False
    t = {'taskType': 'imageBackgroundRemoval', 'taskUUID': str(uuid.uuid4()), 'model': model, 'outputType': 'base64Data', 'outputFormat': 'PNG', 'includeCost': True,
         'inputImage': 'data:image/png;base64,' + base64.b64encode(open(src, 'rb').read()).decode()}
    for a in range(3):
        try: d = GA.post([t])
        except Exception as e: print('exc', src, str(e)[:120]); continue
        if d.get('errors'): print('ERR', src, json.dumps(d['errors'])[:300]); return False
        r = d['data'][0]; b = r.get('imageBase64Data') or next((r[k] for k in r if 'ase64' in k), None)
        if not b: print('no data', src, str(r)[:200]); return False
        open(out, 'wb').write(base64.b64decode(b))
        gen.log({'out': out, 'model': model, 'cost': float(r.get('cost') or 0)})
        print('OK', os.path.basename(out), r.get('cost')); return True
    return False

if __name__ == '__main__':
    model, outdir = sys.argv[1], sys.argv[2]; os.makedirs(outdir, exist_ok=True)
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda f: rmbg(model, f, os.path.join(outdir, os.path.basename(f))), sys.argv[3:]))
    print('total', round(gen.spent(), 3))
