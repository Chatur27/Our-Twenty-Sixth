"""P9 V12.1: native stills, controlled focus and rebuilt optical cavity."""
import hashlib
import os
from pathlib import Path
root=Path(__file__).parent
parent=root/"render-p9-v11-corrected.py"
raw=parent.read_bytes()
assert hashlib.sha256(raw).hexdigest()=="61a3e5ee5b272f0f509b7d02b09b40bb8f87f3a2e531a0204307f77067ba04b5"
os.environ["P9_V118_VARIANT"]="integrated-midfill"
variant=os.environ["P9_V12_VARIANT"]
assert variant in ("focus-control","curved-cavity")
patch12=r'''
variant12=os.environ["P9_V12_VARIANT"]
assert not args.film, "V12 is still qualification only"
reconstruction["study"]="P9-V12.1"
v12={"variant":variant12,"baseline":"V11.8D run 50949567374",
     "visualQualification":"pending","film":False,
     "opticalModel":"relative-index interface approximation; not a validated nested dielectric solver",
     "camera":"f/8 still focus; original V11.8D pose retained"}
# Sharpen the actual lens, not the final PNG. Same render settings in both arms.
pose12=set_pose
def set_pose(t):
    pose12(t)
    cam.data.dof.aperture_fstop=8.0
    v12.setdefault("poses",[]).append({"time":t,"fstop":8.0})
sc.cycles.max_bounces=16
sc.cycles.transmission_bounces=12
sc.cycles.glossy_bounces=8
if variant12=="curved-cavity":
    # Rebuild the entire inner wall, tapering the shoulder continuously instead
    # of retaining a large flat dry rectangular chamber. External mesh unchanged.
    from mathutils.bvhtree import BVHTree
    from math import cos, pi
    old_glass=products[0].data
    fill12=fill
    def profile12(z):
        u=max(0.,min(1.,(z-.16)/(.425-.16)))
        s=.5-.5*cos(pi*u)
        return (.334-.145*s,.225-.108*s,.064+.029*s)
    low=[tuple(v) for v in sections if v[0]<=-.19]
    z12=sorted(set([fill12,.425]+[.16+i*(.425-.16)/48 for i in range(49)]))
    sec12=low+[(z,*profile12(z)) for z in z12]
    # Keep cavity shoulder inside the original envelope. Verify each sampled
    # vertex using odd ray intersections against the exterior mesh.
    shell_bvh=BVHTree.FromPolygons([Vector(v) for v in glass_outer_vertices],outer_faces,all_triangles=True)
    def inside12(p):
        direction=Vector((.917,.341,.207)).normalized()
        origin=Vector(p);count=0
        for _ in range(24):
            hit,normal,idx,distance=shell_bvh.ray_cast(origin,direction)
            if hit is None:return count%2==1
            count+=1;origin=hit+direction*.0002
        raise RuntimeError("exterior intersection count not bounded")
    for z,hx,hy,r in sec12:
        assert all(inside12((x,y,z)) for x,y in ring(hx,hy,r,segs)[::8]),"cavity samples outside outer shell"
    vg=list(glass_outer_vertices);fg=list(outer_faces);mi12=[0]*len(fg);offset12=len(vg)
    for z,hx,hy,r in sec12:vg.extend((x,y,z) for x,y in ring(hx,hy,r,segs))
    for j in range(len(sec12)-1):
        for i in range(segs):
            k=(i+1)%segs;a=offset12+j*segs+i;b=offset12+j*segs+k
            c=offset12+(j+1)*segs+k;e=offset12+(j+1)*segs+i
            fg.append((e,c,b,a));mi12.append(1 if sec12[j+1][0]<=fill12+1e-7 else 2)
    fg.append(tuple(offset12+i for i in range(segs)));mi12.append(1)
    last12=offset12+(len(sec12)-1)*segs
    fg.append(tuple(last12+i for i in reversed(range(segs))));mi12.append(2)
    def mesh12(name,vs12,fs12,mats,indices=None,boundary=0,weld=False):
        result=bpy.data.meshes.new(name);result.from_pydata(vs12,[],fs12);result.update()
        for mat in mats:result.materials.append(mat)
        for i,poly in enumerate(result.polygons):
            poly.use_smooth=len(poly.vertices)<=4
            if indices is not None:poly.material_index=indices[i]
        bm12=bmesh.new();bm12.from_mesh(result)
        if weld:bmesh.ops.remove_doubles(bm12,verts=list(bm12.verts),dist=1e-6)
        assert sum(e.is_boundary for e in bm12.edges)==boundary
        assert all(e.is_manifold or e.is_boundary for e in bm12.edges)
        bm12.to_mesh(result);bm12.free();result.update()
        return result
    products[0].data=mesh12("V12 curved shoulder glass cavity",vg,fg,[external,wetted,dry],mi12,weld=True)
    hx12,hy12,r12=profile12(fill12)
    rim12=ring(hx12,hy12,r12,segs)
    levels12=[(1.,fill12),(.993,fill12-.001),(.98,fill12-.003),(.95,fill12-.005),(.90,fill12-.006),(.75,fill12-.006),(.50,fill12-.006),(.2,fill12-.006),(.08,fill12-.006)]
    vm12=[];fm12=[]
    for scale,z in levels12:vm12.extend((x*scale,y*scale,z) for x,y in rim12)
    for j in range(len(levels12)-1):
        for i in range(segs):
            k=(i+1)%segs;fm12.append((j*segs+i,j*segs+k,(j+1)*segs+k,(j+1)*segs+i))
    fm12.append(tuple(range((len(levels12)-1)*segs,len(levels12)*segs)))
    products[1].data=mesh12("V12 shallow conforming meniscus",vm12,fm12,[meniscus],boundary=segs)
    # Inset absorption boundary follows the new actual cavity profile.
    az12=[(z+.001,hx-.0015,hy-.0015,max(.0005,r-.0015)) for z,hx,hy,r in sec12 if z<fill12-.012]
    ax,ay,ar=profile12(fill12-.010)
    az12.append((fill12-.010,ax-.0015,ay-.0015,ar-.0015))
    va12=[];fa12=[]
    for z,hx,hy,r in az12:va12.extend((x,y,z) for x,y in ring(hx,hy,r,segs))
    for j in range(len(az12)-1):
        for i in range(segs):
            k=(i+1)%segs;fa12.append((j*segs+i,j*segs+k,(j+1)*segs+k,(j+1)*segs+i))
    fa12.append(tuple(reversed(range(segs))));fa12.append(tuple(range((len(az12)-1)*segs,len(az12)*segs)))
    abs_obj.data=mesh12("V12 conforming absorption-only volume",va12,fa12,[abs_mat])
    assert not aoo.inputs["Surface"].is_linked and aoo.inputs["Volume"].is_linked
    assert max(v.co.z for v in abs_obj.data.vertices)<fill12-.006
    assert max((v.co-Vector((x,y,fill12))).length for v,(x,y) in zip(products[1].data.vertices[:segs],rim12))<1e-6
    dry.node_tree.nodes.get("Glass BSDF").inputs["Roughness"].default_value=.012
    meniscus.node_tree.nodes.get("Glass BSDF").inputs["Roughness"].default_value=.012
    av.inputs["Color"].default_value=(.94,.73,.39,1)
    av.inputs["Density"].default_value=.85
    v12.update(cavity="curved shoulder from z=.16 to .425",cavitySections=len(sec12),
               rimLocalHalfExtents=[hx12,hy12],fillLocalZ=fill12,meniscusDepth=.006,
               sampledInsideExterior=True,glassManifold=True,absorptionManifold=True,
               sharedRim=True,absorptionSurfaceDisconnected=True,outerGeometryPreserved=True)
reconstruction["controlledComparison"]["v12"]=v12
'''
src=raw.decode()
anchor='# Embed literal patch into the V11.7 source composer'
assert src.count(anchor)==1
src=src.replace(anchor,'patch += "\\n" + '+repr(patch12)+' + "\\n"\n'+anchor)
exec(compile(src,str(parent),"exec"),{"__name__":"__main__","__file__":str(parent)})
