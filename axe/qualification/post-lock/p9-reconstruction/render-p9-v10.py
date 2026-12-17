"""Blender 4.x headless offline renderer. Original geometry, no reference footage."""
import bpy, bmesh, sys, argparse, json, math, os
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from math import sin, cos, pi, sqrt
p=argparse.ArgumentParser(); p.add_argument('--scene',required=True);p.add_argument('--hdr',required=True);p.add_argument('--out',required=True);p.add_argument('--width',type=int,default=960);p.add_argument('--height',type=int,default=540);p.add_argument('--samples',type=int,default=24);p.add_argument('--times',default='0,5,11.6');p.add_argument('--film',action='store_true');p.add_argument('--denoise',action='store_true');p.add_argument('--frame-start',type=int,default=0);p.add_argument('--frame-end',type=int);p.add_argument('--no-blend',action='store_true');p.add_argument('--optical-test',choices=['baseline','cap-glossy-off','clear-crossing','clear-sky-crossing','hdr-visible-isolation','hdr-material-refinement','hdr-art-direction','hdr-art-dry-bowl','hdr-art-label-probe','hdr-art-final','hdr-art-no-liquid','hdr-art-no-studio','hdr-art-no-world','hdr-art-volume-probe','hdr-art-underfill','hdr-art-liquid-link','hdr-art-edge-rig','hdr-art-underside-polish','hdr-art-polish'],default='hdr-visible-isolation'); args=p.parse_args(sys.argv[sys.argv.index('--')+1:]); d=json.loads(Path(args.scene).read_text());out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
art_variant=args.optical_test.startswith('hdr-art-')
dry_bowl=args.optical_test in ('hdr-art-dry-bowl','hdr-art-final','hdr-art-no-liquid','hdr-art-no-studio','hdr-art-no-world','hdr-art-volume-probe','hdr-art-underfill','hdr-art-liquid-link','hdr-art-edge-rig','hdr-art-underside-polish','hdr-art-polish')
label_final=args.optical_test in ('hdr-art-final','hdr-art-dry-bowl')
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
 if name=='glass':
  mesh.materials.append(mat)
  # Detect inward cavity faces from the original component face ordering.
  for poly in mesh.polygons:
   if poly.center.dot(poly.normal)<0:poly.material_index=1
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
N=300;span=24.;vs=[];fs=[]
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
  q=-y;wave=.044*sin(1.32*x+.73*q-t*.91+.64*sin(q*.83)+.22*cos(x*.7))+.032*sin(-.71*x+1.88*q-t*1.18+.69*cos(x*.65))+.014*sin(2.8*x-2.6*q+t*1.63+.55*sin(q*1.9))+.011*sin(-4.4*x+3.3*q-t*1.77)+.006*sin(6.1*x+5.2*q-t*2.4)+.0035*sin(-9.5*x+8.2*q-t*2.65);v.co.z=-.18+wave*(1-.82*math.exp(-(x*x+q*q)*1.25))*(1-smooth(span*.38,span*.5,max(abs(x),abs(q))))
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

# P9 material study: preserve original canonical transforms and dry-bowl optics.
# Original geometry/camera unchanged, except the existing bounded label attachment
# correction and increased density of the offline ocean grid.
def socket(mat,name):return mat.node_tree.nodes.get('Principled BSDF').inputs[name]

# Nacre: distinguish ivory calcium layers and rose-brown growth striations;
# preserve ridges in the underlying mesh instead of smoothing them away with fill.
nacre_ramp=shell.node_tree.nodes.get('Color Ramp')
for e,c in zip(sorted(nacre_ramp.color_ramp.elements,key=lambda e:e.position),
               ((.30,.14,.105,1),(.59,.36,.27,1),(.85,.66,.51,1),(.95,.87,.74,1))): e.color=c
# Make growth bands read at medium distances.
shell_nodes=shell.node_tree.nodes;shell_links=shell.node_tree.links
bandmix=shell_nodes.new('ShaderNodeMixRGB');bandmix.blend_type='MULTIPLY';bandmix.inputs[0].default_value=.16
shell_links.new(nacre_ramp.outputs['Color'],bandmix.inputs[1])
bandr=shell_nodes.new('ShaderNodeValToRGB');bandr.color_ramp.elements[0].color=(.43,.30,.22,1);bandr.color_ramp.elements[1].color=(1.,.96,.87,1)
shell_links.new(growth.outputs['Color'],bandr.inputs[0]);shell_links.new(bandr.outputs['Color'],bandmix.inputs[2]);shell_links.new(bandmix.outputs[0],shell_bsdf.inputs['Base Color'])
ridge.inputs['Strength'].default_value=.34;ridge.inputs['Distance'].default_value=.010
rough.inputs['To Min'].default_value=.20;rough.inputs['To Max'].default_value=.47
shell_bsdf.inputs['Coat Weight'].default_value=.44;shell_bsdf.inputs['Coat Roughness'].default_value=.16
shell_bsdf.inputs['Subsurface Weight'].default_value=.018
# Glass and cap: sharper but controlled specular perimeter and pearl luster.
socket(glass,'Roughness').default_value=.045
socket(glass,'IOR').default_value=1.465
socket(glass,'Base Color').default_value=(.99,.997,1.,1)
socket(liquid,'Base Color').default_value=(.92,.98,.945,1)
socket(liquid,'Roughness').default_value=.043
socket(pearl,'Roughness').default_value=.205
socket(pearl,'Metallic').default_value=.08
socket(pearl,'Coat Weight').default_value=.62
socket(pearl,'Coat Roughness').default_value=.13
if 'Thin Film Thickness' in pearl.node_tree.nodes.get('Principled BSDF').inputs:
    socket(pearl,'Thin Film Thickness').default_value=255.
    socket(pearl,'Thin Film IOR').default_value=1.38
socket(metal,'Roughness').default_value=.13
socket(label,'Roughness').default_value=.54
# Finer surface ripples over the original moving large-scale wave shape.
socket(water,'Base Color').default_value=(.84,.95,.97,1)
rm.inputs['To Min'].default_value=.065;rm.inputs['To Max'].default_value=.20
water_bsdf=water.node_tree.nodes.get('Principled BSDF')
ripple=wn.new('ShaderNodeTexNoise');ripple.inputs['Scale'].default_value=13.5;ripple.inputs['Detail'].default_value=5.;ripple.inputs['Roughness'].default_value=.72
wl.new(wn.new('ShaderNodeTexCoord').outputs['Object'],ripple.inputs['Vector'])
water_bump=wn.new('ShaderNodeBump');water_bump.inputs['Strength'].default_value=.26;water_bump.inputs['Distance'].default_value=.028
if water_bsdf.inputs['Normal'].is_linked:wl.new(water_bsdf.inputs['Normal'].links[0].from_socket,water_bump.inputs['Normal'])
wl.new(ripple.outputs['Fac'],water_bump.inputs['Height']);wl.new(water_bump.outputs['Normal'],water_bsdf.inputs['Normal'])
# Separate glass edge reflections with stronger, taller studio cards; a gentle
# front key makes branding legible without replacing the existing motion.
bpy.data.objects['Warm key'].data.energy=310
bpy.data.objects['Cool fill'].data.energy=220
bpy.data.objects['Product front'].data.energy=55
bpy.data.objects['Nacre broad bounce'].data.energy=64
bpy.data.objects['Nacre underside bounce'].data.energy=56
sun.energy=.82;sun.angle=.20
sc.view_settings.exposure=-.20


# Direction-dependent cloud layers add depth and a more credible reflected sky.
# No reference pixels or static screen-space backdrop are used.
world_nodes=world.node_tree.nodes;world_links=world.node_tree.links
for e in ramp.color_ramp.elements:
    if abs(e.position-.50)<.001:e.color=(.76,.55,.43,1)
    elif abs(e.position-.72)<.001:e.color=(.24,.44,.58,1)
    elif abs(e.position-.36)<.001:e.color=(.12,.30,.37,1)
ramp.color_ramp.elements.new(.545).color=(.40,.54,.60,1)
cloud_axis=world_nodes.new('ShaderNodeVectorMath');cloud_axis.operation='MULTIPLY';cloud_axis.inputs[1].default_value=(1.8,1.8,8.5)
world_links.new(texcoord.outputs['Normal'],cloud_axis.inputs[0])
cloud_noise=world_nodes.new('ShaderNodeTexNoise');cloud_noise.inputs['Scale'].default_value=5.;cloud_noise.inputs['Detail'].default_value=4.;cloud_noise.inputs['Roughness'].default_value=.62
world_links.new(cloud_axis.outputs['Vector'],cloud_noise.inputs['Vector'])
cloud_mask=world_nodes.new('ShaderNodeValToRGB');cloud_mask.color_ramp.elements[0].position=.48;cloud_mask.color_ramp.elements[1].position=.72
world_links.new(cloud_noise.outputs['Fac'],cloud_mask.inputs[0])
cloud_strength=world_nodes.new('ShaderNodeMath');cloud_strength.operation='MULTIPLY';cloud_strength.inputs[1].default_value=.35
world_links.new(cloud_mask.outputs['Color'],cloud_strength.inputs[0])
cloud_mix=world_nodes.new('ShaderNodeMixRGB');world_links.new(cloud_strength.outputs[0],cloud_mix.inputs[0]);world_links.new(ramp.outputs['Color'],cloud_mix.inputs[1]);cloud_mix.inputs[2].default_value=(.84,.75,.64,1)
world_links.new(cloud_mix.outputs[0],sky.inputs['Color'])


# Finale-only experiment: preserve earlier choreography/illumination and prevent
# the large softboxes from directly illuminating the liquid during the hero shot.
# The label and cap have independent moderate lighting. Do not remove liquid.
hero_outer=bpy.data.collections.new('P9 hero outer receivers')
for o in [base,lid,hinge,products[0],products[2],products[3],products[4]]:hero_outer.objects.link(o)
hero_edge=bpy.data.collections.new('P9 hero glass edges');hero_edge.objects.link(products[0])
hero_label=bpy.data.collections.new('P9 hero print');hero_label.objects.link(products[4])
hero_pearl=bpy.data.collections.new('P9 hero pearl');hero_pearl.objects.link(products[2]);hero_pearl.objects.link(products[3])
standard=[bpy.data.objects[x] for x in ('Warm key','Cool fill','Underwater edge','Pearl bounce','Product front')]
powers=[o.data.energy for o in standard]
hero_lamps=[]
for name,loc,power,size,color,target,group in [
  ('P9 left edge',(-2.6,-1.65,-.7),120,.34,(.82,.96,1.),(0,-1.65,-1.16),hero_edge),
  ('P9 right edge',(2.3,-1.25,-.65),95,.22,(1.,.86,.72),(0,-1.65,-1.16),hero_edge),
  ('P9 printed label key',(.35,-3.6,-.45),65,2.2,(.99,.94,.88),(0,-1.65,-1.16),hero_label),
  ('P9 cap key',(-1.4,-2.5,.25),60,1.3,(1.,.90,.81),(0,-1.65,-.78),hero_pearl)]:
  area(name,loc,0,size,color,target)
  lamp=bpy.data.objects[name];lamp.light_linking.receiver_collection=group
  if group==hero_edge:
    lamp.data.shape='RECTANGLE';lamp.data.size_y=2.2
  hero_lamps.append((lamp.data,power))
original_pose=set_pose
def set_pose(t):
  original_pose(t)
  f=smooth(9.15,10.2,t)
  for lamp,power in zip(standard,powers):
    lamp.data.energy=power*(1-.82*f)
    lamp.light_linking.receiver_collection=hero_outer if t>=9.15 else receivers
  for lamp,power in hero_lamps:lamp.energy=power*f


# P9 V4 — physical asset pass, matching existing pose matrices and framing.
# Liquid: replace inset rounded solid with a cavity-shaped fill and a shallow
# wetting meniscus. Cross-sections remain strictly within the original cavity.
liq_obj=products[1]
def contour(hx,hy,r,segments=96):
    pts=[]
    for i in range(segments):
        q=i//(segments//4);j=i%(segments//4)
        a=(q+j/(segments//4-1))*pi/2
        cx=(hx-r)*(1 if q in (0,3) else -1)
        cy=(hy-r)*(1 if q in (0,1) else -1)
        pts.append((cx+r*cos(a),cy+r*sin(a)))
    return pts
# The inner rounded box has half extents (.336,.227) and bottom -.407.
# Closely follow its curved base with an intentional .0015 clearance.
verts=[];faces=[];segments=96
levels=[]
for i in range(12):
    phi=(pi/2)*i/11
    dz=.064*(1-cos(phi))
    expand=.064*sin(phi)
    levels.append((-.4055+dz,.270+expand,.161+expand,max(.002,expand)))
levels.extend([(-.29,.334,.225,.062),(-.09,.334,.225,.062),(.315,.334,.225,.062)])
for z,hx,hy,radius in levels:
    verts.extend((x,y,z) for x,y in contour(hx,hy,radius,segments))
for j in range(len(levels)-1):
    for i in range(segments):
        k=(i+1)%segments;a=j*segments+i;b=j*segments+k;c=(j+1)*segments+k;e=(j+1)*segments+i
        faces.append((a,b,c,e))
faces.append(tuple(reversed(range(segments))))
# Wetting curve: edge .145, shallow central surface .122. Several concentric
# rings ensure a curved top and stable normals, no disconnected inner slab.
for fraction,z in [(0.995,.310),(.983,.303),(.96,.297),(.92,.2935),(.84,.292),(.65,.292),(.36,.292),(.08,.292)]:
    pts=contour(.334,.225,.062,segments)
    start=len(verts);verts.extend((x*fraction,y*fraction,z) for x,y in pts)
    for i in range(segments):
        k=(i+1)%segments;faces.append((start-segments+i,start-segments+k,start+k,start+i))
faces.append(tuple(range(len(verts)-segments,len(verts))))
new=bpy.data.meshes.new('P9 cavity-conforming fragrance and meniscus')
new.from_pydata(verts,[],faces);new.update()
# Recalculate mesh orientation and confirm the liquid forms a closed manifold.
bm=bmesh.new();bm.from_mesh(new);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
assert all(e.is_manifold for e in bm.edges),'Liquid shell is not closed'
bm.to_mesh(new);bm.free();new.update()
new.materials.append(liquid);liq_obj.data=new
for poly in new.polygons:poly.use_smooth=len(poly.vertices)<=4
# Neutral clear fragrance with subtle honey tint due to actual volume absorption.
socket(liquid,'Base Color').default_value=(1.,.985,.965,1)
socket(liquid,'Roughness').default_value=.020
socket(liquid,'IOR').default_value=1.355
ln=liquid.node_tree.nodes;ll=liquid.node_tree.links
abs_liq=ln.new('ShaderNodeVolumeAbsorption');abs_liq.inputs['Color'].default_value=(.91,.67,.28,1);abs_liq.inputs['Density'].default_value=.17
ll.new(abs_liq.outputs[0],ln.get('Material Output').inputs['Volume'])
# Pearl: natural, satin luster with nonuniform nacre and subtle contour ripples.
pn=pearl.node_tree.nodes;pl=pearl.node_tree.links
pn0=pn.new('ShaderNodeTexNoise');pn0.inputs['Scale'].default_value=8;pn0.inputs['Detail'].default_value=3.2
pl.new(pn.new('ShaderNodeTexCoord').outputs['Object'],pn0.inputs['Vector'])
pr=pn.new('ShaderNodeValToRGB');pr.color_ramp.elements[0].color=(.45,.37,.33,1);pr.color_ramp.elements[1].color=(.94,.87,.78,1);pr.color_ramp.elements.new(.5).color=(.78,.71,.65,1)
pl.new(pn0.outputs['Fac'],pr.inputs[0]);pl.new(pr.outputs['Color'],socket(pearl,'Base Color'))
socket(pearl,'Metallic').default_value=.03;socket(pearl,'Roughness').default_value=.24
socket(pearl,'Coat Weight').default_value=.49;socket(pearl,'Coat Roughness').default_value=.19
# Add fine paper fibre on the frontal printed label, retaining original mask.
microdetail(label,label.node_tree.nodes.get('Principled BSDF'),360,.17,.002)
socket(glass,'Roughness').default_value=.028
# Shell: slight shell-growth deviations in the existing solid, preserving its
# outline and hinge envelope; shape modifications taper near the outer rim.
# Use object-relative angle measured from the hinge for radial grooves.
for o in (base,lid):
    for v in o.data.vertices:
        x,y,z=v.co
        # Lid vertices have already been reflected and translated about hinge.
        forward=(-y if o==base else -.85-y)
        angle=math.atan2(x,forward+.86)
        rr=math.hypot(x,forward+.86)
        border=math.hypot(x/.99,(forward-.02)/1.04)
        taper=smooth(.13,.45,rr)*(1-smooth(.77,1.0,border))
        ripple=(.0055*sin(23*angle+.30*sin(rr*19)+.18*sin(7*angle))+
                .0022*sin(46*angle+.39*sin(rr*29))+
                .0020*sin(rr*88+.85*sin(angle*13)))*taper
        v.co.z+=ripple*(1 if o==base else -1)
    o.data.update()
# Distinct weathered outer shell, refined satin inner nacre.
shell_bsdf.inputs['Coat Weight'].default_value=.26
shell_bsdf.inputs['Coat Roughness'].default_value=.22
ridge.inputs['Strength'].default_value=.48;ridge.inputs['Distance'].default_value=.009
rough.inputs['To Min'].default_value=.23;rough.inputs['To Max'].default_value=.44
# Restrained iridescent variation instead of strong decorative pink bands.
for e,c in zip(sorted(nacre_ramp.color_ramp.elements,key=lambda e:e.position),
   ((.31,.18,.12,1),(.64,.43,.32,1),(.87,.73,.55,1),(.96,.91,.80,1))): e.color=c
exterior=shell.copy();exterior.name='P9 weathered exterior growth layers'
eb=exterior.node_tree.nodes.get('Principled BSDF');eb.inputs['Coat Weight'].default_value=.12
eb.inputs['Coat Roughness'].default_value=.31;eb.inputs['Subsurface Weight'].default_value=.012
if 'Thin Film Thickness' in eb.inputs:
    for link in list(eb.inputs['Thin Film Thickness'].links):exterior.node_tree.links.remove(link)
    eb.inputs['Thin Film Thickness'].default_value=0
er=exterior.node_tree.nodes.get('Color Ramp')
for e,c in zip(sorted(er.color_ramp.elements,key=lambda e:e.position),
   ((.13,.075,.042,1),(.34,.17,.09,1),(.60,.37,.21,1),(.82,.66,.49,1))):e.color=c
for o in (base,lid):
    o.data.materials.append(exterior)
    for face in o.data.polygons:
        if (face.normal.z<-.10 if o==base else face.normal.z>.10):face.material_index=1
# Deeper coastal tones, warm directional sky and blue-gray reflected horizon.
cloud_strength.inputs[1].default_value=.60
cloud_axis.inputs[1].default_value=(1.4,1.4,5.8)
cloud_noise.inputs['Scale'].default_value=6.8
cloud_mix.inputs[2].default_value=(.84,.72,.59,1)
for e in ramp.color_ramp.elements:
    if abs(e.position-.50)<.001:e.color=(.64,.40,.26,1)
    elif abs(e.position-.545)<.001:e.color=(.31,.43,.52,1)
    elif abs(e.position-.72)<.001:e.color=(.15,.34,.53,1)
# Keep the world mostly outdoor, reducing the visible studio-card component.
blend.inputs['To Min'].default_value=.998
blend.inputs['To Max'].default_value=1.
sun.energy=1.35;sun.angle=.075
sun_obj.rotation_euler=(.98,-.62,-.92)
# Smaller ocean roughness and multiscale fine wind ripples.
rm.inputs['To Min'].default_value=.045;rm.inputs['To Max'].default_value=.16
water_bump.inputs['Strength'].default_value=.20;water_bump.inputs['Distance'].default_value=.018
# Stronger grazing side light on nacre, no rectangular panel facing the hero.
bpy.data.objects['Warm key'].data.energy=155
bpy.data.objects['Cool fill'].data.energy=105
bpy.data.objects['Nacre broad bounce'].data.energy=22
bpy.data.objects['Nacre underside bounce'].data.energy=25
bpy.data.objects['Product front'].data.energy=28
powers[:]=[o.data.energy for o in standard]
for i,(lamp,power) in enumerate(hero_lamps):
    if i<2:lamp.size=.22;lamp.size_y=1.65
# Only narrow rim lighting on the hero. The liquid remains in the actual mesh.
hero_lamps[:]=[(l,p) for (l,p) in hero_lamps]
# Reduce inherited rectangular reflections more aggressively after submersion.
prior_pose=set_pose
def set_pose(t):
    prior_pose(t)
    f=smooth(9.15,10.2,t)
    for lamp,power in zip(standard,powers):lamp.data.energy=power*(1-.97*f)
    for o in (base,lid):o.data.update()
    # Avoid synthetic glowing shell; rely on actual linked lights.
    shell_bsdf.inputs['Emission Strength'].default_value=0
    eb.inputs['Emission Strength'].default_value=0
sc.cycles.adaptive_threshold=.02
sc.cycles.max_bounces=12;sc.cycles.transmission_bounces=10
sc.view_settings.exposure=.10


# V5: split the cavity's wetted wall optics from the glass-air interface.
# This is an explicit nested-dielectric approximation; not a validated
# production optics model. Liquid top retains the actual water-like IOR.
wetwall=glass.copy();wetwall.name='P9 wetted inner glass boundary'
wnn=wetwall.node_tree.nodes;wll=wetwall.node_tree.links
wbs=wnn.get('Principled BSDF')
drybs=wnn.new('ShaderNodeBsdfPrincipled')
for inp in wbs.inputs:
    if inp.name in drybs.inputs and hasattr(inp,'default_value'):
        try:drybs.inputs[inp.name].default_value=inp.default_value
        except (TypeError,ValueError):pass
wbs.inputs['IOR'].default_value=1.465/1.355
wbs.inputs['Roughness'].default_value=.012
tot=wnn.new('ShaderNodeTexCoord');sepz=wnn.new('ShaderNodeSeparateXYZ');wll.new(tot.outputs['Object'],sepz.inputs[0])
wet_factor=wnn.new('ShaderNodeMapRange');wet_factor.inputs['From Min'].default_value=.292;wet_factor.inputs['From Max'].default_value=.315
wll.new(sepz.outputs['Z'],wet_factor.inputs['Value'])
wet_mix=wnn.new('ShaderNodeMixShader');wll.new(wet_factor.outputs['Result'],wet_mix.inputs[0]);wll.new(wbs.outputs[0],wet_mix.inputs[1]);wll.new(drybs.outputs[0],wet_mix.inputs[2]);wll.new(wet_mix.outputs[0],wnn.get('Material Output').inputs['Surface'])
products[0].data.materials[1]=wetwall
assert sum(p.material_index==1 for p in products[0].data.polygons)>0,'wetted cavity faces not identified'
# Sides and base represent volume boundary only, near index matched to the
# adjoining wetted wall. Top meniscus remains a separate ordinary dielectric.
matched=liquid.copy();matched.name='P9 matched liquid sides'
socket(matched,'IOR').default_value=1.001
socket(matched,'Roughness').default_value=.004
for m in (liquid,matched):
    for node in m.node_tree.nodes:
        if node.type=='VOLUME_ABSORPTION':node.inputs['Density'].default_value=.035;node.inputs['Color'].default_value=(.93,.76,.47,1)
new.materials.append(matched)
for poly in new.polygons:
    if poly.center.z<.31 and poly.normal.z<.60:poly.material_index=1
# Reset surface top to physically plausible smooth liquid, less brown tint.
socket(liquid,'Base Color').default_value=(.997,.993,.98,1)
# Natural-lit coast: analytic atmospheric scattering, no stock photo backdrop.
physical=world_nodes.new('ShaderNodeTexSky');physical.sky_type='NISHITA'
physical.sun_elevation=math.radians(11);physical.sun_rotation=math.radians(128);physical.sun_disc=False
physical.sun_intensity=.55;physical.altitude=0;physical.air_density=1.15;physical.dust_density=1.4;physical.ozone_density=1.0
physicalmix=world_nodes.new('ShaderNodeMixRGB');physicalmix.inputs[0].default_value=.65
world_links.new(cloud_mix.outputs[0],physicalmix.inputs[1]);world_links.new(physical.outputs[0],physicalmix.inputs[2])
world_links.new(physicalmix.outputs[0],sky.inputs['Color']);sky.inputs['Strength'].default_value=.48
# Extend water geometry with smooth, shallow long-wave swells rather than
# an obvious flat gray band from the 24 m near-water patch.
outer_vertices=[];outer_faces=[]
rings=52;side=300;perimeter=side*4
for j in range(rings+1):
    extent=12+208*(j/rings)**1.5
    for k in range(perimeter):
        q=k//side;u=(k%side)/side
        x,y=[(-extent+2*extent*u,-extent),(extent,-extent+2*extent*u),(extent-2*extent*u,extent),(-extent,extent-2*extent*u)][q]
        outer_vertices.append((x,y,-.18))
for j in range(rings):
    for i in range(perimeter):
        k=(i+1)%perimeter;outer_faces.append((j*perimeter+i,(j+1)*perimeter+i,(j+1)*perimeter+k,j*perimeter+k))
far=bpy.data.meshes.new('P9 continuous distant water swells');far.from_pydata(outer_vertices,[],outer_faces);far.update()
so.data=far;far.materials.append(water)
for poly in far.polygons:poly.use_smooth=True
# Better shading on the cap and shell. Narrow, curved highlights on pearl.
socket(pearl,'Base Color').default_value=(.93,.88,.82,1);socket(pearl,'Roughness').default_value=.16
socket(pearl,'Coat Weight').default_value=.72;socket(pearl,'Coat Roughness').default_value=.14
socket(pearl,'Subsurface Weight').default_value=.035
shell_bsdf.inputs['Coat Weight'].default_value=.42
shell_bsdf.inputs['Coat Roughness'].default_value=.17
ridge.inputs['Strength'].default_value=.24;ridge.inputs['Distance'].default_value=.007
bpy.data.objects['Nacre broad bounce'].data.energy=48
bpy.data.objects['Warm key'].data.energy=205
bpy.data.objects['P9 cap key'].data.shape='DISK';bpy.data.objects['P9 cap key'].data.size=1.9
hero_lamps[:]=[(light,power*(1.65 if i in (0,1,3) else 1.0)) for i,(light,power) in enumerate(hero_lamps)]
# Side-only strip lights emphasize glass contours against the deep blue.
powers[:]=[o.data.energy for o in standard]
v4pose=set_pose
def set_pose(t):
    v4pose(t)
    for v,(x,y,z) in zip(far.vertices,outer_vertices):
        radius=max(abs(x),abs(y));amplitude=smooth(12.,17.,radius)*(1-smooth(150.,220.,radius))
        v.co.z=-.18+amplitude*(.026*sin(.72*x+.63*y-t*.92)+.018*sin(-.91*x+.85*y-t*1.15))
    far.update()
    # Avoid dark flat label; the independent printable surface is preserved.
    sc.view_settings.exposure=.28


# V6: combine the V4 warm atmosphere with the V5 wetted interface and make
# wind-driven swells less regular, retaining deterministic phase over time.
physicalmix.inputs[0].default_value=.24
sky.inputs['Strength'].default_value=.66
sun.energy=.98;sun.angle=.15
# Keep warm low sun and stronger readable interior shell growth.
bpy.data.objects['Warm key'].data.energy=220
bpy.data.objects['Cool fill'].data.energy=95
bpy.data.objects['Nacre broad bounce'].data.energy=48
bpy.data.objects['Nacre underside bounce'].data.energy=33
powers[:]=[o.data.energy for o in standard]
# Organic nacre: broad radial ribs aligned to the real hinge plus tiny
# shell growth scars, rather than only high-frequency radial wave bumps.
# The existing rim and shell pose envelope remain unchanged.
for o in (base,lid):
    for v in o.data.vertices:
        x,y,z=v.co
        forward=(-y if o==base else -.85-y)
        a=math.atan2(x,forward+.86);r=math.hypot(x,forward+.86)
        border=math.hypot(x/.99,(forward-.02)/1.04)
        taper=smooth(.17,.50,r)*(1-smooth(.71,.985,border))
        # Vary rib height across the fan with slight asymmetric imperfections.
        organic=(.008*cos(23*a+.21*sin(8*a)+.3*sin(10*r))*(.65+.35*sin(7*a+1))
                 +.004*cos(46*a+.33*sin(12*r))+.002*cos(81*r+.9*sin(8*a)))*taper
        v.co.z+=organic*(1 if o==base else -1)
    o.data.update()
# Pigment bands based on natural ivory, subtle rose and gray-beige stripes.
for e,c in zip(sorted(nacre_ramp.color_ramp.elements,key=lambda e:e.position),
   ((.34,.21,.15,1),(.65,.45,.34,1),(.88,.76,.63,1),(.96,.90,.80,1))):e.color=c
ridge.inputs['Strength'].default_value=.33;ridge.inputs['Distance'].default_value=.009
shell_bsdf.inputs['Coat Weight'].default_value=.35; shell_bsdf.inputs['Coat Roughness'].default_value=.20
# Pearl luster: highly directional broad reflection, fine natural hue.
socket(pearl,'Roughness').default_value=.14
socket(pearl,'Coat Roughness').default_value=.12
pr.color_ramp.elements[0].color=(.62,.53,.47,1)
pr.color_ramp.elements[1].color=(.97,.92,.84,1)
# Direct light for a softly luminous pearl, not a fake emission.
hero_lamps[:]=[(light,power*(1.18 if i==3 else 1.0)) for i,(light,power) in enumerate(hero_lamps)]
# Ocean spectrum: 16 aperiodic, directional gravity waves at several scales.
# Use numpy for deterministic vertex updates with common phases across meshes.
import numpy as np
rng_ocean=random.Random(82673)
ocean_modes=[]
for j in range(16):
    k=0.81*(1.19**j);a=rng_ocean.uniform(-1.1,1.1)+(0.8 if j%4==0 else 0)
    amp=.026*(.84**j)
    ocean_modes.append((k*cos(a),k*sin(a),sqrt(2.9*k),amp,rng_ocean.uniform(0,2*pi),k))
def wave_field(coords,t,far_field=False):
    a=np.asarray(coords,dtype=np.float32);x=a[:,0];y=a[:,1];r=np.maximum(np.abs(x),np.abs(y));z=np.zeros_like(x)
    for kx,ky,w,amp,phase,k in ocean_modes:
        # Fade fine wavelengths only with coarser distant tessellation.
        f=np.clip(1-(r-12)*k/125,0,1) if far_field else 1
        z+=amp*f*np.sin(kx*x+ky*y-w*t+phase)
    if not far_field:z*=1-.82*np.exp(-(x*x+y*y)*1.25)
    else:z*=np.clip((220-r)/28,0,1)
    a[:,2]=-.18+z
    return np.ascontiguousarray(a)
v5pose=set_pose
def set_pose(t):
    v5pose(t)
    wm.vertices.foreach_set('co',wave_field(vs,t).ravel());wm.update()
    far.vertices.foreach_set('co',wave_field(outer_vertices,t,True).ravel());far.update()
    sc.view_settings.exposure=-.05
# A balanced colored underwater gradient, keeping the dark edges readable.
spot.energy=0
sc.cycles.adaptive_threshold=.012


# V7: evidence-driven, higher perfume fill and meniscus, removing the
# in-label reflection by placing the real fluid surface near the shoulder.
socket(liquid,'Roughness').default_value=.045
# Subtle internal translucent dip tube. Original bottle/neck/cap dimensions
# and all canonical transforms remain intact. It is inspected in stills first.
tube_mat,tube_bs=material('P9 transparent pump dip tube',(.98,.99,1),.19,0,.95,1.43)
tube_curve=bpy.data.curves.new('P9 thin flexible perfume pickup tube','CURVE');tube_curve.dimensions='3D';tube_curve.resolution_u=5;tube_curve.bevel_depth=.008;tube_curve.bevel_resolution=3
spline=tube_curve.splines.new('BEZIER');spline.bezier_points.add(4)
for p,co in zip(spline.bezier_points,[(0,0,.41),(.003,0,.28),(.01,.007,-.03),(.03,.015,-.25),(.13,.025,-.37)]):
    p.co=co;p.handle_left_type='AUTO';p.handle_right_type='AUTO'
tube=bpy.data.objects.new('P9 pickup tube',tube_curve);sc.collection.objects.link(tube);tube.data.materials.append(tube_mat);products.append(tube)
# Shell shading tied to the hinge axis; shell geometry has irregular sculpting,
# and pigment/roughness follow radial rib and growth rings rather than a
# generic horizontal gradient.
def natural_nacre(m,offset):
    n=m.node_tree.nodes;l=m.node_tree.links;b=n.get('Principled BSDF')
    tc=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Object'],sep.inputs[0])
    def f(op,a,b=None):
        x=n.new('ShaderNodeMath');x.operation=op
        for i,v in enumerate((a,b)):
            if v is None:continue
            if isinstance(v,(int,float)):x.inputs[i].default_value=v
            else:l.new(v,x.inputs[i])
        return x.outputs[0]
    yy=f('SUBTRACT',offset,sep.outputs['Y']);xx=sep.outputs['X']
    angle=f('ARCTAN2',xx,yy);rr=f('SQRT',f('ADD',f('MULTIPLY',xx,xx),f('MULTIPLY',yy,yy)))
    no=n.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=6.8;no.inputs['Detail'].default_value=4.5;l.new(tc.outputs['Object'],no.inputs['Vector'])
    ribs=f('COSINE',f('ADD',f('MULTIPLY',angle,23.),f('MULTIPLY',no.outputs['Fac'],.95)))
    bands=f('SINE',f('ADD',f('MULTIPLY',rr,77.),f('MULTIPLY',no.outputs['Fac'],3.4)))
    pig=f('ADD',f('ADD',f('MULTIPLY',ribs,.20),f('MULTIPLY',bands,.12)),f('MULTIPLY',no.outputs['Fac'],.87))
    rampn=n.new('ShaderNodeValToRGB');rampn.color_ramp.elements[0].position=.06;rampn.color_ramp.elements[0].color=(.22,.115,.07,1)
    rampn.color_ramp.elements.new(.32).color=(.58,.31,.20,1);rampn.color_ramp.elements.new(.57).color=(.88,.68,.50,1)
    rampn.color_ramp.elements[1].position=.83;rampn.color_ramp.elements[1].color=(.96,.88,.73,1)
    l.new(pig,rampn.inputs[0]);l.new(rampn.outputs['Color'],b.inputs['Base Color'])
    # Slight variance in satin roughness; the real growth geometry remains.
    rn=n.new('ShaderNodeMapRange');rn.inputs['To Min'].default_value=.17;rn.inputs['To Max'].default_value=.36;l.new(no.outputs['Fac'],rn.inputs['Value']);l.new(rn.outputs['Result'],b.inputs['Roughness'])
    bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.38;bump.inputs['Distance'].default_value=.009
    if b.inputs['Normal'].is_linked:l.new(b.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    l.new(pig,bump.inputs['Height']);l.new(bump.outputs[0],b.inputs['Normal'])
    return b
lidinner=shell.copy();lidinner.name='P9 radial inner lid nacre'
base.data.materials[0]=shell;lid.data.materials[0]=lidinner
shell_bsdf=natural_nacre(shell,.86);lid_bsdf=natural_nacre(lidinner,.01)
# Richer natural blue-green water and directional warm sky. The actual water
# geometry provides the reflection; no composited photo used in the render.
physicalmix.inputs[0].default_value=.08
sky.inputs['Strength'].default_value=.77
world_x=world_nodes.new('ShaderNodeMapRange');world_x.inputs['From Min'].default_value=-.78;world_x.inputs['From Max'].default_value=.55
world_x.inputs['To Min'].default_value=.47;world_x.inputs['To Max'].default_value=0.
world_links.new(sep.outputs['X'],world_x.inputs['Value'])
warmwash=world_nodes.new('ShaderNodeMixRGB');warmwash.inputs[2].default_value=(1.,.55,.23,1)
world_links.new(world_x.outputs['Result'],warmwash.inputs[0]);world_links.new(physicalmix.outputs[0],warmwash.inputs[1]);world_links.new(warmwash.outputs[0],sky.inputs['Color'])
sun.energy=1.4;sun.angle=.085
rm.inputs['To Min'].default_value=.045;rm.inputs['To Max'].default_value=.15
water_bump.inputs['Strength'].default_value=.35;water_bump.inputs['Distance'].default_value=.025
ocean_modes[:]=[(kx,ky,w,amp*1.65,phase,k) for kx,ky,w,amp,phase,k in ocean_modes]
# The camera focal length/placement are untouched; optical focus is a
# separate still-image art study, not yet approved for continuous motion.
cam.data.dof.use_dof=True;cam.data.dof.focus_object=products[0];cam.data.dof.aperture_fstop=2.8
lastpose=set_pose
def set_pose(t):
    lastpose(t)
    lid_bsdf.inputs['Emission Strength'].default_value=0
    sc.view_settings.exposure=-.12
    # Tube is deliberately a separate object within the already locked bounds.
    # Original pose loops position it with the other product parts.

# P9 V8 single-boundary optics, real HDR mode, ocean spectral sampling.
# Each external acquisition is opt-in and reported in the manifest. Do not
# silently substitute procedural assets for a requested scan or denoiser.
import hashlib
reconstruction={"study":"P9-V9","assetMode":"procedural fallback (not scan-qualified)","hdrMode":"procedural fallback","denoiserRequested":args.denoise,"geometry":{}}
def filehash(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for b in iter(lambda:f.read(1<<20),b""):h.update(b)
    return h.hexdigest()
# One physical interface per optical medium pair. No duplicate liquid side
# wall or microscopic air gap. Cavity wall is exact matching profile, and
# the liquid-air meniscus shares coordinates with the cavity contact ring.
# Relative IOR approximates the glass-liquid pair; no invented absorption
# volume, since the meniscus is not a standalone closed volume.
def ring(hx,hy,r,count=128):
    points=[]
    for i in range(count):
        n=count//4;q=i//n;j=i%n;a=(q+j/(n-1))*pi/2
        points.append(((hx-r)*(1 if q in (0,3) else -1)+r*cos(a),
                       (hy-r)*(1 if q in (0,1) else -1)+r*sin(a)))
    return points
# Retain the exact frozen outer wall envelope and the original exterior mesh.
g=d['meshes']['glass'];glass_outer_vertices=[xyz(g['positions'][i:i+3]) for i in range(0,len(g['positions']),3)]
outer_faces=[tuple(g['indices'][i:i+3]) for i in range(0,len(g['indices']),3)]
fill=.338;segs=128
sections=[]
for i in range(13):
    a=(pi/2)*i/12;rr=.064*sin(a);sections.append((-.405+.064*(1-cos(a)),.270+rr,.161+rr,max(.001,rr)))
sections.extend([(-.19,.334,.225,.064),(fill,.334,.225,.064),(.365,.334,.225,.064)])
for i in range(1,13):
    a=(pi/2)*i/12;rr=.064*cos(a);sections.append((.365+.064*sin(a),.270+rr,.161+rr,max(.001,rr)))
verts=list(glass_outer_vertices);faces=list(outer_faces);mi=[0]*len(faces);offset=len(verts)
for z,hx,hy,r in sections:verts.extend((x,y,z) for x,y in ring(hx,hy,r,segs))
for j in range(len(sections)-1):
    for i in range(segs):
        k=(i+1)%segs;a=offset+j*segs+i;b=offset+j*segs+k;c=offset+(j+1)*segs+k;e=offset+(j+1)*segs+i
        faces.append((e,c,b,a));mi.append(1 if sections[j+1][0]<=fill+1e-7 else 2)
# Reversed inner cavity closure — normals face the cavity.
faces.append(tuple(offset+i for i in range(segs)));mi.append(1)
last=offset+(len(sections)-1)*segs
faces.append(tuple(last+i for i in reversed(range(segs))));mi.append(2)
def glass_bsdf(name,ior,rough,color=(1,1,1)):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear()
    b=n.new('ShaderNodeBsdfGlass');b.inputs['Color'].default_value=(*color,1);b.inputs['IOR'].default_value=ior;b.inputs['Roughness'].default_value=rough
    o=n.new('ShaderNodeOutputMaterial');l.new(b.outputs[0],o.inputs['Surface']);return m
external=glass_bsdf('V8 glass-air exterior',1.465,.018)
wetted=glass_bsdf('V8 single glass-fragrance interface',1.465/1.355,.010,(.999,.997,.991))
dry=glass_bsdf('V8 dry cavity glass-air interface',1.465,.018)
meniscus=glass_bsdf('V9 fragrance-air meniscus',1.355,.045,(.999,.993,.975))
gmesh=bpy.data.meshes.new('V8 outer envelope and segmented inner cavity')
gmesh.from_pydata(verts,[],faces);gmesh.update()
for m in (external,wetted,dry):gmesh.materials.append(m)
for poly,index in zip(gmesh.polygons,mi):poly.material_index=index;poly.use_smooth=len(poly.vertices)<=4
bm=bmesh.new();bm.from_mesh(gmesh);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6)
assert all(e.is_manifold for e in bm.edges),'V8 glass mesh must be edge-manifold'
bm.to_mesh(gmesh);bm.free();gmesh.update();products[0].data=gmesh
# Meniscus has only the single liquid-air optical boundary. Its outer rim
# joins the cavity ring exactly. Inner curvature represents capillary wetting.
mv=[];mf=[];mlevels=[(1.,fill),(.993,fill-.004),(.98,fill-.009),(.956,fill-.014),(.925,fill-.017),(.83,fill-.018),(.65,fill-.018),(.35,fill-.018),(.08,fill-.018)]
base_ring=ring(.334,.225,.064,segs)
for s,z in mlevels:mv.extend((x*s,y*s,z) for x,y in base_ring)
for j in range(len(mlevels)-1):
    for i in range(segs):
        k=(i+1)%segs;a=j*segs+i;b=j*segs+k;c=(j+1)*segs+k;e=(j+1)*segs+i;mf.append((a,b,c,e))
mf.append(tuple(range((len(mlevels)-1)*segs,len(mlevels)*segs)))
mm=bpy.data.meshes.new('V8 joined capillary meniscus, no side wall');mm.from_pydata(mv,[],mf);mm.update();mm.materials.append(meniscus)
for f in mm.polygons:f.use_smooth=len(f.vertices)<=4
bm=bmesh.new();bm.from_mesh(mm);assert sum(e.is_boundary for e in bm.edges)==segs;bm.free()
products[1].data=mm
reconstruction["geometry"]={"outerGlassFrozenMesh":True,"glassManifold":True,"meniscusBoundaryEdges":segs,"sharedContactRing":True,"duplicateLiquidSidewalls":False,"wetInterfaceIOR":1.465/1.355,"liquidAirIOR":1.355,"fillLocalZ":fill,"volumeAbsorption":"separate closed absorption-only volume; no surface BSDF or duplicate refractive wall"}
# Subtle shell color for the fallback only, not a replacement scan.
for mat in (shell,lidinner):
    for node in mat.node_tree.nodes:
        if node.type=='VALTORGB' and len(node.color_ramp.elements)==4:
            colors=[(.42,.28,.20,1),(.65,.47,.36,1),(.87,.73,.59,1),(.96,.88,.77,1)]
            for e,c in zip(node.color_ramp.elements,colors):e.color=c
# Actual optional scanned mesh. The import requires a reviewed axis mapping
# because automatically guessing which edge is the hinge is unsafe. The
# scanner manifest and license are recorded; no generated photo is a texture.
scanpath=os.environ.get('P9_SCAN_GLB')
def reviewed_scan(path,mapping):
    assert mapping.get('approved') is True and len(mapping.get('axes',[]))==3,'scan axes require explicit reviewed mapping'
    axes=mapping['axes'];assert sorted(abs(int(x)) for x in axes)==[1,2,3]
    before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=path)
    imported=[o for o in bpy.data.objects if o not in before and o.type=='MESH']
    assert len(imported)==1,'review and consolidate multi-object scan before use'
    scan=imported[0];sm=scan.data.copy()
    assert len(sm.polygons)>=30000,'scan below high-detail threshold'
    coords=[]
    for v in sm.vertices:
        x=scan.matrix_world@v.co;coords.append([x[abs(a)-1]*(1 if a>0 else -1) for a in axes])
    arr=np.asarray(coords);lo=arr.min(0);hi=arr.max(0);ext=hi-lo
    assert ext.min()>1e-9 and ext[2]/max(ext[:2])<.55,'scan not suitable as single valve'
    scale=min(2.06/ext[0],1.92/ext[1]);sz=min(scale,.42/ext[2])
    for v,q in zip(sm.vertices,arr):
        v.co=((q[0]-(hi[0]+lo[0])/2)*scale,(q[1]-hi[1])*scale+.86,(q[2]-lo[2])*sz-.339)
    if np.linalg.det(np.array([[int(abs(a)==j+1)*(1 if a>0 else -1) for j in range(3)] for a in axes]))<0:
        bm=bmesh.new();bm.from_mesh(sm);bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.to_mesh(sm);bm.free()
    sm.update()
    # Keep real scanned base color/normal and introduce a damp clear coat,
    # a new art material rather than a claim about the original dry specimen.
    for m in sm.materials:
        if m and m.use_nodes:
            for node in m.node_tree.nodes:
                if node.type=='BSDF_PRINCIPLED':
                    node.inputs['Coat Weight'].default_value=.32;node.inputs['Coat Roughness'].default_value=.18
    record={"sha256":filehash(path),"mapping":mapping,"faces":len(sm.polygons),"vertices":len(sm.vertices),"horizontalScale":float(scale),"verticalScale":float(sz),"originalBounds":[[float(v) for v in a] for a in (lo,hi)]}
    for o in list(bpy.data.objects):
        if o not in before:bpy.data.objects.remove(o,do_unlink=True)
    return sm,record
if scanpath:
    mapping=json.loads(os.environ.get('P9_SCAN_MAPPING','{}'))
    sm,record=reviewed_scan(scanpath,mapping);base.data=sm
    lidpath=os.environ.get('P9_LID_SCAN_GLB')
    if lidpath:
        lm=json.loads(os.environ.get('P9_LID_SCAN_MAPPING','{}'))
        lidscan,lrecord=reviewed_scan(lidpath,lm)
    else:
        lidscan=sm.copy();lrecord=dict(record,copyOfBase=True)
    for v in lidscan.vertices:v.co.z=.065-v.co.z;v.co-=lid_origin
    bm=bmesh.new();bm.from_mesh(lidscan);bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.to_mesh(lidscan);bm.free();lidscan.update();lid.data=lidscan
    reconstruction["assetMode"]="reviewed licensed scan meshes with original material maps and artistic damp coat"
    reconstruction["scan"]={"base":record,"lid":lrecord,"notes":"two different single-valve specimens/scan packages of the same taxon; not represented as a verified biological pair"}
elif os.environ.get('P9_REQUIRE_SCAN')=='1':
    raise RuntimeError("Scan acquisition/review missing; strict P9 render blocked")
# Photographic HDR replacement, using sky-only EXR rather than composited
# photo. In the actual scene, photons and reflections originate from it.
photo=os.environ.get('P9_HDR_PHOTO')
if photo:
    photoimg=bpy.data.images.load(photo);photoimg.pack()
    world_nodes=world.node_tree.nodes;world_links=world.node_tree.links
    hd=world_nodes.new('ShaderNodeTexEnvironment');hd.image=photoimg
    # Rotate around the vertical to bring the warm light to camera-left.
    wt=world_nodes.new('ShaderNodeTexCoord');rot=world_nodes.new('ShaderNodeVectorRotate');rot.rotation_type='AXIS_ANGLE';rot.inputs['Axis'].default_value=(0,0,1);rot.inputs['Angle'].default_value=math.radians(32)
    world_links.new(wt.outputs['Normal'],rot.inputs['Vector'])
    world_links.new(rot.outputs['Vector'],hd.inputs['Vector'])
    skybg=world_nodes.new('ShaderNodeBackground');skybg.inputs['Strength'].default_value=.6;world_links.new(hd.outputs['Color'],skybg.inputs['Color'])
    world_links.new(skybg.outputs[0],world_nodes.get('World Output').inputs['Surface'])
    sun.energy=.0
    reconstruction["hdrMode"]="photographic sky-only HDRI lighting and reflection"
    reconstruction["hdr"]={"sha256":filehash(photo),"imageSize":list(photoimg.size),"rotationDegrees":32}
elif os.environ.get('P9_REQUIRE_HDR')=='1':raise RuntimeError("Required photographic HDR missing")

# Slightly inset single volume boundary: no Surface connection, no extra
# refractive wall. It only attenuates travelling rays inside the perfume.
abs_mat=bpy.data.materials.new('V9 fragrance absorber only');abs_mat.use_nodes=True
an=abs_mat.node_tree.nodes;al=abs_mat.node_tree.links;an.clear()
av=an.new('ShaderNodeVolumeAbsorption');av.inputs['Color'].default_value=(.96,.82,.53,1);av.inputs['Density'].default_value=.12
aoo=an.new('ShaderNodeOutputMaterial');al.new(av.outputs[0],aoo.inputs['Volume'])
averts=[];afaces=[]
asections=[(z+.001,hx-.0015,hy-.0015,max(.0005,r-.0015)) for z,hx,hy,r in sections if z<fill-.001]
asections.append((fill-.020,.3325,.2235,.0625))
for z,hx,hy,r in asections:averts.extend((x,y,z) for x,y in ring(hx,hy,r,segs))
for i in range(len(asections)-1):
    for j in range(segs):
        k=(j+1)%segs;afaces.append((i*segs+j,i*segs+k,(i+1)*segs+k,(i+1)*segs+j))
afaces.append(tuple(reversed(range(segs))));afaces.append(tuple(range((len(asections)-1)*segs,len(asections)*segs)))
am=bpy.data.meshes.new('V9 closed absorption-only fill');am.from_pydata(averts,[],afaces);am.update();am.materials.append(abs_mat)
bm=bmesh.new();bm.from_mesh(am);assert all(e.is_manifold for e in bm.edges),'Absorption volume must be closed';bm.free()
abs_obj=bpy.data.objects.new('V9 absorption-only fragrance volume',am);sc.collection.objects.link(abs_obj);products.append(abs_obj)
reconstruction['geometry']['absorptionClosedManifold']=True
# Softer pearl luster and highlight detail. Avoid opaque clay appearance.
socket(pearl,'Roughness').default_value=.115;socket(pearl,'Coat Weight').default_value=.75;socket(pearl,'Coat Roughness').default_value=.11
# Slightly brighter underwater light shafts with a separate narrow cap key.
spot.spot_size=.55;spot.spot_blend=.55;spot.shadow_soft_size=.12

# FFT spectrum using Blender Ocean simulation sampling. Sample the same field
# on near and far vertices; preserve dry shell clearance via local taper.
# Use the original main meshes and retain exact camera and shell motion.
ocean_sampling=[]
for src_mesh,label_id,coord in [(wm,'near',vs),(far,'far',outer_vertices)]:
    mesh=src_mesh.copy();mesh.name='V8 spectral sampling '+label_id
    mesh.vertices.foreach_set('co',np.asarray(coord,dtype=np.float32).ravel());mesh.update()
    sampler=bpy.data.objects.new('V8 spectral sampling '+label_id,mesh);sc.collection.objects.link(sampler);sampler.hide_render=True
    mod=sampler.modifiers.new('P9 JONSWAP spectrum','OCEAN');mod.geometry_mode='DISPLACE';mod.spectrum='JONSWAP';mod.spatial_size=24
    mod.resolution=12;mod.viewport_resolution=12;mod.wind_velocity=6.0;mod.wave_scale=.24;mod.choppiness=.0;mod.wave_alignment=.34;mod.wave_direction=.55;mod.damping=.52;mod.random_seed=82673;mod.depth=18;mod.fetch_jonswap=60;mod.sharpen_peak_jonswap=0.
    ocean_sampling.append((src_mesh,sampler,mod,np.asarray(coord,dtype=np.float32),label_id))
assert bpy.app.build_options.mod_oceansim,'Blender Ocean simulation not available'
reconstruction["ocean"]={"spectrum":"JONSWAP","spatialSize":24,"windVelocity":6,"seed":82673,"nearFarSameSpectrum":True,"shelterTaper":True,"temporalContinuity":"not sequence qualified"}
# The sampling mesh is hidden from rendering but evaluated by the dependency
# graph; evaluated vertices must actually displace before asserting a pass.
# Restrained standalone product lighting: real lamps, independently linked to paper/pearl.
area('V9 surface label and pearl fill',(-.75,-3.25,1.6),0,1.8,(1.,.93,.83),(0,-1.65,.48))
surface_fill=bpy.data.objects['V9 surface label and pearl fill'];surface_receivers=bpy.data.collections.new('V9 surface label and pearl only')
for o in [products[2],products[3],products[4]]:surface_receivers.objects.link(o)
surface_fill.light_linking.receiver_collection=surface_receivers
underkey=bpy.data.objects['P9 cap key'];underkey.location=(-.82,-2.42,-.55);underkey.rotation_euler=(Vector((0,-1.65,-.76))-underkey.location).to_track_quat('-Z','Y').to_euler()
underkey.data.size=1.35
shaft_data=bpy.data.lights.new('V9 submerged soft shaft','SPOT');shaft_data.energy=0;shaft_data.color=(.44,.82,1.);shaft_data.spot_size=.70;shaft_data.spot_blend=.78;shaft_data.shadow_soft_size=.15
shaft_obj=bpy.data.objects.new('V9 submerged soft shaft',shaft_data);sc.collection.objects.link(shaft_obj);shaft_obj.location=(-2.0,-.5,-.27);shaft_obj.rotation_euler=(Vector((.4,1.5,-4.0))-shaft_obj.location).to_track_quat('-Z','Y').to_euler()

spectral_stats=[]
v7pose=set_pose
def set_pose(t):
    v7pose(t)
    for mesh,sampler,mod,coord,part in ocean_sampling:mod.time=1.75+t*.55
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    for mesh,sampler,mod,coord,part in ocean_sampling:
        ev=sampler.evaluated_get(dg);ee=ev.to_mesh()
        assert len(ee.vertices)==len(coord),'Ocean sampler changed topology'
        data=np.empty(len(coord)*3,dtype=np.float32);ee.vertices.foreach_get('co',data);ev.to_mesh_clear()
        a=data.reshape(-1,3);disp=a[:,2]-coord[:,2];r=np.maximum(np.abs(coord[:,0]),np.abs(coord[:,1]))
        assert np.isfinite(disp).all() and float(np.std(disp))>1e-6,'Ocean simulation produced no measurable displacement'
        # Limit amplitude without changing phase; importantly do not scale
        # each time independently. Near/far taper applies same shelter.
        dist2=coord[:,0]**2+coord[:,1]**2
        taper=(1-.82*np.exp(-1.25*dist2))*np.clip((220-r)/28,0,1)
        result=coord.copy();result[:,2]=-.18+np.clip(disp,-.235,.235)*taper
        mesh.vertices.foreach_set('co',result.ravel());mesh.update()
        spectral_stats.append({"time":t,"part":part,"rawRms":float(np.sqrt(np.mean(disp**2))),"maxDisplacement":float(np.max(np.abs(result[:,2]+.18)))})
    # Prevent the prior fallback shell self-glow.
    shell_bsdf.inputs['Emission Strength'].default_value=0
    lid_bsdf.inputs['Emission Strength'].default_value=0
    sc.view_settings.exposure=-.08
    surface_fill.data.energy=115*smooth(5.2,7.2,t)*(1-smooth(8.15,9.4,t))
    shaft_data.energy=520*smooth(9.15,10.3,t)
    # Keep the outer glass contrast visible in the underwater hero.
    if t>=9.6:
        for i,(lamp,power) in enumerate(hero_lamps):
            if i<2:lamp.energy=power*1.65*smooth(9.15,10.2,t)
            elif i==3:lamp.energy=power*2.6*smooth(9.15,10.2,t)
        spot.energy=1150*smooth(9.1,10.25,t)
        ambient.energy=210*smooth(9.15,10.3,t)
# Denoiser must be actual OIDN when strict requested.
if os.environ.get('P9_REQUIRE_DENOISE')=='1' and not args.denoise:
    raise RuntimeError('Strict P9 run requires --denoise')
if args.denoise:
    sc.cycles.denoiser='OPENIMAGEDENOISE';sc.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
    reconstruction["denoiser"]="OPENIMAGEDENOISE"
else:reconstruction["denoiser"]="none — diagnostic only"


# V10 controlled photographic refinement; original V9 retained byte-for-byte.
reconstruction["study"]="P9-V10"
reconstruction["refinement"]={"baseline":"P9-V9","cameraAndOuterGlass":"unchanged","caustics":"art-directed lighting approximation, not validated photon caustics","shellPair":"same scanned specimens, bounded alignment adjustment"}
# Pearl: layered dielectric, subdued iridescence and fine organic variation.
pb=pearl.node_tree.nodes.get('Principled BSDF')
pb.inputs['Roughness'].default_value=.23
pb.inputs['Metallic'].default_value=0
pb.inputs['Coat Weight'].default_value=.42
pb.inputs['Coat Roughness'].default_value=.20
pb.inputs['Subsurface Weight'].default_value=.065
if 'Thin Film Thickness' in pb.inputs:pb.inputs['Thin Film Thickness'].default_value=320
pn=pearl.node_tree.nodes;pl=pearl.node_tree.links
pt=pn.new('ShaderNodeTexNoise');pt.inputs['Scale'].default_value=36;pt.inputs['Detail'].default_value=4
pl.new(pn.new('ShaderNodeTexCoord').outputs['Generated'],pt.inputs['Vector'])
pr10=pn.new('ShaderNodeValToRGB');pr10.color_ramp.elements[0].color=(.55,.43,.34,1);pr10.color_ramp.elements[1].color=(.94,.89,.80,1)
pl.new(pt.outputs['Fac'],pr10.inputs[0]);pl.new(pr10.outputs['Color'],pb.inputs['Base Color'])
microdetail(pearl,pb,125,.12,.0018)
socket(metal,'Roughness').default_value=.20
microdetail(metal,metal.node_tree.nodes.get('Principled BSDF'),190,.08,.001)
# Retain the joined optical boundary; stronger absorption makes the fill readable.
av.inputs['Color'].default_value=(.95,.72,.36,1)
av.inputs['Density'].default_value=.32
# Matte printed paper, not a luminous white patch.
socket(label,'Roughness').default_value=.64
microdetail(label,label.node_tree.nodes.get('Principled BSDF'),210,.10,.0006)
# Reduce lid lateral envelope around its existing hinge; no pose edits.
for v in lid.data.vertices:v.co.x*=.94
lid.data.update()
# Preserve scanned textures; differentiate damp lower valve from upper.
for ob,coat,roughness in [(base,.42,.23),(lid,.23,.29)]:
    for mat in ob.data.materials:
        if mat and mat.use_nodes:
            for node in mat.node_tree.nodes:
                if node.type=='BSDF_PRINCIPLED':
                    node.inputs['Coat Weight'].default_value=coat
                    node.inputs['Coat Roughness'].default_value=roughness
# Water microfacets, not metallic highlights.
wb10=water.node_tree.nodes.get('Principled BSDF')
wr=water.node_tree.nodes.new('ShaderNodeTexNoise');wr.inputs['Scale'].default_value=8.5;wr.inputs['Detail'].default_value=5
water.node_tree.links.new(water.node_tree.nodes.new('ShaderNodeTexCoord').outputs['Object'],wr.inputs['Vector'])
wmr=water.node_tree.nodes.new('ShaderNodeMapRange');wmr.inputs['To Min'].default_value=.16;wmr.inputs['To Max'].default_value=.32
water.node_tree.links.new(wr.outputs['Fac'],wmr.inputs['Value']);water.node_tree.links.new(wmr.outputs['Result'],wb10.inputs['Roughness'])
microdetail(water,wb10,48,.20,.004)
# More readable depth and soft volumetric shafts; no composited background.
scatter.inputs['Density'].default_value=.065
scatter.inputs['Anisotropy'].default_value=.48
absorb.inputs['Density'].default_value=.075
shaft_data.spot_size=.90;shaft_data.spot_blend=.86
underkey.data.size=1.8
# Depth of field deliberately restrained to preserve label legibility.
v9pose=set_pose
def set_pose(t):
    v9pose(t)
    surface_fill.data.energy*=.72
    if t>=9.6:
        shaft_data.energy*=1.8
        ambient.energy*=1.65
        spot.energy*=1.25
        underkey.data.energy*=.72
    # Same spectral phase and topology, reduced hard crests near shell.
    for mesh,sampler,mod,coord,part in ocean_sampling:
        data=np.empty(len(coord)*3,dtype=np.float32)
        mesh.vertices.foreach_get('co',data)
        result=data.reshape(-1,3)
        dist2=coord[:,0]**2+coord[:,1]**2
        result[:,2]=-.18+(result[:,2]+.18)*(.86-.18*np.exp(-.7*dist2))
        mesh.vertices.foreach_set('co',result.ravel());mesh.update()


# Film renders to numbered PNGs for deterministic external encoding; no giant render by default.
if args.width<16 or args.height<16 or args.samples<1:raise ValueError('Invalid render settings')
if args.film:
 raise RuntimeError('P9 still qualification only; production animation forbidden')
 count=len(d['poses']);end=count if args.frame_end is None else args.frame_end
 if not 0<=args.frame_start<end<=count:raise ValueError('Invalid frame range')
 times=[(i,d['duration']*i/(count-1)) for i in range(args.frame_start,end)]
else:
 times=list(enumerate(float(t) for t in args.times.split(',')))
 if not times or any(not math.isfinite(t) or not 0<=t<=d['duration'] for _,t in times):raise ValueError('Invalid shot time')
for i,t in times:
 set_pose(t);sc.cycles.seed=17+i;sc.render.filepath=str(out/(f'frame_{i:05d}.png' if args.film else f'shot_{t:04.1f}.png'));bpy.ops.render.render(write_still=True)
(out/'render-manifest.json').write_text(json.dumps({'schema':1,'brand':d['brand'],'width':args.width,'height':args.height,'samples':args.samples,'fps':d['fps'],'duration':d['duration'],'film':args.film,'opticalTest':args.optical_test,'frames':[i for i,t in times],'times':[t for i,t in times]},indent=2))
reconstruction['spectralStats']=spectral_stats
(out/'reconstruction-manifest.json').write_text(json.dumps(reconstruction,indent=2))
if not args.no_blend:bpy.ops.wm.save_as_mainfile(filepath=str(out/'cinematic.blend'))
