"""Kalbantys portretai reelsams: python3 tools/reels/kalba.py tomas erna … (raktas – tik RUNWARE_API_KEY). Portretas + balsas → vaizdo įrašas su tikru lūpų judesiu."""
import sys,os,uuid,json,base64,subprocess,time; sys.path[:0]=['/home/claude/kauno-seseliai/tools']
import gen,genaudio as GA,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
os.chdir('/home/claude/reels/kalba'); SND='/home/claude/kauno-seseliai/zaidimas/snd/v_'; MOD=os.environ.get('MOD','prunaai:p-video@2-pro-avatar'); KAINA=dict(prunaai=.06,bytedance=.133)[MOD.split(':')[0]]; TAG=MOD.split(':')[0][:3]
V=dict(tomas=('szqgn3',None,'an irritated, tense middle-aged man, annoyed frown, speaks impatiently'),erna=('jp0s1j',2.62,'a flirty cheerful woman with big blonde hair, playful smile, speaks teasingly'),rasa=('14nx99w',None,'a nervous worried woman with glasses, anxious eyes, speaks hesitantly'),minde=('1c2fv4q',None,'a nervous young man, uneasy, speaks quickly and defensively'),paulius=('dttjel',None,'a calm polite young man in a suit, composed, speaks evenly'))
def go(k):
    a,t,p=V[k]; im=cv2.imread(f'/home/claude/reels/lupos/{k}.png'); h,w=im.shape[:2]; W=int(h*9/16); x=(w-W)//2+dict(rasa=8).get(k,0); im=cv2.resize(cv2.resize(im[:,x:x+W],None,fx=4,fy=4,interpolation=cv2.INTER_NEAREST),(1080,1920),interpolation=cv2.INTER_AREA); cv2.imwrite(k+'_in.png',im)
    subprocess.run(['ffmpeg','-v','error','-y','-i',SND+a+'.mp3']+(['-t',str(t)] if t else [])+['-af','adelay=250|250,apad=pad_dur=0.35,loudnorm=I=-16:TP=-1.5','-ar','44100','-ac','1','-b:a','192k',k+'.mp3'],check=True)
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',k+'.mp3'],capture_output=True,text=True).stdout)
    if gen.spent()+np.ceil(d)*KAINA>gen.CAP: return k,'CAP'
    b=lambda f,m:f'data:{m};base64,'+base64.b64encode(open(f,'rb').read()).decode(); u=str(uuid.uuid4()); open('pending.txt','a').write(f'{k} {u}\n')
    m=GA.post([{'taskType':'mediaStorage','taskUUID':str(uuid.uuid4()),'operation':'upload','media':b(k+'.mp3','audio/mpeg')}]); print(json.dumps(m)[:200],flush=True); au=m['data'][0]['mediaUUID']
    r=GA.post([{'taskType':'videoInference','taskUUID':u,'model':MOD,'positivePrompt':f'Pixel art portrait of {p}. The mouth articulates every syllable clearly and naturally, the jaw and cheeks move with the words, small natural head movement and blinking. Keep the crisp pixel art illustration style, the same face, clothes, colours and the dark background. Static camera, no hands, no text','inputs':{'image':b(k+'_in.png','image/png'),'audio':au},**({'resolution':'1080p'} if TAG=='pru' else {}),'deliveryMethod':'async','outputFormat':'MP4','includeCost':True}])
    if r.get('errors'): return k,json.dumps(r['errors'])[:600]
    for i in range(110):
        time.sleep(8)
        try: r=GA.post([{'taskType':'getResponse','taskUUID':u}])
        except Exception: continue
        if r.get('errors'): return k,json.dumps(r['errors'])[:600]
        for q in r.get('data',[]):
            if q.get('videoURL'):
                gen.log({'file':f'kalba/{k}.mp4','model':MOD,'cost':float(q.get('cost') or 0),'uuid':u,'t':time.time()}); return k,round(d,2),q.get('cost'),subprocess.run(['curl','-s','-f','-m','120','-o',k+'_'+TAG+'.mp4',q['videoURL']]).returncode==0
    return k,'laikas'
with ThreadPoolExecutor(4) as ex: print(list(ex.map(go,sys.argv[1:] or V)))
