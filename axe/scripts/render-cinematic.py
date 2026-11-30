"""Blender 4.x headless offline renderer. Original geometry, no reference footage."""
import bpy, sys, argparse, json, math, os
from pathlib import Path
from mathutils import Vector
from math import sin, cos, pi, sqrt
p=argparse.ArgumentParser(); p.add_argument('--scene',required=True);p.add_argument('--hdr',required=True);p.add_argument('--out',required=True);p.add_argument('--width',type=int,default=960);p.add_argument('--height',type=int,default=540);p.add_argument('--samples',type=int,default=24);p.add_argument('--times',default='0,5,11.6');p.add_argument('--film',action='store_true');p.add_argument('--denoise',action='store_true'); args=p.parse_args(sys.argv[sys.argv.index('--')+1:]); d=json.loads(Path(args.scene).read_text());out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=args.samples;sc.cycles.use_denoising=args.denoise;sc.cycles.max_bounces=10;sc.cycles.transmission_bounces=8;sc.cycles.glossy_bounces=4;sc.cycles.volume_bounces=2;sc.render.resolution_x=args.width;sc.render.resolution_y=args.height;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.render.fps=d['fps'];sc.render.film_transparent=False
try: sc.view_settings.view_transform='AgX'
except: pass
sc.view_settings.exposure=0.05
# Convert AXE's Y-up +Z-forward coordinates to Blender Z-up.
def xyz(v):return (v[0],-v[2],v[1])
def material(name,color,rough=.25,metal=0.,trans=0.,ior=1.45):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*color,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['IOR'].default_value=ior;b.inputs['Transmission Weight'].default_value=trans;return m,b
shell,b=material('Nacre • layered pink',(.78,.20,.25),.30,.02);b.inputs['Coat Weight'].default_value=.38;b.inputs['Coat Roughness'].default_value=.16;b.inputs['Subsurface Weight'].default_value=.055;b.inputs['Subsurface Radius'].default_value=(.24,.10,.055)
# Fine material maps are evaluated in object coordinates, not painted onto the image.
def microdetail(m,b,scale,strength,dist):
 n=m.node_tree.nodes;l=m.node_tree.links;tc=n.new('ShaderNodeTexCoord');noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=scale;noise.inputs['Detail'].default_value=3.;bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=strength;bump.inputs['Distance'].default_value=dist;l.new(tc.outputs['Object'],noise.inputs['Vector']);l.new(noise.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],b.inputs['Normal']);return noise
microdetail(shell,b,145,.14,.009);shell_bsdf=b;shell_bsdf.inputs['Emission Color'].default_value=(.63,.12,.15,1)
metal,b=material('Polished champagne metal',(.72,.51,.26),.17,.95)
pearl,b=material('Baroque pearl',(.78,.67,.61),.18,.16);b.inputs['Coat Weight'].default_value=.48;microdetail(pearl,b,84,.11,.006)
glass,b=material('Clear thick-wall perfume glass',(.98,1.,.995),.065,0,1.,1.47)
liquid,b=material('Fragrance liquid',(.82,.94,.89),.085,0,1.,1.36)
# Bottle label uses the same original typographic mask. Correct texture orientation via UVs.
label,b=material('Printed ivory label',(.9,.84,.73),.48);im=bpy.data.images.new('Brand mask',width=d['label']['width'],height=d['label']['height'],alpha=False);import array
pix=array.array('f');w=d['label']['width'];h=d['label']['height'];raw=d['label']['data'];
for row in range(h-1,-1,-1):
 for ink in raw[row*w:(row+1)*w]:
  f=ink/255.;pix.extend((.86*(1-f)+.025*f,.79*(1-f)+.025*f,.67*(1-f)+.02*f,1.))
im.pixels.foreach_set(pix);im.pack();tex=label.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im;label.node_tree.links.new(tex.outputs['Color'],b.inputs['Base Color'])
# Real hollow glass: outer closed surface plus reverse-wound inner surface.
def obj(name,parts,mat):
 v=[];faces=[]
 for key,reverse in parts:
  m=d['meshes'][key];off=len(v);v.extend(xyz(m['positions'][i:i+3]) for i in range(0,len(m['positions']),3));idx=m['indices'];faces.extend(tuple(off+x for x in (idx[i:i+3][::-1] if reverse else idx[i:i+3])) for i in range(0,len(idx),3))
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],faces);mesh.update();o=bpy.data.objects.new(name,mesh);sc.collection.objects.link(o);o.data.materials.append(mat)
 for poly in mesh.polygons:poly.use_smooth=True
 if name=='label':
  uv=mesh.uv_layers.new(name='Label');
  for poly in mesh.polygons:
   for loop in poly.loop_indices:
    q=mesh.vertices[mesh.loops[loop].vertex_index].co;uv.data[loop].uv=(q.x/.498+.5,q.z/.388+.5)
 return o
base=obj('shell',[('shell',False)],shell);lid=obj('lid',[('shell',True)],shell);hinge=obj('hinge',[('hinge',False)],shell)
products=[obj('glass',[('glass',False),('glassInner',True)],glass),obj('liquid',[('liquid',False)],liquid),obj('neck',[('neck',False)],metal),obj('cap',[('cap',False)],pearl),obj('label',[('label',False)],label)]
# Match the runtime transforms via vertex transforms (lid) and rigid matrices (bottle).
from mathutils import Matrix
A=Matrix(((1,0,0),(0,0,-1),(0,1,0)));Ai=A.inverted()
# Mirror lid in local Y then hinge rotation. Negative scale is intentional.
for v in lid.data.vertices: v.co.z=.065-v.co.z
lid_origin=Vector(xyz((0,0,-.85)))
for v in lid.data.vertices:v.co-=lid_origin
lid.location=lid_origin
# A physical undulating water surface; materials use transmission, not a screen-space substitute.
water,b=material('Ocean dielectric',(.43,.75,.77),.14,0,1.,1.333);microdetail(water,b,14,.12,.015)
N=180;span=24.;vs=[];fs=[]
for j in range(N+1):
 for i in range(N+1):vs.append((span*(i/N-.5),span*(j/N-.5),-.18))
for j in range(N):
 for i in range(N):k=j*(N+1)+i;fs.append((k,k+1,k+N+2,k+N+1))
wm=bpy.data.meshes.new('Wave surface');wm.from_pydata(vs,[],fs);wm.update();wo=bpy.data.objects.new('Ocean',wm);sc.collection.objects.link(wo);wo.data.materials.append(water)
for f in wm.polygons:f.use_smooth=True
# The finite central tessellated patch joins a flat outer skirt. No exposed edge within the camera field.
outer=220.;edge=span*.5;sv=[(-edge,-edge,-.18),(edge,-edge,-.18),(edge,edge,-.18),(-edge,edge,-.18),(-outer,-outer,-.18),(outer,-outer,-.18),(outer,outer,-.18),(-outer,outer,-.18)];sf=[(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)];sm=bpy.data.meshes.new('Ocean horizon skirt');sm.from_pydata(sv,[],sf);sm.update();so=bpy.data.objects.new('Ocean horizon skirt',sm);sc.collection.objects.link(so);so.data.materials.append(water)
# A dark teal seabed provides a credible refracted background instead of a flat color.
sea,b=material('Deep ocean',(.006,.045,.055),.84);bpy.ops.mesh.primitive_plane_add(size=440,location=(0,0,-24));bpy.context.object.data.materials.append(sea)
world=bpy.data.worlds.new('Photographic studio illumination');sc.world=world;world.use_nodes=True;n=world.node_tree.nodes;l=world.node_tree.links;env=n.new('ShaderNodeTexEnvironment');env.image=bpy.data.images.load(args.hdr);env.image.pack();l.new(env.outputs['Color'],n.get('Background').inputs['Color']);n.get('Background').inputs['Strength'].default_value=.75
# Camera-facing horizon is an original sky, while photographic HDR lights the surfaces.
texcoord=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');l.new(texcoord.outputs['Normal'],sep.inputs[0]);ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.12,.29,.34,1);ramp.color_ramp.elements[1].color=(.70,.40,.40,1);l.new(sep.outputs['Z'],ramp.inputs['Fac']);sky=n.new('ShaderNodeBackground');l.new(ramp.outputs['Color'],sky.inputs['Color']);sky.inputs['Strength'].default_value=.65;lp=n.new('ShaderNodeLightPath');mix=n.new('ShaderNodeMixShader');l.new(lp.outputs['Is Camera Ray'],mix.inputs[0]);l.new(n.get('Background').outputs[0],mix.inputs[1]);l.new(sky.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],n.get('World Output').inputs['Surface'])
# Bounded underwater atmosphere. Separate volume avoids placing fog above the waterline.
vol=bpy.data.materials.new('Underwater atmosphere');vol.use_nodes=True;vn=vol.node_tree.nodes;vl=vol.node_tree.links;vn.remove(vn.get('Principled BSDF'));absorb=vn.new('ShaderNodeVolumeAbsorption');absorb.inputs['Color'].default_value=(.12,.52,.61,1);absorb.inputs['Density'].default_value=.19;scatter=vn.new('ShaderNodeVolumeScatter');scatter.inputs['Color'].default_value=(.20,.47,.54,1);scatter.inputs['Density'].default_value=.019;scatter.inputs['Anisotropy'].default_value=.35;add=vn.new('ShaderNodeAddShader');vl.new(absorb.outputs[0],add.inputs[0]);vl.new(scatter.outputs[0],add.inputs[1]);vl.new(add.outputs[0],vn.get('Material Output').inputs['Volume']);bpy.ops.mesh.primitive_cube_add(size=2,location=(0,0,-12.10));fog=bpy.context.object;fog.name='Underwater volume';fog.scale=(200,200,11.9);fog.data.materials.append(vol)
# Studio softboxes and warm sun, reusable without reference assets.
def area(name,loc,power,size,color,target):
 data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='RECTANGLE';data.size=size;data.size_y=size*.42;data.color=color;o=bpy.data.objects.new(name,data);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
area('Warm key',(-3,-4,6),420,4,(1.,.76,.68),(0,0,0));area('Cool fill',(4,2,2),260,3,(.62,.88,1.),(0,0,-.5));area('Underwater edge',(-2,-1,-3),65,2,(.38,.85,1.),(0,-1,-1));area('Pearl bounce',(-1,-3,-1.8),90,2.5,(1.,.68,.56),(0,0,.05));area('Product front',(1.2,-2.8,-1.2),55,2.,(.78,.92,1.),(0,-1,-1.2))
# Directional light shafts in the bounded volume. Artistic fills, not a physical sunlight forecast.
spot=bpy.data.lights.new('Surface shafts','SPOT');spot.energy=650;spot.color=(.72,.90,1.);spot.spot_size=.50;spot.spot_blend=.58;spot.shadow_soft_size=.22;sp=bpy.data.objects.new('Surface shafts',spot);sc.collection.objects.link(sp);sp.location=(-2.7,-.7,3.8);sp.rotation_euler=(Vector((.5,-1,-4))-sp.location).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=24
# Frame each pose using exactly the same canonical camera and projection as the runtime.
def pose_at(t):return d['poses'][min(len(d['poses'])-1,max(0,round(t/d['duration']*(len(d['poses'])-1))))]
def smooth(a,b,x):q=max(0,min(1,(x-a)/(b-a)));return q*q*(3-2*q)
def set_pose(t):
 pose=pose_at(t);shell_bsdf.inputs['Emission Strength'].default_value=.22*pose['depth'];lid.rotation_euler.x=-pose['lid'];b=pose['bottle'];R=A@Matrix.Rotation(-b[3],3,'X')@Ai
 # AXE rotateYZ is a negative X rotation. Blender basis conversion preserves X.
 for o in products:o.location=xyz(b[:3]);o.rotation_euler=R.to_euler();o.scale=(pose['scale'],)*3;o.hide_render=not pose['visible']
 for v,(x,y,z) in zip(wm.vertices,vs):
  # x,y corresponds to AXE x,-z. Shelter around the stationary shell.
  q=-y;wave=.044*sin(1.8*x+1.25*q+t*.73)+.019*sin(-2.7*x+3.7*q-t*1.13)+.008*sin(6.4*x-3.8*q+t*1.45);v.co.z=-.18+wave*(1-.82*math.exp(-(x*x+q*q)*1.25))*(1-smooth(span*.38,span*.5,max(abs(x),abs(q))))
 wm.update();cam.location=xyz(pose['camera']);cam.rotation_euler=(Vector(xyz(pose['target']))-cam.location).to_track_quat('-Z','Y').to_euler();aspect=args.width/args.height;focal=(1.68-.36*smooth(.7,1.6,pose['lid'])*(1-pose['horizon'])-.58*smooth(.05,1.05,-pose['camera'][1]))*min(1,aspect*1.25);prod=smooth(9.6,10,t);cam.data.lens=24*focal*(1+.24*prod);cam.data.shift_x=.095*prod if aspect>1 else 0;cam.data.shift_y=0 if aspect>1 else .08-.195*prod
# Film renders to numbered PNGs for deterministic external encoding; no giant render by default.
times=[i/d['fps'] for i in range(len(d['poses']))] if args.film else [float(t) for t in args.times.split(',')]
for i,t in enumerate(times):set_pose(t);sc.render.filepath=str(out/(f'frame_{i:05d}.png' if args.film else f'shot_{t:04.1f}.png'));bpy.ops.render.render(write_still=True)
# Save editable last scene for professional asset iteration.
bpy.ops.wm.save_as_mainfile(filepath=str(out/'cinematic.blend'))
