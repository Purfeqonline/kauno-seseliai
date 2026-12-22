# žiebtuvėlio garsas iš įrašų: dangtelis (v4), titnagas (ratukas + v2), vos girdima liepsna (v5). garsas.py out.wav poslinkis
import sys,os,subprocess,numpy as np
W=os.path.dirname(os.path.abspath(__file__))+'/'; SR=48000; o,sh=sys.argv[1],float(sys.argv[2])
def L(k,a,b,af=None,fo=.04):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',W+k+'.wav']+(['-af',af] if af else [])+['-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32)[int(a*SR):int(b*SR)].copy()
    n=int(.002*SR); x[:n]*=np.linspace(0,1,n); n=int(fo*SR); x[-n:]*=np.linspace(1,0,n)**2; return x/np.abs(x).max()
m=np.zeros(int(5.2*SR),np.float32)
def put(x,t,g): i=int((t+sh)*SR); j=max(0,-i); i=max(0,i); n=min(len(x)-j,len(m)-i); m[i:i+n]+=x[j:j+n]*g
room='highpass=f=140,aecho=0.9:0.5:23|37:0.10|0.06'
put(L('v4',.03,.60,room,.25),.38,.62)                                   # dangtelis spragteli (smūgis ties 0.46 s)
put(L('v4',.075,.40,'asetrate=48000*1.12,aresample=48000,'+room,.2),.585,.20)  # atsitrenkia į galą
put(L('ratukas',.0,.19,'highpass=f=500,lowpass=f=9000',.05),1.03,.30)      # ratukas
put(L('v2',.975,1.22,'highpass=f=900,lowpass=f=10000',.16),1.135,.34)      # kibirkštis
put(L('v5',.0,.50,'lowpass=f=750,highpass=f=70',.4),1.17,.075)             # liepsna įsižiebia – vos girdisi
h=L('v5',.40,1.60,'lowpass=f=1100,highpass=f=120',.6); put(h*np.linspace(1,.3,len(h)),1.45,.012)
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','1','-ar',str(SR),'-i','-','-c:a','pcm_s16le',o],input=m.astype(np.float32).tobytes(),check=True)
