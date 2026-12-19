"""P9-V11.7 — evidence-selected integrated offline still candidate; no film."""
import ast
import hashlib
import os
from pathlib import Path

ROOT = Path(__file__).parent
PINS = {
    "v10": "e56a913e3388ce769273dabd9319e0e5a808eff59f9e3da3a1ed49e90183c294",
    "v11-cap-b": "89cef3b4da97f4fd659e40b1d31884682c884778b2e8d0bf68729ff1b466158d",
    "v11-cap-c": "0b3f82277fed873befc7d501e4e52c2a65d9a68ab78407017037520917055011",
    "v11-liquid": "1c2dd5ce610dfd407cd76b84bc9c47024838fa28934f4441bffb4df33e38893e",
    "v11-shell": "8d68162822b968327245ceaf61d16afd37054fa4c2eb6849379a27ffe2ff0abd",
    "v11-ocean": "48354c5072d520b76b102ae5075a83b31b85c0ba04cf9ee90ef9edc972bca38b",
    "v11-underwater": "3a3df7e73e054726d861d26b906e5a33ce395f9fceaeb86aa124760402ea94bc",
    "v11-composition": "196a5afa879bcda21099ac0cbd554a03df0b714a2f50198c775d9f3da6e30b94",
}
def pinned(name):
    data = (ROOT / f"render-p9-{name}.py").read_bytes()
    if hashlib.sha256(data).hexdigest() != PINS[name]:
        raise RuntimeError(f"Source pin mismatch: {name}")
    return data.decode()

def literal_patch(name):
    tree = ast.parse(pinned(name))
    matches = [node.value for node in tree.body if isinstance(node, ast.Assign)
               and any(isinstance(t, ast.Name) and t.id == "patch" for t in node.targets)]
    if len(matches) != 1:
        raise RuntimeError(f"Unexpected patch structure: {name}")
    return ast.literal_eval(matches[0])

def replace_once(source, needle, replacement):
    if source.count(needle) != 1:
        raise RuntimeError(f"Expected exactly one occurrence: {needle}")
    return source.replace(needle, replacement)

# Only the evidence-selected variants; no runtime or canonical scene changes.
os.environ.update(P9_V11B_VARIANT="layered-rig",
                  P9_V112_VARIANT="lower-fill",
                  P9_V113_VARIANT="hinge-taper")
source = replace_once(pinned("v10"), "fill=.338;segs=128", "fill=.245;segs=128")
cap = literal_patch("v11-cap-b")
cal = literal_patch("v11-cap-c")
# C's per-pose study bookkeeping is superseded by the integrated manifest;
# its actual lamp calibration is retained verbatim.
cal = "\n".join(line for line in cal.splitlines()
                if not line.startswith('        reconstruction['))
cap = replace_once(cap, '            lamp.data.energy = power if pose_at(t)["visible"] else 0.', cal)
components = [
    ("liquid", literal_patch("v11-liquid")),
    ("shell", literal_patch("v11-shell")),
    ("ocean", literal_patch("v11-ocean")),
    ("underwater", literal_patch("v11-underwater")),
    ("cap", cap),
    ("composition", literal_patch("v11-composition")),
]
merged = ["import copy\nv117_studies = {}"]
for key, patch in components:
    merged += [patch, f'v117_studies[{key!r}] = copy.deepcopy(reconstruction["controlledComparison"])']
merged += [
    'v117_studies["cap"]["variant"] = "V11.1C underwater-cap-fill"',
    'v117_studies["cap"]["calibration"] = {"underwaterWarmSoftFillWatts":35,"warmStripWatts":33.6,"coolRimWatts":12.96,"rampSeconds":[9.15,10.3]}',
    'reconstruction["study"] = "P9-V11.7"',
    'reconstruction["controlledComparison"] = {"variant":"integrated-cinematic-still","visualQualification":"pending actual integrated inspection","camera":"offline alternate only; continuity not approved","components":v117_studies,"sourceSHA256":'+repr(PINS)+'}',
]
source = replace_once(source, "# Film renders to numbered PNGs",
                      "\n".join(merged)+"\n# Film renders to numbered PNGs")
exec(compile(source, str(ROOT / "render-p9-v10.py"), "exec"),
     {"__name__":"__main__","__file__":str(ROOT / "render-p9-v10.py")})
