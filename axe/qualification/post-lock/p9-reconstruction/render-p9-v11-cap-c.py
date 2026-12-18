"""P9-V11.1C: one bounded underwater cap-only lighting calibration."""
import hashlib
import os
from pathlib import Path
baseline = Path(__file__).with_name("render-p9-v11-cap-b.py")
raw = baseline.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "89cef3b4da97f4fd659e40b1d31884682c884778b2e8d0bf68729ff1b466158d"
source = raw.decode()
os.environ["P9_V11B_VARIANT"] = "layered-rig"
needle = '            lamp.data.energy = power if pose_at(t)["visible"] else 0.'
assert source.count(needle) == 1
patch = '''            # Above-water pose is exactly the V11.1B rig. Underwater
            # blend to a larger warm softbox; keep the two coherent highlights.
            f = smooth(9.15, 10.3, t)
            lamp.data.energy = power if pose_at(t)["visible"] else 0.
            if lamp.name == "V11B soft front":
                lamp.data.energy *= 1 + 4.0*f
                lamp.data.size = .78 + .37*f
                lamp.data.size_y = .53 + .32*f
                lamp.data.color = (1., .97-.06*f, .94-.13*f)
            elif lamp.name == "V11B warm strip":
                lamp.data.energy *= 1 + .20*f
            elif lamp.name == "V11B cool rim":
                lamp.data.energy *= 1 - .28*f
                lamp.data.color = (.72+.12*f,.89+.04*f,1.)
        reconstruction["study"] = "P9-V11.1C"
        reconstruction["controlledComparison"]["variant"] = "underwater-cap-fill"
        reconstruction["controlledComparison"]["comparison"] = "V11.1B layered-rig"
        reconstruction["controlledComparison"]["scope"] = "only cap-only lamp parameters, underwater ramp; identical cap shader"
        reconstruction["controlledComparison"]["calibration"] = {"underwaterWarmSoftFillWatts":35,"warmStripWatts":33.6,"coolRimWatts":12.96,"rampSeconds":[9.15,10.3],"surfaceUnchanged":True}
'''
exec(compile(source.replace(needle, patch), str(baseline), "exec"),
     {"__name__": "__main__", "__file__": str(baseline)})
