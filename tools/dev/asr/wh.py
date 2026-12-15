import numpy as np, onnxruntime as ort, subprocess, base64, time, os
D='/home/claude/asr/sherpa-onnx-whisper-turbo/'
so=ort.SessionOptions(); so.intra_op_num_threads=2
ENC=ort.InferenceSession(D+'turbo-encoder.int8.onnx', so, providers=['CPUExecutionProvider'])
DEC=ort.InferenceSession(D+'turbo-decoder.int8.onnx', so, providers=['CPUExecutionProvider'])
M=ENC.get_modelmeta().custom_metadata_map
codes=M['all_language_codes'].split(','); toks=[int(x) for x in M['all_language_tokens'].split(',')]
LT=toks[codes.index('lt')]; SOT=int(M['sot']); TR=int(M['transcribe']); NOTS=int(M['no_timestamps']); EOT=int(M['eot'])
TOK={}
for line in open(D+'turbo-tokens.txt',encoding='utf-8'):
    t,i=line.rstrip('\n').rsplit(' ',1); TOK[int(i)]=base64.b64decode(t)
def load(f):
    raw=subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.float32).copy()
def melfb(sr=16000,n_fft=400,n_mels=128):
    def hz2mel(f):
        f=np.asarray(f,float); m=f/(200/3); lo=1000; lm=lo/(200/3); ls=np.log(6.4)/27
        return np.where(f>=lo, lm+np.log(np.maximum(f,1e-9)/lo)/ls, m)
    def mel2hz(m):
        m=np.asarray(m,float); lo=1000; lm=lo/(200/3); ls=np.log(6.4)/27
        return np.where(m>=lm, lo*np.exp(ls*(m-lm)), m*(200/3))
    fft=np.linspace(0,sr/2,n_fft//2+1); mels=mel2hz(np.linspace(hz2mel(0),hz2mel(8000),n_mels+2))
    fd=np.diff(mels); ramps=mels[:,None]-fft[None,:]; W=np.zeros((n_mels,len(fft)))
    for i in range(n_mels):
        lo=-ramps[i]/fd[i]; up=ramps[i+2]/fd[i+1]; W[i]=np.maximum(0,np.minimum(lo,up))
    W*= (2.0/(mels[2:n_mels+2]-mels[:n_mels]))[:,None]
    return W.astype(np.float32)
FB=melfb()
def logmel(a):
    N=480000; a=a[:N]; a=np.pad(a,(0,N-len(a)))
    w=np.hanning(401)[:-1].astype(np.float32)
    ap=np.pad(a,(200,200),mode='reflect')
    fr=np.lib.stride_tricks.sliding_window_view(ap,400)[::160][:3000]
    sp=np.abs(np.fft.rfft(fr*w,axis=1))**2
    m=FB@sp.T; lm=np.log10(np.maximum(m,1e-10)); lm=np.maximum(lm,lm.max()-8); return ((lm+4)/4).astype(np.float32)
def transcribe(a, maxtok=220):
    mel=logmel(a)[None]
    k,v=ENC.run(None,{'mel':mel})
    sk=np.zeros((4,1,448,1280),np.float32); sv=np.zeros_like(sk)
    toks=[SOT,LT,TR,NOTS]; out=[]; off=0; cur=toks
    for step in range(maxtok):
        lg,sk,sv=DEC.run(None,{'tokens':np.array([cur],np.int64),'in_n_layer_self_k_cache':sk,'in_n_layer_self_v_cache':sv,'n_layer_cross_k':k,'n_layer_cross_v':v,'offset':np.array([off],np.int64)})
        off+=len(cur); t=int(lg[0,-1].argmax())
        if t==EOT: break
        out.append(t); cur=[t]
    return b''.join(TOK.get(t,b'') for t in out if t<EOT).decode('utf-8','replace').strip()
if __name__=='__main__':
    import sys
    for f in sys.argv[1:]:
        t=time.time(); print(f, '→', transcribe(load(f)), round(time.time()-t,1),'s')
