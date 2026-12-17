import bpy,json,sys
from pathlib import Path
p=Path(sys.argv[sys.argv.index('--')+1]);p.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=4;s.cycles.use_denoising=True
s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL';s.render.resolution_x=32;s.render.resolution_y=32;s.render.resolution_percentage=100
s.render.filepath=str(p/'oidn-smoke.png');bpy.ops.render.render(write_still=True)
assert (p/'oidn-smoke.png').stat().st_size>100
(p/'oidn-probe.json').write_text(json.dumps({'version':bpy.app.version_string,'denoiser':s.cycles.denoiser,'renderCompleted':True},indent=2))
