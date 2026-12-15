import json, math
D=json.load(open('/tmp/geo/lt-geojson/geojson/subdistricts.geojson'))
names={'Aleksoto':'Aleksotas','Centro':'Centras','Dainavos':'Dainava','Eigulių':'Eiguliai','Gričiupio':'Gričiupis','Panemunės':'Panemunė','Petrašiūnų':'Petrašiūnai','Šančių':'Šančiai','Šilainių':'Šilainiai','Vilijampolės':'Vilijampolė','Žaliakalnio':'Žaliakalnis'}
P={}
for f in D['features']:
    n=f['properties'].get('name','')
    for k,v in names.items():
        if n.startswith(k+' seniūnija'):
            g=f['geometry']; cs=g['coordinates']
            ring=cs[0] if g['type']=='Polygon' else max((p[0] for p in cs), key=len)
            if ring[0][0]<24.5: P[v]=ring
json.dump(P, open('kaunas.json','w'), ensure_ascii=False)
print({k:len(v) for k,v in P.items()})
