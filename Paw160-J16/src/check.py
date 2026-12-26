"""Python 3 + NumPy. Dimensioned interface envelopes only. Not a dynamics or safety analysis."""
import numpy as np, math,csv
from plane import *
from pathlib import Path
out=Path('test');out.mkdir(exist_ok=True)
rim=[(-44,-19),(-23,-43),(3,-46),(43,-40),(82,-29),(104,-9),(104,9),(82,29),(43,40),(3,46),(-23,43),(-44,19)]
def rect(left,right,w):return [(left,-w),(right,-w),(right,w),(left,w)]
def polygon(frame,pts):
 origin,c,s=frame
 return np.array([origin+[0,0]+np.stack([c*u-s*v,s*u+c*v],1) for u,v in pts]).transpose(1,0,2)
def sat_sep(a,b):
 # positive = found separating line. Conservative minimum estimate along a separating axis
 sep=np.full(len(a),-1000.)
 for f in (a,b):
  normals=f-np.roll(f,1,1);normals=np.stack([-normals[:,:,1],normals[:,:,0]],2)
  normals/=np.linalg.norm(normals,axis=2)[:,:,None]
  qa=a@normals.transpose(0,2,1);qb=b@normals.transpose(0,2,1)
  sep=np.maximum(sep,np.maximum((qa.min(1)-qb.max(1)).max(1),(qb.min(1)-qa.max(1)).max(1)))
 return sep
def stair_gap(p,h,d):
 best=1e6
 for j in [-1,0,1]:
  # each vertex and edges interpolated every <=1 mm vs three lower-right quadrants
  for i in range(p.shape[1]):
   a=p[:,i];diff=p[:,i-1]-a
   n=math.ceil(np.linalg.norm(diff,axis=1).max())
   pts=a[:,None,:]+diff[:,None,:]*np.linspace(0,1,n+1)[None,:,None]
   dx,dz=np.maximum(0,j*d-pts[:,:,0]),np.maximum(0,pts[:,:,1]-(j+1)*h)
   best=min(best,float(np.sqrt((dx*dx+dz*dz).min())))
 return best
def analyze(h,d):
 pts=np.array([[x,z,*solve(x,z)] for x,z in path(h)])
 x,z,k,l,a,b,r=pts.T
 H=np.stack([x*0+A,x*0+B],1);K=np.stack([k,l],1);W=np.stack([x,z],1)
 fh=H,x*0+1,x*0;fk=K,(A-k)/L,(B-l)/L;fw=K,(x-k)/L,(z-l)/L
 # Output envelope offset is the axis normal to the drawing. Only compare overlapping strips.
 hp=polygon(fh,rim);kp=polygon(fk,rim);kt=polygon(fk,rect(70,180,20))
 km=polygon(fk,rect(42.35,94.55,21));wm=polygon(fw,rect(146.45,198.65,21))
 wp=polygon(fw,rect(121,137,17));ws=polygon(fw,rect(-20,117,18))
 ks=polygon(fk,rect(-21,21,12))
 gaps=[sat_sep(one,other).min() for one,other in [(hp,km),(hp,ks),(hp,wm),(kp,wm),(kt,wm),(kp,wp),(kt,wp)]]
 gap=min(stair_gap(p,h,d) for p in (hp,kp,kt,km,wm,wp,ws))
 tread=min(np.hypot(np.maximum(0,j*d-x),np.maximum(0,z-(j+1)*h)).min()-50 for j in [-1,0,1])
 if h in [150,180] and d==270:
  with open(out/f'path_{h}.csv','w',encoding='utf-8-sig',newline='') as f:
   w=csv.writer(f,delimiter=';');w.writerow(['n','Wx','Wz','Kx','Kz','H_deg','K_deg','HW_mm','motorH_rev_from_start','motorK_rev_from_start'])
   for i,p in enumerate(pts):w.writerow([i]+[round(q,5) for q in list(p)+[(a[i]-a[0])*16/360,(b[i]-b[0])*16/360]])
 return [h,d,len(x),a.min(),a.max(),b.min(),b.max(),r.min(),r.max(),gap,tread,*gaps]
if __name__=='__main__':
 with open(out/'clearance.csv','w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f,delimiter=';');w.writerow('h d n Hmin Hmax Kmin Kmax rmin rmax fixed_to_stairs tire_to_stairs H_Kmotor H_Ksensor H_Wmotor K_Wmotor thigh_Wmotor K_lock thigh_lock'.split())
  mat=[]
  for h in range(150,181):
   for d in [270,300]:
    u=analyze(h,d);mat.append(u);w.writerow([round(q,5) for q in u])
  t=np.array(mat)
  print('min',t.min(0).round(3),'max',t.max(0).round(3),'sum',t[:,2].sum())
  print('180',t[-1].round(3))
  assert t[:,10].min()>-1e-6 and t[:,9].min()>0 and t[:,11:].min()>0
