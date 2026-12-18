"""AXE P9-V11.1: pinned V10 still-only A/B test of nacre shader."""
import hashlib
import os
from pathlib import Path

baseline = Path(__file__).with_name("render-p9-v10.py")
raw = baseline.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "e56a913e3388ce769273dabd9319e0e5a808eff59f9e3da3a1ed49e90183c294", "V10 source mismatch"
variant = os.environ["P9_V11_VARIANT"]
assert variant in ("control", "nacre")
anchor = "# Film renders to numbered PNGs"
source = raw.decode("utf-8")
assert source.count(anchor) == 1
patch = r'''
# V11.1: only the cap material is changed. No cap geometry, camera, lamps,
# collar, glass, shell, fluid or ocean changes, including at pose time.
reconstruction["study"] = "P9-V11.1"
reconstruction["controlledComparison"] = {
    "baseline": "P9-V10", "variant": os.environ["P9_V11_VARIANT"],
    "scope": "cap shader only", "visualQualification": "pending",
    "baselineSHA256": "e56a913e3388ce769273dabd9319e0e5a808eff59f9e3da3a1ed49e90183c294"
}
if os.environ["P9_V11_VARIANT"] == "nacre":
    # Clear all inherited texture inputs: V10 stacked several noise/bump
    # networks that suppress coherent specular highlights.
    nodes = pearl.node_tree.nodes
    links = pearl.node_tree.links
    nodes.clear()
    bs = nodes.new("ShaderNodeBsdfPrincipled")
    output = nodes.new("ShaderNodeOutputMaterial")
    links.new(bs.outputs["BSDF"], output.inputs["Surface"])
    bs.inputs["Base Color"].default_value = (.87, .81, .73, 1)
    bs.inputs["Metallic"].default_value = 0
    bs.inputs["IOR"].default_value = 1.53
    bs.inputs["Roughness"].default_value = .135
    bs.inputs["Coat Weight"].default_value = .48
    bs.inputs["Coat Roughness"].default_value = .095
    bs.inputs["Coat IOR"].default_value = 1.46
    bs.inputs["Subsurface Weight"].default_value = .025
    bs.inputs["Subsurface Radius"].default_value = (.09, .065, .04)
    bs.inputs["Subsurface Scale"].default_value = .025
    assert "Thin Film Thickness" in bs.inputs, "Required thin-film support missing"
    bs.inputs["Thin Film IOR"].default_value = 1.40
    coords = nodes.new("ShaderNodeTexCoord")
    broad = nodes.new("ShaderNodeTexNoise")
    broad.inputs["Scale"].default_value = 4.5
    broad.inputs["Detail"].default_value = 2
    links.new(coords.outputs["Generated"], broad.inputs["Vector"])
    film = nodes.new("ShaderNodeMapRange")
    film.inputs["To Min"].default_value = 180
    film.inputs["To Max"].default_value = 365
    links.new(broad.outputs["Fac"], film.inputs["Value"])
    links.new(film.outputs["Result"], bs.inputs["Thin Film Thickness"])
    tint = nodes.new("ShaderNodeValToRGB")
    tint.color_ramp.elements[0].color = (.78, .70, .66, 1)
    tint.color_ramp.elements[1].color = (.94, .91, .84, 1)
    links.new(broad.outputs["Fac"], tint.inputs["Fac"])
    links.new(tint.outputs["Color"], bs.inputs["Base Color"])
    fine = nodes.new("ShaderNodeTexNoise")
    fine.inputs["Scale"].default_value = 105
    fine.inputs["Detail"].default_value = 2
    links.new(coords.outputs["Generated"], fine.inputs["Vector"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = .045
    bump.inputs["Distance"].default_value = .0007
    links.new(fine.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bs.inputs["Normal"])
'''
exec(compile(source.replace(anchor, patch + "\n" + anchor), str(baseline), "exec"), {"__name__": "__main__", "__file__": str(baseline)})
