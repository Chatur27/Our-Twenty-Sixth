"""Isolated experimental runtime materialization; tracked production files remain unchanged."""
import hashlib,json,os,shutil,subprocess,tempfile,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
mode=os.environ['AXE_LOW_OVERHEAD_MODE'];assert mode in ('baseline','low-overhead')
source=(ROOT/'index.html').read_text()
# The only intervention is automatic scroll coalescing when a film is visible.
# Keep the animation clock, media rate, progress UI, live fallback and manual
# input untouched. Keep immediate manual/final sync. No probe wrappers in QA.
old='if(playing&&p<1&&now-lastScrollSync<65)return;'
new='if(playing&&p<1&&now-lastScrollSync<(cinematic?.visible===true?130:65))return;'
assert source.count(old)==1
candidate=source.replace(old,new,1) if mode=='low-overhead' else source
out=Path('/tmp/axe-perf-paired');out.mkdir(exist_ok=True)
(out/'runtime-candidate.json').write_text(json.dumps({'mode':mode,'sourceIndexSha256':hashlib.sha256(source.encode()).hexdigest(),'servedIndexSha256':hashlib.sha256(candidate.encode()).hexdigest(),'change':'film-visible automatic scroll 130ms instead of 65ms; all other runtime paths unchanged','releaseApproved':False},indent=2)+'\n')
with tempfile.TemporaryDirectory(prefix='axe-isolated-runtime-') as td:
 work=Path(td);axe=work/'axe'
 for folder in ['tests','qualification']:(axe/folder).mkdir(parents=True,exist_ok=True)
 (axe/'index.html').write_text(candidate)
 shutil.copyfile(ROOT/'server.js',axe/'server.js')
 shutil.copyfile(ROOT/'tests/cinematic_browser.py',axe/'tests/cinematic_browser.py')
 shutil.copyfile(ROOT/'qualification/edge-performance.py',axe/'qualification/edge-performance.py')
 subprocess.run([sys.executable,'axe/qualification/edge-performance.py'],cwd=work,check=True)
