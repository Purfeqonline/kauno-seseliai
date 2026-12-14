#!/usr/bin/env python3
# like gen.py but uses resolution tier (needs reference images): genr.py out model RES "prompt" ref...
import sys, os, json, uuid, base64, subprocess, time
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prompts')]
import gen
def genr(out, model, res, prompt, refs, retries=2):
    if gen.spent() > gen.CAP: sys.exit('CAP reached')
    task = {"taskType": "imageInference", "taskUUID": str(uuid.uuid4()), "model": model, "positivePrompt": prompt, "resolution": res,
            "outputType": "base64Data", "outputFormat": "PNG", "numberResults": 1, "includeCost": True,
            "inputs": {"referenceImages": ["data:image/png;base64," + base64.b64encode(open(r, 'rb').read()).decode() for r in refs]}}
    body = json.dumps([task])
    for a in range(retries + 1):
        p = subprocess.run(['curl', '-s', '-m', '240', '-X', 'POST', 'https://api.runware.ai/v1', '-H', 'Authorization: Bearer ' + gen.KEY, '-H', 'Content-Type: application/json', '--data-binary', '@-'], input=body.encode(), capture_output=True)
        try: d = json.loads(p.stdout)
        except Exception: print('bad', p.stdout[:200]); time.sleep(3); continue
        if d.get('errors'): print('ERR', json.dumps(d['errors'])[:500]); time.sleep(3); continue
        r = d['data'][0]; open(out, 'wb').write(base64.b64decode(r['imageBase64Data']))
        c = float(r.get('cost') or 0); gen.log({'out': out, 'model': model, 'cost': c, 't': time.time()})
        print(f'OK {out} cost={c:.4f} total={gen.spent():.3f}'); return True
    return False
if __name__ == '__main__':
    sys.exit(0 if genr(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:]) else 1)
