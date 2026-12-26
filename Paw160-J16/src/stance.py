"""Small loaded-stance subproblem, locked tire rolls with the whole shin. Geometry only."""
import plane as p, math,csv
p.A=-20.
def calc(x,h):
 p.B=h
 k,l,a,b,_=p.solve(x,50)
 return k,l,a,b,math.atan2(50-l,x-k)
d0=calc(-65,345)[-1]
w=[]
for i in range(31):
 h=345-i;x=-65
 for j in range(60):
  k,l,a,b,d=calc(x,h);x=-65-50*(d-d0)
 assert abs(x+65+50*(calc(x,h)[-1]-d0))<1e-5
 w.append([i,h,x,k,l,a,b,math.degrees(d),x+65,abs(x-p.A)*.06695325,abs(x-k)*.06695325])
print(w[0],w[-1])
with open('test/stance.csv','w',encoding='utf-8-sig',newline='') as f:
 c=csv.writer(f,delimiter=';');c.writerow(['down_mm','Hz','Wx','Kx','Kz','H_deg','K_deg','shin_deg','roll_mm','H_Nm_Fz_only','K_Nm_Fz_only'])
 for q in w:c.writerow([round(s,5) for s in q])
