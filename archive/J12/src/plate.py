"""Generate geometry-only 3MF and audit all STL edges. Python >=3.9, stdlib."""
from pathlib import Path
import math, struct,collections,csv,zipfile,xml.etree.ElementTree as ET
def read(p):
 data=p.read_bytes()
 n=struct.unpack_from('<I',data,80)[0];assert len(data)==84+50*n
 vs={};ts=[]
 for r in struct.iter_unpack('<12fH',data[84:]):
  t=[]
  for a in range(3,12,3):
   v=tuple(0 if abs(c)<1e-6 else c for c in r[a:a+3])
   t.append(vs.setdefault(v,len(vs)))
  ts.append(t)
 edges=collections.Counter(tuple(sorted((a,b))) for i,j,k in ts for a,b in [(i,j),(j,k),(k,i)])
 non2=sum(1 for (a,b),c in edges.items() if c!=2 or a==b)
 return list(vs),ts,non2
geom={}
with open('test/mesh.csv','w',newline='') as fh:
 w=csv.writer(fh,delimiter=';');w.writerow(['name','vertices','faces','edge_errors'])
 for f in sorted(Path('STL').glob('*.stl')):
  vs,ts,err=read(f);geom[int(f.name[:2])]=(vs,ts,f.stem)
  w.writerow([f.stem,len(vs),len(ts),err]);assert err==0,(f,err)
plate=[(25,10,12),(0,10,100),(7,158,17),(6,153,112),(5,222,102),(9,158,196),(26,111,196),(26,132,196),(21,14,170)]
box=[];objs=[];build=[]
for i,(n,x,y) in enumerate(plate,1):
 vs,ts,name=geom[n]
 (xmin,xmax),(ymin,ymax),(zmin,zmax)=[(min(q),max(q)) for q in zip(*vs)]
 x1=x+xmax-xmin;y1=y+ymax-ymin
 assert min(x,y)>6 and max(x1,y1)<250
 for a,b,c,d in box:assert x>c+4 or y>d+4 or a>x1+4 or b>y1+4,(name,x,y,a,b,c,d)
 box.append((x,y,x1,y1));print(name,round(x1,1),round(y1,1))
 verts=''.join('<vertex x="%.7g" y="%.7g" z="%.7g"/>'%(u-xmin,v-ymin,max(0,w-zmin)) for u,v,w in vs)
 tri=''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(t) for t in ts)
 objs.append(f'<object id="{i}" type="model" name="{name}"><mesh><vertices>{verts}</vertices><triangles>{tri}</triangles></mesh></object>')
 build.append(f'<item objectid="{i}" transform="1 0 0 0 1 0 0 0 1 {x} {y} 0"/>')
mod='<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xml:lang="ru-RU" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><metadata name="Title">Paw160 J12 • Ручная проверка • Без двигателя</metadata><resources>'+''.join(objs)+'</resources><build>'+''.join(build)+'</build></model>'
rel='<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'
ct='<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>'
filename='Paw160-J12-A1.3mf'
with zipfile.ZipFile(filename,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
 for k,t in [('[Content_Types].xml',ct),('_rels/.rels',rel),('3D/3dmodel.model',mod)]:z.writestr(k,t)
with zipfile.ZipFile(filename) as z:
 assert z.testzip() is None
 root=ET.fromstring(z.read('3D/3dmodel.model'))
 assert len(root.findall('.//{*}item'))==len(plate)
 for mesh in root.findall('.//{*}mesh'):
  vertices=[tuple(float(a.get(t)) for t in 'xyz') for a in mesh[0]]
  assert len(vertices)==len(set(vertices))
print('OK')
