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

reconstruction["study"]="P9-V11.5"
reconstruction["controlledComparison"]={"baseline":"P9-V10","variant":"directional-volume","scope":"underwater volumetric illumination only","visualQualification":"pending","caustics":"not solved; actual spot lamps generate volumetric shafts, no claim of photon caustics"}
# Genuine volume-scattering illumination, not a background overlay. Narrow
# two additional soft beams in the water, aimed behind rather than at label.
beam_lamps=[]
for name,location,target,power,color in [
 ("left soft sunbeam",(-1.7,-.15,-.23),(-.65,1.0,-3.4),390.,(.53,.83,1.)),
 ("right soft sunbeam",(1.55,.1,-.25),(.60,1.65,-3.6),250.,(.69,.88,1.))]:
    dat=bpy.data.lights.new("V11.5 "+name,"SPOT")
    dat.energy=0.;dat.color=color;dat.spot_size=.32;dat.spot_blend=.70;dat.shadow_soft_size=.10
    ob=bpy.data.objects.new(dat.name,dat);sc.collection.objects.link(ob)
    ob.location=location;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat("-Z","Y").to_euler()
    # Direct light only on the existing medium and floor, not product.
    ob.light_linking.receiver_collection=underwater_receivers
    beam_lamps.append((dat,power))
original_pose_u=set_pose
def set_pose(t):
    original_pose_u(t)
    f=smooth(9.15,10.3,t)
    scatter.inputs["Density"].default_value=.065+.022*f
    scatter.inputs["Anisotropy"].default_value=.48+.13*f
    absorb.inputs["Density"].default_value=.075-.013*f
    shaft_data.spot_size=.90-.38*f
    shaft_data.spot_blend=.86-.23*f
    shaft_data.energy*=1+.25*f
    for dat,power in beam_lamps:dat.energy=power*f
'''
exec(compile(source.replace(anchor, patch+"\n"+anchor),str(baseline),"exec"),{"__name__":"__main__","__file__":str(baseline)})
