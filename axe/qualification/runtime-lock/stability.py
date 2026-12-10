"""P6 real-browser lifecycle and retained-resource stability; not a timed playback benchmark."""
import hashlib,json,os,re,shutil,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
from materialize import check_frozen,extract_originals,materialize

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
OUT=Path('/tmp/axe-lock-stability');OUT.mkdir(exist_ok=True)
RUNNER=os.environ['AXE_STABILITY_RUNNER'];assert RUNNER in ('A','B')
REPORT={'schema':1,'sourceCommit':os.environ['GITHUB_SHA'],'runner':RUNNER,'modes':{},'releaseApproved':False,
 'thresholds':{'candidateExtraRetainedHeapBytes':2097152,'candidateExtraRetainedNodes':10,'candidateExtraRetainedListeners':10,'cyclesAfterWarmup':8},
 'limitations':'Software Chromium CI, CDP after GC outside timed acceptance. Heap and DOM counts are retained-resource indicators, not OS/GPU memory. PageTransitionEvent teardown is dispatched to exercise the actual pagehide handler; page is then closed.'}
def save():
 (OUT/'stability.json').write_text(json.dumps(REPORT,indent=2)+'\n')
def actual_mp4(page,role,orient):
 page.wait_for_function("(suffix)=>{const v=document.querySelector('#cinematic-film');return !v.hidden&&v.currentSrc.endsWith(suffix)}",arg=f'/{role}-{orient}.mp4',timeout=20000)
def progress(page,expected):
 page.wait_for_function("(p)=>+document.querySelector('#progress').value===p&&document.querySelector('#percent').value===Math.round(p/10)+'%'",arg=expected,timeout=10000)
def mount_film(page,role):
 result=page.evaluate("""role=>{const old=engine;projects.ocean={...projects.ocean,id:'test-ocean-'+role+'-film',media:{schema:1,approved:true,duration:11.6,frameRate:12,frameCount:140,landscape:'media/'+role+'-landscape.mp4',portrait:'media/'+role+'-portrait.mp4'}};if(!axeExperiences.projects.has(projects.ocean.id))axeExperiences.register('storefront',projects.ocean);mount('ocean');return {disposed:old.disposed,oldFrame:old.frame,oldListeners:old.listeners.size,activeListeners:engine.listeners.size}}""",role)
 assert result=={'disposed':True,'oldFrame':None,'oldListeners':0,'activeListeners':1},result
def snapshot(page,cdp):
 page.wait_for_timeout(180)
 cdp.send('HeapProfiler.collectGarbage');cdp.send('HeapProfiler.collectGarbage')
 heap=cdp.send('Runtime.getHeapUsage');counts=cdp.send('Memory.getDOMCounters')
 obj=cdp.send('Runtime.evaluate',{'expression':"document.querySelector('#cinematic-film')",'objectGroup':'axe-stability-listeners'})['result']['objectId']
 try:
  listeners=cdp.send('DOMDebugger.getEventListeners',{'objectId':obj})['listeners']
  types=sorted(l['type'] for l in listeners)
 finally:cdp.send('Runtime.releaseObjectGroup',{'objectGroup':'axe-stability-listeners'})
 state=page.evaluate("()=>({engineListeners:engine.listeners.size,engineFrame:engine.frame,playing:engine.state.playing,visible:cinematic.visible,playPending:cinematic.playPending})")
 return {'usedHeapBytes':heap['usedSize'],'nodes':counts['nodes'],'documents':counts['documents'],'jsEventListeners':counts['jsEventListeners'],'videoListenerTypes':types,'state':state}
def cycle(page,role,cycle_no):
 orient='landscape' if cycle_no%2==0 else 'portrait'
 other='portrait' if orient=='landscape' else 'landscape'
 view=lambda o: {'width':960,'height':540} if o=='landscape' else {'width':390,'height':844}
 page.set_viewport_size(view(orient));mount_film(page,role);actual_mp4(page,role,orient);progress(page,0)
 page.locator('#play').click();page.wait_for_function("()=>{const v=document.querySelector('#cinematic-film');return engine.state.playing&&!v.paused&&v.currentTime>.65}",timeout=15000)
 page.locator('#play').click();page.wait_for_function("()=>!engine.state.playing&&document.querySelector('#cinematic-film').paused",timeout=15000)
 page.locator('#progress').fill('500');progress(page,500);page.wait_for_function("()=>{const v=document.querySelector('#cinematic-film');return !v.hidden&&Math.abs(v.currentTime-v.duration*.5)<.08}",timeout=15000)
 scroll=page.evaluate("()=>{const range=document.documentElement.scrollHeight-innerHeight;const y=Math.round(range*.25);window.scrollTo(0,y);return {range,y}}")
 assert scroll['range']>0,scroll
 page.wait_for_function("(p)=>!engine.state.playing&&Math.abs(engine.state.progress-p)<.02&&Math.abs(+document.querySelector('#progress').value-p*1000)<20",arg=scroll['y']/scroll['range'],timeout=10000)
 page.set_viewport_size(view(other));actual_mp4(page,role,other)
 page.locator('#play').click();page.wait_for_function("()=>engine.state.playing&&!document.querySelector('#cinematic-film').paused",timeout=15000)
 page.emulate_media(reduced_motion='reduce');page.wait_for_function("()=>document.querySelector('#play').disabled&&!engine.state.playing&&document.querySelector('#cinematic-film').paused",timeout=10000)
 page.emulate_media(reduced_motion='no-preference');page.wait_for_function("()=>!document.querySelector('#play').disabled",timeout=10000)
 page.locator('#shop-nav').click();progress(page,1000);page.wait_for_function("()=>!document.querySelector('#info').hidden&&document.querySelector('#cinematic-film').currentTime>11.4",timeout=15000)
 page.locator('#restart').click();progress(page,0);actual_mp4(page,role,other)
 page.locator('#settings').click();page.locator('#presentation').select_option('live');page.locator('#close-settings').click()
 page.wait_for_function("()=>document.querySelector('#cinematic-film').hidden&&document.querySelector('#scene').style.visibility==='visible'",timeout=10000)
 page.locator('#settings').click();page.locator('#presentation').select_option('film');page.locator('#close-settings').click();actual_mp4(page,role,other)
 # Identical quiescent end state for retained-resource comparisons.
 page.set_viewport_size(view('landscape'));mount_film(page,'dry');actual_mp4(page,'dry','landscape');progress(page,0)
 page.wait_for_function("()=>!cinematic.playPending&&!engine.state.playing&&engine.frame===null",timeout=10000)
 return {'cycle':cycle_no,'film':role,'orientation':orient,'manualScroll':True,'seek':True,'pause':True,'reducedMotion':True,'orientationSwitch':True,'finaleAndReset':True,'sourceFallback':True}
def teardown(page,cdp):
 page.set_viewport_size({'width':390,'height':844})
 page.evaluate("""()=>{projects.ocean={...projects.ocean,id:'test-ocean-missing',media:{...projects.ocean.media,portrait:'media/missing.mp4'}};axeExperiences.register('storefront',projects.ocean);mount('ocean')}""")
 page.wait_for_function("()=>document.querySelector('#status').textContent.includes('Cinematic media unavailable')&&document.querySelector('#cinematic-film').hidden",timeout=20000)
 page.set_viewport_size({'width':960,'height':540});mount_film(page,'dry');actual_mp4(page,'dry','landscape')
 page.locator('#play').click();page.wait_for_function("()=>engine.state.playing",timeout=10000)
 persisted=page.evaluate("""()=>{dispatchEvent(new PageTransitionEvent('pagehide',{persisted:true}));return {playing:engine.state.playing,disposed:engine.disposed,frame:engine.frame}}""")
 assert persisted=={'playing':False,'disposed':False,'frame':None},persisted
 page.locator('#play').click();page.wait_for_function("()=>engine.state.playing",timeout=10000)
 result=page.evaluate("""()=>{dispatchEvent(new PageTransitionEvent('pagehide',{persisted:false}));const v=document.querySelector('#cinematic-film');return {engineDisposed:engine.disposed,frame:engine.frame,engineListeners:engine.listeners.size,cinematicDisposed:cinematic.disposed,latest:cinematic.latest,playPending:cinematic.playPending,paused:v.paused,source:v.hasAttribute('src'),rendererDisposed:!renderer||renderer.disposed,rendererLatest:renderer?.latest??null}}""")
 assert result=={'engineDisposed':True,'frame':None,'engineListeners':0,'cinematicDisposed':True,'latest':None,'playPending':False,'paused':True,'source':False,'rendererDisposed':True,'rendererLatest':None},result
 after=snapshot(page,cdp)
 assert not any(t in after['videoListenerTypes'] for t in ['loadedmetadata','loadeddata','seeked','playing','waiting','error']),after
 return {'missingMediaFallback':True,'persistedPagehide':persisted,'nonPersistedPagehide':result,'postTeardown':after}

save()
check_frozen(ROOT)
with tempfile.TemporaryDirectory(prefix='axe-stability-input-') as td:
 temp=Path(td);assets={}
 for role in ('dry','edge'):assets[role]=extract_originals(HERE/'originals',temp/role,role)
 REPORT['assets']=assets;save()
 with sync_playwright() as pw:
  for mode in (('baseline','dom-coalesced') if RUNNER=='A' else ('dom-coalesced','baseline')):
   site=temp/('site-'+mode);row={'runtime':materialize(ROOT,site,mode),'cycles':[],'samples':[],'passed':False};REPORT['modes'][mode]=row;save()
   (site/'package.json').write_text('{"type":"module"}');(site/'media').mkdir()
   for role in assets:
    for orient in ('landscape','portrait'):shutil.copyfile(temp/role/(orient+'.mp4'),site/'media'/f'{role}-{orient}.mp4')
   server=subprocess.Popen(['node',str(site/'server.js')],env={**os.environ,'PORT':'0'},stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
   browser=None
   try:
    port=int(re.search(r'http://127\.0\.0\.1:(\d+)',server.stdout.readline()).group(1))
    browser=pw.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    row['chromiumVersion']=browser.version
    page=browser.new_page(viewport={'width':960,'height':540});errors=[];page.on('pageerror',lambda err:errors.append(str(err)));page.goto(f'http://127.0.0.1:{port}/index.html')
    page.locator('#title').wait_for()
    cdp=page.context.new_cdp_session(page)
    for i in range(10):
     role='dry' if (i%2==0)==(RUNNER=='A') else 'edge'
     result=cycle(page,role,i);row['cycles'].append(result)
     if i>=1:row['samples'].append(snapshot(page,cdp))
     save();print('AXE_STABILITY_CYCLE',json.dumps({'mode':mode,**result}),flush=True)
    first=row['samples'][0];last=row['samples'][-1]
    assert len(row['samples'])==9 and all(s['videoListenerTypes']==first['videoListenerTypes'] and s['state']['engineListeners']==1 and s['state']['engineFrame'] is None and not s['state']['playing'] and not s['state']['playPending'] for s in row['samples']),row['samples']
    row['retainedGrowth']={k:last[k]-first[k] for k in ('usedHeapBytes','nodes','documents','jsEventListeners')}
    row['peakRetainedGrowth']={k:max(x[k] for x in row['samples'])-first[k] for k in ('usedHeapBytes','nodes','documents','jsEventListeners')}
    row['teardown']=teardown(page,cdp);assert not errors,errors
    cdp.detach();page.close();row['passed']=True
   except Exception as e:
    row['error']=repr(e)
    if 'page' in locals():
     try:row['failureState']=page.evaluate("()=>({progress:document.querySelector('#progress')?.value,status:document.querySelector('#status')?.textContent,video:document.querySelector('#cinematic-film')?.currentSrc,playing:engine?.state?.playing})")
     except Exception:pass
   finally:
    if browser:browser.close()
    server.terminate();server.wait(timeout=10)
    save();print('AXE_STABILITY_MODE',json.dumps(row),flush=True)
check_frozen(ROOT)
base=REPORT['modes']['baseline'];candidate=REPORT['modes']['dom-coalesced'];gates={'bothFunctional':base['passed'] and candidate['passed']}
if gates['bothFunctional']:
 b=base['peakRetainedGrowth'];c=candidate['peakRetainedGrowth']
 gates.update({'heapNonRegression':c['usedHeapBytes']<=max(0,b['usedHeapBytes'])+2097152,'nodesNonRegression':c['nodes']<=max(0,b['nodes'])+10,'listenersNonRegression':c['jsEventListeners']<=max(0,b['jsEventListeners'])+10,'documentsNonRegression':c['documents']<=max(0,b['documents'])})
REPORT['gates']=gates;REPORT['runnerTargetMet']=all(gates.values());save();print('AXE_STABILITY_GATES',json.dumps(gates),flush=True)
if not REPORT['runnerTargetMet']:raise SystemExit('Stability qualification gate failure')
