# žiebtuvėlio garsas (sintezė): dangtelis, titnagas, liepsna. garsas.py out.wav t_dangtelis t_titnagas
import sys, numpy as np, wave
from scipy.signal import butter, sosfilt
SR=48000; o,a,b=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); rng=np.random.default_rng(4); x=np.zeros(int(SR*5.2))
f=lambda n,lo,hi:sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),rng.standard_normal(n))
def put(s,t,g): i=int(t*SR); n=min(len(s),len(x)-i); x[i:i+n]+=s[:n]*g
def tink(fs,d):
    t=np.arange(int(.25*SR))/SR; return sum(k*np.sin(2*np.pi*q*t+j)*np.exp(-t/d/(1+j*.25)) for j,(q,k) in enumerate(fs))
def tr(n,d): return f(n,1800,9000)*np.exp(-np.arange(n)/SR/d)
put(tr(1200,.004),a,.5); put(tink([(2350,1),(3720,.7),(5480,.5),(7900,.3)],.035),a+.004,.22)      # kilstelėja
put(tr(1600,.006),a+.13,.8); put(tink([(1980,1),(3150,.8),(4870,.6),(6900,.35)],.05),a+.134,.34)  # atsitrenkia
n=int(.11*SR); e=np.interp(np.arange(n)/n,[0,.1,.75,1],[0,1,.7,0])*(.55+.45*np.sign(np.sin(2*np.pi*95*np.arange(n)/SR))); put(f(n,2500,11000)*e,b-.11,.5)  # titnagas
n=int(.7*SR); e=np.interp(np.arange(n)/n,[0,.06,.3,1],[0,1,.35,0]); put(f(n,90,700)*e,b-.02,1.0); put(f(n,700,2500)*e,b-.02,.22)
m=len(x)-int((b+.2)*SR); put(f(m,120,500)*np.minimum(1,np.arange(m)/9000)*(1+.5*np.sin(np.arange(m)/SR*23)),b+.2,.10)
x*=.8/np.abs(x).max(); w=wave.open(o,'wb'); w.setparams((1,2,SR,0,'NONE','')); w.writeframes((x*32767).astype('<i2').tobytes())
