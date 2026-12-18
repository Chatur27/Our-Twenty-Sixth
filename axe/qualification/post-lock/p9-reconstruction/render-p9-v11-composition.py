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

reconstruction["study"]="P9-V11.6"
reconstruction["controlledComparison"]={"baseline":"P9-V10","variant":"hero-framing","scope":"offline still camera focal length and focus only","visualQualification":"pending","camera":"alternative still framing, NOT canonical runtime camera; requires separate continuity approval before animation"}
original_pose_p=set_pose
def set_pose(t):
    original_pose_p(t)
    factor=1.13 if t<9.6 else 1.05
    cam.data.lens*=factor
    cam.data.dof.aperture_fstop=3.5 if t<9.6 else 4.0
    bpy.context.view_layer.update()
    objects=[products[0],products[2],products[3],products[4]]
    pts=[world_to_camera_view(sc,cam,o.matrix_world@Vector(v)) for o in objects for v in o.bound_box]
    assert all(q.z>0 and .025<=q.x<=.975 and .025<=q.y<=.975 for q in pts),"alternate camera clips product"
    if t<9.6:
        pts_shell=[world_to_camera_view(sc,cam,o.matrix_world@Vector(v)) for o in (base,lid) for v in o.bound_box]
        assert all(q.z>0 and .015<=q.x<=.985 and .015<=q.y<=.985 for q in pts_shell),"alternate camera clips shell"
    reconstruction["controlledComparison"].setdefault("poses",[]).append({"time":t,"focalMultiplier":factor,"fstop":cam.data.dof.aperture_fstop})
'''
exec(compile(source.replace(anchor, patch+"\n"+anchor),str(baseline),"exec"),{"__name__":"__main__","__file__":str(baseline)})
