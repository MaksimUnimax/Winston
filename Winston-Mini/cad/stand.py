"""Winston Mini display plate and two slide-in feet. CAD in mm. CadQuery 2.x."""
from pathlib import Path
import math, os, struct, collections, zipfile, xml.etree.ElementTree as ET, tempfile
import cadquery as cq
from cadquery import exporters
folder=Path(__file__).absolute().parent
thick=2.8
slot=3.2
lens=24
XY=lambda: cq.Workplane("XY")
def rect(x,y,w,h,r,z=0,d=thick):
 return XY().workplane(offset=z).center(x,y).rect(w,h).extrude(d).edges('|Z').fillet(r)
def disc(x,y,r,z,d):
 return XY().workplane(offset=z).center(x,y).circle(r).extrude(d)
def ear(s):
 return XY().moveTo(s*20,66).lineTo(s*39,84).threePointArc((s*46.5,85.3),(s*49.7,79)).lineTo(s*49,46).threePointArc((s*45,38),(s*35,39)).close().extrude(thick)
def stripe(s):
 return XY().workplane(offset=thick).moveTo(s*30,68).lineTo(s*40,78).threePointArc((s*43.8,79),(s*45,76)).lineTo(s*44.5,53).threePointArc((s*43,49.5),(s*40,51)).close().extrude(.8)
def smile(s):
 return XY().workplane(offset=thick).moveTo(0,20).lineTo(0,16).threePointArc((s*6,12.4),(s*11.8,15.8)).lineTo(s*10.1,17.1).threePointArc((s*6,14.4),(s*1.05,17.1)).lineTo(s*1.05,20).close().extrude(.8)
face=rect(0,44,82,60,21).union(rect(0,15,67,30,4))
for sign in [-1,1]:
 face=face.union(ear(sign)).union(stripe(sign))
face=face.union(rect(0,56,66,21,10,thick,.8))
for s in [-1,1]:
 face=face.union(rect(s*15.0,56,7.6,13,3.7,thick+.8,.8))
 face=face.union(smile(s))
 face=face.cut(rect(s*23,31,3.6,13,1.79,-.5,thick+2))
face=face.union(disc(0,33,14.5,thick,.8)).cut(disc(0,33,lens/2,-1,thick+3)).clean()
foot=rect(0,6.5,64,13,2.4,0,5).cut(XY().workplane(offset=-1).center(0,10.25).rect(slot,13.5).extrude(7)).clean()
for name,body in [('mask',face),('foot',foot)]:
 a=body.val()
 print(name,a.isValid(),len(body.solids().vals()),tuple(round(v,2) for v in (a.BoundingBox().xlen,a.BoundingBox().ylen,a.BoundingBox().zlen)),round(a.Volume()/1000,3))
 assert a.isValid() and len(body.solids().vals())==1
# Bench pose. X horizontal, Y up, Z forward.
poses=[face.translate((0,3.5,-thick/2))]+[foot.rotate((0,0,0),(0,1,0),-90).translate((x+2.5,0,0)) for x in (-25,25)]
for i,p in enumerate(poses):
 for q in poses[:i]:
  assert p.val().intersect(q.val()).Volume() < 1e-6
a=cq.Compound.makeCompound([p.val() for p in poses])
print('assembled',tuple(round(t,2) for t in (a.BoundingBox().xlen,a.BoundingBox().ylen,a.BoundingBox().zlen)),'nominal slot clearance',round(slot-thick,2))
exporters.export(a,str(folder/'Winston-Stand.step'))
def mesh(body):
 with tempfile.TemporaryDirectory() as td:
  f=Path(td)/'p.stl'
  exporters.export(body,str(f),tolerance=.025,angularTolerance=.095)
  raw=f.read_bytes()
 vs={};ts=[]
 for r in struct.iter_unpack('<12fH',raw[84:]):
  t=[]
  for a in range(3,12,3):
   v=tuple(0 if abs(c)<1e-6 else round(c,5) for c in r[a:a+3]);t.append(vs.setdefault(v,len(vs)))
  assert len(set(t))==3
  ts.append(t)
 edges=collections.Counter((t[j],t[(j+1)%3]) for t in ts for j in range(3))
 assert all(a!=b and k==1 and edges[b,a]==1 for (a,b),k in edges.items())
 return vs,ts
objs=[];build=[]
for i,(body,name,x,y) in enumerate([(face,'01_Winston',128,70),(foot,'02_Left',90,166),(foot,'03_Right',166,166)],1):
 vs,ts=mesh(body)
 assert min(q[2] for q in vs)==0 and all(5<u+x<251 and 5<v+y<251 for u,v,w in vs)
 verts=''.join(f'<vertex x="{u}" y="{v}" z="{w}"/>' for u,v,w in vs)
 tris=''.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a,b,c in ts)
 objs.append(f'<object id="{i}" type="model" name="{name}"><mesh><vertices>{verts}</vertices><triangles>{tris}</triangles></mesh></object>')
 build.append(f'<item objectid="{i}" transform="1 0 0 0 1 0 0 0 1 {x} {y} 0"/>')
 print('Closed mesh',name,len(ts))
data='<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources>'+''.join(objs)+'</resources><build>'+''.join(build)+'</build></model>'
rel='<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'
ct='<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>'
filename=folder.parent/'Winston-Stand.3mf'
with zipfile.ZipFile(filename,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
 for k,t in [('[Content_Types].xml',ct),('_rels/.rels',rel),('3D/3dmodel.model',data)]:z.writestr(k,t)
with zipfile.ZipFile(filename) as z:
 assert not z.testzip()
 assert len(ET.fromstring(z.read('3D/3dmodel.model')).findall('.//{*}item'))==3
if os.environ.get('WINSTON_RENDER')=='1':
 for i,b in enumerate(poses):
  exporters.export(b,str(folder.parent.parent/f'pose{i}.stl'),tolerance=.02,angularTolerance=.09)
