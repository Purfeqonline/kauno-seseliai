import sys,os,uuid,json,base64,subprocess,time; sys.path[:0]=['/home/claude/kauno-seseliai/tools']
import gen,genaudio as GA,trailer
from concurrent.futures import ThreadPoolExecutor
O='/home/claude/kauno-seseliai/tools/dev/klipai/'
K={'liutas':('r_karo','heavy snow falls steadily, the camera slowly pushes in towards the lion statue on the pedestal, the street lamp flickers softly, one window light goes out; the lion is a metal statue and does not move, keep the pixel art style'),
 'vokas':('vokas','steam curls up from the tea cup, snow falls outside the windows, the desk lamp flickers twice and then goes out, leaving the envelope in dim blue moonlight, static camera, keep the pixel art style'),
 'langas':('langas','snow falls, static camera; the dark silhouette in the lit window slowly turns its head towards us, steps away from the window, and then the light in the window switches off and the whole house is dark, keep the pixel art style'),
 'telefonas':('telefonas','the old telephone on the desk suddenly rings: the handset trembles and rattles on its cradle, the desk lamp light shakes slightly, dust drifts in the light, very slow push in, nobody appears, keep the pixel art style')}
def clip(k):
    if gen.spent()+.42>gen.CAP: print('CAP'); return False
    f,p=K[k]; j=O+k+'_in.jpg'; subprocess.run(['ffmpeg','-v','error','-y','-i',O+f+'.png','-vf','scale=720:1280','-q:v','2',j],check=True); u=str(uuid.uuid4())
    open(O+'pending.txt','a').write(f'{k} {u}\n')
    d=GA.post([{'taskType':'videoInference','taskUUID':u,'model':trailer.KLING,'positivePrompt':p,'inputs':{'frameImages':[{'image':'data:image/jpeg;base64,'+base64.b64encode(open(j,'rb').read()).decode(),'frame':'first'}]},'duration':5,'outputFormat':'MP4','deliveryMethod':'async','includeCost':True}])
    if d.get('errors'): print(k,json.dumps(d['errors'])[:500]); return False
    for i in range(80):
        time.sleep(8)
        try: d=GA.post([{'taskType':'getResponse','taskUUID':u}])
        except Exception as e: continue
        if d.get('errors'): print(k,json.dumps(d['errors'])[:400]); return False
        for x in d.get('data',[]):
            if x.get('videoURL') or x.get('status')=='success':
                gen.log({'file':f'klipai/{k}.mp4','model':trailer.KLING,'cost':float(x.get('cost') or 0),'uuid':u,'t':time.time()}); print(k,x.get('cost'),x.get('videoURL'))
                return subprocess.run(['curl','-s','-f','-m','120','-o',O+k+'.mp4',x.get('videoURL','')]).returncode==0
with ThreadPoolExecutor(4) as ex: print(list(ex.map(clip,sys.argv[1:] or K)))
