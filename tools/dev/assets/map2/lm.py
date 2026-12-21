import json, sys
sys.argv=['x']
from sketch import proj
LM=[ # (pavadinimas, lat, lon, žymeklio tipas)
 ('Kauno pilis',54.8990,23.8853,'castle'),
 ('Rotušė',54.8970,23.8865,'townhall'),
 ('Arkikatedra',54.8975,23.8899,'cathedral'),
 ('Karo muziejus',54.8988,23.9118,'museum'),
 ('„Romuva“',54.8966,23.9105,'cinema'),
 ('„Britanika“ (griaučiai)',54.8955,23.9184,'skeleton'),
 ('Funikulierius',54.9000,23.9140,'funicular'),
 ('Soboras',54.8964,23.9264,'sobor'),
 ('„Respublikos“ griaučiai',54.8957,23.9278,'skeleton'),
 ('Prisikėlimo bažnyčia',54.9020,23.9170,'resurrection'),
 ('Sporto halė',54.8961,23.9358,'hall'),
 ('Ąžuolynas',54.9030,23.9385,None),
 ('Geležinkelio stotis',54.8864,23.9314,'station'),
 ('Šančių kareivinės',54.8840,23.9470,'barracks'),
 ('Petrašiūnų kapinės',54.8895,23.9820,None),
 ('Petrašiūnų elektrinė',54.8825,23.9930,'power'),
 ('Pažaislis',54.8761,24.0181,'monastery'),
 ('Kauno HE',54.8740,23.9995,'dam'),
]
out={}
for sec in 'AB':
    pj,S=proj(sec); L=[]
    for n,lat,lon,t in LM:
        x,y=pj(lon,lat)
        if 20<x<1580 and 20<y<880: L.append((n,round(x),round(y),t))
    out[sec]=L
json.dump(out,open('landmarks.json','w'),ensure_ascii=False,indent=0)
for s in out: print(s, out[s])
