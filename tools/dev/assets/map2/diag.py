import json, math
from PIL import Image, ImageDraw, ImageFont
P=json.load(open('kaunas.json'))
lon0,lat0=23.75,54.965; kx=111320*math.cos(math.radians(54.89)); ky=110540
W=2000; S=W/((24.11-23.75)*kx)
def pr(p): return ((p[0]-lon0)*kx*S, (lat0-p[1])*ky*S)
H=int((54.965-54.815)*ky*S)
im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
cols=['#e6194b','#3cb44b','#ffe119','#4363d8','#f58231','#911eb4','#46f0f0','#f032e6','#bcf60c','#fabebe','#008080']
for i,(n,r) in enumerate(P.items()):
    pts=[pr(p) for p in r]; d.polygon(pts, outline='black', fill=cols[i])
    cx=sum(x for x,y in pts)/len(pts); cy=sum(y for x,y in pts)/len(pts); d.text((cx,cy),n,fill='black')
# landmarks
for n,lat,lon in [('pilis',54.8988,23.8853),('rotuse',54.8968,23.8858),('soboras',54.8981,23.9134),('arena',54.8904,23.9148),('pazaislis',54.8763,24.0210)]:
    x,y=pr((lon,lat)); d.ellipse([x-6,y-6,x+6,y+6],fill='black'); d.text((x+8,y),n,fill='black')
im.save('diag.png'); print(W,H,S)
