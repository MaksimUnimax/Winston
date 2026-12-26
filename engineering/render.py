import os,sys,math,json,bpy
from mathutils import Vector,Matrix
from pathlib import Path
base = Path(__file__).resolve().parent
os.chdir(base / 'kit')
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
S.render.engine='CYCLES';S.cycles.samples=14;S.cycles.max_bounces=4;S.cycles.use_denoising=False
S.render.film_transparent=True
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA'
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
S.world=bpy.data.worlds.new('World');S.world.use_nodes=True
S.world.node_tree.nodes.get('Background').inputs[0].default_value=(.82,.88,1,1)
S.world.node_tree.nodes.get('Background').inputs[1].default_value=.5
materials={}
def mat(c):
 if c not in materials:
  a=bpy.data.materials.new(c);a.use_nodes=True
  bs=a.node_tree.nodes.get('Principled BSDF')
  bs.inputs['Base Color'].default_value=tuple((int(c[k:k+2],16)/255)**2.1 for k in (0,2,4))+(1,)
  bs.inputs['Metallic'].default_value=.52 if c=='8392A3' else .14
  bs.inputs['Roughness'].default_value=.38
  materials[c]=a
 return materials[c]
rows=json.load(open('test/pose.json'));spec=json.load(open('test/parts.json'))
objs=[]
for i,(g,n,x,y,z,ang,c) in enumerate(rows):
 file='STL/'+n+'.stl'
 if os.path.isfile(file):
  bpy.ops.wm.stl_import(filepath=os.path.abspath(file))
  o=bpy.context.object;o.location=(x,y,z);o.rotation_euler.z=math.radians(ang)
 elif n=='servo':
  bpy.ops.mesh.primitive_cube_add(size=1,location=(x+(-12.39 if g!='W' else 12.39)*math.cos(math.radians(ang-(180 if g=='W' else 0))),y+(-12.39 if g!='W' else 12.39)*math.sin(math.radians(ang-(180 if g=='W' else 0))),z-30.8))
  o=bpy.context.object;o.rotation_euler.z=math.radians(ang);o.scale=(45.22,24.72,34.4)
 else:
  b=spec[n][2]
  bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=b[3],depth=b[5],location=(x,y,z+b[5]/2))
  o=bpy.context.object
  if n.startswith('bearing'):
   bvel=o.modifiers.new('Edges','BEVEL');bvel.width=.8;bvel.segments=3
 o.data.materials.append(mat(c));o.name=g+'-'+n;objs.append(o)
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';S.camera=cam;cam.data.clip_end=3000
def aim(obj,target):
 obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
for ll,e,sz in [((-320,280,450),4000000,420),((180,-100,480),1300000,340),((170,120,-300),3300000,300)]:
 bpy.ops.object.light_add(type='AREA',location=ll)
 l=bpy.context.object;l.data.energy=e;l.data.shape='DISK';l.data.size=sz;aim(l,(0,-90,35))
def view(name,v,target,scale,w,h,sel):
 for o,row in zip(objs,rows):o.hide_render=not sel(*row[:2])
 cam.location=Vector(target)+Vector(v).normalized()*870;d=Vector(v).normalized();right=Vector((0,1,0)).cross(d).normalized();up=d.cross(right);cam.rotation_euler=Matrix((right,up,d)).transposed().to_euler();cam.data.ortho_scale=scale
 S.render.resolution_x=w;S.render.resolution_y=h;S.render.resolution_percentage=100
 S.render.filepath=str(base / (name+'.png'));bpy.ops.render.render(write_still=True)
view('iso',(.43,.32,1),(-28,-87,38),367,1260,1230,lambda g,n:True)
view('reducer',(.14,-.3,1),(29,0,9),184,1260,780,lambda g,n:g=='H' and not(n.startswith(('03','04','bearing6807'))))
view('brake',(-.25,.25,-1),(-24,-166,86),143,1060,880,lambda g,n:g=='W' and not(n.startswith(('16','17','servo','12','horn','15'))))
