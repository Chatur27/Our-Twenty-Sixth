"""V12.3A/B and V12.4 standalone environment comparison; no integration."""
import hashlib,os
from pathlib import Path
root=Path(__file__).parent
parent=root/"render-p9-v11-corrected.py"
raw=parent.read_bytes()
assert hashlib.sha256(raw).hexdigest()=="61a3e5ee5b272f0f509b7d02b09b40bb8f87f3a2e531a0204307f77067ba04b5"
os.environ["P9_V118_VARIANT"]="integrated-midfill"
phase=os.environ["P9_ENV_PHASE"]
assert phase in ("shell","ocean","underwater")
patch_env=r'''
phase_env=os.environ["P9_ENV_PHASE"]
assert not args.film
reconstruction["study"]={"shell":"P9-V12.3A","ocean":"P9-V12.3B","underwater":"P9-V12.4"}[phase_env]
env_record={"phase":phase_env,"isolated":True,"productVisible":False,"visualQualification":"pending","poses":[]}
sc.cycles.max_bounces=16;sc.cycles.transmission_bounces=12;sc.cycles.volume_bounces=4
sc.cycles.adaptive_threshold=.016
original_env_pose=set_pose
if phase_env=="shell":
    # Retain each original scan texture/UV/material, not generated replacement.
    for ob in (base,lid):
        for mat in ob.data.materials:
            if mat and mat.use_nodes:
                for b in mat.node_tree.nodes:
                    if b.type=="BSDF_PRINCIPLED":
                        b.inputs["Coat Weight"].default_value=.16
                        b.inputs["Coat Roughness"].default_value=.24
                        b.inputs["Roughness"].default_value=.32
                        # Existing normal maps remain upstream. Add restrained
                        # fine-scale surface relief only, not synthetic scan detail.
                        n=mat.node_tree.nodes;l=mat.node_tree.links
                        tex=n.new("ShaderNodeTexNoise");tex.inputs["Scale"].default_value=95;tex.inputs["Detail"].default_value=3
                        tc=n.new("ShaderNodeTexCoord");l.new(tc.outputs["Object"],tex.inputs["Vector"])
                        bump=n.new("ShaderNodeBump");bump.inputs["Strength"].default_value=.13;bump.inputs["Distance"].default_value=.002
                        l.new(tex.outputs["Fac"],bump.inputs["Height"])
                        if b.inputs["Normal"].is_linked:l.new(b.inputs["Normal"].links[0].from_socket,bump.inputs["Normal"])
                        l.new(bump.outputs["Normal"],b.inputs["Normal"])
    floor_mat,fb=material("Shell inspection neutral matte",(.21,.20,.19),.58)
    bpy.ops.mesh.primitive_plane_add(size=200);shell_floor=bpy.context.object;shell_floor.data.materials.append(floor_mat)
    area("Shell QA raking key",(-3,-3,3),175,2.,(1,.93,.84),(0,0,0))
    area("Shell QA soft fill",(2,-1,2.5),85,3.,(.87,.93,1),(0,0,0))
    area("Shell QA edge",(0,2,3),110,1.5,(1,.96,.9),(0,0,0))
    env_lamps=[bpy.data.objects[n] for n in ("Shell QA raking key","Shell QA soft fill","Shell QA edge")]
    env_record.update(scanTextureRetained=True,hingeHidden=True,detail="subtle procedural bump atop retained scan normals; not measured microgeometry")
elif phase_env=="ocean":
    # Continuous spectral geometry plus bounded cross-swell shared between
    # near and far meshes. A lower dielectric roughness reveals real reflections.
    wmr.inputs["To Min"].default_value=.055;wmr.inputs["To Max"].default_value=.16
    wb10.inputs["IOR"].default_value=1.333
    env_record.update(spectrum="retained JONSWAP plus cross-swell",contact="open water only, not hull contact",hdr="reviewed photographic sky")
else:
    env_record.update(volume="physical Cycles scattering and absorption",caustics="art-directed volumetric illumination; no photon caustic claim")
def set_pose(t):
    # Hold shell geometry at one opening pose while comparing two camera angles.
    original_env_pose(8.0 if phase_env=="shell" else t)
    for o in products:o.hide_render=True
    hinge.hide_render=True
    cam.data.dof.use_dof=False
    lens_factor.outputs[0].default_value=0
    if phase_env=="shell":
        for ob in list(bpy.data.objects):
            if ob.type in ("MESH","CURVE") and ob not in (base,lid,shell_floor):ob.hide_render=True
            if ob.type=="LIGHT":ob.hide_render=ob not in env_lamps
        base.hide_render=False;lid.hide_render=False;shell_floor.hide_render=False
        bpy.context.view_layer.update()
        points=[ob.matrix_world@Vector(v) for ob in (base,lid) for v in ob.bound_box]
        target=sum(points,Vector())/len(points)
        shell_floor.location.z=min(q.z for q in points)-.02
        camera_direction=Vector((.10,-1,.28) if t<8.05 else (.55,-1,.45)).normalized()
        cam.data.lens=55;cam.data.shift_x=0;cam.data.shift_y=0
        cam.location=target+camera_direction*5
        cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler()
        bpy.context.view_layer.update()
        proj=[world_to_camera_view(sc,cam,q) for q in points]
        extent=max(max(abs(q.x-.5) for q in proj),max(abs(q.y-.5) for q in proj))
        cam.location=target+camera_direction*(5*extent/.37)
        bpy.context.view_layer.update()
        assert all(.02<q.x<.98 and .02<q.y<.98 and q.z>0 for q in [world_to_camera_view(sc,cam,v) for v in points])
    elif phase_env=="ocean":
        base.hide_render=True;lid.hide_render=True;po.hide_render=True
        # No product softbox reflection contaminates the open-water study.
        for ob in bpy.data.objects:
            if ob.type=="LIGHT":ob.hide_render=True
        for mesh,sampler,mod,coord,part in ocean_sampling:
            arr=np.empty(len(coord)*3,dtype=np.float32);mesh.vertices.foreach_get("co",arr)
            arr=arr.reshape(-1,3);x,y=coord[:,0],coord[:,1]
            fade=np.clip((220-np.maximum(np.abs(x),np.abs(y)))/35,0,1)
            delta=(.042*np.sin(.62*x+.96*y-1.3*t+.42*np.sin(.23*y))+.022*np.sin(-.94*x+.36*y-1.7*t))*fade
            assert np.isfinite(delta).all()
            arr[:,2]+=delta;mesh.vertices.foreach_set("co",arr.ravel());mesh.update()
        cam.data.lens=32;cam.data.shift_x=0;cam.data.shift_y=0
        cam.location=(0,-5,.85 if t<5 else .42);target=Vector((0,5,.18 if t<5 else -.05))
        cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler()
    else:
        base.hide_render=True;lid.hide_render=True
        # Vary camera depth independently and use genuine attenuation/shafts.
        scatter.inputs["Density"].default_value=.040
        scatter.inputs["Anisotropy"].default_value=.58
        absorb.inputs["Density"].default_value=.056
        shaft_data.energy=620;shaft_data.spot_size=.45;shaft_data.spot_blend=.74
        for dat,power in beam_lamps:dat.energy=power*.95
        ambient.energy=150;spot.energy=820
        cam.data.lens=28;cam.data.shift_x=0;cam.data.shift_y=0
        cam.location=(0,-4,-1.9 if t<11 else -3.4)
        target=Vector((0,2,-.55 if t<11 else -2.0))
        cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler()
    assert all(o.hide_render for o in products)
    env_record["poses"].append({"time":t,"camera":list(cam.location),"productHidden":True})
reconstruction["controlledComparison"]["v12env"]=env_record
'''
src=raw.decode()
anchor='# Embed literal patch into the V11.7 source composer'
assert src.count(anchor)==1
src=src.replace(anchor,'patch += "\\n" + '+repr(patch_env)+' + "\\n"\n'+anchor)
exec(compile(src,str(parent),"exec"),{"__name__":"__main__","__file__":str(parent)})
