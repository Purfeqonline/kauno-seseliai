# Žiebtuvėlis: uždarytas → atsidaro → įsižiebia (Kling, pirmas ir paskutinis kadras)
import sys,os,json,uuid,base64,subprocess,time
W=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path[:0]=[W+'../..']
import gen,genaudio as GA,trailer
def b(n):
    subprocess.run(['ffmpeg','-v','error','-y','-i',W+n+'.png','-vf','scale=1280:720:flags=lanczos','-q:v','2',W+n+'_in.jpg'],check=True); return 'data:image/jpeg;base64,'+base64.b64encode(open(W+n+'_in.jpg','rb').read()).decode()
P=("Locked-off static camera, extreme close-up. The brass flip-top petrol lighter starts CLOSED and unlit. First the gloved thumb pushes the lid and it swings open to the left on its hinge with a quick click, revealing the empty metal chimney and wick, still with no flame. "
   "Then the thumb moves onto the little flint wheel and rolls it down once: a few tiny sparks jump, and only after that the flame catches and grows on the wick, warm light spreading over the glove and the brass. The flame then burns steadily, flickering slightly. Snow falls slowly. The hand stays in place. Keep the pixel art style.")
u=str(uuid.uuid4()); out=W+'k4.mp4'
t={'taskType':'videoInference','taskUUID':u,'model':trailer.KLING,'positivePrompt':P,'inputs':{'frameImages':[{'image':b('za'),'frame':'first'},{'image':b('zb'),'frame':'last'}]},'duration':5,'outputFormat':'MP4','deliveryMethod':'async','includeCost':True}
open(W+'pending.txt','a').write(u+'\n'); d=GA.post([t])
if d.get('errors'): sys.exit(json.dumps(d['errors'])[:800])
for i in range(80):
    time.sleep(8); d=GA.post([{'taskType':'getResponse','taskUUID':u}])
    if d.get('errors'): sys.exit(json.dumps(d['errors'])[:600])
    for x in d.get('data',[]):
        if x.get('videoURL'):
            gen.log({'file':'hd94/k4.mp4','model':trailer.KLING,'cost':float(x.get('cost') or 0),'uuid':u,'t':time.time()}); print(x.get('cost'),x['videoURL'],gen.spent())
            sys.exit(subprocess.run(['curl','-s','-f','-m','120','-o',out,x['videoURL']]).returncode)
