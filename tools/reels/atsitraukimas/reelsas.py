import sys,os,subprocess,base64,cv2,numpy as np
from multiprocessing import Pool
R='/home/claude/kauno-seseliai/tools/reels/'; sys.path.insert(0,R); sys.path.insert(0,'.')
import kadrai as K
VO=[(.20,1.20,.12),(1.52,3.45,1.05),(4.26,5.10,3.55),(5.45,7.42,4.42),(8.32,9.27,8.0),(10.18,11.40,9.35),(12.45,14.05,11.0)]
TX=[dict(a=0,b=2.75,tx=['Kaunas,'],y=330,size=104,rot=-1.5,now=1),dict(a=1.1,b=2.75,tx=['1994-ieji'],y=490,size=120,rot=1,red=1),
    dict(a=3.5,b=5.95,tx=['Tiksliau –'],y=300,size=84,rot=-1.2),dict(a=4.4,b=5.95,tx=['mūsų svetainė'],y=445,size=104,rot=1,red=1),
    dict(a=7.95,b=9.25,tx=['Viena byla.'],y=360,size=110,rot=-1.2),dict(a=9.3,b=10.75,tx=['Du detektyvai.'],y=360,size=104,rot=1,red=1),
    dict(a=10.95,b=99,tx=['O su kuo'],y=310,size=88,rot=-1.2),dict(a=11.25,b=99,tx=['spręstum tu?'],y=455,size=112,rot=1,red=1),dict(a=12.15,b=99,brand=1,y=690)]
def titrai():
    from playwright.sync_api import sync_playwright
    os.makedirs('tx',exist_ok=True)
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--allow-file-access-from-files']); g=b.new_page(); g.goto('file://'+R+'scena.html'); g.evaluate("document.fonts.load('700 80px \"Courier Prime\"').then(()=>document.fonts.load('900 76px \"Playfair Display\"')).then(()=>document.fonts.load('700 42px \"IBM Plex Sans\"'))"); g.wait_for_timeout(500)
        for i,x in enumerate(TX):
            for k in range(8):
                t=9 if (x.get('now') or k==7) else k/30+.012
                js="([x,t])=>{g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,1080,1920);if(x.brand)brand(t,x.y);else strip(x.tx,x.y,{size:x.size,rot:x.rot,t,...(x.red?{bg:RED,fg:PAPER}:{})});return C.toDataURL('image/png').split(',')[1]}"
                open(f'tx/{i}_{k}.png','wb').write(base64.b64decode(g.evaluate(js,[x,t])))
        b.close()
_c={}
def uz(i,k):
    if (i,k) not in _c: m=cv2.imread(f'tx/{i}_{k}.png',-1); y=np.where(m[...,3].max(1)>0)[0]; _c[i,k]=(y[0],y[-1]+1,m[y[0]:y[-1]+1].astype(np.float32)) if len(y) else None
    return _c[i,k]
def kadras(n):
    t=n/30; o=K.kadras(t)
    for i,x in enumerate(TX):
        if x['a']<=t<x['b']:
            u=uz(i,min(7,int(round((t-x['a'])*30))))
            if u is None: continue
            y0,y1,m=u; a=m[...,3:]/255; f=1. if x['b']>90 else min(1,(x['b']-t)/.1); a=a*f; o[y0:y1]=(o[y0:y1]*(1-a)+m[...,:3]*a+.5).astype(np.uint8)
    return cv2.cvtColor(o,cv2.COLOR_BGR2RGB)
def garsas():
    import reels as Q; from scipy.signal import butter,sosfilt
    SR=Q.SR; M=Q.Mix(K.D); N=len(M.a); t=np.arange(N)/SR; v=Q.snd(Q.KL+'raw/rb_svetaine.mp3',af='highpass=f=70,'+Q.VOICE)
    for s,e,a in VO: M.add(Q.frag(v,s,e),a,1.12,True)
    m=Q.snd('m_title',0,K.D+1)[:N]; m=np.pad(m,((0,N-len(m)),(0,0))); lo=sosfilt(butter(2,900,fs=SR,output='sos'),m,axis=0).astype(np.float32)   # tolstant muzika lieka „televizoriuje“
    k=np.interp(t,[0,2.3,4.3,5.9,7.6,K.D],[0,0,.8,.8,0,0])[:,None].astype(np.float32); m=m*(1-k)+lo*k*1.15; M.music(m,0,.85,.45,fin=.25,fout=1.2)
    w=Q.snd('amb_blizzard',3,8)[:int(5.2*SR)]; w=w*np.interp(np.arange(len(w))/SR,[0,.3,2.2,4.6,5.2],[0,1,1,.12,0])[:,None].astype(np.float32); M.add(w,0,.5)
    M.add(Q.virsmo_garsas(1.9) if False else Q.virsmo_garsas(),5.75,1.5); M.add(Q.snd('ev_embers',0,9),5.9,.35)
    for x in TX[1:-1]: M.add(Q.snd('stamp'),x['a']-.02,.55)
    M.add(Q.snd('reveal'),12.05,.35); raw='/tmp/ats.f32'; (np.tanh(M.a*.9)/.9).astype(np.float32).tofile(raw); return raw,SR
if __name__=='__main__':
    if not os.path.exists('tx/8_7.png') or '--tx' in sys.argv: titrai()
    if '--foto' in sys.argv:
        ts=[.3,1.4,2.9,3.8,5.0,8.3,9.6,11.1,11.8,13.5]; I=[cv2.resize(cv2.cvtColor(kadras(int(x*30)),cv2.COLOR_RGB2BGR),(432,768),interpolation=cv2.INTER_AREA) for x in ts]; cv2.imwrite('v.jpg',np.vstack([np.hstack(I[:5]),np.hstack(I[5:])]),[1,88]); sys.exit()
    raw,SR=garsas(); o='/home/claude/reels/Reels_5_Ziurim_is_uz_sofos.mp4'
    if '--garsas' not in sys.argv:
        cv2.setNumThreads(1); ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','v_.mp4'],stdin=subprocess.PIPE)
        with Pool(2) as P:
            for f in P.imap(kadras,range(int(K.D*30)),chunksize=4): ff.stdin.write(f.tobytes())
        ff.stdin.close(); assert ff.wait()==0; os.replace('v_.mp4','v.mp4')
    subprocess.run(['ffmpeg','-v','error','-y','-i','v.mp4','-f','f32le','-ar',str(SR),'-ac','2','-i',raw,'-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-14:TP=-2,aresample=48000,alimiter=limit=0.70:attack=1:release=60:level=false','-ar',str(SR),'-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',o],check=True); print(o,os.path.getsize(o)/1e6)
