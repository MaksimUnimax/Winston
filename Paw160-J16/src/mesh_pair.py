"""Numerical radial-gap test on both nominal 72/18 profiles. Not a tolerance or contact-force check."""
import numpy as np,csv,math
from math import pi
def invol(a):
 a=np.clip(a,-1.,1.)
 q=np.arccos(a)
 return np.tan(q)-q
def limits(m,n):
 p=m*n/2
 return p,p*math.cos(pi/9),p+m,p-1.25*m
def half(m,n,r):
 p,b,o,f=limits(m,n)
 return pi/(2*n)+invol(b/p)-invol(b/r)-.11/(2*p)
def sample(m):
 p,b,o,f=limits(m,18)
 # contour sampled at flanks, tip, fillet-free radial root and floor
 radii=np.r_[np.linspace(f,b,32),np.linspace(b,o,151)]
 flank=half(m,18,radii)
 rr=np.r_[radii,radii,np.full(41,o),np.full(41,f)]
 u=np.r_[flank,-flank,np.linspace(-flank[-1],flank[-1],41),np.linspace(flank[0],2*pi/18-flank[0],41)]
 u=np.concatenate([u+pi+2*pi*i/18 for i in range(-3,4)]);rr=np.tile(rr,7)
 # radius of the 72-tooth profile as a function of local tooth angle
 pp,bb,oo,ff=limits(m,72)
 r=np.linspace(ff,oo,8193)
 phi=half(m,72,r)
 for deg in np.linspace(0,20,401):
  a=math.radians(deg);phase=u+pi/18+a
  X=45*m+rr*np.cos(phase);Y=rr*np.sin(phase)
  ao=np.abs((np.arctan2(Y,X)+a/4+pi/72)%(2*pi/72)-pi/72)
  ref=np.interp(ao,phi[::-1],r[::-1])
  gap=np.hypot(X,Y)-ref
  yield [m,deg,round(float(gap.min()),6)]
with open('test/mesh_pair.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,delimiter=';');w.writerow(['module_mm','pinion_deg','min_radial_difference_mm'])
 for m in [.8,1.]:
  a=list(sample(m));w.writerows(a)
  print(m,min(t[2] for t in a))
  assert min(t[2] for t in a)>0
