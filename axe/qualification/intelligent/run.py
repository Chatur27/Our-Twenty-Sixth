"""Balanced diagnostic runs; original acceptance harness remains unchanged."""
import hashlib,json,os,shutil,statistics,subprocess,sys,tempfile
from pathlib import Path
from materialize import materialize,MODES,replace_once
from metrics import PROBE
ROOT=Path(__file__).resolve().parents[2];HERE=Path(__file__).resolve().parent
OUT=Path('/tmp/axe-intelligent');OUT.mkdir(exist_ok=True)
MEDIA=Path('/tmp/axe-runtime-edge')
SOURCE='4dfc1001a3f321d1aeb31e9c736dbbdfa6a1a650'
HASHES={'landscape':'880fef3c7640f35cdfc3e36fa01ae69741e1a635557f32f7ae3baf237f251a20','portrait':'4a83ccd4c5750abec52f5f80d3d5b397c530fddb1a714bc73a3369c1b990125a'}
runner=os.environ['AXE_ABLATION_RUNNER'];assert runner in ('A','B')
order=list(MODES)+list(reversed(MODES)) if runner=='A' else list(reversed(MODES))+list(MODES)
manifest=json.loads((MEDIA/'film-evidence.json').read_text());assert manifest['commit']==SOURCE and manifest['approved'] is False and len(manifest['films'])==2
for role,sha in HASHES.items():
 f=MEDIA/(role+'.mp4');item=next(x for x in manifest['films'] if x['file']==f.name);assert item['sha256']==sha and item['frames']==140 and item['fps']==12 and f.stat().st_size==item['bytes']
 with f.open('rb') as fp:assert hashlib.file_digest(fp,'sha256').hexdigest()==sha
 subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(f),'-f','null','-'],check=True)
original=(ROOT/'tests/cinematic_browser.py').read_text()
source=(ROOT/'index.html').read_text()
# CDP metrics and DOM counts are diagnostics, not final performance acceptance.
generated=replace_once(original,'from pathlib import Path','from pathlib import Path\nfrom metrics import snapshot,difference,browser_info')
generated=replace_once(generated,'    for w,h in [(960,540),(390,844)]:',
 '    cdp=page.context.new_cdp_session(page);cdp.send("Performance.enable");gpuInfo=browser_info(b)\n    page.evaluate('+repr(PROBE)+')\n    for w,h in ([(390,844),(960,540)] if os.environ["AXE_DIRECTION"]=="PL" else [(960,540),(390,844)]):')
generated=replace_once(generated,'     page.evaluate("window.__axeDiagnostics.reset()");page.locator(\'#play\').click()',
 '     page.evaluate("()=>{window.__axeDiagnostics.reset();window.__axeIntelligentProbe.reset()}");beforeMetrics=snapshot(cdp);page.locator(\'#play\').click()')
generated=replace_once(generated,"'diagnostics':diag})","'diagnostics':diag,'probe':page.evaluate('()=>window.__axeIntelligentProbe.read()'),'cdp':difference(beforeMetrics,snapshot(cdp)),'gpuInfo':gpuInfo})")
generated=replace_once(generated,'    # Restore portrait for the subsequent missing-file fallback scenario.',
 '    page.evaluate("()=>window.__axeIntelligentProbe.restore()");cdp.detach()\n    page.set_viewport_size({"width":390,"height":844});page.wait_for_function("(ext)=>{let v=document.querySelector(\'#cinematic-film\');return !v.hidden&&v.currentSrc.endsWith(\'/tall.\'+ext)}",arg=ext,timeout=15000)\n'
 '    page.emulate_media(reduced_motion="reduce");page.wait_for_function("()=>document.querySelector(\'#play\').disabled");assert page.locator("#cinematic-film").evaluate("v=>v.paused");page.emulate_media(reduced_motion="no-preference");page.wait_for_function("()=>!document.querySelector(\'#play\').disabled")\n'
 '    # Restore portrait for the subsequent missing-file fallback scenario.')
compile(generated,'<intelligent diagnostic harness>','exec')
report={'schema':1,'runner':runner,'sourceCommit':os.environ['GITHUB_SHA'],'filmCommit':SOURCE,'hashes':HASHES,'order':order,'trials':[],'releaseApproved':False,'limitations':'Instrumented diagnostic only. CDP layout/style/task metrics are CPU-side proxies; GPU feature status is not GPU timing. Video-driven callback cadence is intentionally different and not physical FPS. Compositor probe changes appearance and is not eligible for release.'}
def save():(OUT/'intelligent.json').write_text(json.dumps(report,indent=2)+'\n')
save()
for i,mode in enumerate(order):
 direction=('LP' if i<4 else 'PL') if runner=='A' else ('PL' if i<4 else 'LP')
 name=f'{i+1:02d}-{mode}';path=OUT/(name+'.json');row={'trial':i+1,'mode':mode,'order':direction,'loadBefore':list(os.getloadavg()),'orientations':[]}
 try:
  with tempfile.TemporaryDirectory(prefix='axe-intelligent-') as td:
   site=Path(td)/'axe';(site/'tests').mkdir(parents=True);candidate=materialize(source,mode);(site/'index.html').write_text(candidate);shutil.copyfile(ROOT/'server.js',site/'server.js');shutil.copyfile(HERE/'metrics.py',site/'tests/metrics.py');(site/'tests/cinematic_browser.py').write_text(generated)
   row['servedIndexSha256']=hashlib.sha256(candidate.encode()).hexdigest()
   env={**os.environ,'AXE_RENDERED_MEDIA_DIR':str(MEDIA),'AXE_RENDERED_COMMIT':SOURCE,'AXE_MEDIA_QA_REPORT':str(path),'AXE_FULL_PLAYBACK':'1','AXE_DIRECTION':direction}
   proc=subprocess.run([sys.executable,str(site/'tests/cinematic_browser.py')],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=210);(OUT/(name+'.log')).write_text(proc.stdout);row['returncode']=proc.returncode
   if proc.returncode==0:
    r=json.loads(path.read_text());assert r['status']=='pass' and r['artifactCommit']==SOURCE and len(r['fullPlayback'])==2
    for q in r['fullPlayback']:
     p=q['probe'];assert q['completed'] and p['visible'] and p['suspended'] is True and p['progress']==1000
     if mode=='frame-driven':assert p['scheduler']['video']>0,'frame scheduler did not activate'
     row['orientations'].append({'orientation':'landscape' if q['viewport'][0]>q['viewport'][1] else 'portrait','frames':q['totalFrameCounterDelta'],'drops':q['droppedDelta'],'dropPercent':q['droppedPercent'],'p95Ms':q['diagnostics']['modes']['film']['cadence']['p95Ms'],'probe':p,'cdp':q['cdp'],'gpuFeatureStatus':q['gpuInfo'].get('gpu',{}).get('featureStatus',{}),'completed':True})
 except Exception as e:row['returncode']=125;row['error']=repr(e)
 row['loadAfter']=list(os.getloadavg());report['trials'].append(row);save();print('AXE_INTELLIGENT_TRIAL',json.dumps(row),flush=True)
summary={}
for mode in MODES:
 summary[mode]={}
 for orient in ('landscape','portrait'):
  rows=[q for t in report['trials'] if t['mode']==mode for q in t['orientations'] if q['orientation']==orient];frames=sum(q['frames'] for q in rows);drops=sum(q['drops'] for q in rows)
  summary[mode][orient]={'count':len(rows),'frames':frames,'drops':drops,'aggregate':100*drops/frames if frames else None,'worst':max((q['dropPercent'] for q in rows),default=None),'median':statistics.median([q['dropPercent'] for q in rows]) if rows else None,'allAtMostOne':len(rows)==2 and all(q['dropPercent']<=1 for q in rows),'medianProgressWrites':statistics.median([q['probe']['progressWrites'] for q in rows]) if rows else None,'medianEngineEmits':statistics.median([q['probe']['emits'] for q in rows]) if rows else None}
report['summary']=summary;save();print('AXE_INTELLIGENT_SUMMARY',json.dumps(summary),flush=True)
assert len(report['trials'])==8 and all(t['returncode']==0 and len(t['orientations'])==2 for t in report['trials']),'Diagnostic functional failure or missing measurements'
