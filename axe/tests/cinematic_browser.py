"""Real browser media decode/scrub with original generated QA clips, NOT commercial film."""
import tempfile, subprocess, shutil, threading, os, json
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from playwright.sync_api import sync_playwright,expect
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix='axe-media-test-') as td:
 p=Path(td);shutil.copy(root/'index.html',p/'index.html');(p/'media').mkdir()
 for name,size in [('wide','320x180'),('tall','180x320')]:
  subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i',f'testsrc2=size={size}:rate=24','-t','11.6','-an','-c:v','libvpx','-b:v','180k','-g','12',str(p/'media'/f'{name}.webm')],check=True)
 class Quiet(SimpleHTTPRequestHandler):
  def log_message(self,*a):pass
 server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(p)));threading.Thread(target=server.serve_forever,daemon=True).start()
 try:
  with sync_playwright() as pw:
   args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'];opts={'args':args};custom=os.environ.get('CHROMIUM_PATH');
   if custom:opts['executable_path']=custom
   b=pw.chromium.launch(**opts);page=b.new_page(viewport={'width':960,'height':540});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{server.server_port}/index.html');expect(page.locator('#title')).not_to_be_empty();
   page.evaluate("projects.ocean.media={schema:1,approved:true,duration:11.6,landscape:'media/wide.webm',portrait:'media/tall.webm'};mount('ocean')")
   page.wait_for_function("!document.querySelector('#cinematic-film').hidden",timeout=20000);assert page.locator('#scene').evaluate("e=>e.style.visibility==='hidden'")
   page.locator('#progress').fill('500');page.wait_for_function("()=>{let v=document.querySelector('#cinematic-film');return !v.hidden&&Math.abs(v.currentTime-v.duration*.5)<.08}",timeout=15000)
   page.locator('#restart').click();page.wait_for_function("()=>{let v=document.querySelector('#cinematic-film');return !v.hidden&&v.currentTime<.08}",timeout=15000)
   page.set_viewport_size({'width':390,'height':844});page.wait_for_function("()=>{let v=document.querySelector('#cinematic-film');return !v.hidden&&v.currentSrc.endsWith('/tall.webm')}",timeout=15000)
   page.locator('#shop-nav').click();page.wait_for_function("()=>{let v=document.querySelector('#cinematic-film');return !v.hidden&&v.currentTime>11.4}",timeout=15000);expect(page.locator('#info')).to_be_visible()
   page.locator('#settings').click();page.locator('#presentation').select_option('live');page.locator('#close-settings').click();expect(page.locator('#cinematic-film')).to_be_hidden();assert page.locator('#scene').evaluate("e=>e.style.visibility==='visible'")
   page.locator('#settings').click();page.locator('#presentation').select_option('film');page.locator('#close-settings').click();page.wait_for_function("!document.querySelector('#cinematic-film').hidden",timeout=15000)
   page.evaluate("projects.ocean.media.portrait='media/missing.webm';mount('ocean')");page.wait_for_function("()=>document.querySelector('#status').textContent.includes('Cinematic media unavailable')",timeout=15000);expect(page.locator('#cinematic-film')).to_be_hidden();assert page.locator('#scene').evaluate("e=>e.style.visibility==='visible'");assert not errors,errors
   print(json.dumps({'status':'pass','scope':'actual media decode, seek, replay, orientation, finale, renderer preference and missing-file fallback','webgl':not page.locator('#fallback').is_visible()}));b.close()
 finally:server.shutdown();server.server_close()
