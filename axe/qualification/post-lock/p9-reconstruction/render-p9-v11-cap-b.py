"""P9-V11.1B — staged nacre shader / cap-only reflection rig; stills only."""
import hashlib
import os
from pathlib import Path

baseline = Path(__file__).with_name("render-p9-v10.py")
raw = baseline.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "e56a913e3388ce769273dabd9319e0e5a808eff59f9e3da3a1ed49e90183c294"
variant = os.environ["P9_V11B_VARIANT"]
assert variant in ("layered", "layered-rig")
anchor = "# Film renders to numbered PNGs"
source = raw.decode()
assert source.count(anchor) == 1
patch = r'''
# V11.1B: unchanged V10 controls, with nested interventions:
# layered = cap material only; layered-rig = same material plus cap-only lights.
variant_b = os.environ["P9_V11B_VARIANT"]
reconstruction["study"] = "P9-V11.1B"
reconstruction["controlledComparison"] = {
    "baseline": "P9-V10 (rerendered control from run 50378183716)",
    "rejectedPredecessor": "P9-V11.1 nacre from run 50378183716",
    "variant": variant_b,
    "scope": "cap shader only" if variant_b == "layered" else "same cap shader plus isolated cap illumination",
    "visualQualification": "pending",
    "baselineSHA256": "e56a913e3388ce769273dabd9319e0e5a808eff59f9e3da3a1ed49e90183c294",
    "iridescence": "thin-film BSDF plus artistic angle-dependent tint; not calibrated natural pearl"
}
cap = products[3]
assert cap.data.materials[0] == pearl
nodes = pearl.node_tree.nodes
links = pearl.node_tree.links
nodes.clear()
bs = nodes.new("ShaderNodeBsdfPrincipled")
bs.name = "Principled BSDF"
output = nodes.new("ShaderNodeOutputMaterial")
links.new(bs.outputs["BSDF"], output.inputs["Surface"])
# Less diffuse white: maintain shadow modelling, let coherent dielectric
# reflections create luster. No metallic or emission shortcut.
for field, value in {
    "Metallic": 0., "IOR": 1.58, "Specular IOR Level": .63,
    "Roughness": .205, "Coat Weight": .68, "Coat IOR": 1.48,
    "Coat Roughness": .11, "Subsurface Weight": .012,
    "Subsurface Radius": (.08,.055,.03), "Subsurface Scale": .025,
    "Thin Film IOR": 1.43
}.items():
    bs.inputs[field].default_value = value

coord = nodes.new("ShaderNodeTexCoord")
broad = nodes.new("ShaderNodeTexNoise")
broad.inputs["Scale"].default_value = 5.2
broad.inputs["Detail"].default_value = 2.4
links.new(coord.outputs["Generated"], broad.inputs["Vector"])
film = nodes.new("ShaderNodeMapRange")
film.inputs["To Min"].default_value = 245.
film.inputs["To Max"].default_value = 405.
links.new(broad.outputs["Fac"], film.inputs["Value"])
links.new(film.outputs["Result"], bs.inputs["Thin Film Thickness"])
body = nodes.new("ShaderNodeValToRGB")
body.color_ramp.elements[0].color = (.45,.37,.33,1)
body.color_ramp.elements[1].color = (.72,.67,.59,1)
links.new(broad.outputs["Fac"], body.inputs["Fac"])
# Subtle angle tint is deliberately low-strength; it is an art approximation,
# independent of the actual thin-film interference in the Principled shader.
facing = nodes.new("ShaderNodeLayerWeight")
edge = nodes.new("ShaderNodeValToRGB")
edge.color_ramp.elements[0].color = (.77,.66,.61,1)
edge.color_ramp.elements[1].color = (.61,.73,.75,1)
edge.color_ramp.elements.new(.48).color = (.73,.69,.64,1)
links.new(facing.outputs["Facing"], edge.inputs["Fac"])
mix = nodes.new("ShaderNodeMixRGB")
mix.blend_type = "MIX"
mix.inputs[0].default_value = .19
links.new(body.outputs["Color"], mix.inputs[1])
links.new(edge.outputs["Color"], mix.inputs[2])
links.new(mix.outputs["Color"], bs.inputs["Base Color"])
rough = nodes.new("ShaderNodeMapRange")
rough.inputs["To Min"].default_value = .17
rough.inputs["To Max"].default_value = .25
links.new(broad.outputs["Fac"], rough.inputs["Value"])
links.new(rough.outputs["Result"], bs.inputs["Roughness"])
# Two organic scales, restrained enough to preserve the strip reflections.
medium = nodes.new("ShaderNodeTexNoise")
medium.inputs["Scale"].default_value = 12.
medium.inputs["Detail"].default_value = 2.
links.new(coord.outputs["Generated"], medium.inputs["Vector"])
bump_a = nodes.new("ShaderNodeBump")
bump_a.inputs["Strength"].default_value = .14
bump_a.inputs["Distance"].default_value = .0017
links.new(medium.outputs["Fac"], bump_a.inputs["Height"])
fine = nodes.new("ShaderNodeTexNoise")
fine.inputs["Scale"].default_value = 89.
fine.inputs["Detail"].default_value = 2.
links.new(coord.outputs["Generated"], fine.inputs["Vector"])
bump_b = nodes.new("ShaderNodeBump")
bump_b.inputs["Strength"].default_value = .07
bump_b.inputs["Distance"].default_value = .0009
links.new(bump_a.outputs["Normal"], bump_b.inputs["Normal"])
links.new(fine.outputs["Fac"], bump_b.inputs["Height"])
links.new(bump_b.outputs["Normal"], bs.inputs["Normal"])
links.new(bump_a.outputs["Normal"], bs.inputs["Coat Normal"])

if variant_b == "layered-rig":
    # Exclude only the cap from original direct-light receiver sets. The
    # existing recipients, power, light geometry and pose are unchanged.
    replaced = []
    for collection in list(bpy.data.collections):
        if cap.name in collection.objects and collection != sc.collection:
            # Do not touch scene membership or unrelated collections.
            users = [ob for ob in bpy.data.objects if ob.type=="LIGHT" and
                     ob.light_linking.receiver_collection == collection]
            if users:
                collection.objects.unlink(cap)
                replaced.extend(ob.name for ob in users)
    cap_receivers = bpy.data.collections.new("V11B cap-only light receivers")
    cap_receivers.objects.link(cap)
    strips = []
    for name, w, h, power, color, offset in [
        ("warm strip", .16, .72, 28., (1.,.91,.79), (-.84,1.03,.52)),
        ("cool rim", .10, .56, 18., (.72,.89,1.), (.78,.35,.34)),
        ("soft front", .78, .53, 7., (1.,.97,.94), (.12,1.25,.08))
    ]:
        data = bpy.data.lights.new("V11B "+name, "AREA")
        data.shape = "RECTANGLE"; data.size = w; data.size_y = h
        data.color = color; data.energy = power
        ob = bpy.data.objects.new("V11B "+name, data)
        sc.collection.objects.link(ob)
        ob.light_linking.receiver_collection = cap_receivers
        assert list(cap_receivers.objects) == [cap]
        strips.append((ob, Vector(offset), power))
    reconstruction["controlledComparison"]["capRemovedFromOriginalReceiverLights"] = sorted(set(replaced))
    reconstruction["controlledComparison"]["rig"] = [
        {"name":ob.name,"power":power,"size":[ob.data.size,ob.data.size_y],"cameraRelativeOffset":list(offset)}
        for ob,offset,power in strips]
    pose_v10 = set_pose
    def set_pose(t):
        pose_v10(t)
        # V10 may change which original receivers a lamp uses at pose time.
        # Ensure current linked sets exclude the cap, including late handover.
        for lamp in bpy.data.objects:
            if lamp.type != "LIGHT" or lamp in [x[0] for x in strips]: continue
            c = lamp.light_linking.receiver_collection
            if c and c != sc.collection and cap.name in c.objects:
                c.objects.unlink(cap)
        bpy.context.view_layer.update()
        center = sum((cap.matrix_world @ Vector(v) for v in cap.bound_box), Vector()) / 8
        camera_quat = cam.matrix_world.to_quaternion()
        right = camera_quat @ Vector((1,0,0))
        up = camera_quat @ Vector((0,1,0))
        front = camera_quat @ Vector((0,0,1))
        for lamp, offset, power in strips:
            lamp.location = center + right*offset.x + front*offset.y + up*offset.z
            lamp.rotation_euler = (center-lamp.location).to_track_quat("-Z","Y").to_euler()
            lamp.data.energy = power if pose_at(t)["visible"] else 0.
'''
exec(compile(source.replace(anchor, patch + "\n" + anchor), str(baseline), "exec"),
     {"__name__": "__main__", "__file__": str(baseline)})
