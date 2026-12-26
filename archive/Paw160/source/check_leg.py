"""Проверка плоского макета передней лапы. Python 3, без зависимостей.
Нулевая точка X на грани подступенка, Z на нижней плоскости.
Подъём, затем та же траектория в обратном порядке. Без динамики."""
import math
from math import hypot, degrees, atan2, acos, sqrt, cos, sin, radians
L=160.0
A,B=-20.,345.
def path(h):
 for n in range(round(20+h)+1):yield (-65.,45.+n)
 for n in range(1,136):yield (-65.+n,65.+h)
 for n in range(1,21):yield (70.,65.+h-n)
def solve(x,z):
 dx,dz=x-A,z-B
 r=hypot(dx,dz)
 assert 0<r<2*L
 f=sqrt(L*L-r*r/4)/r
 kx,kz=A+dx/2+dz*f,B+dz/2-dx*f
 alpha=degrees(atan2(kx-A,B-kz))
 beta=degrees(2*acos(r/(2*L)))
 assert abs(A+L*(sin(radians(alpha))+sin(radians(alpha+beta)))-x)<1e-6
 assert abs(B-L*(cos(radians(alpha))+cos(radians(alpha+beta)))-z)<1e-6
 return kx,kz,alpha,beta,r
def test(h,d):
 # Соседние ступени при большей глубине отодвигаются. Ход проверяем при 270 и 300 мм.
 # Приращение центра колеса 1 мм. Диаметр условного корпуса сустава 76, ширина звена 36.
 def dist(x,z):
  return min(hypot(max(0,-x),max(0,z-h)),hypot(max(0,-d-x),max(0,z)),hypot(max(0,d-x),max(0,z-2*h)))
 def bar(p,q,x,z):
  # 160 равных интервалов вдоль каждого звена
  return min(dist(p+(x-p)*i/160,q+(z-q)*i/160) for i in range(161))-18
 def ptdist(P,Q,x,z):
  t=max(0,min(1,((x-A)*(P-A)+(z-B)*(Q-B))/L**2))
  return hypot(x-A-t*(P-A),z-B-t*(Q-B))
 out=[]
 for x,z in path(h):
  k,l,a,b,r=solve(x,z)
  assert dist(x,z)>=45-1e-6
  gaps=[dist(k,l)-38,dist(A,B)-38,bar(k,l,x,z),bar(A,B,k,l),r-45-38,ptdist(k,l,x,z)-45-18]
  assert min(gaps)>0,(h,d,x,z,gaps)
  out.append([a,b,r,min(gaps)])
 aa,bb,rr,g=zip(*out)
 assert (max(bb)-min(bb))*3<360 and (max(aa)-min(aa))*3<360
 return [h,d,len(out),min(aa),max(aa),min(bb),max(bb),min(rr),max(rr),min(g)]
if __name__=='__main__':
 print('H D N alpha_min alpha_max beta_min beta_max reach_min reach_max min_sampled_gap')
 for H in range(150,181):
  for D in (270,300):
   print(*[round(i,3) for i in test(H,D)])
