"""Generate a temporary, explicitly diagnostic copy of the frozen cinematic renderer.

No product/runtime changes. Single-factor ablations are not release candidates.
"""
import argparse
import hashlib
import json
from pathlib import Path

VARIANTS = {
    "control": ("control", ""),
    "warm-key-off": ("light", "Warm key"),
    "cool-fill-off": ("light", "Cool fill"),
    "underwater-edge-off": ("light", "Underwater edge"),
    "pearl-bounce-off": ("light", "Pearl bounce"),
    "product-front-off": ("light", "Product front"),
    "coastal-sun-off": ("light", "Low coastal sun"),
    "all-explicit-lights-off": ("lights", ""),
    "world-off": ("world", ""),
    "water-camera-off": ("water-camera", ""),
    "water-all-rays-off": ("water-all", ""),
    "fog-off": ("fog", ""),
    "cap-all-rays-off": ("cap", ""),
    "glass-liquid-off": ("glass-liquid", ""),
}

def replace_once(source, old, new):
    if source.count(old) != 1:
        raise ValueError("Renderer anchor changed: " + old)
    return source.replace(old, new, 1)

def instrument(source, variant):
    mode, target = VARIANTS[variant]
    helper = """
# Diagnostic ablation only. Every job starts from a clean scene.
def apply_ablation(t):
 mode, target = ABLATION_MODE, ABLATION_TARGET
 if mode=='light':
  light=bpy.data.lights.get(target)
  if light is None:raise RuntimeError('Missing diagnostic light '+target)
  light.energy=0
 elif mode=='lights':
  for obj in sc.objects:
   if obj.type=='LIGHT':obj.data.energy=0
 elif mode=='world':
  for node in sc.world.node_tree.nodes:
   if node.type=='BACKGROUND':node.inputs['Strength'].default_value=0
 elif mode=='water-camera':
  wo.visible_camera=False;so.visible_camera=False
 elif mode=='water-all':
  wo.hide_render=True;so.hide_render=True
 elif mode=='fog':fog.hide_render=True
 elif mode=='cap':products[3].hide_render=True
 elif mode=='glass-liquid':
  products[0].hide_render=True;products[1].hide_render=True
 elif mode!='control':raise RuntimeError('Unknown diagnostic ablation '+mode)
 bpy.context.view_layer.update()
 # Record actual active light energies and geometry/ray visibility for audit.
 records.append({
  'time':t,'camera':list(cam.location),'waterlineMix':lens_factor.outputs[0].default_value,
  'lights':{o.name:float(o.data.energy) for o in sc.objects if o.type=='LIGHT'},
  'worldStrengths':{n.name:float(n.inputs['Strength'].default_value) for n in sc.world.node_tree.nodes if n.type=='BACKGROUND'},
  'oceanHidden':wo.hide_render,'oceanCameraVisible':wo.visible_camera,
  'skirtHidden':so.hide_render,'skirtCameraVisible':so.visible_camera,
  'fogHidden':fog.hide_render,'productHidden':{o.name:o.hide_render for o in products},
 })
"""
    constants = "\nABLATION_MODE="+repr(mode)+"\nABLATION_TARGET="+repr(target)+"\nrecords=[]\n"
    source = replace_once(source, "for i,t in times:\n set_pose(t);sc.cycles.seed=", constants+helper+"\nfor i,t in times:\n set_pose(t);apply_ablation(t);sc.cycles.seed=")
    anchor = "if not args.no_blend:bpy.ops.wm.save_as_mainfile"
    source = replace_once(source, anchor, "(out/'ablation-evidence.json').write_text(json.dumps({'schema':1,'variant':"+repr(variant)+",'mode':ABLATION_MODE,'target':ABLATION_TARGET,'baseOpticalTest':args.optical_test,'records':records},indent=2))\n"+anchor)
    compile(source, "<instrumented-renderer>", "exec")
    return source

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--source",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--variant",choices=VARIANTS,required=True)
    a=p.parse_args()
    raw=a.source.read_bytes()
    patched=instrument(raw.decode("utf-8"),a.variant)
    a.output.write_text(patched,encoding="utf-8")
    print(json.dumps({"variant":a.variant,"sourceSha256":hashlib.sha256(raw).hexdigest(),"instrumentedSha256":hashlib.sha256(patched.encode()).hexdigest()}))

if __name__=="__main__":
    main()
