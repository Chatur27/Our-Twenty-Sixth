"""Blender 4.x headless offline renderer. Original geometry, no reference footage."""
import bpy, bmesh, sys, argparse, json, math, os
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from math import sin, cos, pi, sqrt
p=argparse.ArgumentParser(); p.add_argument('--scene',required=True);p.add_argument('--hdr',required=True);p.add_argument('--out',required=True);p.add_argument('--width',type=int,default=960);p.add_argument('--height',type=int,default=540);p.add_argument('--samples',type=int,default=24);p.add_argument('--times',default='0,5,11.6');p.add_argument('--film',action='store_true');p.add_argument('--denoise',action='store_true');p.add_argument('--frame-start',type=int,default=0);p.add_argument('--frame-end',type=int);p.add_argument('--no-blend',action='store_true');p.add_argument('--optical-test',choices=['baseline','cap-glossy-off','clear-crossing','clear-sky-crossing','hdr-visible-isolation','hdr-material-refinement','hdr-art-direction','hdr-art-dry-bowl','hdr-art-label-probe','hdr-art-final','hdr-art-no-liquid','hdr-art-no-studio','hdr-art-no-world','hdr-art-volume-probe','hdr-art-underfill','hdr-art-liquid-link','hdr-art-edge-rig','hdr-art-underside-polish','hdr-art-polish'],default='hdr-visible-isolation'); args=p.parse_args(sys.argv[sys.argv.index('--')+1:]); d=json.loads(Path(args.scene).read_text());out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
art_variant=args.optical_test.startswith('hdr-art-')
dry_bowl=args.optical_test in ('hdr-art-dry-bowl','hdr-art-final','hdr-art-no-liquid','hdr-art-no-studio','hdr-art-no-world','hdr-art-volume-probe','hdr-art-underfill','hdr-art-liquid-link','hdr-art-edge-rig','hdr-art-underside-polish','hdr-art-polish')
label_final=args.optical_test=='hdr-art-final'
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=args.samples;sc.cycles.use_denoising=args.denoise;sc.cycles.max_bounces=10;sc.cycles.transmission_bounces=8;sc.cycles.glossy_bounces=4;sc.cycles.volume_bounces=2;sc.render.resolution_x=args.width;sc.render.resolution_y=args.height;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.render.fps=d['fps'];sc.render.film_transparent=False
try: sc.view_settings.view_transform='AgX'
except: pass
sc.view_settings.exposure=-.12
sc.cycles.use_adaptive_sampling=True
sc.cycles.adaptive_threshold=.035
# Convert AXE's Y-up +Z-forward coordinates to Blender Z-up.
def xyz(v):return (v[0],-v[2],v[1])
def material(name,color,rough=.25,metal=0.,trans=0.,ior=1.45):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*color,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['IOR'].default_value=ior;b.inputs['Transmission Weight'].default_value=trans;return m,b
shell,b=material('Nacre • layered rose ivory',(.65,.30,.32),.32,.02);b.inputs['Coat Weight'].default_value=.24;b.inputs['Coat Roughness'].default_value=.26;b.inputs['Subsurface Weight'].default_value=.045;b.inputs['Subsurface Radius'].default_value=(.24,.10,.055)
# Wide rose/ivory growth bands with restrained microtexture.
n=shell.node_tree.nodes;l=shell.node_tree.links;tc=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Generated'],sep.inputs[0]);noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=5.5;noise.inputs['Detail'].default_value=4.;l.new(tc.outputs['Generated'],noise.inputs['Vector']);mix=n.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.inputs[0].default_value=.38;l.new(sep.outputs['Y'],mix.inputs[1]);l.new(noise.outputs['Fac'],mix.inputs[2]);r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.06;r.color_ramp.elements[0].color=(.22,.046,.067,1);r.color_ramp.elements[1].position=.94;r.color_ramp.elements[1].color=(.78,.53,.43,1);r.color_ramp.elements.new(.38).color=(.48,.13,.17,1);r.color_ramp.elements.new(.68).color=(.76,.34,.30,1);l.new(mix.outputs[0],r.inputs[0]);l.new(r.outputs['Color'],b.inputs['Base Color']);rough=n.new('ShaderNodeMapRange');rough.inputs['To Min'].default_value=.24;rough.inputs['To Max'].default_value=.40;l.new(noise.outputs['Fac'],rough.inputs['Value']);l.new(rough.outputs['Result'],b.inputs['Roughness'])
if 'Thin Film Thickness' in b.inputs and 'Thin Film IOR' in b.inputs:b.inputs['Thin Film Thickness'].default_value=280.;b.inputs['Thin Film IOR'].default_value=1.40
# Fine material maps are evaluated in object coordinates, not painted onto the image.
def microdetail(m,b,scale,strength,dist):
 n=m.node_tree.nodes;l=m.node_tree.links;tc=n.new('ShaderNodeTexCoord');noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=scale;noise.inputs['Detail'].default_value=3.;bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=strength;bump.inputs['Distance'].default_value=dist;l.new(tc.outputs['Object'],noise.inputs['Vector']);l.new(noise.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],b.inputs['Normal']);return noise
microdetail(shell,b,145,.23,.006)
nodes=shell.node_tree.nodes;links=shell.node_tree.links
growth=nodes.new('ShaderNodeTexWave');growth.wave_type='RINGS';growth.rings_direction='Y';growth.inputs['Scale'].default_value=16.;growth.inputs['Distortion'].default_value=2.3;growth.inputs['Detail'].default_value=3.;growth.inputs['Detail Scale'].default_value=1.5
links.new(nodes.new('ShaderNodeTexCoord').outputs['Generated'],growth.inputs['Vector'])
ridge=nodes.new('ShaderNodeBump');ridge.inputs['Strength'].default_value=.29;ridge.inputs['Distance'].default_value=.009
if b.inputs['Normal'].is_linked:links.new(b.inputs['Normal'].links[0].from_socket,ridge.inputs['Normal'])
links.new(growth.outputs['Color'],ridge.inputs['Height']);links.new(ridge.outputs['Normal'],b.inputs['Normal'])
shell_bsdf=b;shell_bsdf.inputs['Emission Color'].default_value=(.56,.17,.18,1)
if art_variant:
 # Ivory nacre with rose growth layers and spatially varying thin-film interference.
 for e in r.color_ramp.elements:
  p0=e.position
  e.color=(.28,.13,.12,1) if p0<.1 else ((.54,.31,.25,1) if p0<.5 else ((.83,.68,.55,1) if p0<.8 else (.91,.84,.72,1)))
 rough.inputs['To Min'].default_value=.19;rough.inputs['To Max'].default_value=.36
 b.inputs['Coat Weight'].default_value=.35;b.inputs['Coat Roughness'].default_value=.20
 b.inputs['Subsurface Weight'].default_value=.055
 if 'Thin Film Thickness' in b.inputs:
  variation=nodes.new('ShaderNodeMapRange');variation.inputs['To Min'].default_value=155.;variation.inputs['To Max'].default_value=410.;links.new(noise.outputs['Fac'],variation.inputs['Value']);links.new(variation.outputs['Result'],b.inputs['Thin Film Thickness'])
 shell_bsdf.inputs['Emission Color'].default_value=(.36,.22,.17,1)
metal,b=material('Polished champagne metal',(.72,.51,.26),.17,.95)
pearl,b=material('Baroque pearl',(.78,.67,.61),.18,.16);b.inputs['Coat Weight'].default_value=.48;microdetail(pearl,b,84,.11,.006)
glass,b=material('Clear thick-wall perfume glass',(.98,1.,.995),.065,0,1.,1.47)
if args.optical_test=='hdr-material-refinement':b.inputs['Roughness'].default_value=.095
if art_variant:b.inputs['Roughness'].default_value=.083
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
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],faces);mesh.update();bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=0.000001);bm.to_mesh(mesh);bm.free();mesh.update();o=bpy.data.objects.new(name,mesh);sc.collection.objects.link(o);o.data.materials.append(mat)
 for poly in mesh.polygons:poly.use_smooth=True
 if name=='label':
  uv=mesh.uv_layers.new(name='Label');
  for poly in mesh.polygons:
   for loop in poly.loop_indices:
    q=mesh.vertices[mesh.loops[loop].vertex_index].co;uv.data[loop].uv=(q.x/.498+.5,q.z/.388+.5)
 return o
base=obj('shell',[('shell',False)],shell);lid=obj('lid',[('shell',True)],shell);hinge=obj('hinge',[('hinge',False)],shell)
products=[obj('glass',[('glass',False),('glassInner',True)],glass),obj('liquid',[('liquid',False)],liquid),obj('neck',[('neck',False)],metal),obj('cap',[('cap',False)],pearl),obj('label',[('label',False)],label)]
# Offline printed label attachment: keep the original X/Y outline and UVs, but
# place the label outside the planar glass surface at AXE z=.2600. The original
# rounded solid spans .239.. .283 and intersects the glass. This is a bounded
# offline asset adjustment, not a change to the shared motion envelope.
if label_final:
 printed=products[4]
 for v in printed.data.vertices:v.co.y=-(.2617+(-v.co.y-.261)*(.003/.044))
 printed.data.update()
 adhesive,ab=material('Matte label adhesive backing',(.28,.25,.20),.73)
 printed.data.materials.append(adhesive)
 for face in printed.data.polygons:
  if face.normal.y>0.1:face.material_index=1
# Match the runtime transforms via vertex transforms (lid) and rigid matrices (bottle).
from mathutils import Matrix
A=Matrix(((1,0,0),(0,0,-1),(0,1,0)));Ai=A.inverted()
# Mirror lid in local Y then hinge rotation. Negative scale is intentional.
for v in lid.data.vertices: v.co.z=.065-v.co.z
lid_origin=Vector(xyz((0,0,-.85)))
for v in lid.data.vertices:v.co-=lid_origin
lid.location=lid_origin
# A physical undulating water surface; materials use transmission, not a screen-space substitute.
water,b=material('Ocean dielectric',(.67,.88,.89),.22,0,1.,1.333);microdetail(water,b,29,.15,.009)
# Camera-only optical transition near the waterline. Reflection/transmission rays retain the dielectric.
wn=water.node_tree.nodes;wl=water.node_tree.links;surface_out=wn.get('Material Output').inputs['Surface'];original=surface_out.links[0].from_socket
clear=wn.new('ShaderNodeBsdfTransparent');clear.inputs['Color'].default_value=(.93,.98,.99,1)
camera_path=wn.new('ShaderNodeLightPath');lens_factor=wn.new('ShaderNodeValue');lens_factor.name='Waterline optical transmission';lens_factor.outputs[0].default_value=0
camera_factor=wn.new('ShaderNodeMath');camera_factor.operation='MULTIPLY';wl.new(camera_path.outputs['Is Camera Ray'],camera_factor.inputs[0]);wl.new(lens_factor.outputs[0],camera_factor.inputs[1])
lens_mix=wn.new('ShaderNodeMixShader');wl.new(camera_factor.outputs[0],lens_mix.inputs[0]);wl.new(original,lens_mix.inputs[1]);wl.new(clear.outputs[0],lens_mix.inputs[2]);wl.new(lens_mix.outputs[0],surface_out)
# Exclude water from the stationary shell's dry interior. The masking
# boundary lies INSIDE the opaque hull, at its middle surface rather than
# an arbitrary floating disk. It follows local world height, so displaced
# water meets the hull instead of intersecting the visible concave interior.
if dry_bowl:
 pos=wn.new('ShaderNodeNewGeometry');sepw=wn.new('ShaderNodeSeparateXYZ');wl.new(pos.outputs['Position'],sepw.inputs[0])
 def op(operation,a,b=None):
  node=wn.new('ShaderNodeMath');node.operation=operation
  for i,v in enumerate((a,b)):
   if v is None:continue
   if isinstance(v,(float,int)):node.inputs[i].default_value=v
   else:wl.new(v,node.inputs[i])
  return node.outputs[0]
 zforward=op('MULTIPLY',sepw.outputs['Y'],-1.)
 widthmap=wn.new('ShaderNodeMapRange');widthmap.clamp=True;widthmap.interpolation_type='SMOOTHSTEP'
 widthmap.inputs['From Min'].default_value=-.95;widthmap.inputs['From Max'].default_value=.30
 widthmap.inputs['To Min'].default_value=.57;widthmap.inputs['To Max'].default_value=1.05
 wl.new(zforward,widthmap.inputs['Value'])
 rx=op('DIVIDE',sepw.outputs['X'],widthmap.outputs['Result'])
 rz=op('DIVIDE',op('SUBTRACT',zforward,.02),1.02)
 r2=op('ADD',op('MULTIPLY',rx,rx),op('MULTIPLY',rz,rz))
 middle=op('ADD',op('MULTIPLY',r2,.30),-.30)
 inside=op('MULTIPLY',op('LESS_THAN',middle,sepw.outputs['Z']),op('LESS_THAN',r2,.81))
 boundary=wn.new('ShaderNodeBsdfTransparent');boundary.inputs['Color'].default_value=(1,1,1,1)
 hullmix=wn.new('ShaderNodeMixShader');wl.new(inside,hullmix.inputs[0]);wl.new(lens_mix.outputs[0],hullmix.inputs[1]);wl.new(boundary.outputs[0],hullmix.inputs[2]);wl.new(hullmix.outputs[0],surface_out)
N=180;span=24.;vs=[];fs=[]
for j in range(N+1):
 for i in range(N+1):vs.append((span*(i/N-.5),span*(j/N-.5),-.18))
for j in range(N):
 for i in range(N):k=j*(N+1)+i;fs.append((k,k+1,k+N+2,k+N+1))
wm=bpy.data.meshes.new('Wave surface');wm.from_pydata(vs,[],fs);wm.update();wo=bpy.data.objects.new('Ocean',wm);sc.collection.objects.link(wo);wo.data.materials.append(water)
for f in wm.polygons:f.use_smooth=True
# The finite central tessellated patch joins a flat outer skirt. No exposed edge within the camera field.
outer=220.;edge=span*.5;sv=[(-edge,-edge,-.18),(edge,-edge,-.18),(edge,edge,-.18),(-edge,edge,-.18),(-outer,-outer,-.18),(outer,-outer,-.18),(outer,outer,-.18),(-outer,outer,-.18)];sf=[(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)];sm=bpy.data.meshes.new('Ocean horizon skirt');sm.from_pydata(sv,[],sf);sm.update();so=bpy.data.objects.new('Ocean horizon skirt',sm);sc.collection.objects.link(so);so.data.materials.append(water)
if art_variant:
 # Multiscale roughness; preserve the proven crossing window and ray isolation.
 wn=water.node_tree.nodes;wl=water.node_tree.links;wb=wn.get('Principled BSDF')
 rn=wn.new('ShaderNodeTexNoise');rn.inputs['Scale'].default_value=1.65;rn.inputs['Detail'].default_value=4.5
 wl.new(wn.new('ShaderNodeTexCoord').outputs['Object'],rn.inputs['Vector'])
 rm=wn.new('ShaderNodeMapRange');rm.inputs['To Min'].default_value=.11;rm.inputs['To Max'].default_value=.31;wl.new(rn.outputs['Fac'],rm.inputs['Value']);wl.new(rm.outputs['Result'],wb.inputs['Roughness'])
# A dark teal seabed provides a credible refracted background instead of a flat color.
sea,b=material('Submerged textured sand',(.016,.075,.081),.88)
# Restrained procedural seabed and refracted-light approximation, not a physical caustic simulation.
sn=sea.node_tree.nodes;sl=sea.node_tree.links;st=sn.new('ShaderNodeTexCoord');sand=sn.new('ShaderNodeTexNoise');sand.inputs['Scale'].default_value=3.2;sand.inputs['Detail'].default_value=4.;sl.new(st.outputs['Object'],sand.inputs['Vector'])
sr=sn.new('ShaderNodeValToRGB');sr.color_ramp.elements[0].color=(.009,.029,.038,1);sr.color_ramp.elements[1].color=(.045,.14,.14,1);sl.new(sand.outputs['Fac'],sr.inputs[0]);sl.new(sr.outputs['Color'],b.inputs['Base Color'])
caustic=sn.new('ShaderNodeTexVoronoi');caustic.feature='DISTANCE_TO_EDGE';caustic.inputs['Scale'].default_value=2.8;warp=sn.new('ShaderNodeTexNoise');warp.inputs['Scale'].default_value=1.4;warp.inputs['Detail'].default_value=4.;sl.new(st.outputs['Object'],warp.inputs['Vector']);stretch=sn.new('ShaderNodeVectorMath');stretch.operation='SCALE';stretch.inputs['Scale'].default_value=.58;sl.new(warp.outputs['Color'],stretch.inputs[0]);distort=sn.new('ShaderNodeVectorMath');distort.operation='ADD';sl.new(st.outputs['Object'],distort.inputs[0]);sl.new(stretch.outputs['Vector'],distort.inputs[1]);sl.new(distort.outputs['Vector'],caustic.inputs['Vector']);cr=sn.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.015;cr.color_ramp.elements[0].color=(.06,.31,.29,1);cr.color_ramp.elements[1].position=.095;cr.color_ramp.elements[1].color=(0.,0.,0.,1);sl.new(caustic.outputs['Distance'],cr.inputs[0]);sl.new(cr.outputs['Color'],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=.065
microdetail(sea,b,22,.18,.012)
if art_variant:
 b.inputs['Emission Strength'].default_value=.027;caustic.inputs['Scale'].default_value=1.65;stretch.inputs['Scale'].default_value=1.3
bpy.ops.mesh.primitive_plane_add(size=440,location=(0,0,-6.3));seabed=bpy.context.object;seabed.data.materials.append(sea)
world=bpy.data.worlds.new('Photographic studio illumination');sc.world=world;world.use_nodes=True;n=world.node_tree.nodes;l=world.node_tree.links;env=n.new('ShaderNodeTexEnvironment');env.image=bpy.data.images.load(args.hdr);env.image.pack();l.new(env.outputs['Color'],n.get('Background').inputs['Color']);n.get('Background').inputs['Strength'].default_value=.75
# Diagnostic: separate visible sky from studio HDR illumination to avoid exposed HDR hotspots.
if args.optical_test=='clear-sky-crossing':
 sky=n.new('ShaderNodeBackground');sky.inputs['Color'].default_value=(.36,.56,.63,1);sky.inputs['Strength'].default_value=.75
 ray=n.new('ShaderNodeLightPath');mix=n.new('ShaderNodeMixShader');l.new(ray.outputs['Is Camera Ray'],mix.inputs[0]);l.new(n.get('Background').outputs[0],mix.inputs[1]);l.new(sky.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],n.get('World Output').inputs['Surface'])
# Camera-facing horizon is an original sky, while photographic HDR lights the surfaces.
texcoord=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');l.new(texcoord.outputs['Normal'],sep.inputs[0]);ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.12,.29,.34,1);ramp.color_ramp.elements[1].color=(.70,.40,.40,1);l.new(sep.outputs['Z'],ramp.inputs['Fac']);sky=n.new('ShaderNodeBackground');l.new(ramp.outputs['Color'],sky.inputs['Color']);sky.inputs['Strength'].default_value=.65;lp=n.new('ShaderNodeLightPath');mix=n.new('ShaderNodeMixShader');l.new(lp.outputs['Is Camera Ray'],mix.inputs[0]);l.new(n.get('Background').outputs[0],mix.inputs[1]);l.new(sky.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],n.get('World Output').inputs['Surface'])
# Outdoor sky dominates reflections; studio photograph contributes subtle material lighting.
n.get('Background').inputs['Strength'].default_value=.20;sky.inputs['Strength'].default_value=.85
ramp.color_ramp.elements[0].color=(.16,.32,.38,1);ramp.color_ramp.elements[1].color=(.82,.54,.49,1);ramp.color_ramp.elements.new(.36).color=(.72,.49,.45,1);ramp.color_ramp.elements.new(.72).color=(.25,.49,.59,1)
l.remove(mix.inputs[0].links[0]);mix.inputs[0].default_value=.985
# Map the signed sky direction to a true horizon gradient.
mapping=n.new('ShaderNodeMapRange');mapping.inputs['From Min'].default_value=-1.;mapping.inputs['From Max'].default_value=1.;mapping.inputs['To Min'].default_value=0.;mapping.inputs['To Max'].default_value=1.;l.new(sep.outputs['Z'],mapping.inputs['Value']);l.new(mapping.outputs['Result'],ramp.inputs['Fac'])
ramp.color_ramp.elements[0].color=(.065,.18,.22,1);ramp.color_ramp.elements[1].color=(.35,.57,.66,1)
for e in ramp.color_ramp.elements:
 if abs(e.position-.36)<.001:e.color=(.24,.42,.48,1)
 if abs(e.position-.72)<.001:e.color=(.48,.62,.68,1)
ramp.color_ramp.elements.new(.50).color=(.83,.57,.52,1)
sky.inputs['Strength'].default_value=1.05
# Evidence-driven candidate: exclude HDR from directly visible and transmitted sky only.
if args.optical_test in ('hdr-visible-isolation','hdr-material-refinement','hdr-art-direction','hdr-art-dry-bowl','hdr-art-label-probe','hdr-art-final','hdr-art-no-liquid','hdr-art-no-studio','hdr-art-no-world','hdr-art-volume-probe','hdr-art-underfill','hdr-art-liquid-link','hdr-art-edge-rig','hdr-art-underside-polish','hdr-art-polish'):
 visible=n.new('ShaderNodeMath');visible.operation='MAXIMUM';l.new(lp.outputs['Is Camera Ray'],visible.inputs[0]);l.new(lp.outputs['Is Transmission Ray'],visible.inputs[1])
 blend=n.new('ShaderNodeMapRange');blend.inputs['From Min'].default_value=0.;blend.inputs['From Max'].default_value=1.;blend.inputs['To Min'].default_value=.985;blend.inputs['To Max'].default_value=1.;l.new(visible.outputs[0],blend.inputs['Value']);l.new(blend.outputs['Result'],mix.inputs[0])
# Diagnostic only: keep camera-visible background but isolate all world
# illumination on non-camera paths. Do not use as a production correction.
if args.optical_test=='hdr-art-no-world':
 output=n.get('World Output').inputs['Surface'];previous=output.links[0].from_socket
 black=n.new('ShaderNodeBackground');black.inputs['Color'].default_value=(0,0,0,1);black.inputs['Strength'].default_value=0
 ablate=n.new('ShaderNodeMixShader');l.new(lp.outputs['Is Camera Ray'],ablate.inputs[0]);l.new(black.outputs[0],ablate.inputs[1]);l.new(previous,ablate.inputs[2]);l.new(ablate.outputs[0],output)
# Bounded underwater atmosphere. Separate volume avoids placing fog above the waterline.
vol=bpy.data.materials.new('Underwater atmosphere');vol.use_nodes=True;vn=vol.node_tree.nodes;vl=vol.node_tree.links;vn.remove(vn.get('Principled BSDF'));absorb=vn.new('ShaderNodeVolumeAbsorption');absorb.inputs['Color'].default_value=(.12,.52,.61,1);absorb.inputs['Density'].default_value=.115;scatter=vn.new('ShaderNodeVolumeScatter');scatter.inputs['Color'].default_value=(.20,.47,.54,1);scatter.inputs['Density'].default_value=.045;scatter.inputs['Anisotropy'].default_value=.35;add=vn.new('ShaderNodeAddShader');vl.new(absorb.outputs[0],add.inputs[0]);vl.new(scatter.outputs[0],add.inputs[1]);vl.new(add.outputs[0],vn.get('Material Output').inputs['Volume']);bpy.ops.mesh.primitive_cube_add(size=2,location=(0,0,-12.10));fog=bpy.context.object;fog.name='Underwater volume';fog.scale=(200,200,11.9);fog.data.materials.append(vol)
# Subtle depth cues: sparse suspended micro-particles. Deterministic mesh; no 2D overlay.
import random
rng=random.Random(421);pv=[];pf=[]
for _ in range(185):
 x=rng.uniform(-4.5,4.5);y=rng.uniform(-6,3);z=rng.uniform(-5.7,-.34);r=rng.uniform(.003,.012);j=len(pv)
 pv.extend([(x+r,y,z),(x-r,y,z),(x,y+r,z),(x,y-r,z),(x,y,z+r),(x,y,z-r)])
 pf.extend(tuple(j+k for k in face) for face in [(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)])
pm=bpy.data.meshes.new('Suspended mineral particles');pm.from_pydata(pv,[],pf);pm.update();po=bpy.data.objects.new('Suspended mineral particles',pm);sc.collection.objects.link(po)
particle,pb=material('Subtle suspended particles',(.18,.32,.33),.8);pb.inputs['Emission Color'].default_value=(.14,.32,.33,1);pb.inputs['Emission Strength'].default_value=.025;po.data.materials.append(particle)
# Studio softboxes and warm sun, reusable without reference assets.
def area(name,loc,power,size,color,target):
 data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size;data.color=color;o=bpy.data.objects.new(name,data);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
area('Warm key',(-3,-4,6),420,4,(1.,.76,.68),(0,0,0));area('Cool fill',(4,2,2),260,3,(.62,.88,1.),(0,0,-.5));area('Underwater edge',(-2,-1,-3),100,2,(.38,.85,1.),(0,-1,-1));area('Pearl bounce',(-1,-3,-1.8),90,2.5,(1.,.68,.56),(0,0,.05));area('Product front',(1.2,-2.8,-1.2),55,2.,(.78,.92,1.),(0,-1,-1.2))
# Directional light shafts in the bounded volume. Artistic fills, not a physical sunlight forecast.
spot=bpy.data.lights.new('Surface shafts','SPOT');spot.energy=0;spot.color=(.72,.90,1.);spot.spot_size=.64;spot.spot_blend=.75;spot.shadow_soft_size=.22;sp=bpy.data.objects.new('Surface shafts',spot);sc.collection.objects.link(sp);sp.location=(-2.7,-.7,3.8);sp.rotation_euler=(Vector((.5,-1,-4))-sp.location).to_track_quat('-Z','Y').to_euler()
# Restrict studio softboxes to hero objects rather than the ocean.
receivers=bpy.data.collections.new('Product light receivers')
for o in [base,lid,hinge,*products]:receivers.objects.link(o)
for o in [x for x in sc.objects if x.type=='LIGHT' and x.data.type=='AREA']:
 if hasattr(o,'light_linking'):o.light_linking.receiver_collection=receivers
if art_variant:
 # Narrow reflection cards for glass; broad, shell-only bounce for the dark underside.
 key=bpy.data.objects['Warm key'];key.data.energy=245;key.data.shape='RECTANGLE';key.data.size=1.15;key.data.size_y=4.2;key.location=(-3.8,-1.6,4.2);key.rotation_euler=(Vector((0,0,0))-key.location).to_track_quat('-Z','Y').to_euler()
 fill=bpy.data.objects['Cool fill'];fill.data.energy=155;fill.data.shape='RECTANGLE';fill.data.size=.7;fill.data.size_y=3.6;fill.location=(3.5,1.3,2.5);fill.rotation_euler=(Vector((0,0,-.5))-fill.location).to_track_quat('-Z','Y').to_euler()
 bpy.data.objects['Product front'].data.energy=22
 bpy.data.objects['Pearl bounce'].data.energy=48
 shell_only=bpy.data.collections.new('Nacre bounce receivers')
 for o in [base,lid,hinge]:shell_only.objects.link(o)
 area('Nacre broad bounce',(0,-2.7,2.1),105,4,(1.,.87,.72),(0,0,0))
 area('Nacre underside bounce',(-.8,-1.8,-2.0),72,3,(.65,.86,1.),(0,0,-.25))
 for name in ('Nacre broad bounce','Nacre underside bounce'):
  o=bpy.data.objects[name]
  if not hasattr(o,'light_linking'):raise RuntimeError('Required light linking unavailable')
  o.light_linking.receiver_collection=shell_only
if args.optical_test=='hdr-art-no-studio':
 for name in ('Warm key','Cool fill','Underwater edge','Pearl bounce','Product front','Nacre broad bounce','Nacre underside bounce'):
  bpy.data.objects[name].data.energy=0
if args.optical_test=='hdr-art-underfill':
 # Soft, submerged shell-only source. The existing optical paths and product
 # illumination remain intact. Test before deciding whether to retain.
 area('Closure submerged nacre fill',(0,-.65,-1.2),0,2.4,(.60,.80,1.),(0,0,-.23))
 closure_fill=bpy.data.objects['Closure submerged nacre fill']
 closure_fill.light_linking.receiver_collection=shell_only
# The liquid-off and studio-off ablations reduced the rectangular highlight;
# the world-off ablation did not. Retain liquid and test direct-light
# receiver isolation separately from a camera-aware finale edge rig.
if args.optical_test=='hdr-art-liquid-link':
 no_liquid_receivers=bpy.data.collections.new('Studio receivers excluding liquid')
 for o in [base,lid,hinge,products[0],*products[2:]]:no_liquid_receivers.objects.link(o)
 for name in ('Warm key','Cool fill','Underwater edge','Pearl bounce','Product front'):
  bpy.data.objects[name].light_linking.receiver_collection=no_liquid_receivers
if args.optical_test in ('hdr-art-edge-rig','hdr-art-polish'):
 # A gradual handover only after submersion. Preserve the crossing lights.
 original_lights=[(bpy.data.objects[name].data,bpy.data.objects[name].data.energy) for name in ('Warm key','Cool fill','Underwater edge','Pearl bounce','Product front')]
 edge_receivers=bpy.data.collections.new('Glass edge receivers')
 edge_receivers.objects.link(products[0])
 printed_receivers=bpy.data.collections.new('Label only receivers');printed_receivers.objects.link(products[4])
 pearl_receivers=bpy.data.collections.new('Cap and metal receivers')
 for o in products[2:4]:pearl_receivers.objects.link(o)
 closure_lights=[]
 for name,loc,power,size,color,target,collection in [
  ('Final left rim',(-2.5,-1.2,-.65),95,.38,(.75,.91,1.),(0,-1.65,-1.16),edge_receivers),
  ('Final right rim',(2.2,-1.3,-.8),75,.32,(1.,.87,.71),(0,-1.65,-1.16),edge_receivers),
  ('Final label soft key',(.2,-3.2,-.35),40,2.1,(.92,.94,1.),(0,-1.65,-1.16),printed_receivers),
  ('Final pearl key',(-1.,-2.8,.5),42,1.3,(1.,.91,.78),(0,-1.65,-.75),pearl_receivers)]:
  area(name,loc,0,size,color,target);o=bpy.data.objects[name];o.light_linking.receiver_collection=collection
  if collection==edge_receivers:o.data.shape='RECTANGLE';o.data.size_y=2.1
  closure_lights.append((o.data,power))
if args.optical_test in ('hdr-art-underside-polish','hdr-art-polish'):
 # Bounded artistic bounce approximation on outward-facing underside only.
 # The earlier linked underfill brightened the central underside, not the
 # dark rim. This independent material experiment must pass visual review.
 underside=shell.copy();underside.name='Nacre exterior underside QA';underside_bsdf=underside.node_tree.nodes.get('Principled BSDF')
 underside_bsdf.inputs['Emission Color'].default_value=(.52,.39,.29,1)
 underside_bsdf.inputs['Emission Strength'].default_value=0
 base.data.materials.append(underside)
 for face in base.data.polygons:
  if face.normal.z<-.18:face.material_index=1
sun=bpy.data.lights.new('Low coastal sun','SUN');sun.energy=.72;sun.angle=.32;sun.color=(1.,.79,.67);sun_obj=bpy.data.objects.new('Low coastal sun',sun);sc.collection.objects.link(sun_obj);sun_obj.rotation_euler=(.80,-.40,-.65)
cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=24
# Large low-intensity underwater fill, restricted to atmosphere and seabed to retain product contrast.
ambient=bpy.data.lights.new('Deep water gradient','AREA');ambient.energy=0;ambient.shape='DISK';ambient.size=5.;ambient.color=(.19,.52,.62);ao=bpy.data.objects.new('Deep water gradient',ambient);sc.collection.objects.link(ao);ao.location=(-3.6,1.8,-1.6);ao.rotation_euler=(Vector((0.,0.,-4.7))-ao.location).to_track_quat('-Z','Y').to_euler()
# Keep the added fill from appearing as a luminous disk in the surface/ocean reflection.
underwater_receivers=bpy.data.collections.new('Underwater fill receivers')
for o in [seabed,fog,po]:underwater_receivers.objects.link(o)
if hasattr(ao,'light_linking'):ao.light_linking.receiver_collection=underwater_receivers
# Frame each pose using exactly the same canonical camera and projection as the runtime.
def pose_at(t):return d['poses'][min(len(d['poses'])-1,max(0,round(t/d['duration']*(len(d['poses'])-1))))]
def smooth(a,b,x):q=max(0,min(1,(x-a)/(b-a)));return q*q*(3-2*q)
def set_pose(t):
 # Stage underwater lights only after the camera has passed the surface; no reflection in opening shots.
 spot.energy=900*smooth(8.85,10.05,t);ambient.energy=175*smooth(9.15,10.3,t)
 pose=pose_at(t);shell_bsdf.inputs['Emission Strength'].default_value=(.105 if args.optical_test=='hdr-material-refinement' else .075)*pose['depth'];lid.rotation_euler.x=-pose['lid'];b=pose['bottle'];R=A@Matrix.Rotation(-b[3],3,'X')@Ai
 # AXE rotateYZ is a negative X rotation. Blender basis conversion preserves X.
 for o in products:o.location=xyz(b[:3]);o.rotation_euler=R.to_euler();o.scale=(pose['scale'],)*3;o.hide_render=not pose['visible']
 if args.optical_test=='hdr-art-label-probe':products[4].hide_render=True
 if args.optical_test=='hdr-art-no-liquid':products[1].hide_render=True
 if args.optical_test=='hdr-art-volume-probe':fog.hide_render=True
 if args.optical_test=='hdr-art-underfill':closure_fill.data.energy=110*smooth(7.6,8.5,t)*(1-smooth(9.35,10.0,t))
 if args.optical_test in ('hdr-art-edge-rig','hdr-art-polish'):
  handover=smooth(9.45,10.25,t)
  for light,power in original_lights:light.energy=power*(1-.93*handover)
  for light,power in closure_lights:light.energy=power*handover
 if args.optical_test in ('hdr-art-underside-polish','hdr-art-polish'):
  underside_bsdf.inputs['Emission Strength'].default_value=.12*smooth(7.9,8.6,t)*(1-smooth(9.35,9.9,t))
 for v,(x,y,z) in zip(wm.vertices,vs):
  # x,y corresponds to AXE x,-z. Shelter around the stationary shell.
  q=-y;wave=.047*sin(1.35*x+.82*q-t*.91+.33*sin(q*1.7))+.027*sin(-2.15*x+2.9*q-t*1.32+.45*sin(x*.92))+.014*sin(5.1*x-3.4*q+t*1.63)+.007*sin(7.2*x+4.9*q-t*1.77)+.0035*sin(11.3*x+9.2*q-t*2.4);v.co.z=-.18+wave*(1-.82*math.exp(-(x*x+q*q)*1.25))*(1-smooth(span*.38,span*.5,max(abs(x),abs(q))))
 wm.update();po.location=(.035*sin(t*.31),.045*sin(t*.23),.023*cos(t*.26));aspect=args.width/args.height
 if abs(aspect-16/9)<.002:shot=pose['shots']['landscape']
 elif abs(aspect-9/16)<.002:shot=pose['shots']['portrait']
 else:raise ValueError('Production optics require 16:9 or 9:16 output')
 cam.location=xyz(shot['camera']);cam.rotation_euler=(Vector(xyz(shot['target']))-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=24*shot['focal'];cam.data.shift_x=shot['shift'][0];cam.data.shift_y=shot['shift'][1]
 # Smooth camera-facing transmission through the meniscus, keeping the physical world stationary.
 distance=abs(shot['camera'][1]+.18);lens_factor.outputs[0].default_value=.94*(1-smooth(.065,.40,distance))*(smooth(7.9,8.12,t)*(1-smooth(8.75,9.05,t)))
 # Isolated diagnostic variants; baseline is unchanged and no runtime source is modified.
 if args.optical_test=='cap-glossy-off':
  products[3].visible_glossy=not (8.25<=t<=8.90)
 elif args.optical_test in ('clear-crossing','clear-sky-crossing','hdr-visible-isolation','hdr-material-refinement','hdr-art-direction','hdr-art-dry-bowl','hdr-art-label-probe','hdr-art-final','hdr-art-no-liquid','hdr-art-no-studio','hdr-art-no-world','hdr-art-volume-probe','hdr-art-underfill','hdr-art-liquid-link','hdr-art-edge-rig','hdr-art-underside-polish','hdr-art-polish'):
  # Test whether a complete camera-ray window removes the competing dielectric image.
  # Preserve the physical shader for indirect rays and taper before/after the crossing.
  window=smooth(8.12,8.40,t)*(1-smooth(8.85,9.15,t))
  if args.optical_test=='hdr-material-refinement':window*=.92
  lens_factor.outputs[0].default_value=max(lens_factor.outputs[0].default_value,window)
 # Independent Blender projection assertion; no silent lens adjustment.
 if t>=9.6 and pose['visible']:
  bpy.context.view_layer.update()
  pts=[world_to_camera_view(sc,cam,o.matrix_world@Vector(v)) for o in products for v in o.bound_box]
  if not all(q.z>0 and .03<=q.x<=.97 and .03<=q.y<=.97 for q in pts):raise RuntimeError('Shared optics product framing failed at '+str(t))
# Film renders to numbered PNGs for deterministic external encoding; no giant render by default.
if args.width<16 or args.height<16 or args.samples<1:raise ValueError('Invalid render settings')
if args.film:
 count=len(d['poses']);end=count if args.frame_end is None else args.frame_end
 if not 0<=args.frame_start<end<=count:raise ValueError('Invalid frame range')
 times=[(i,d['duration']*i/(count-1)) for i in range(args.frame_start,end)]
else:
 times=list(enumerate(float(t) for t in args.times.split(',')))
 if not times or any(not math.isfinite(t) or not 0<=t<=d['duration'] for _,t in times):raise ValueError('Invalid shot time')
for i,t in times:
 set_pose(t);sc.cycles.seed=17+i;sc.render.filepath=str(out/(f'frame_{i:05d}.png' if args.film else f'shot_{t:04.1f}.png'));bpy.ops.render.render(write_still=True)
(out/'render-manifest.json').write_text(json.dumps({'schema':1,'brand':d['brand'],'width':args.width,'height':args.height,'samples':args.samples,'fps':d['fps'],'duration':d['duration'],'film':args.film,'opticalTest':args.optical_test,'frames':[i for i,t in times],'times':[t for i,t in times]},indent=2))
if not args.no_blend:bpy.ops.wm.save_as_mainfile(filepath=str(out/'cinematic.blend'))
