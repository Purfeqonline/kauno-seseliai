from img import *
N="Edit this image: show the very same room late in the EVENING: the window is dark night blue with a street lamp and falling snow outside, the fluorescent ceiling lights are off, only a warm desk lamp and soft warm light fill the room, cozy mood."+SAME
def j(k): return genr.genr(k+'_n.png','google:4@3','0.5K',N,[k+'.png'])
with ThreadPoolExecutor(2) as ex: print(list(ex.map(j,['c2_hq','c3_hq'])))
from PIL import Image
for k in ['c2_hq_n','c3_hq_n']: Image.open(k+'.png').convert('RGB').resize((344,192),Image.BOX).save(Z+f's/{k}.png')
W=Image.new('RGB',(1400,400)); [W.paste(Image.open(k+'.png').convert('RGB').resize((700,390)),(i*700,0)) for i,k in enumerate(['c2_hq_n','c3_hq_n'])]; W.save('/tmp/n.jpg')
