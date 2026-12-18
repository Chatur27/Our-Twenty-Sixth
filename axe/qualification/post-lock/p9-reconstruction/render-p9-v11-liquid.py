"""P9-V11.2: controlled liquid meniscus visibility and absorption still study."""
import hashlib
import os
from pathlib import Path
baseline = Path(__file__).with_name("render-p9-v10.py")
raw = baseline.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "e56a913e3388ce769273dabd9319e0e5a808eff59f9e3da3a1ed49e90183c294"
source = raw.decode()
variant = os.environ["P9_V112_VARIANT"]
assert variant in ("lower-fill", "lower-fill-absorption")
# Move the existing wet/dry division and meniscus together: no extra wall,
# no independent floating disk, no duplicate liquid interface.
needle = "fill=.338;segs=128"
assert source.count(needle) == 1
source = source.replace(needle, "fill=.245;segs=128")
anchor = "# Film renders to numbered PNGs"
assert source.count(anchor) == 1
patch = r'''
variant_l = os.environ["P9_V112_VARIANT"]
reconstruction["study"] = "P9-V11.2"
reconstruction["controlledComparison"] = {
    "baseline":"P9-V10 verified rerender run 50378183716",
    "variant":variant_l,
    "scope":"coupled meniscus/wet-dry height" if variant_l=="lower-fill" else "same coupled height plus absorption",
    "baselineSHA256":"e56a913e3388ce769273dabd9319e0e5a808eff59f9e3da3a1ed49e90183c294",
    "visualQualification":"pending", "capCandidate":"V10 control; V11.1C not integrated",
    "fillLocalZBefore":.338, "fillLocalZAfter":fill,
    "note":"art-directed fill height; static capillary meniscus not a dynamic fluid simulation"
}
# Confirm rim vertices match the actual cavity coordinates at the join.
assert len(products[1].data.vertices) >= segs
rim = [v.co for v in products[1].data.vertices[:segs]]
expected = [Vector((x,y,fill)) for x,y in ring(.334,.225,.064,segs)]
error = max((a-b).length for a,b in zip(rim,expected))
assert error < 1e-6, "meniscus rim mismatch"
bm = bmesh.new();bm.from_mesh(products[0].data)
assert all(e.is_manifold for e in bm.edges);bm.free()
bm = bmesh.new();bm.from_mesh(abs_obj.data)
assert all(e.is_manifold for e in bm.edges);bm.free()
assert not aoo.inputs["Surface"].is_linked and aoo.inputs["Volume"].is_linked
assert max(v.co.z for v in abs_obj.data.vertices) < fill
assert abs(fill-.245)<1e-8
if variant_l == "lower-fill-absorption":
    av.inputs["Color"].default_value=(.96,.80,.48,1)
    av.inputs["Density"].default_value=.90
reconstruction["controlledComparison"]["absorptionDensity"]=av.inputs["Density"].default_value
reconstruction["controlledComparison"]["absorptionColor"]=list(av.inputs["Color"].default_value)
reconstruction["controlledComparison"]["rimMaxError"]=error
reconstruction["controlledComparison"]["volumeSurfaceDisconnected"]=True
'''
exec(compile(source.replace(anchor, patch+"\n"+anchor),str(baseline),"exec"),
     {"__name__":"__main__","__file__":str(baseline)})
