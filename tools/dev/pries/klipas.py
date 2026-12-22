# Kling: pirmas ir paskutinis kadras. klipas.py c2 c3
import sys,os,json,uuid,base64,subprocess,time; from concurrent.futures import ThreadPoolExecutor
W=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path[:0]=[W+'../..']; import gen,genaudio as GA,trailer
S='Locked-off static camera, no camera movement at all, no zoom. No people, no hands, nobody enters. Keep the pixel art style and every object exactly in its place. '
P={'c2':S+'Empty car at night. The small key and metal ring hanging from the ignition sway gently like a tiny pendulum and slowly come to rest. The headlight beams flicker weakly twice, turn yellow and slowly fade away until everything outside is dark blue night. Thin fog drifts very slowly. The air is still, absolutely no snow falling, nothing else moves: the steering wheel, the wipers and the door stay still.',
 'c3':S+'A frosted window of a dark wooden house at night. For a moment nothing happens. Then deep inside the dark room a faint orange glow appears, slowly grows and flickers, flames rise behind the glass and the frost flowers on the panes slowly melt. The window frame, wall, icicles and snow stay still. No snow falling, glass does not break.'}
def b(f):
    o='/tmp/'+f+'.jpg'; subprocess.run(['ffmpeg','-v','error','-y','-i',W+f+'.png','-vf','scale=1280:720:flags=lanczos','-q:v','2',o],check=True); return 'data:image/jpeg;base64,'+base64.b64encode(open(o,'rb').read()).decode()
def run(k):
    u=str(uuid.uuid4()); open(W+'pending.txt','a').write(k+' '+u+'\n')
    d=GA.post([{'taskType':'videoInference','taskUUID':u,'model':trailer.KLING,'positivePrompt':P[k],'inputs':{'frameImages':[{'image':b(k+'a'),'frame':'first'},{'image':b(k+'b'),'frame':'last'}]},'duration':5,'outputFormat':'MP4','deliveryMethod':'async','includeCost':True}])
    if d.get('errors'): return k,json.dumps(d['errors'])[:500]
    for i in range(80):
        time.sleep(8); d=GA.post([{'taskType':'getResponse','taskUUID':u}])
        if d.get('errors'): return k,json.dumps(d['errors'])[:500]
        for x in d.get('data',[]):
            if x.get('videoURL'):
                gen.log({'file':f'pries/{k}.mp4','model':trailer.KLING,'cost':float(x.get('cost') or 0),'uuid':u,'t':time.time()}); return k,x.get('cost'),subprocess.run(['curl','-s','-f','-m','120','-o',W+k+'.mp4',x['videoURL']]).returncode
with ThreadPoolExecutor(2) as ex: print(list(ex.map(run,sys.argv[1:])),gen.spent())
