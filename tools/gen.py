#!/usr/bin/env python3
"""Runware image generation with a hard spending cap. Usage: gen.py out.png model WxH "prompt" [ref1.png ...]"""
import sys, json, uuid, base64, subprocess, os, time
CAP = float(os.environ.get('CAP', '12.0'))
LEDGER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ledger.json')
KEY = os.environ.get('RUNWARE_API_KEY', '')  # raktas tik aplinkos kintamajame, niekada faile
def spent():
    try: return sum(x['cost'] for x in json.load(open(LEDGER)))
    except Exception: return 0.0
import fcntl, threading
_LK = threading.Lock()
def log(entry):
    # užrakinta ir atominė: lygiagretūs procesai / gijos nebeištrina istorijos
    with _LK, open(LEDGER + '.lock', 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        try: L = json.load(open(LEDGER))
        except FileNotFoundError: L = []
        L.append(entry)
        tmp = LEDGER + '.tmp'; json.dump(L, open(tmp, 'w'), indent=1); os.replace(tmp, LEDGER)
def gen(out, model, size, prompt, refs=(), retries=2):
    if spent() > CAP: sys.exit(f'CAP reached: {spent():.3f} > {CAP}')
    w, h = map(int, size.split('x'))
    task = {"taskType": "imageInference", "taskUUID": str(uuid.uuid4()), "model": model, "positivePrompt": prompt,
            "width": w, "height": h, "outputType": "base64Data", "outputFormat": "PNG", "numberResults": 1, "includeCost": True}
    if refs:
        task["inputs"] = {"referenceImages": ["data:image/png;base64," + base64.b64encode(open(r, 'rb').read()).decode() for r in refs]}
    body = json.dumps([task])
    for a in range(retries + 1):
        p = subprocess.run(['curl', '-s', '-m', '240', '-X', 'POST', 'https://api.runware.ai/v1', '-H', 'Authorization: Bearer ' + KEY,
                            '-H', 'Content-Type: application/json', '--data-binary', '@-'], input=body.encode(), capture_output=True)
        try: d = json.loads(p.stdout)
        except Exception: print('bad response', p.stdout[:300], p.stderr[:300]); time.sleep(3); continue
        if d.get('errors'): print('ERR', json.dumps(d['errors'])[:600]); time.sleep(3); continue
        r = d['data'][0]
        open(out, 'wb').write(base64.b64decode(r['imageBase64Data']))
        c = float(r.get('cost') or 0); log({'out': out, 'model': model, 'cost': c, 't': time.time()})
        print(f'OK {out} cost={c:.4f} total={spent():.3f}')
        return True
    return False
if __name__ == '__main__':
    out, model, size, prompt = sys.argv[1:5]
    ok = gen(out, model, size, prompt, sys.argv[5:])
    sys.exit(0 if ok else 1)
