"""V11.8 isolated optical diagnosis and integrated candidate; stills only."""
import hashlib, os
from pathlib import Path
root=Path(__file__).parent
original=root/"render-p9-v11-integrated.py"
data=original.read_bytes()
assert hashlib.sha256(data).hexdigest()=="268b21a87ad5362471710aa2370bbde3ef1e95d1a09cfb4a0dec496e9dda49ba"
variant=os.environ["P9_V118_VARIANT"]
assert variant in ("label-ray-diagnostic","optical-correction","integrated-correction","integrated-midfill")
src=data.decode()
# Insert after all V11.7 study patches, immediately before the still-only loop.
needle='source = replace_once(source, "# Film renders to numbered PNGs",'
assert src.count(needle)==1
patch=r'''
variant118=os.environ["P9_V118_VARIANT"]
# Test directly whether the rectangle is reflected/refracted from the paper
# backing. The ray-visibility ablation is diagnostic only, never a candidate.
assert len(products[4].data.materials)==2
backing=products[4].data.materials[1]
assert backing.name=="Matte label adhesive backing"
back_shader=backing.node_tree.nodes.get("Principled BSDF")
before118=tuple(back_shader.inputs["Base Color"].default_value)
if variant118=="label-ray-diagnostic":
    products[4].visible_glossy=False
    products[4].visible_transmission=False
else:
    # Dark neutral, low-specular absorbent rear adhesive, without changing
    # the printed face or using ray-dependent transparency.
    back_shader.inputs["Base Color"].default_value=(.035,.033,.030,1)
    back_shader.inputs["Roughness"].default_value=.88
    back_shader.inputs["Specular IOR Level"].default_value=.16
    # Retain shared contact ring; reduce exaggerated curvature and smooth
    # only the optical interface, not the external glass.
    mshape=products[1].data
    for v in mshape.vertices:
        v.co.z=fill+(v.co.z-fill)*.40
    mshape.update()
    meniscus.node_tree.nodes.get("Glass BSDF").inputs["Roughness"].default_value=.024
    av.inputs["Color"].default_value=(.96,.84,.60,1)
    av.inputs["Density"].default_value=.55
    assert max(v.co.z for v in abs_obj.data.vertices)<fill
    assert max((v.co-e).length for v,e in zip(mshape.vertices[:segs],expected))<1e-6
    assert not aoo.inputs["Surface"].is_linked
    # The rear wall is now less optically prominent; check actual images.
if variant118=="integrated-midfill":
    # Narrow the broad headspace band with a calibrated intermediate fill,
    # and lightly roughen the DRY inner wall (never the frozen exterior).
    dry.node_tree.nodes.get("Glass BSDF").inputs["Roughness"].default_value=.055
if variant118 in ("integrated-correction","integrated-midfill"):
    # Scanned hinge ears: bounded local taper on both valves, no face deletion.
    # Base hinge at y=.86; lid local hinge near y=.01. Preserve fan lobes.
    for obj118,pivot118 in ((base,.86),(lid,.01)):
        counts118=(len(obj118.data.vertices),len(obj118.data.polygons))
        for v in obj118.data.vertices:
            reach=max(0.,pivot118-v.co.y)
            k=.20+.80*smooth(.12,.57,reach)
            v.co.x*=k
        obj118.data.update()
        assert counts118==(len(obj118.data.vertices),len(obj118.data.polygons))
    # Natural ivory body with restrained nacre interference, not emission.
    body.color_ramp.elements[0].color=(.59,.52,.45,1)
    body.color_ramp.elements[1].color=(.87,.82,.73,1)
    rough.inputs["To Min"].default_value=.20
    rough.inputs["To Max"].default_value=.31
    bs.inputs["Coat Weight"].default_value=.52
    bs.inputs["Coat Roughness"].default_value=.15
    mix.inputs[0].default_value=.26
    # Rebalance genuine underwater volume and directional lighting without
    # altering surface scene or adding a composited fake shaft.
    pose118=set_pose
    def set_pose(t):
        pose118(t)
        f=smooth(9.15,10.3,t)
        scatter.inputs["Density"].default_value+=.012*f
        scatter.inputs["Anisotropy"].default_value+=.035*f
        for dat,power in beam_lamps:dat.energy*=1+.65*f
        shaft_data.energy*=1+.12*f
        for lamp,offset,power in strips:
            if lamp.name=="V11B soft front":lamp.data.energy*=1+.20*f
reconstruction["study"]="P9-V11.8"
reconstruction["controlledComparison"]["v118"]={
    "variant":variant118,"baseline":"P9-V11.7 run 50513508245","visualQualification":"pending",
    "diagnosticOnly":variant118=="label-ray-diagnostic",
    "backingBefore":list(before118),"backingAfter":list(back_shader.inputs["Base Color"].default_value),
    "labelRayVisibility":[products[4].visible_glossy,products[4].visible_transmission],
    "fillLocalZ":fill,"absorptionDensity":av.inputs["Density"].default_value,
    "shell":"both hinge-ear tapers" if variant118 in ("integrated-correction","integrated-midfill") else "V11.7",
    "capAndUnderwater":"ivory nacre and real light/volume balance" if variant118 in ("integrated-correction","integrated-midfill") else "V11.7",
    "dryInnerRoughness":dry.node_tree.nodes.get("Glass BSDF").inputs["Roughness"].default_value,
    "outerGlass":"unchanged","film":"forbidden"
}
'''
# Embed literal patch into the V11.7 source composer, retaining its pins.
src=src.replace(needle,"merged.append("+repr(patch)+")\n"+needle)
if variant=="integrated-midfill":
    # V11.7 composition builds V10 after pin validation. Adjust the coupled
    # fill height and the exact previous-study assertion only for this variant.
    src=src.replace('"fill=.245;segs=128")','"fill=.295;segs=128")')
    anchor='exec(compile(source,'
    assert src.count(anchor)==1
    src=src.replace(anchor,'source = replace_once(source, "assert abs(fill-.245)<1e-8", "assert abs(fill-.295)<1e-8")\n'+anchor)
exec(compile(src,str(original),"exec"),{"__name__":"__main__","__file__":str(original)})
