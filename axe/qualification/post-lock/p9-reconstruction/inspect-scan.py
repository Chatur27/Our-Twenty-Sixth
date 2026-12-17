import bpy,sys,numpy as np, json
from mathutils import Vector
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:];p=Path(args[0]);out=Path(args[1]);out.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(p));obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
a=np.array([list(o.matrix_world@v.co) for o in obs for v in o.data.vertices]);lo=a.min(0);hi=a.max(0);c=(lo+hi)/2;extent=hi-lo
print('SCAN BOUNDS',lo,hi,'extent',extent,'meshes',len(obs),'faces',sum(len(o.data.polygons) for o in obs))
data={'source':p.name,'bounds':[lo.tolist(),hi.tolist()],'extents':extent.tolist(),'meshes':len(obs),'faces':sum(len(o.data.polygons) for o in obs)}
(out/'geometry.json').write_text(json.dumps(data,indent=2))
# Normalize with original orientation unchanged.
for o in obs:
    m=o.matrix_world.copy()
    for v in o.data.vertices:v.co=(m@v.co-Vector(c))/max(extent)
    from mathutils import Matrix
    o.matrix_world=Matrix.Identity(4)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=20;sc.cycles.use_denoising=False
sc.render.resolution_x=320;sc.render.resolution_y=320;sc.render.resolution_percentage=100
sc.world.color=(.35,.35,.35);sc.view_settings.view_transform='AgX'
for name,loc,energy,size in [('key',(2,-3,3),420,3),('fill',(-2,3,1),250,2)]:
  l=bpy.data.lights.new(name,'AREA');l.energy=energy;l.shape='DISK';l.size=size;o=bpy.data.objects.new(name,l);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
camera=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'));sc.collection.objects.link(camera);sc.camera=camera;camera.data.type='ORTHO';camera.data.ortho_scale=1.15
for name,loc in [('posx',(2,0,0)),('negx',(-2,0,0)),('posy',(0,2,0)),('negy',(0,-2,0)),('posz',(0,0,2)),('negz',(0,0,-2))]:
    camera.location=loc;camera.rotation_euler=(-camera.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
