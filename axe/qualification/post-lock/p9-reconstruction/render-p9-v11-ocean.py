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

reconstruction["study"]="P9-V11.4"
reconstruction["controlledComparison"]={"baseline":"P9-V10","variant":"multiscale-ripple","scope":"ocean geometry and water microfacets only","visualQualification":"pending","contact":"sheltered near-shell wave taper, not a solved fluid-solid contact simulation"}
# V10 overwrote the older multiscale normal chain with a last-stage noise.
# Reconnect the older ripple into the final fine bump, preserving dielectric.
last=wb10.inputs["Normal"].links[0].from_node
assert last.type=="BUMP" and water_bump!=last
water.node_tree.links.new(water_bump.outputs["Normal"],last.inputs["Normal"])
water_bump.inputs["Strength"].default_value=.25
water_bump.inputs["Distance"].default_value=.016
last.inputs["Strength"].default_value=.22
last.inputs["Distance"].default_value=.006
wmr.inputs["To Min"].default_value=.09
wmr.inputs["To Max"].default_value=.23
original_pose_o=set_pose
def set_pose(t):
    original_pose_o(t)
    for mesh,sampler,mod,coord,part in ocean_sampling:
        data=np.empty(len(coord)*3,dtype=np.float32)
        mesh.vertices.foreach_get("co",data)
        xyz0=data.reshape(-1,3)
        x,y=coord[:,0],coord[:,1]
        rr=np.maximum(np.abs(x),np.abs(y))
        # Deterministic short wave shared across near/far. Fine geometry fades
        # out in distant coarse tessellation, and is suppressed at dry hull.
        shelter=1-.96*np.exp(-1.2*(x*x+y*y))
        fade=np.clip((25-rr)/13,0,1)
        ripple=.010*np.sin(5.3*x+3.9*y-2.4*t+.47*np.sin(1.1*y))+.006*np.sin(-7.2*x+3.1*y-2.9*t+1.2)
        delta=ripple*shelter*fade
        assert np.isfinite(delta).all() and float(np.max(np.abs(delta)))<=.0161
        xyz0[:,2]+=delta
        mesh.vertices.foreach_set("co",xyz0.ravel());mesh.update()
reconstruction["controlledComparison"]["maxAddedWaveAmplitude"]=.016
'''
exec(compile(source.replace(anchor, patch+"\n"+anchor),str(baseline),"exec"),{"__name__":"__main__","__file__":str(baseline)})
