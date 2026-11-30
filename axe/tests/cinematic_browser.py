"""Real browser media decode/scrub with original generated QA clips, NOT commercial film."""
import tempfile, subprocess, shutil, os, json, re, hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix='axe-media-test-') as td:
 p=Path(td);shutil.copy(root/'index.html',p/'index.html');shutil.copy(root/'server.js',p/'server.js');(p/'package.json').write_text('{"type":"module"}');(p/'media').mkdir()
 rendered=os.environ.get('AXE_RENDERED_MEDIA_DIR');ext='mp4' if rendered else 'webm';evidence=None
 if rendered:
  folder=Path(rendered);evidence=json.loads((folder/'film-evidence.json').read_text());assert evidence['approved'] is False and evidence['commit']==os.environ['AXE_RENDERED_COMMIT']
  for role,name in [('landscape','wide'),('portrait','tall')]:
   f=folder/(role+'.mp4');item=next(x for x in evidence['films'] if x['file']==f.name);assert item['approved'] is False and f.stat().st_size==item['bytes']
   with f.open('rb') as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==item['sha256']
   shutil.copyfile(f,p/'media'/f'{name}.mp4')
 else:
  for name,size in [('wide','320x180'),('tall','180x320')]:
   subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i',f'testsrc2=size={size}:rate=24','-t','11.6','-an','-c:v','libvpx','-b:v','180k','-g','12',str(p/'media'/f'{name}.webm')],check=True)
 server=subprocess.Popen(['node',str(p/'server.js')],env={**os.environ,'PORT':'0'},stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True);line=server.stdout.readline();match=re.search(r'http://127\.0\.0\.1:(\d+)',line);assert match,line;port=int(match.group(1))
 try:
  with sync_playwright() as pw:
   args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'];opts={'args':args};custom=os.environ.get('CHROMIUM_PATH');
   if custom:opts['executable_path']=custom
   b=pw.chromium.launch(**opts);page=b.new_page(viewport={'width':960,'height':540});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{port}/index.html');expect(page.locator('#title')).not_to_be_empty();
   # Test-only temporary registry; never alter production project configuration.
   timing={'frameRate':evidence['films'][0]['fps'],'frameCount':evidence['films'][0]['frames']} if evidence else {}
   page.evaluate("({ext,timing})=>{projects.ocean={...projects.ocean,id:'test-ocean-film',media:{schema:1,approved:true,duration:11.6,landscape:'media/wide.'+ext,portrait:'media/tall.'+ext,...timing}};axeExperiences.register('storefront',projects.ocean);mount('ocean')}",{'ext':ext,'timing':timing})
   page.wait_for_function("!document.querySelector('#cinematic-film').hidden",timeout=20000);assert page.locator('#scene').evaluate("e=>e.style.visibility==='hidden'");assert page.evaluate("()=>!renderer||renderer.suspended===true")
   page.locator('#progress').fill('500');page.wait_for_function("()=>{let v=document.querySelector('#cinematic-film');return !v.hidden&&Math.abs(v.currentTime-v.duration*.5)<.08}",timeout=15000)
   page.locator('#restart').click();page.wait_for_function("()=>{let v=document.querySelector('#cinematic-film');return !v.hidden&&v.currentTime<.08}",timeout=15000)
   page.set_viewport_size({'width':390,'height':844});page.wait_for_function("(ext)=>{let v=document.querySelector('#cinematic-film');return !v.hidden&&v.currentSrc.endsWith('/tall.'+ext)}",arg=ext,timeout=15000)
   assert page.locator('#cinematic-film').evaluate("e=>getComputedStyle(e).objectFit==='contain'")
   page.locator('#shop-nav').click();page.wait_for_function("()=>{let v=document.querySelector('#cinematic-film');return !v.hidden&&v.currentTime>11.4}",timeout=15000);expect(page.locator('#info')).to_be_visible()
   page.locator('#restart').click();page.wait_for_function("!document.querySelector('#cinematic-film').hidden",timeout=15000)
   page.locator('#play').click();page.wait_for_function("()=>{const v=document.querySelector('#cinematic-film');return !v.paused&&v.currentTime>.7}",timeout=15000)
   page.locator('#play').click();page.wait_for_function("()=>document.querySelector('#cinematic-film').paused",timeout=15000)
   perf=page.evaluate("window.__axeDiagnostics.report()");assert perf['schema']==1
   full_runs=[]
   if os.environ.get('AXE_FULL_PLAYBACK')=='1':
    for w,h in [(960,540),(390,844)]:
     page.set_viewport_size({'width':w,'height':h});page.locator('#restart').click();page.wait_for_function("()=>{const v=document.querySelector('#cinematic-film');return !v.hidden&&v.currentTime<.08}",timeout=20000)
     before=page.evaluate("()=>{const v=document.querySelector('#cinematic-film');const q=v.getVideoPlaybackQuality();return {total:q.totalVideoFrames,dropped:q.droppedVideoFrames}}")
     page.evaluate("window.__axeDiagnostics.reset()");page.locator('#play').click()
     page.wait_for_function("()=>+document.querySelector('#progress').value>=999",timeout=35000)
     page.wait_for_function("()=>{const v=document.querySelector('#cinematic-film');return !v.hidden&&v.paused&&v.currentTime>11.4}",timeout=20000)
     diag=page.evaluate("window.__axeDiagnostics.report()");assert diag['video']['totalFrames']>before['total']
     full_runs.append({'viewport':[w,h],'completed':True,'totalFrameCounterDelta':diag['video']['totalFrames']-before['total'],'decodedDelta':diag['video']['totalFrames']-before['total'],'droppedDelta':max(0,diag['video']['droppedFrames']-before['dropped']),'droppedPercent':100*max(0,diag['video']['droppedFrames']-before['dropped'])/(diag['video']['totalFrames']-before['total']),'diagnostics':diag})
    # Restore portrait for the subsequent missing-file fallback scenario.

   page.locator('#settings').click();page.locator('#presentation').select_option('live');page.locator('#close-settings').click();expect(page.locator('#cinematic-film')).to_be_hidden();assert page.locator('#scene').evaluate("e=>e.style.visibility==='visible'");assert page.evaluate("()=>!renderer||renderer.suspended===false")
   page.locator('#settings').click();page.locator('#presentation').select_option('film');page.locator('#close-settings').click();page.wait_for_function("!document.querySelector('#cinematic-film').hidden",timeout=15000)
   page.evaluate("projects.ocean={...projects.ocean,id:'test-ocean-missing',media:{...projects.ocean.media,portrait:'media/missing.webm'}};axeExperiences.register('storefront',projects.ocean);mount('ocean')");page.wait_for_function("()=>document.querySelector('#status').textContent.includes('Cinematic media unavailable')",timeout=15000);expect(page.locator('#cinematic-film')).to_be_hidden();assert page.locator('#scene').evaluate("e=>e.style.visibility==='visible'");assert not errors,errors
   diag=page.evaluate("window.__axeDiagnostics.report()");assert diag['schema']==1 and diag['project']=='test-ocean-missing';assert 'limitations' in diag
   result={'status':'pass','source':'actual cinematic artifact' if rendered else 'synthetic fixture','artifactCommit':evidence['commit'] if evidence else None,'performance':perf,'fullPlayback':full_runs,'scope':'actual media decode, seek, replay, orientation, finale, renderer preference and missing-file fallback','webgl':not page.locator('#fallback').is_visible()};print(json.dumps(result));
   if os.environ.get('AXE_MEDIA_QA_REPORT'):Path(os.environ['AXE_MEDIA_QA_REPORT']).write_text(json.dumps(result,indent=2)+'\n')
   b.close()
 except Exception:
  try:print(page.evaluate("()=>{const v=document.querySelector('#cinematic-film');return {progress:document.querySelector('#progress').value,time:v.currentTime,duration:v.duration,ready:v.readyState,seeking:v.seeking,hidden:v.hidden,error:v.error?.message,seekable:Array.from({length:v.seekable.length},(_,i)=>[v.seekable.start(i),v.seekable.end(i)]),status:document.querySelector('#status').textContent}}"))
  except Exception:pass
  raise
 finally:server.terminate();server.wait(timeout=10)
