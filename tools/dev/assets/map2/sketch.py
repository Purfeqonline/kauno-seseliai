import json, math, sys
from PIL import Image, ImageDraw, ImageFilter
P=json.load(open('kaunas.json')); R=json.load(open('shared.json'))
kx=111320*math.cos(math.radians(54.89)); ky=110540
SEC={'A':(23.82,24.00,54.905), 'B':(23.895,24.075,54.8715)}  # lon0, lon1, lat centre
def proj(sec):
    lon0,lon1,latc=SEC[sec]; W,H=1600,900; S=W/((lon1-lon0)*kx); hm=H/S/ky
    lat1=latc+hm/2
    return (lambda lon,lat: ((lon-lon0)*kx*S, (lat1-lat)*ky*S)), S
RIVER=[k for k in R if k!='Šilainiai|Vilijampolė']
TINT={'Centras':'#7a3b2e','Žaliakalnis':'#8a7a55','Šilainiai':'#6e7378','Eiguliai':'#6e7378','Dainava':'#6e7378','Vilijampolė':'#857555','Gričiupis':'#5a5550','Šančiai':'#8a7a55','Panemunė':'#2f4a30','Petrašiūnai':'#4a4a48','Aleksotas':'#7d7a5e'}
def draw(sec, K=2):
    pj,S=proj(sec); W,H=1600*K,900*K
    im=Image.new('RGB',(W,H),'#26302a'); d=ImageDraw.Draw(im)
    q=lambda p: tuple(v*K for v in pj(p[0],p[1]))
    for n,ring in P.items(): d.polygon([q(p) for p in ring], fill=TINT[n])
    # senamiestis ir Naujamiestis
    def blob(lon,lat,rm,c):
        x,y=q((lon,lat)); r=rm*S*K; d.ellipse([x-r,y-r*0.7,x+r,y+r*0.7],fill=c)
    blob(23.889,54.8975,520,'#b0452e')                # senamiestis
    blob(23.906,54.8965,700,'#9a5a3e')                # Naujamiestis
    blob(23.9385,54.9030,520,'#1f3b22')               # Ąžuolynas
    blob(23.988,54.864,1000,'#1c3a20'); blob(24.008,54.853,900,'#1c3a20'); blob(23.968,54.852,700,'#1c3a20')  # Panemunės šilas
    blob(23.882,54.866,700,'#9a9a7a')                 # aerodromas
    blob(23.982,54.8895,300,'#c8c8c0')                # Petrašiūnų kapinės
    blob(23.993,54.8825,280,'#303030')                # elektrinė
    # upės
    for k in RIVER:
        w = 110 if k.startswith(('Šilainiai','Vilijampolė|Centras','Vilijampolė|Žaliakalnis','Vilijampolė|Eiguliai')) else 190
        for s in R[k]:
            pts=[q(p) for p in s]; d.line(pts, fill='#2a5f86', width=int(w*S*K), joint='curve')
            for x,y in pts: r=w*S*K/2; d.ellipse([x-r,y-r,x+r,y+r],fill='#2a5f86')
    # Nemunas į vakarus (Vilijampolės pietinis kraštas) – iš poligono
    vp=P['Vilijampolė']; west=[p for p in vp if p[0]<23.835 and p[1]<54.913]
    # marios
    mar=[(24.003,54.8735),(24.02,54.8705),(24.04,54.8685),(24.06,54.866),(24.085,54.861),(24.11,54.857)]
    for i in range(len(mar)-1):
        w=(700+i*250)*S*K; d.line([q(mar[i]),q(mar[i+1])],fill='#2a5f86',width=int(w))
        x,y=q(mar[i+1]); d.ellipse([x-w/2,y-w/2,x+w/2,y+w/2],fill='#2a5f86')
    # keliai
    roads=[[(23.8870,54.8965),(23.8975,54.8977),(23.9133,54.8981)],
           [(23.9140,54.8985),(23.9300,54.9060),(23.9500,54.9150),(23.9750,54.9230),(24.0000,54.9300)],
           [(23.8920,54.8935),(23.9100,54.8915),(23.9250,54.8885)],
           [(23.9133,54.8981),(23.9200,54.8880)],
           [(23.9250,54.8885),(23.9400,54.8800),(23.9530,54.8740)],
           [(23.8930,54.9010),(23.9000,54.9150),(23.9120,54.9300)],
           [(23.8800,54.9035),(23.8450,54.9040),(23.8100,54.9050)],
           [(23.9530,54.8740),(23.9650,54.8660),(23.9800,54.8600)],
           [(23.9500,54.9150),(23.9800,54.9030),(24.0050,54.8880)]]
    for r in roads: d.line([q(p) for p in r], fill='#d8c48a', width=int(7*K), joint='curve')
    im=im.resize((1600,900),Image.LANCZOS)
    im.save(f'sketch_{sec}.png'); return pj
if __name__=='__main__':
    for s in SEC: draw(s)
    print('ok')
