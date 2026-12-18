"""AXE isolated P9 still study; never a production film."""
import hashlib
import os
from pathlib import Path
baseline = Path(__file__).with_name("render-p9-v10.py")
raw = baseline.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "e56a913e3388ce769273dabd9319e0e5a808eff59f9e3da3a1ed49e90183c294"
source = raw.decode()
anchor = "# Film renders to numbered PNGs"
assert source.count(anchor)==1
patch = r'''

variant_s = os.environ["P9_V113_VARIANT"]
assert variant_s in ("hinge-ablation","hinge-taper")
assert reconstruction["assetMode"].startswith("reviewed licensed scan")
reconstruction["study"]="P9-V11.3"
reconstruction["controlledComparison"]={"baseline":"P9-V10","variant":variant_s,"scope":"procedural hinge ablation" if variant_s=="hinge-ablation" else "hinge ablation plus bounded scanned lid neck taper","visualQualification":"pending","scanPair":"two separate specimens, not biologically verified pair"}
# V10 uses an original procedural hinge in addition to two acquired scans.
# Remove it experimentally, then optionally taper the scanned lid near the
# physical hinge pivot, without deleting faces or modifying the scan source.
hinge.hide_render=True
if variant_s=="hinge-taper":
    before_count=(len(lid.data.vertices),len(lid.data.polygons))
    for v in lid.data.vertices:
        # local y=0 at hinge, negative away from it; smoothly blend to scan.
        v.co.x *= .68 + .32*smooth(.02,.52,-v.co.y)
    lid.data.update()
    assert before_count==(len(lid.data.vertices),len(lid.data.polygons))
reconstruction["controlledComparison"]["lidVertexCount"]=len(lid.data.vertices)
reconstruction["controlledComparison"]["lidFaceCount"]=len(lid.data.polygons)
'''
exec(compile(source.replace(anchor, patch+"\n"+anchor),str(baseline),"exec"),{"__name__":"__main__","__file__":str(baseline)})
