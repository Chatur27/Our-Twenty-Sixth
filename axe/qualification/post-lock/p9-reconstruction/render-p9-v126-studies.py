"""V12.6 controlled correction studies; never animation or production."""
import hashlib, os
from pathlib import Path
parent=Path(__file__).with_name('render-p9-v125-integrated.py')
raw=parent.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='28b2b1dd2ba210d1a52f3d0b2b540f07265f06eb967c999701b5f1a00db53070'
phase=os.environ['P9_V126_PHASE']
assert phase in ('optics','liquid','ocean','lighting')
patch126=r'''
phase126=os.environ['P9_V126_PHASE']
assert not args.film
before126=set_pose
r126={'phase':phase126,'baseline':'P9-V12.5 run 52136261046','isolatedChangeSet':True,'visualQualification':'pending','poses':[],'film':False}
# All four variants inherit the exact V12.5 product, canonical pose, scanned
# shell alignment, cameras and HDR; only the selected subsystem is varied.
if phase126=='optics':
    # Explicit interface-relative indices, independently of the perfume colour.
    # This is an interface approximation in Cycles, not a nested-media solver.
    glass126=products[0].data.materials[0].node_tree.nodes.get('Glass BSDF')
    assert glass126 and abs(glass126.inputs['IOR'].default_value-1.47)<1e-5
    air126=1.0; seawater126=1.333; flint126=1.47; fragrance126=1.36
    # Sanity checks against normal-incidence Fresnel and Snell at 45 degrees.
    airR=((flint126-air126)/(flint126+air126))**2
    waterR=((flint126-seawater126)/(flint126+seawater126))**2
    theta=math.degrees(math.asin(seawater126/flint126*math.sin(math.pi/4)))
    assert .03<airR<.04 and .002<waterR<.003 and 39<theta<41
    r126.update(physicalIndices={'air':air126,'water':seawater126,'glass':flint126,'fragrance':fragrance126},fresnelNormalIncidence={'airGlass':airR,'waterGlass':waterR},snellWaterGlass45Degrees=theta,model='interface-relative IOR; no verified nested-medium solver; fully submerged endpoints only')
elif phase126=='liquid':
    absorber126=products[6].data.materials[0].node_tree.nodes.get('Volume Absorption')
    assert absorber126 and abs(absorber126.inputs['Density'].default_value-.34)<1e-5
    before_color=list(absorber126.inputs['Color'].default_value)
    before_density=float(absorber126.inputs['Density'].default_value)
    # Pale straw fragrance, attenuation with distance rather than opaque tint.
    absorber126.inputs['Color'].default_value=(.95,.81,.48,1)
    absorber126.inputs['Density'].default_value=.85
    assert not products[6].data.materials[0].node_tree.nodes.get('Material Output').inputs['Surface'].is_linked
    r126.update(absorptionBefore={'color':before_color,'density':before_density},absorptionAfter={'color':list(absorber126.inputs['Color'].default_value),'density':float(absorber126.inputs['Density'].default_value)},model='closed absorption-only volume; unchanged glass and meniscus; empirically selected colour, not measured perfume spectrum')
elif phase126=='ocean':
    # One deterministic nonperiodic directional gravity-wave field for both
    # meshes, with attenuation adapted to distance and the shell contact zone.
    rng126=np.random.default_rng(126031)
    modes126=[]
    for band,nm in (( (3.5,15.),16),((1.3,3.5),12),((.48,1.3),12)):
        for _ in range(nm):
            lam=float(rng126.uniform(*band));k=2*math.pi/lam
            a=float(rng126.normal(.70,.40) if rng126.random()<.76 else rng126.uniform(-math.pi,math.pi))
            amp=float((.018 if lam>3.5 else .008 if lam>1.3 else .0028)*rng126.uniform(.70,1.30))
            modes126.append((k*math.cos(a),k*math.sin(a),math.sqrt(9.81*k),amp,float(rng126.uniform(0,2*math.pi)),lam))
    def h126(x,y,t):
        rad=np.maximum(np.abs(x),np.abs(y));z=np.zeros_like(x)
        for kx,ky,omega,amp,ph,lam in modes126:
            # Continuous LOD taper: near/far boundary sees identical phase,
            # height and analytic shading normals, avoiding hard patch seams.
            fade=np.clip(1-(rad-8)/max(12.,lam*12),0,1);fade=fade*fade*(3-2*fade)
            q=kx*x+ky*y-omega*t+ph
            z+=amp*fade*(np.cos(q)+.15*np.cos(2*q))
        shelter=1-.96*np.exp(-1.15*(x*x+y*y))
        edge=np.clip((220-rad)/35,0,1)
        return -.18+z*shelter*edge
    wmr.inputs['To Min'].default_value=.035;wmr.inputs['To Max'].default_value=.105
    wb10.inputs['IOR'].default_value=1.333
    last_bump=wb10.inputs['Normal'].links[0].from_node
    assert last_bump.type=='BUMP'
    last_bump.inputs['Strength'].default_value=.12
    last_bump.inputs['Distance'].default_value=.0025
    water_bump.inputs['Strength'].default_value=.17
    water_bump.inputs['Distance'].default_value=.009
    r126.update(model='40 directional dispersive gravity-wave modes with bounded second harmonics, shared LOD and shell shelter; replaces repeated JONSWAP displacement for this study',modeCount=len(modes126),waterIOR=1.333,roughnessRange=[.035,.105],fluidSolidContact='not solved; existing dry-shell mask retained')
elif phase126=='lighting':
    # Actual participating medium and lamps, not painted compositing.
    nac126=products[3].data.materials[0]
    bs126=nac126.node_tree.nodes.get('Principled BSDF')
    assert bs126
    bs126.inputs['Roughness'].default_value=.13
    bs126.inputs['Coat Weight'].default_value=.70
    bs126.inputs['Coat Roughness'].default_value=.10
    bs126.inputs['Subsurface Weight'].default_value=.045
    if 'Thin Film Thickness' in bs126.inputs:
        bs126.inputs['Thin Film Thickness'].default_value=260
        bs126.inputs['Thin Film IOR'].default_value=1.42
    for node in nac126.node_tree.nodes:
        if node.type=='BUMP':
            node.inputs['Strength'].default_value=.045
            node.inputs['Distance'].default_value=.00045
        if node.type=='VALTORGB':
            node.color_ramp.elements[0].color=(.68,.62,.55,1)
            node.color_ramp.elements[1].color=(.93,.90,.83,1)
    # Physically rendered submerged rim and soft shafts, linked to the existing
    # atmosphere/seabed receivers; real lamps, no emission on nacre.
    for i,(dat,power) in enumerate(beam_lamps):
        ob=bpy.data.objects.get(dat.name);assert ob is not None
        ob.location=(-2.2 if i==0 else 2.2,.5,-.25)
        target=Vector((-.65 if i==0 else .60,1.8,-3.8))
        ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
        dat.spot_size=.32 if i==0 else .39
        dat.spot_blend=.78
    r126.update(model='real Cycles scattering/absorption and linked directional lamps; stylised shafts, not photon-caustic simulation',nacre='restrained fine bump, smooth dielectric coat and thin film; not measured nacre BRDF')
def set_pose(t):
    before126(t)
    rec={'time':t}
    if phase126=='optics':
        # Both selected frames must be wholly on one side of the waterline.
        bpy.context.view_layer.update()
        z=[(o.matrix_world@Vector(v)).z for o in products[:5] for v in o.bound_box]
        fully_submerged=max(z)<-.24
        if t>=9.6:assert fully_submerged,(t,min(z),max(z))
        else:assert min(z)>-.24,(t,min(z),max(z))
        exterior=flint126/(seawater126 if fully_submerged else air126)
        glass126.inputs['IOR'].default_value=exterior
        rec.update(fullySubmerged=fully_submerged,exteriorIOR=float(exterior),productZBounds=[min(z),max(z)])
    elif phase126=='liquid':
        rec.update(absorptionDensity=float(absorber126.inputs['Density'].default_value))
    elif phase126=='ocean':
        seam=[];stats=[]
        for mesh,sampler,mod,coord,part in ocean_sampling:
            arr=coord.copy();x,y=arr[:,0].copy(),arr[:,1].copy()
            arr[:,2]=h126(x,y,t)
            assert np.isfinite(arr).all()
            mesh.vertices.foreach_set('co',arr.ravel());mesh.update()
            # Same slope-derived normals on coincident vertices, including
            # transition ring. The geometry itself remains displaced.
            eps=.012
            dx=(h126(x+eps,y,t)-h126(x-eps,y,t))/(2*eps)
            dy=(h126(x,y+eps,t)-h126(x,y-eps,t))/(2*eps)
            normals=np.column_stack((-dx,-dy,np.ones_like(dx)))
            normals/=np.linalg.norm(normals,axis=1)[:,None]
            mesh.normals_split_custom_set_from_vertices(normals.tolist())
            mask=np.isclose(np.maximum(np.abs(x),np.abs(y)),12,atol=.0001)
            seam.append({(round(float(a),4),round(float(b),4)):float(c) for a,b,c in arr[mask]})
            stats.append({'part':part,'heightMin':float(arr[:,2].min()),'heightMax':float(arr[:,2].max()),'rms':float(np.std(arr[:,2]))})
        common=set(seam[0])&set(seam[1])
        assert len(common)==1200,len(common)
        gap=max(abs(seam[0][key]-seam[1][key]) for key in common)
        assert gap<1e-5,gap
        rec.update(seamVertices=len(common),seamMaxHeightGap=gap,waveStats=stats)
    elif phase126=='lighting':
        if t>=9.6:
            scatter.inputs['Density'].default_value=.057
            scatter.inputs['Anisotropy'].default_value=.67
            absorb.inputs['Density'].default_value=.046
            ambient.energy=250;spot.energy=1050
            shaft_data.energy=880;shaft_data.spot_size=.39;shaft_data.spot_blend=.70
            for i,(dat,power) in enumerate(beam_lamps):dat.energy=power*(1.65 if i==0 else 1.35)
            for i,(lamp,power) in enumerate(hero_lamps):
                if i in (0,1):lamp.energy*=1.22
                elif i==2:lamp.energy*=1.12
                elif i==3:lamp.energy*=.79
        rec.update(scatterDensity=float(scatter.inputs['Density'].default_value),ambientWatts=float(ambient.energy),shaftWatts=float(shaft_data.energy))
    r126['poses'].append(rec)
reconstruction['study']='P9-V12.6'
reconstruction['controlledComparison']['v126']=r126
'''
src=raw.decode()
anchor="patch=patch.replace('__PRODUCT_SECTION__'"
assert src.count(anchor)==1
src=src.replace(anchor,'patch += '+repr('\n'+patch126+'\n')+'\n'+anchor)
exec(compile(src,str(parent),'exec'),{'__name__':'__main__','__file__':str(parent)})
