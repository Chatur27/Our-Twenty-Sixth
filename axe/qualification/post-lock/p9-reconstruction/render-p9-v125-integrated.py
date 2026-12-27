"""V12.5 corrected integration candidate. No film or runtime changes."""
import hashlib,os
from pathlib import Path
root=Path(__file__).parent
parent=root/'render-p9-v11-corrected.py'
studio=root/'render-p9-v122-studio.py'
pins={parent:'61a3e5ee5b272f0f509b7d02b09b40bb8f87f3a2e531a0204307f77067ba04b5',studio:'b0a49f5f8df318e4bf12318a387e8844aa5d9387efba00182b1b076737f1bd60'}
for f,h in pins.items():assert hashlib.sha256(f.read_bytes()).hexdigest()==h
os.environ['P9_V118_VARIANT']='integrated-midfill'
# Exact product construction from the accepted-for-integration studio candidate.
# Isolate its namespace: do not run studio lights, floor, camera, or rendering.
s=studio.read_text()
product_section=s[s.index('def principled('):s.index('# Independent studio sweep.')]
patch=r'''
import types
studio_namespace={'bpy':bpy,'bmesh':bmesh,'math':math,'Vector':Vector,'d':d,'sc':sc,'args':types.SimpleNamespace(variant='clear')}
exec(compile(__PRODUCT_SECTION__, 'v122-pinned-product-only','exec'),studio_namespace)
new=studio_namespace['product']
assert len(new)==len(products)==7
# Preserve the cinematic objects, motion transforms and light-linking identities.
# Rebind each exact studio mesh/curve, keeping the original object pose.
for old,fresh in zip(products,[new[i] for i in (0,1,3,4,5,6,2)]):
    assert old.type==fresh.type,(old.name,old.type,fresh.type)
    old.data=fresh.data
    bpy.data.objects.remove(fresh,do_unlink=True)
sc.cycles.max_bounces=20;sc.cycles.transmission_bounces=16
sc.cycles.glossy_bounces=10;sc.cycles.volume_bounces=4
sc.cycles.adaptive_threshold=.012
# Shell textures were successful for detail, but not physical continuity.
# Rigid alignment of the two scan tips: do not stretch/delete scan faces.
def tip_center(obj):
    y=max(v.co.y for v in obj.data.vertices)
    v=[q.co.copy() for q in obj.data.vertices if q.co.y>y-.035]
    assert len(v)>0
    return sum(v,Vector())/len(v)
base_tip=tip_center(base);lid_tip=tip_center(lid)
for ob in (base,lid):
    for mat in ob.data.materials:
        if mat and mat.use_nodes:
            for b in mat.node_tree.nodes:
                if b.type=='BSDF_PRINCIPLED':
                    b.inputs['Coat Weight'].default_value=.16
                    b.inputs['Coat Roughness'].default_value=.24
                    b.inputs['Roughness'].default_value=.32
                    n=mat.node_tree.nodes;l=mat.node_tree.links
                    tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=95;tex.inputs['Detail'].default_value=3
                    tc=n.new('ShaderNodeTexCoord');l.new(tc.outputs['Object'],tex.inputs['Vector'])
                    bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.13;bump.inputs['Distance'].default_value=.002
                    l.new(tex.outputs['Fac'],bump.inputs['Height'])
                    if b.inputs['Normal'].is_linked:l.new(b.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
                    l.new(bump.outputs['Normal'],b.inputs['Normal'])
# The dark/white oval came from the dry-bowl shader opening, not wave geometry.
# Preserve the hull-local exclusion only during surface hero photography;
# no camera-ray transparency or hole in the underwater scene.
assert dry_bowl
waterlinks=water.node_tree.links
waternodes=water.node_tree.nodes
mask_enable=waternodes.new('ShaderNodeValue');mask_enable.name='V12.5 hull-only mask enable'
mask_gate=waternodes.new('ShaderNodeMath');mask_gate.operation='MULTIPLY'
waterlinks.new(inside,mask_gate.inputs[0]);waterlinks.new(mask_enable.outputs[0],mask_gate.inputs[1])
waterlinks.new(mask_gate.outputs[0],hullmix.inputs[0])
wmr.inputs['To Min'].default_value=.055;wmr.inputs['To Max'].default_value=.16
wb10.inputs['IOR'].default_value=1.333
prev125=set_pose
record125={'variant':'clear-studio-product + corrected environment','visualQualification':'pending','studioProductTransfer':True,'studioGeometrySHA256':__STUDIO_SHA__,'poses':[],'film':False}
def set_pose(t):
    lid.location=lid_origin
    prev125(t)
    bpy.context.view_layer.update()
    delta=base.matrix_world@base_tip-lid.matrix_world@lid_tip
    assert delta.length<.45,('scan alignment exceeded bound',delta.length)
    lid.location+=delta
    bpy.context.view_layer.update()
    gap=(base.matrix_world@base_tip-lid.matrix_world@lid_tip).length
    assert gap<1e-5
    hinge.hide_render=True
    cam.data.dof.use_dof=False
    lens_factor.outputs[0].default_value=0.0
    mask_enable.outputs[0].default_value=1.0 if t<9.4 else 0.0
    for mesh,sampler,mod,coord,part in ocean_sampling:
        arr=np.empty(len(coord)*3,dtype=np.float32);mesh.vertices.foreach_get('co',arr)
        arr=arr.reshape(-1,3);x,y=coord[:,0],coord[:,1]
        fade=np.clip((220-np.maximum(np.abs(x),np.abs(y)))/35,0,1)
        shelter=1-.96*np.exp(-1.2*(x*x+y*y))
        delta_wave=(.042*np.sin(.62*x+.96*y-1.3*t+.42*np.sin(.23*y))+.022*np.sin(-.94*x+.36*y-1.7*t))*fade*shelter
        assert np.isfinite(delta_wave).all()
        arr[:,2]+=delta_wave;mesh.vertices.foreach_set('co',arr.ravel());mesh.update()
    if t>=9.6:
        scatter.inputs['Density'].default_value=.040
        scatter.inputs['Anisotropy'].default_value=.58
        absorb.inputs['Density'].default_value=.056
        shaft_data.energy=620;shaft_data.spot_size=.45;shaft_data.spot_blend=.74
        for dat,power in beam_lamps:dat.energy=power*.95
        ambient.energy=150;spot.energy=820
        # Preserve legibility and fill from real area lights only.
        cam.data.lens*=1.12
        bpy.context.view_layer.update()
        pts=[world_to_camera_view(sc,cam,o.matrix_world@Vector(v)) for o in products[:5] for v in o.bound_box]
        if not all(.02<q.x<.98 and .02<q.y<.98 and q.z>0 for q in pts):cam.data.lens/=1.12
    record125['poses'].append({'time':t,'hingeCorrection':list(delta),'hingeTipGap':gap,'hullMask':bool(t<9.4),'dof':False})
reconstruction['geometry']={'outerGlassFrozenMesh':True,'glassManifold':True,'sharedContactRing':True,'duplicateLiquidSidewalls':False,'fillLocalZ':.332,'wetInterfaceIOR':1.47/1.36,'liquidAirIOR':1.36,'volumeAbsorption':'separate closed absorption-only studio volume','model':'relative-IOR approximation, not validated nested dielectric solver'}
reconstruction['study']='P9-V12.5'
reconstruction['controlledComparison']['v125']=record125
'''
patch=patch.replace('__PRODUCT_SECTION__',repr(product_section)).replace('__STUDIO_SHA__',repr(pins[studio]))
src=parent.read_text();anchor='# Embed literal patch into the V11.7 source composer'
assert src.count(anchor)==1
src=src.replace(anchor,"patch += "+repr("\n"+patch+"\n")+"\n"+anchor)
exec(compile(src,str(parent),'exec'),{'__name__':'__main__','__file__':str(parent)})
