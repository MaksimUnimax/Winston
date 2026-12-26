"""PAW160 J16 bench, revision A. CadQuery 2.7. Run from kit via python src/paw.py.
All dimensions in mm. XY is the sagittal plane, Z points outward. Fit prints only."""
from pathlib import Path
import math,json,os
from math import sin,cos,pi,radians,degrees,atan2,acos,sqrt
import cadquery as cq
from cadquery import Vector as V
for d in ['CAD','STL','profiles','test']:Path(d).mkdir(exist_ok=True)
def box(x,y,z,w,h,d):return cq.Solid.makeBox(w,h,d,V(x,y,z))
def cyl(x,y,z,r,h):return cq.Solid.makeCylinder(r,h,V(x,y,z))
def rod(r,z,h):return cyl(0,0,z,r,h)
def trans(s,x=0,y=0,z=0,a=0):
 if a:s=s.rotate((0,0,0),(0,0,1),a)
 return s.translate((x,y,z))
def polygon(pts,z,h):return cq.Workplane("XY",origin=(0,0,z)).polyline(pts).close().extrude(h).val()
def ring(x,y,r,n=4,a=0):return [(x+r*cos(radians(a)+2*pi*i/n),y+r*sin(radians(a)+2*pi*i/n)) for i in range(n)]
def drill(s,pts,r,z=-80,h=200):return s.cut(*[cyl(x,y,z,r,h) for x,y in pts])
def bored(s,r=4.12):return drill(s,[(0,0)],r)
def dshaft(z,h,clear=0):
 return rod(4+clear,z,h).cut(box(-5,3.2+clear,z-1,10,5,h+2))
def dcut(s):return s.cut(dshaft(-60,150,.13))
def taper(s,pts,z,r=3.35,r2=1.7):
 return s.cut(*[cq.Solid.makeCone(r2,r,r-r2,V(x,y,z-r+r2)) for x,y in pts])
def key(a):return [(u,v) for u in (-29,5) for v in (-17.5,17.5)] if not a else [(u,v) for u in (-5,29) for v in (-17.5,17.5)]
def pitch(x):return ring(x,0,12,4,45)
def joint_holes(s,x,z):
 s=drill(s,pitch(x),1.7);s=drill(s,[(x,0)],4.15)
 return taper(s,pitch(x),z)
def gear(m,n,h,phase=0,thin=.11):
 # Standard 20 degree involutes. thin is total circular tooth thinning at pitch.
 rp=m*n/2;rb=rp*cos(pi/9);ro=rp+m;rf=rp-1.25*m;ri=max(rf,rb)
 def inv(r):
  t=acos(min(1,rb/r));return math.tan(t)-t
 def half(r):return pi/(2*n)+inv(rp)-inv(r)-thin/(2*rp)
 def pt(r,a):return V(r*cos(a),r*sin(a),0)
 def arc(r,start,stop):return cq.Edge.makeThreePointArc(pt(r,start),pt(r,(start+stop)/2),pt(r,stop))
 es=[];da=2*pi/n
 for j in range(n):
  a=radians(phase)+da*j;u=half(ri);v=half(ro)
  rr=[ri+(ro-ri)*(i/12)**1.5 for i in range(13)]
  if rf<ri:es.append(cq.Edge.makeLine(pt(rf,a-u),pt(ri,a-u)))
  es.append(cq.Edge.makeSpline([pt(r,a-half(r)) for r in rr]))
  es.append(arc(ro,a-v,a+v))
  es.append(cq.Edge.makeSpline([pt(r,a+half(r)) for r in reversed(rr)]))
  if rf<ri:es.append(cq.Edge.makeLine(pt(ri,a+u),pt(rf,a+u)))
  es.append(arc(rf,a+u,a+da-u))
 return cq.Solid.extrudeLinear(cq.Wire.assembleEdges(es),[],V(0,0,h))
P={};colors={};counts={};spec={}
def part(name,s,col='light',num=1,pr=True):
 s=s.clean()
 assert s.isValid() and len(s.Solids())==1,(name,len(s.Solids()))
 P[name]=s;colors[name]=col
 b=s.BoundingBox()
 spec[name]=[num,round(s.Volume()/1000,3),[round(i,2) for i in [b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax]]]
 print(name,spec[name],flush=True)
 if pr:
  counts[name]=num
  cq.exporters.export(trans(s,z=-b.zmin),f'STL/{name}.stl',tolerance=.025,angularTolerance=.095)
 return s
# Z 0..8 + 27 + 8. Countersunk guard screws enter from the outboard side.
tie=[(-39,15),(-39,-15),(0,41.5),(0,-41.5),(38,35),(38,-35),(76,24),(76,-24),(99.5,0)]
outline=[(-44,-19),(-23,-43),(3,-46),(43,-40),(82,-29),(104,-9),(104,9),(82,29),(43,40),(3,46),(-23,43),(-44,19)]
# grow rim around spacers to 5 mm. Face attachment for test fixture.
def base(k=0,front=False):
 pts=outline
 s=polygon(pts,0,8)
 if k:s=s.fuse(box(81,-20,0,79,40,8),cyl(160,0,0,20,8))
 s=drill(s,tie,1.7)
 if front:s=taper(s,tie,8)
 s=drill(s,[(45,0),(81,0)],10.1)
 s=drill(s,[(45,0),(81,0)],11.10,-1 if front else 1,8)
 s=drill(s,[(0,0)],22.3 if front else 10.1)
 s=drill(s,[(0,0)],23.61 if front else 11.10,-1 if front else 1,8)
 if not front:
  s=drill(s,[(81+u,v) for u,v in key(False)],1.7)
  s=taper(s,[(81+u,v) for u,v in key(False)],8)
  s=drill(s,[(-16,0),(16,0)],1.7)
  s=taper(s,[(-16,0),(16,0)],8)
  if k:s=joint_holes(s,160,8)
  else:
   anchors=[(-27,-22),(-27,22),(25,26),(25,-26)]
   s=taper(drill(s,anchors,2.3),anchors,8,4.4,2.3)
 return s
# Make a perimeter guard, the standoffs are built into the ring.
part('01_H_back',base(),num=1)
part('02_K_thigh',base(1),num=1)
part('03_cover',base(front=True),num=2)
wall=polygon(outline,0,27)
inside=cyl(0,0,-1,38.3,29).fuse(cyl(45,0,-1,31.2,29),cyl(81,0,-1,11,29))
wall=drill(wall.cut(inside),tie,1.7)
part('04_guard',wall,'dark',2)
part('05_D18',dcut(gear(.8,18,10,10)), 'orange',2)
gi=gear(.8,72,10).fuse(trans(gear(1.00,18,14,10),z=10))
gi=drill(gi,ring(0,0,18,6),4.7)
part('06_I72_18',bored(gi,4.04),'teal',2)
go=gear(1.00,72,12).fuse(rod(17.39,12,12))
go=drill(go,ring(0,0,24,8),4.8)
go=drill(dcut(go),pitch(0),1.7)
# Hex nut traps, flats 5.7 mm
for x,y in pitch(0):go=go.cut(polygon(ring(x,y,3.35,6),-.1,3.2))
part('07_O72',go,'orange',2)
part('08_D_spacer',bored(rod(6,0,15.4)),'teal',2)
part('09_O_spacer',bored(rod(6,0,12.4)),'teal',2)
# Add seats for fixture M4 bolts to rear plate. Clamping frame for nominal servo envelopes.
def sleeve(w):
 a,b=(-10.55,35.65) if w else (-35.65,10.55)
 ca=box(a-3,-21,0,b-a+6,42,49).cut(box(a,-12.75,-1,b-a,25.5,51))
 ca=drill(ca,key(w),1.68)
 ca=ca.cut(box(b-1 if w else a-5,-8,3,7,16,24))
 return ca
def cap(w):
 a,b=(-10.55,35.65) if w else (-35.65,10.55)
 s=drill(box(a-3,-21,0,b-a+6,42,4),key(w),1.68)
 return s.cut(box(-15 if not w else -6,-8,-1,21,16,6))
part('10_case_HK',sleeve(False),'dark',2)
part('11_lid_HK',cap(False),'teal',2)
# pilot blanks to match actual horn. Unfinished screw recesses require measurement
part('12_flange_D8',dcut(rod(10.2,0,9)),'metal',3)
part('13_sensor_bridge',drill(drill(box(-21,-12,0,42,24,3),[(-16,0),(16,0)],1.7),[(0,0)],5.1),'teal',2)
part('14_sensor_post',bored(rod(3,0,7),1.68),'metal',4)
# Shin + captive pawl, by hand on bench
braces=[(129,13),(129,-13)]
pk=[(160+u,v) for u,v in key(True)]
def shin():
 s=box(0,-18,0,160,36,8).fuse(cyl(0,0,0,20,8),cyl(160,0,0,24,8),box(154,-21,0,37,42,8))
 s=s.fuse(cyl(160,0,8,14.4,8),cyl(129,0,8,8,8))
 s=joint_holes(s,0,8)
 s=drill(s,[(160,0)],10.1);s=drill(s,[(160,0)],11.1,-1,9);s=drill(s,[(160,0)],11.1,9,8)
 s=drill(s,[(129,0)],2.84);s=drill(s,[(129,0)],4.08,6)
 s=taper(drill(s,pk+braces,1.7),pk+braces,8)
 for x in [40,69,98]:s=drill(s,[(x,0)],8.5)
 return s
part('15_shin',shin())
part('16_case_W',sleeve(True),'dark')
part('17_lid_W',cap(True),'teal')
part('18_lock_bridge',drill(bored(box(-8,-17,0,16,34,6),2.82),[(0,-13),(0,13)],1.72),'teal')
part('19_lock_post',bored(rod(3.2,0,27),1.72),'metal',2)
part('20_lock_collar',bored(rod(6,0,5),2.56).cut(cq.Solid.makeCylinder(1.25,8,V(0,0,2.5),V(1,0,0))),'orange',1)
lockholes=ring(0,0,31,24)
wheelholes=ring(0,0,19,6,0)
index=drill(drill(bored(rod(38,0,5),4.3),lockholes,2.8),wheelholes,1.7)
index=index.cut(*[cq.Solid.makeCone(3.35,1.7,1.65,V(x,y,0)) for x,y in wheelholes])
part('21_index_plate',index,'metal')
rim=dcut(rod(39,0,20))
rim=drill(rim,wheelholes,1.72)
rim=drill(rim,ring(0,0,22,6,30),7.2)
# flush nuts on outside of rim
for x,y in wheelholes:rim=rim.cut(polygon(ring(x,y,3.35,6),16.7,4))
part('22_rim',rim,'teal')
part('23_tire',rod(50,0,20).cut(rod(39,-1,22)),'dark')
# Test coupons, separate from assembly
s=box(0,0,0,130,62,7)
for x,y,r in [(30,31,23.61),(72,16,11.10),(72,46,11.0),(96,14,4.08),(116,14,4.12),(96,32,1.7),(116,32,2.8)]:s=drill(s,[(x,y)],r)
s=s.cut(trans(dshaft(-1,10,.13),106,48))
part('00_fits',s)
part('24_test_arm',joint_holes(drill(box(0,-16,0,174,32,8).fuse(rod(20,0,8)),[(x,0) for x in [50,100,150,160]],3.1),0,8),'light')
jig=box(-40,-39,0,136,78,6)
for x in [0,45,81]:
 jig=jig.fuse(cyl(x,0,6,6,1))
 if x==45:axle=cyl(x,0,7,3.90,29)
 else:axle=trans(dshaft(7,29,-.15),x,0)
 jig=jig.fuse(axle)
# gear D and O must rotate freely, need free shafts. remove axles on D and O; use insertable free dowels
jig=drill(jig,[(0,0),(81,0)],4.18,-1,39)
part('25_jig',jig)
sample=rod(3.96,0,7).fuse(dshaft(7,36,-.09))
part('26_sample_key',sample,'teal',2)
part('27_keeper',box(-7,-8,0,14,16,6.8).cut(box(-3,-.05,-1,6,9,9),rod(3,-1,9)),'orange')
# Hardware placeholders
part('bearing608',bored(rod(11,0,7),4),'metal',12,False)
part('bearing6807',bored(rod(23.5,0,7),17.5),'metal',2,False)
part('bush',bored(rod(4,0,10),2.5),'metal',1,False)
part('bolt5',rod(2.5,0,60).cut(cq.Solid.makeCylinder(1.05,7,V(0,-3.5,2),V(0,1,0))),'orange',1,False)
part('shaftD',rod(4,0,52.5).cut(box(-5,3.2,-1,10,2,30.1)),'metal',2,False)
part('shaftI',rod(4,0,43),'metal',2,False)
part('shaftO',rod(4,0,53).cut(box(-5,3.2,20.9,10,2,33)),'metal',2,False)
part('shaftW',rod(4,0,53.0).cut(box(-5,3.2,-1,10,2,12),box(-5,3.2,32.9,10,2,23)),'metal',1,False)
part('servo',box(-35,-12.36,-48,45.22,24.72,34.4),'blue',3,False)
part('horn',rod(10,0,2.6),'metal',3,False)
part('spring_envelope',bored(rod(4,0,20),3.2),'blue',1,False)
json.dump(spec,open('test/parts.json','w'),indent=2)
# Nominal rolling posture. O phase follows the link. Idler turns backwards.
rgb={'dark':'263848','light':'CBDBE0','orange':'F49738','teal':'158B8B','metal':'8392A3','blue':'385C86'}
assy=cq.Assembly(name='Paw160_J16_A')
places=[];shapes=[]
def place(g,x,y,z,t):
 def inner(name,u=0,v=0,w=0,a=0):
  if type(name)==int:name=next(i for i in P if i.startswith(f'{name:02d}_'))
  X=x+cos(radians(t))*u-sin(radians(t))*v;Y=y+sin(radians(t))*u+cos(radians(t))*v;Z=z+w
  c=rgb[colors[name]];col=cq.Color(*[int(c[k:k+2],16)/255 for k in (0,2,4)])
  pos=[g,name,X,Y,Z,a+t,c]
  places.append(pos)
  q=trans(P[name],X,Y,Z,t+a)
  shapes.append(q)
  assy.add(P[name],loc=cq.Location(V(X,Y,Z),V(0,0,1),t+a),name=f'{len(places):03d}_{g}_{name}',color=col)
 return inner
def motor(f,u,a,wheel=False):
 f(16 if wheel else 10,u,0,-49)
 f(17 if wheel else 11,u,0,-53)
 f('servo',u,0,0,180 if wheel else 0)
 f('horn',u,0,-13.6,a)
 f(12,u,0,-11,a)
def cassette(g,x,y,z,t,rel):
 f=place(g,x,y,z,t)
 f(1 if g=='H' else 2);f(3,0,0,35);f(4,0,0,8)
 f(5,81,0,9,16*rel);f(6,45,0,9,-4*rel);f(7,0,0,21,rel)
 f(8,81,0,19);f(9,0,0,8)
 for u in (0,45,81):
  f('bearing608',u,0,1)
  f('bearing608' if u else 'bearing6807',u,0,35)
 f('shaftD',81,0,-10,16*rel);f('shaftI',45,0,0,-4*rel);f('shaftO',0,0,0,rel)
 motor(f,81,16*rel)
 f(13,0,0,-10)
 for u in (-16,16):f(14,u,0,-7)
k=-sqrt(160**2-92.5**2);phi=degrees(atan2(92.5,-k))
cassette('H',0,0,0,0,phi)
cassette('K',k,-92.5,45,phi,-2*phi)
f=place('W',k,-92.5,90,-phi)
f(15)
for j in (0,9):f('bearing608',160,0,j+1 if j==0 else j)
motor(f,160,0,True)
f('shaftW',160,0,-10);f('bush',129,0,6);f('bolt5',129,0,-37)
f(18,129,0,-33)
for u,v in braces:f(19,u,v,-27)
f('spring_envelope',129,0,-27);f(20,129,0,-7);f(21,160,0,18)
f(22,160,0,23);f(23,160,0,23)
json.dump(places,open('test/pose.json','w'))
# Test AABB candidates using triangulation-free OCC solid intersection, not just projected clearances.
def audit():
 log=[];bb=[s.BoundingBox() for s in shapes]
 for i,s in enumerate(shapes):
  for j in range(i):
   a,b=bb[i],bb[j]
   if any(min(getattr(a,c+'max'),getattr(b,c+'max'))-max(getattr(a,c+'min'),getattr(b,c+'min'))<.0005 for c in 'xyz'):continue
   v=s.intersect(shapes[j]).Volume()
   if v>.001:log.append([i,places[i][:2],j,places[j][:2],round(v,5)]);print('CLASH',log[-1],flush=True)
 json.dump(log,open('test/clashes.json','w'),indent=2)
print('Export assembly',flush=True)
assy.export('CAD/Paw160-J16.step')
print('Clash check',flush=True)
audit()
print('done',flush=True)
