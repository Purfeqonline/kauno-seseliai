from pagrindinis import *
c=json.load(open(D+'jauki_kamera.json')); K=((c[0],c[1],c[2]),np.degrees(c[3]),np.degrees(c[4]),2*np.degrees(np.arctan(688/c[5])))
if __name__=='__main__': print(K); pikseliuok(T+'r_gidas2.png',kamera(*K,W*S,H*S),False,'savas2.png')
