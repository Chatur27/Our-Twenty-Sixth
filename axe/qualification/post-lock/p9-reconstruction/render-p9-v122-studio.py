"""AXE P9 V12.2 independent product studio. No ocean, runtime, or animation."""
import argparse, hashlib, json, math, sys
from pathlib import Path
from mathutils import Vector
import bpy, bmesh
from bpy_extras.object_utils import world_to_camera_view

p=argparse.ArgumentParser()
p.add_argument('--scene',required=True);p.add_argument('--out',required=True)
p.add_argument('--width',type=int,required=True);p.add_argument('--height',type=int,required=True)
p.add_argument('--samples',type=int,default=256);p.add_argument('--variant',choices=['clear','amber','empty-diagnostic'],required=True)
p.add_argument('--no-denoise',action='store_true');p.add_argument('--views',default='front,three-quarter')
args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
data=Path(args.scene).read_bytes();assert hashlib.sha256(data).hexdigest()=='6845010af5ebf066e280a67d83f5973b89057cf838a238a2379c6621c5333627'
d=json.loads(data);bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=args.samples
sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.012
sc.cycles.max_bounces=20;sc.cycles.transmission_bounces=16;sc.cycles.glossy_bounces=10;sc.cycles.volume_bounces=4
sc.cycles.use_denoising=not args.no_denoise
if not args.no_denoise:sc.cycles.denoiser='OPENIMAGEDENOISE';sc.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
sc.render.resolution_x=args.width;sc.render.resolution_y=args.height;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_depth='8'
sc.view_settings.view_transform='AgX';sc.view_settings.exposure=0
sc.world.use_nodes=True;bg=sc.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.36,.40,.45,1);bg.inputs['Strength'].default_value=.22

def principled(name,col,rough,metal=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    return m,b
def glass(name,ior,rough=.008):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear()
    b=n.new('ShaderNodeBsdfGlass');b.inputs['IOR'].default_value=ior;b.inputs['Roughness'].default_value=rough;b.inputs['Color'].default_value=(1,1,1,1)
    l.new(b.outputs[0],n.new('ShaderNodeOutputMaterial').inputs['Surface']);return m
def noise(m,b,scale,dist,strength):
    n=m.node_tree.nodes;l=m.node_tree.links;tc=n.new('ShaderNodeTexCoord');t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=3
    l.new(tc.outputs['Object'],t.inputs['Vector']);bump=n.new('ShaderNodeBump');bump.inputs['Distance'].default_value=dist;bump.inputs['Strength'].default_value=strength;l.new(t.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],b.inputs['Normal']);return t
def mesh(name,verts,faces,mats,indices=None,boundary=0,weld=False):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    for m in mats:me.materials.append(m)
    for i,f in enumerate(me.polygons):
        f.use_smooth=len(f.vertices)<=4
        if indices is not None:f.material_index=indices[i]
    bm=bmesh.new();bm.from_mesh(me)
    if weld:bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6)
    assert sum(e.is_boundary for e in bm.edges)==boundary,(name,'boundary')
    assert all(e.is_manifold or e.is_boundary for e in bm.edges),(name,'manifold')
    bm.to_mesh(me);bm.free();me.update();o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);return o
def original(key,name,mat):
    a=d['meshes'][key];v=[(a['positions'][i],-a['positions'][i+2],a['positions'][i+1]) for i in range(0,len(a['positions']),3)]
    f=[tuple(a['indices'][i:i+3]) for i in range(0,len(a['indices']),3)]
    return mesh(name,v,f,[mat],weld=True)
# Preserve bottle exterior from original brand geometry. New, restrained rounded
# cavity geometry with a shallow upper headspace, no aggressive V12.1 taper.
outer=glass('Optical flint glass, exterior',1.47)
wet=glass('Glass-fragrance interface (relative IOR)',1.47/1.36,.008)
dry=glass('Glass-air cavity',1.47,.008)
men=glass('Fragrance-air interface',1.36,.009)
n=128;fill=.332
def ring(hx,hy,r):
    pts=[]
    for k in range(n):
        q,j=divmod(k,n//4);a=(q+j/(n//4-1))*math.pi/2
        pts.append(((hx-r)*(1 if q in (0,3) else -1)+r*math.cos(a),(hy-r)*(1 if q in (0,1) else -1)+r*math.sin(a)))
    return pts
# Consistent near-parallel walls, rounded lower and upper shoulders. Give
# reservoir a meaningful liquid height and realistic bottom glass thickness.
sections=[]
for i in range(17):
    a=math.pi/2*i/16;off=.040*math.sin(a)
    sections.append((-.390+.040*(1-math.cos(a)),.280+off,.174+off,max(.001,off+.010)))
sections.extend([(-.15,.320,.214,.05),(.12,.320,.214,.05),(fill,.320,.214,.05),(.365,.320,.214,.05)])
for i in range(1,17):
    a=math.pi/2*i/16;off=.040*math.cos(a)
    sections.append((.365+.040*math.sin(a),.280+off,.174+off,max(.001,off+.01)))
g=d['meshes']['glass'];ov=[(g['positions'][i],-g['positions'][i+2],g['positions'][i+1]) for i in range(0,len(g['positions']),3)];of=[tuple(g['indices'][i:i+3]) for i in range(0,len(g['indices']),3)]
from mathutils.bvhtree import BVHTree
bvh=BVHTree.FromPolygons([Vector(v) for v in ov],of,all_triangles=True)
def inside(p):
    direct=Vector((.917,.341,.207)).normalized();origin=Vector(p);count=0
    for _ in range(24):
        hit,norm,idx,dist=bvh.ray_cast(origin,direct)
        if hit is None:return count%2==1
        count+=1;origin=hit+direct*.0002
    raise RuntimeError('exterior ray count')
assert all(inside((x,y,z)) for z,hx,hy,r in sections for x,y in ring(hx,hy,r)[::4])
v=list(ov);f=list(of);mi=[0]*len(f);off=len(v)
for z,hx,hy,r in sections:v.extend((x,y,z) for x,y in ring(hx,hy,r))
for j in range(len(sections)-1):
    for i in range(n):
        k=(i+1)%n;f.append((off+(j+1)*n+i,off+(j+1)*n+k,off+j*n+k,off+j*n+i));mi.append(1 if sections[j+1][0]<=fill and args.variant!='empty-diagnostic' else 2)
f.append(tuple(off+i for i in range(n)));mi.append(1 if args.variant!='empty-diagnostic' else 2)
last=off+(len(sections)-1)*n;f.append(tuple(last+i for i in reversed(range(n))));mi.append(2)
bottle=mesh('TIDELINE original outer shell / rebuilt cavity',v,f,[outer,wet,dry],mi,weld=True)
product=[bottle]
if args.variant!='empty-diagnostic':
    r0=ring(.320,.214,.05);mv=[];mf=[]
    for scale,z in [(1,fill),(.994,fill-.001),(.98,fill-.003),(.94,fill-.005),(.85,fill-.006),(.55,fill-.006),(.12,fill-.006)]:
        mv.extend((x*scale,y*scale,z) for x,y in r0)
    levels=len(mv)//n
    for j in range(levels-1):
        for i in range(n):
            k=(i+1)%n;mf.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    mf.append(tuple(range((levels-1)*n,levels*n)))
    surface=mesh('Single meniscus with common cavity rim',mv,mf,[men],boundary=n);product.append(surface)
    assert max((surface.data.vertices[i].co-Vector((x,y,fill))).length for i,(x,y) in enumerate(r0))<1e-6
    absorb=bpy.data.materials.new('Fragrance absorption only');absorb.use_nodes=True;nodes=absorb.node_tree.nodes;links=absorb.node_tree.links;nodes.clear()
    av=nodes.new('ShaderNodeVolumeAbsorption');av.inputs['Color'].default_value=(.98,.91,.73,1) if args.variant=='clear' else (.95,.69,.32,1)
    av.inputs['Density'].default_value=.34 if args.variant=='clear' else 1.05
    output=nodes.new('ShaderNodeOutputMaterial');links.new(av.outputs[0],output.inputs['Volume']);assert not output.inputs['Surface'].is_linked
    sec=[(z+.001,hx-.0015,hy-.0015,r-.0015) for z,hx,hy,r in sections if z<fill-.012]+[(fill-.009,.3185,.2125,.0485)]
    va=[];fa=[]
    for z,hx,hy,r in sec:va.extend((x,y,z) for x,y in ring(hx,hy,r))
    for j in range(len(sec)-1):
        for i in range(n):
            k=(i+1)%n;fa.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    fa.append(tuple(reversed(range(n))));fa.append(tuple(range((len(sec)-1)*n,len(sec)*n)))
    volume=mesh('Conforming closed fragrance absorber',va,fa,[absorb]);product.append(volume)
# Brushed gold collar and nacre cap, original exterior silhouette.
gold,gb=principled('Satin champagne gold',(.76,.49,.20),.20,1);noise(gold,gb,180,.0008,.12)
neck=original('neck','Original metal collar',gold);product.append(neck)
nacre,nb=principled('Layered warm nacre',(.82,.80,.73),.16)
nb.inputs['Coat Weight'].default_value=.55;nb.inputs['Coat Roughness'].default_value=.12
nb.inputs['Subsurface Weight'].default_value=.025
if 'Thin Film Thickness' in nb.inputs:nb.inputs['Thin Film Thickness'].default_value=220;nb.inputs['Thin Film IOR'].default_value=1.42
nt=noise(nacre,nb,100,.0013,.19)
nodes=nacre.node_tree.nodes;links=nacre.node_tree.links
ramp=nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.48,.43,.36,1);ramp.color_ramp.elements[1].color=(.94,.92,.86,1)
links.new(nt.outputs['Fac'],ramp.inputs[0]);links.new(ramp.outputs['Color'],nb.inputs['Base Color'])
cap=original('cap','Original pearl cap',nacre);product.append(cap)
# Thin, opaque printed brand face; preserve original mask and outline.
paper,pb=principled('Ivory printed paper',(.83,.77,.66),.61);noise(paper,pb,210,.00035,.14)
label=original('label','TIDELINE paper label',paper);product.append(label)
for v in label.data.vertices:v.co.y=-(.262+(-v.co.y-.261)*(.002/.044))
label.data.update()
mask=d['label'];im=bpy.data.images.new('Original TIDELINE brand mask',width=mask['width'],height=mask['height'],alpha=False)
import array
pixels=array.array('f')
for j in range(mask['height']-1,-1,-1):
    for ink in mask['data'][j*mask['width']:(j+1)*mask['width']]:
        f0=ink/255.;pixels.extend((.89*(1-f0)+.015*f0,.83*(1-f0)+.015*f0,.72*(1-f0)+.013*f0,1))
im.pixels.foreach_set(pixels);im.pack()
uv=label.data.uv_layers.new(name='Brand UV')
for poly in label.data.polygons:
    for i in poly.loop_indices:
        q=label.data.vertices[label.data.loops[i].vertex_index].co;uv.data[i].uv=(q.x/.498+.5,q.z/.388+.5)
tex=paper.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im;paper.node_tree.links.new(tex.outputs['Color'],pb.inputs['Base Color'])
# Dip tube, slender curved clear polymer; no distracting duplicate liquid wall.
tube,tb=principled('Translucent dip tube',(.92,.94,.95),.13);tb.inputs['Transmission Weight'].default_value=.70;tb.inputs['IOR'].default_value=1.43
curve=bpy.data.curves.new('Dip tube path','CURVE');curve.dimensions='3D';curve.bevel_depth=.008;curve.bevel_resolution=5
spline=curve.splines.new('BEZIER');spline.bezier_points.add(3)
for bp,co in zip(spline.bezier_points,[(0,0,.388),(0,0,.12),(.025,0,-.24),(.10,0,-.35)]):
    bp.co=co;bp.handle_left_type='AUTO';bp.handle_right_type='AUTO'
o=bpy.data.objects.new('Dip tube',curve);sc.collection.objects.link(o);o.data.materials.append(tube);product.append(o)
# Independent studio sweep. Large luminous areas form readable polished edges.
floor,fb=principled('Warm grey studio sweep',(.23,.22,.20),.32)
# Curved floor-to-wall cyclorama with no horizon seam.
profile=[(-12,-.474),(1.5,-.474)]+[(1.5+2*math.sin(math.pi/2*i/32),-.474+2*(1-math.cos(math.pi/2*i/32))) for i in range(1,33)]+[(3.5,7)]
verts=[(x,y,z) for y,z in profile for x in (-12,12)]
faces=[(i*2,i*2+1,i*2+3,i*2+2) for i in range(len(profile)-1)]
sweep=bpy.data.meshes.new('Seamless cyclorama');sweep.from_pydata(verts,[],faces);sweep.update()
so=bpy.data.objects.new('Seamless cyclorama',sweep);sc.collection.objects.link(so);sweep.materials.append(floor)
for poly in sweep.polygons:poly.use_smooth=True
def area(name,loc,target,power,sx,sy,col):
    l=bpy.data.lights.new(name,'AREA');l.energy=power;l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.color=col
    o=bpy.data.objects.new(name,l);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
area('Left vertical softbox',(-2.4,-1.1,.7),(0,0,.16),170,.65,2.6,(1,.94,.84))
area('Right narrow edge strip',(2.1,-.25,.45),(0,0,.15),135,.35,2.4,(.83,.91,1))
area('Offset rear edge panel',(-1.6,1.3,1.4),(0,0,.12),45,.65,1.5,(1,.96,.86))
area('Overhead cap softbox',(.1,-.3,2.6),(0,0,.4),75,1.5,1.05,(1,.95,.9))
area('Front label fill',(.0,-3,1.4),(0,0,.06),28,1.9,1.2,(1,.96,.9))
bpy.ops.object.camera_add();cam=bpy.context.object;sc.camera=cam;cam.data.lens=70;cam.data.sensor_fit='HORIZONTAL'
cam.data.dof.use_dof=False # diagnostic: sharp entire product, no photographic blur
views=args.views.split(',');records=[]
for view in views:
    assert view in ('front','three-quarter')
    # Derive framing from actual projected product corners and native aspect.
    direction=Vector((0,-1,.13) if view=='front' else (.36,-1,.15)).normalized()
    target=Vector((0,0,.13))
    cam.location=target+direction*3.7;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    bpy.context.view_layer.update()
    bounds=[o.matrix_world@Vector(v) for o in product for v in o.bound_box]
    proj=[world_to_camera_view(sc,cam,v) for v in bounds]
    extent=max(max(abs(q.x-.5) for q in proj),max(abs(q.y-.5) for q in proj))
    cam.location=target+direction*(3.7*extent/.39)
    bpy.context.view_layer.update()
    proj=[world_to_camera_view(sc,cam,v) for v in bounds]
    assert all(q.z>0 and .025<q.x<.975 and .025<q.y<.975 for q in proj)
    sc.cycles.seed=42;sc.render.filepath=str(out/(view+'.png'));bpy.ops.render.render(write_still=True)
    records.append({'view':view,'sha256':hashlib.sha256((out/(view+'.png')).read_bytes()).hexdigest(),'cameraDistance':(cam.location-target).length})
manifest={'study':'P9-V12.2','variant':args.variant,'width':args.width,'height':args.height,'samples':args.samples,'denoiser':'none-diagnostic' if args.no_denoise else 'OPENIMAGEDENOISE','sceneSha256':hashlib.sha256(data).hexdigest(),'studioOnly':True,'animation':False,'outerGeometryPreserved':True,'cavitySampleInside':True,'glassManifold':True,'sharedMeniscusRim':args.variant!='empty-diagnostic','fillLocalZ':fill,'opticalModel':'single-boundary relative-IOR approximation, not validated nested dielectric solver','depthOfField':False,'views':records,'visualQualification':'pending'}
(out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
