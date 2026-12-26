import cadquery as c,json
q=c.importers.importStep('CAD/Paw160-J16.step')
l=q.solids().vals();print('solids',len(l),flush=True);b=q.val().BoundingBox()
print('bounds',b.xlen,b.ylen,b.zlen,flush=True)
l0=json.load(open('test/pose.json'));assert len(l)==len(l0)
print('invalid',[(i,x.Volume()) for i,x in enumerate(l) if not x.isValid()],flush=True)
print('volume (cm3)',sum(i.Volume() for i in l)/1000)
