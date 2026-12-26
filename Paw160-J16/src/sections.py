"""Section contours. Execute in package directory after paw.py. Not NC paths."""
exec(open('src/paw.py').read().split('# Nominal rolling posture')[0].replace('if pr:', 'if False:'))
import ezdxf,csv
with open('profiles/index.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,delimiter=';');w.writerow(['Сечение','h от тыла, мм','Замкнутых контуров','Примитивов'])
 for i,zz in [(0,[3]),(1,[3]),(2,[3]),(3,[3]),(4,[12]),(5,[5]),(6,[5,14]),(7,[5,16]),(13,[1]),(15,[3,10]),(18,[3]),(21,[3]),(22,[8]),(24,[4])]:
  n=next(n for n in P if n.startswith(f'{i:02d}_'))
  for z in zz:
   wp=cq.Workplane('XY').add(P[n]).section(z).wires()
   assert wp.size()>0 and all(k.IsClosed() for k in wp.vals())
   prof=f'{n}_Z{z:02d}.dxf'
   cq.exporters.exportDXF(wp,'profiles/'+prof,approx='spline')
   doc=ezdxf.readfile('profiles/'+prof);assert not doc.audit().has_errors
   w.writerow([prof,z,wp.size(),len(doc.modelspace())])
print('All sections OK')
