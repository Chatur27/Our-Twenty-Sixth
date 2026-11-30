"""Real browser media decode/scrub with original generated QA clips, NOT commercial film."""
import tempfile, subprocess, shutil, os, json, re
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix='axe-media-test-') as td:
 p=Path(td);shutil.copy(root/'index.html',p/'index.html');shutil.copy(root/'server.js',p/'server.js');(p/'package.json').write_text('{"type":"module"}');(p/'media').mkdir()
 for name,size in [('wide','320x180'),('tall','180x320')]:
  subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i',f'testsrc2=size={size}:rate=24','-t','11.6','-an','-c:v','libvpx','-b:v','180k','-g','12',str(p/'media'/f'{name}.webm')],check=True)
 server=subprocess.Popen(['node',str(p/'server.js')],env={**os.environ,'PORT':'0'},stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True);line=server.stdout.readline();match=re.search(r'http://127\.0\.0\.1:(\d+)',line);assert match,line;port=int(match.group(1))
 try:
  with sync_playwright() as pw:
   args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'];opts={'args':args};custom=os.environ.get('CHROMIUM_PATH');
   if custom:opts['executable_path']=custom
   b=pw.chromium.launch(**opts);page=b.new_page(viewport={'width':960,'height':540});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{port}/index.html');expect(page.locator('#title')).not_to_be_empty();
   page.evaluate("projects.ocean={...projects.ocean,id:'test-ocean-film',media:{schema:1,approved:true,duration:11.6,landscape:'media/wide.webm',portrait:'media/tall.webm'}};axeExperiences.register('storefront',projects.ocean);mount('ocean')")
   page.wait_for_function("!document.querySelector('#cinematic-film').hidden",timeout=20000);assert page.locator('#scene').evaluate("e=>e.style.visibility==='hidden'")
   page.locator('#progress').fill('500');page.wait_for_function("()=>{let v=document.querySelector('#cinematic-film');return !v.hidden&&Math.abs(v.currentTime-v.duration*.5)<.08}",timeout=15000)
   page.locator('#restart').click();page.wait_for_function("()=>{let v=document.querySelector('#cinematic-film');return !v.hidden&&v.currentTime<.08}",timeout=15000)
   page.set_viewport_size({'width':390,'height':844});page.wait_for_function("()=>{let v=document.querySelector('#cinematic-film');return !v.hidden&&v.currentSrc.endsWith('/tall.webm')}",timeout=15000)
   page.locator('#shop-nav').click();page.wait_for_function("()=>{let v=document.querySelector('#cinematic-film');return !v.hidden&&v.currentTime>11.4}",timeout=15000);expect(page.locator('#info')).to_be_visible()
   page.locator('#settings').click();page.locator('#presentation').select_option('live');page.locator('#close-settings').click();expect(page.locator('#cinematic-film')).to_be_hidden();assert page.locator('#scene').evaluate("e=>e.style.visibility==='visible'")
   page.locator('#settings').click();page.locator('#presentation').select_option('film');page.locator('#close-settings').click();page.wait_for_function("!document.querySelector('#cinematic-film').hidden",timeout=15000)
   page.evaluate("projects.ocean={...projects.ocean,id:'test-ocean-missing',media:{...projects.ocean.media,portrait:'media/missing.webm'}};axeExperiences.register('storefront',projects.ocean);mount('ocean')");page.wait_for_function("()=>document.querySelector('#status').textContent.includes('Cinematic media unavailable')",timeout=15000);expect(page.locator('#cinematic-film')).to_be_hidden();assert page.locator('#scene').evaluate("e=>e.style.visibility==='visible'");assert not errors,errors
   diag=page.evaluate("window.__axeDiagnostics.report()");assert diag['schema']==1 and diag['project']=='test-ocean-missing';assert 'limitations' in diag
   print(json.dumps({'status':'pass','scope':'actual media decode, seek, replay, orientation, finale, renderer preference and missing-file fallback','webgl':not page.locator('#fallback').is_visible()}));b.close()
 except Exception:
  try:print(page.evaluate("()=>{const v=document.querySelector('#cinematic-film');return {progress:document.querySelector('#progress').value,time:v.currentTime,duration:v.duration,ready:v.readyState,seeking:v.seeking,hidden:v.hidden,error:v.error?.message,seekable:Array.from({length:v.seekable.length},(_,i)=>[v.seekable.start(i),v.seekable.end(i)]),status:document.querySelector('#status').textContent}}"))
  except Exception:pass
  raise
 finally:server.terminate();server.wait(timeout=10)
