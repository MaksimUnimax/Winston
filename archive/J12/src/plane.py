"""Проверка плоского макета передней лапы. Python 3, без зависимостей.
Нулевая точка X на грани подступенка, Z на нижней плоскости.
Подъём, затем та же траектория в обратном порядке. Без динамики."""
import math
from math import hypot, degrees, atan2, acos, sqrt, cos, sin, radians
L=160.0
A,B=-20.,345.
def path(h):
 for n in range(round(20+h)+1):yield (-65.,50.+n)
 for n in range(1,136):yield (-65.+n,70.+h)
 for n in range(1,21):yield (70.,70.+h-n)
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
