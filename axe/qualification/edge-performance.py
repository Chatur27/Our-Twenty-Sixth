"""Bounded paired diagnosis on immutable films. Does not modify runtime or approve release."""
import hashlib,json,os,platform,re,shutil,statistics,subprocess,tempfile,time
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path('/tmp/axe-ab');out=Path('/tmp/axe-perf-paired');out.mkdir(exist_ok=True)
repo=Path(__file__).resolve().parents[1]
assets={
 'dry':{'commit':'156ce63ceaaeda256815f6a5fb42bb2d27c3a54f','run':46930010745,'sha':{'landscape':'7cf78b14478531245a4720cba52b09ff13f543eed0f1ec8019ac52b0c06306ec','portrait':'9abab9812fcb8bd7f3409566db49634890439132e8260736a54df28ddcad1ffa'}},
 'edge':{'commit':'4dfc1001a3f321d1aeb31e9c736dbbdfa6a1a650','run':46947520449,'sha':{'landscape':'880fef3c7640f35cdfc3e36fa01ae69741e1a635557f32f7ae3baf237f251a20','portrait':'4a83ccd4c5750abec52f5f80d3d5b397c530fddb1a714bc73a3369c1b990125a'}}
}
runner=os.environ['AXE_PAIR_RUNNER']
order=['dry','edge','edge','dry','dry','edge'] if runner=='A' else ['edge','dry','dry','edge','edge','dry']
report={'schema':1,'sourceCommit':os.environ['GITHUB_SHA'],'runner':runner,'platform':platform.platform(),'cpu':Path('/proc/cpuinfo').read_text().split('model name',1)[-1].splitlines()[0],'logicalCpu':os.cpu_count(),'order':order,'assets':assets,'trials':[],'nativeControls':[],'releaseApproved':False,'limitations':'Software CI only; independent runners may differ. Native controls use the same server/browser build but no AXE UI and measure complete playback including startup. They are diagnostic, not directly equivalent to the integration acceptance window. Callback cadence is not GPU FPS.'}
def save():
 (out/'paired.json').write_text(json.dumps(report,indent=2)+'\n')
def load():
 return list(os.getloadavg())
for label,a in assets.items():
 m=json.loads((root/label/'film-evidence.json').read_text())
 assert m['commit']==a['commit'] and m['approved'] is False and len(m['films'])==2
 a['media']={}
 for orient,sha in a['sha'].items():
  f=root/label/(orient+'.mp4');item=next(i for i in m['films'] if i['file']==f.name)
  assert item['approved'] is False and item['sha256']==sha and item['frames']==140 and item['fps']==12 and item['bytes']==f.stat().st_size
  with f.open('rb') as fp:assert hashlib.file_digest(fp,'sha256').hexdigest()==sha
  a['media'][orient]=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=codec_name,profile,level,width,height,pix_fmt,avg_frame_rate,bit_rate,has_b_frames,nb_frames:format=size,duration,bit_rate','-of','json',str(f)]))
  # Verify full decode and log offline decoding speed as supporting evidence only.
  start=time.monotonic();subprocess.run(['ffmpeg','-v','error','-xerror','-threads','1','-i',str(f),'-f','null','-'],check=True);a['media'][orient]['singleThreadDecodeWallSeconds']=round(time.monotonic()-start,4)
save()
for i,label in enumerate(order):
 path=out/f'{i+1}-{label}.json';env={**os.environ,'AXE_RENDERED_MEDIA_DIR':str(root/label),'AXE_RENDERED_COMMIT':assets[label]['commit'],'AXE_MEDIA_QA_REPORT':str(path),'AXE_FULL_PLAYBACK':'1'}
 entry={'trial':i+1,'asset':label,'loadBefore':load(),'orientations':[]}
 try:
  p=subprocess.run(['python','axe/tests/cinematic_browser.py'],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=190)
  (out/f'{i+1}-{label}.log').write_text(p.stdout);entry['returncode']=p.returncode
  if p.returncode==0 and path.exists():
   r=json.loads(path.read_text());assert r['artifactCommit']==assets[label]['commit'] and len(r['fullPlayback'])==2
   for q in r['fullPlayback']:
    entry['orientations'].append({'orientation':'landscape' if q['viewport'][0]>q['viewport'][1] else 'portrait','frames':q['totalFrameCounterDelta'],'dropped':q['droppedDelta'],'dropPercent':q['droppedPercent'],'p95Ms':q['diagnostics']['modes']['film']['cadence']['p95Ms'],'completed':q['completed']})
 except subprocess.TimeoutExpired:
  entry['returncode']=124
 entry['loadAfter']=load();report['trials'].append(entry);save();print('AXE_PAIRED_TRIAL',json.dumps(entry),flush=True)
# Independent native-video diagnostic controls using the same loopback range server.
with tempfile.TemporaryDirectory(prefix='axe-native-') as td:
 p=Path(td);shutil.copy(repo/'server.js',p/'server.js');(p/'package.json').write_text('{"type":"module"}')
 (p/'index.html').write_text('<!doctype html><meta charset=utf-8><style>body{margin:0;background:#000}video{width:100vw;height:100vh;object-fit:contain}</style><video muted playsinline preload="auto"></video>')
 for label in assets:
  for orient in assets[label]['sha']:shutil.copyfile(root/label/(orient+'.mp4'),p/(label+'-'+orient+'.mp4'))
 server=subprocess.Popen(['node',str(p/'server.js')],env={**os.environ,'PORT':'0'},stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
 try:
  port=int(re.search(r'http://127\.0\.0\.1:(\d+)',server.stdout.readline()).group(1))
  with sync_playwright() as pw:
   for label in (['dry','edge'] if runner=='A' else ['edge','dry']):
    for orient,w,h in [('landscape',960,540),('portrait',390,844)]:
     q={'asset':label,'orientation':orient,'loadBefore':load()}
     b=pw.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
     try:
      report['chromiumVersion']=b.version
      page=b.new_page(viewport={'width':w,'height':h});page.goto(f'http://127.0.0.1:{port}/index.html')
      page.evaluate("(src)=>{document.querySelector('video').src=src}",label+'-'+orient+'.mp4')
      page.wait_for_function("()=>document.querySelector('video').readyState>=3",timeout=20000)
      before=page.evaluate("()=>{let q=document.querySelector('video').getVideoPlaybackQuality();return {total:q.totalVideoFrames,dropped:q.droppedVideoFrames}}")
      page.evaluate("()=>document.querySelector('video').play()")
      page.wait_for_function("()=>document.querySelector('video').ended",timeout=35000)
      after=page.evaluate("()=>{let q=document.querySelector('video').getVideoPlaybackQuality();return {total:q.totalVideoFrames,dropped:q.droppedVideoFrames}}")
      frames=after['total']-before['total'];drops=after['dropped']-before['dropped'];assert frames>0 and drops>=0
      q.update({'completed':True,'frames':frames,'dropped':drops,'dropPercent':100*drops/frames})
     except Exception as e:q.update({'completed':False,'error':str(e)})
     finally:b.close()
     q['loadAfter']=load();report['nativeControls'].append(q);save();print('AXE_NATIVE_CONTROL',json.dumps(q),flush=True)
 finally:server.terminate();server.wait(timeout=10)
summary={}
for label in assets:
 summary[label]={}
 for orient in ('landscape','portrait'):
  rows=[q for t in report['trials'] if t['asset']==label for q in t['orientations'] if q['orientation']==orient];frames=sum(q['frames'] for q in rows);drops=sum(q['dropped'] for q in rows);rates=[q['dropPercent'] for q in rows]
  summary[label][orient]={'trials':len(rows),'frames':frames,'drops':drops,'aggregateDropPercent':100*drops/frames if frames else None,'medianDropPercent':statistics.median(rates) if rates else None,'worstDropPercent':max(rates) if rates else None,'allTrialsAtOrBelowOnePercent':len(rows)==3 and all(q['completed'] and q['dropPercent']<=1 for q in rows)}
report['summary']=summary;report['softwareTargetMet']=all(summary['edge'][o]['allTrialsAtOrBelowOnePercent'] for o in ('landscape','portrait'));save();print('AXE_PAIRED_SUMMARY',json.dumps(summary),flush=True);print('AXE_EDGE_TARGET',report['softwareTargetMet'],flush=True)
if any(t['returncode']!=0 or len(t['orientations'])!=2 for t in report['trials']) or not all(q['completed'] for q in report['nativeControls']):raise SystemExit('Functional diagnostic failure')
