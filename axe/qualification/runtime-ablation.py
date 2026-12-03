"""Test-only single-factor runtime ablations. Never patch tracked runtime or approve release."""
import hashlib,json,os,platform,re,statistics,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=Path('/tmp/axe-runtime-ablation');OUT.mkdir(exist_ok=True)
MEDIA=Path('/tmp/axe-runtime-edge')
SOURCE='4dfc1001a3f321d1aeb31e9c736dbbdfa6a1a650'
HASHES={'landscape':'880fef3c7640f35cdfc3e36fa01ae69741e1a635557f32f7ae3baf237f251a20','portrait':'4a83ccd4c5750abec52f5f80d3d5b397c530fddb1a714bc73a3369c1b990125a'}
runner=os.environ['AXE_ABLATION_RUNNER'];assert runner in ('A','B')
variants=['baseline','scroll-off','suspension-dedupe','rate-hold']
order=variants+list(reversed(variants)) if runner=='A' else list(reversed(variants))+variants
manifest=json.loads((MEDIA/'film-evidence.json').read_text())
assert manifest['commit']==SOURCE and manifest['approved'] is False and len(manifest['films'])==2
for role,sha in HASHES.items():
 f=MEDIA/(role+'.mp4');item=next(x for x in manifest['films'] if x['file']==f.name)
 assert item['sha256']==sha and item['approved'] is False and item['frames']==140 and item['fps']==12 and item['bytes']==f.stat().st_size
 with f.open('rb') as fp:assert hashlib.file_digest(fp,'sha256').hexdigest()==sha
 subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(f),'-f','null','-'],check=True)
PROBE=r"""(variant)=>{
 if(window.__axeRuntimeProbe)throw Error('duplicate runtime probe');
 if(!renderer)throw Error('WebGL required for comparable ablations');
 const v=document.querySelector('#cinematic-film'), r=renderer, scroll=syncScroll, suspend=r.setSuspended, render=r.render, rate=cinematic.rate;
 let counts={};const reset=()=>{counts={scrollCalls:0,scrollWrites:0,scrollSkipped:0,suspendCalls:0,suspendChanges:0,suspendSkipped:0,liveRenders:0,rateCalls:0,rateWrites:0,rateHeld:0,waiting:0,seeking:0,seeked:0,ratechange:0,playing:0,pause:0,ended:0}};
 reset();
 const events=['waiting','seeking','seeked','ratechange','playing','pause','ended'];
 const handlers=Object.fromEntries(events.map(e=>[e,()=>{counts[e]++}]));
 for(const e of events)v.addEventListener(e,handlers[e]);
 const actualScroll=window.scrollTo;window.scrollTo=function(...args){counts.scrollWrites++;return actualScroll.apply(window,args)};
 syncScroll=function(p,playing=false){counts.scrollCalls++;if(variant==='scroll-off'&&playing&&p<1&&cinematic.visible){counts.scrollSkipped++;return}return scroll(p,playing)};
 r.setSuspended=function(flag){counts.suspendCalls++;if(variant==='suspension-dedupe'&&this.suspended===flag){counts.suspendSkipped++;return}const before=this.suspended;const ret=suspend.call(this,flag);if(this.suspended!==before)counts.suspendChanges++;return ret};
 r.render=function(...args){counts.liveRenders++;return render.apply(this,args)};
 cinematic.rate=function(x){counts.rateCalls++;if(variant==='rate-hold'&&this.latest?.s.playing&&this.visible){const t=this.latest.project.media;const base=t.frameRate?(t.frameCount-1)/t.frameRate/t.duration:1;if(Math.abs(x-base)>.00001)counts.rateHeld++;x=base}const before=v.playbackRate;const ret=rate.call(this,x);if(v.playbackRate!==before)counts.rateWrites++;return ret};
 window.__axeRuntimeProbe={reset,read:()=>({...counts,variant,actualRate:v.playbackRate,visible:!v.hidden,suspended:r.suspended,scrollY,progress:+document.querySelector('#progress').value}),restore:()=>{syncScroll=scroll;window.scrollTo=actualScroll;r.setSuspended=suspend;r.render=render;cinematic.rate=rate;for(const e of events)v.removeEventListener(e,handlers[e]);delete window.__axeRuntimeProbe}};
}"""
# Instrument the existing full functional QA in a disposable sibling file.
# The actual served index.html is byte-for-byte unchanged. The browser-local wrappers
# are active only during full playback, and restored before the remaining fallback checks.
original=(ROOT/'tests/cinematic_browser.py').read_text()
def replace_once(text,old,new):
 assert text.count(old)==1,('harness anchor mismatch',old)
 return text.replace(old,new,1)
generated=replace_once(original,"    for w,h in [(960,540),(390,844)]:",
 "    page.evaluate("+repr(PROBE)+",os.environ['AXE_ABLATION_VARIANT'])\n"
 "    for w,h in ([(390,844),(960,540)] if os.environ['AXE_ABLATION_ORIENTATION']=='PL' else [(960,540),(390,844)]):")
generated=replace_once(generated,'     page.evaluate("window.__axeDiagnostics.reset()");page.locator(\'#play\').click()',
 '     page.evaluate("()=>{window.__axeDiagnostics.reset();window.__axeRuntimeProbe.reset()}");page.locator(\'#play\').click()')
generated=replace_once(generated,"'diagnostics':diag})",
 "'diagnostics':diag,'runtimeProbe':page.evaluate('()=>window.__axeRuntimeProbe.read()')})")
generated=replace_once(generated,"    # Restore portrait for the subsequent missing-file fallback scenario.",
 "    page.evaluate('()=>window.__axeRuntimeProbe.restore()')\n"
 "    page.set_viewport_size({'width':390,'height':844});page.wait_for_function(\"(ext)=>{let v=document.querySelector('#cinematic-film');return !v.hidden&&v.currentSrc.endsWith('/tall.'+ext)}\",arg=ext,timeout=15000)\n"
 "    # Restore portrait for the subsequent missing-file fallback scenario.")
compile(generated,'<generated runtime QA>','exec')
temporary=ROOT/'tests/_runtime_ablation_generated.py'
assert not temporary.exists()
temporary.write_text(generated)
report={'schema':1,'sourceCommit':os.environ['GITHUB_SHA'],'filmCommit':SOURCE,'hashes':HASHES,'runner':runner,'platform':platform.platform(),'cpu':Path('/proc/cpuinfo').read_text().split('model name',1)[-1].splitlines()[0],'order':order,'trials':[],'releaseApproved':False,'limitations':'Test-only interventions; instrumentation may perturb timing. Scroll-off and rate-hold change behavior, not approved corrections. Native controls and uninstrumented acceptance use separate paired protocol.'}
def save():(OUT/'runtime-ablation.json').write_text(json.dumps(report,indent=2)+'\n')
save()
try:
 for i,variant in enumerate(order):
  # Every variant is tested once in each orientation order on each independent runner.
  direction=('LP' if i<4 else 'PL') if runner=='A' else ('PL' if i<4 else 'LP')
  name=f'{i+1:02d}-{variant}';path=OUT/(name+'.json')
  env={**os.environ,'AXE_RENDERED_MEDIA_DIR':str(MEDIA),'AXE_RENDERED_COMMIT':SOURCE,'AXE_MEDIA_QA_REPORT':str(path),'AXE_FULL_PLAYBACK':'1','AXE_ABLATION_VARIANT':variant,'AXE_ABLATION_ORIENTATION':direction}
  row={'trial':i+1,'variant':variant,'orientationOrder':direction,'loadBefore':list(os.getloadavg()),'orientations':[]}
  try:
   proc=subprocess.run([sys.executable,str(temporary)],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=210)
   (OUT/(name+'.log')).write_text(proc.stdout);row['returncode']=proc.returncode
   if proc.returncode==0 and path.exists():
    q=json.loads(path.read_text());assert q['status']=='pass' and q['artifactCommit']==SOURCE and len(q['fullPlayback'])==2
    for a in q['fullPlayback']:
     probe=a['runtimeProbe'];d=a['diagnostics'];assert probe['variant']==variant and a['completed'] and a['totalFrameCounterDelta']>0 and d['webgl'] and probe['visible']
     row['orientations'].append({'orientation':'landscape' if a['viewport'][0]>a['viewport'][1] else 'portrait','frames':a['totalFrameCounterDelta'],'dropped':a['droppedDelta'],'dropPercent':a['droppedPercent'],'completed':a['completed'],'probe':probe,'media':d['media'],'modes':d['modes']})
  except subprocess.TimeoutExpired as e:
   row['returncode']=124;(OUT/(name+'.log')).write_bytes((e.stdout or b'') if isinstance(e.stdout,bytes) else (e.stdout or '').encode())
  except Exception as e:
   row['returncode']=125;row['error']=repr(e)
  row['loadAfter']=list(os.getloadavg());report['trials'].append(row);save();print('AXE_RUNTIME_TRIAL',json.dumps(row),flush=True)
finally:temporary.unlink(missing_ok=True)
summary={}
for variant in variants:
 summary[variant]={}
 for orientation in ('landscape','portrait'):
  rows=[q for t in report['trials'] if t['variant']==variant for q in t['orientations'] if q['orientation']==orientation]
  frames=sum(q['frames'] for q in rows);drops=sum(q['dropped'] for q in rows)
  summary[variant][orientation]={'count':len(rows),'frames':frames,'drops':drops,'aggregate':100*drops/frames if frames else None,'median':statistics.median(q['dropPercent'] for q in rows) if rows else None,'worst':max((q['dropPercent'] for q in rows),default=None),'allAtMostOne':len(rows)==2 and all(q['dropPercent']<=1 for q in rows)}
report['summary']=summary;report['measurementCount']=sum(len(t['orientations']) for t in report['trials']);save();print('AXE_RUNTIME_SUMMARY',json.dumps(summary),flush=True)
assert len(report['trials'])==8 and report['measurementCount']==16 and all(t['returncode']==0 and len(t['orientations'])==2 for t in report['trials']),'Incomplete or functional diagnostic failure'
