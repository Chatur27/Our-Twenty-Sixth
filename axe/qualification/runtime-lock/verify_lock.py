"""Offline verification of preserved P5/P6 evidence before final runtime lock."""
import hashlib,json,zipfile
from pathlib import Path
from collections import Counter
HERE=Path(__file__).resolve().parent
CANDIDATE='38c8a3d0997ee29b0addb51e20a126d17d83a7b67257ca6191473bf6c15ee1ac'
BASELINE='842b3fac104833a488e1558296869948ad8f64602df120b2a6deab4f781838b2'
HASHES={
 'P5-A':'47c6f04676883a6d534ac2dd195fb127200eaa59a4b59793098c183d176b08f7',
 'P5-B':'4f86cc69813314e2d2456df40d54d7dc9293e5be6265ce21ec3e0db56f1933af',
 'P6-A':'42d8bbfce8199c4a03fefcf9547bfc72dd6b6645c3296626808b80835edfe43e',
 'P6-B':'216827896e178ae3c0b691aea077c5484b039771939afc8e8c9fd2d902617a8e'}
ASSETS={
 'dry':('5de573f5c63ca16c95711b45d3f2d939c0aacfd49b7cde4ca193b4c5ec14036e','7cf78b14478531245a4720cba52b09ff13f543eed0f1ec8019ac52b0c06306ec','9abab9812fcb8bd7f3409566db49634890439132e8260736a54df28ddcad1ffa'),
 'edge':('218e7ce6ddde6e5646dee36cf2aee1be2161bcca3cb3ddaa9fd6fb8b83a2c42c','880fef3c7640f35cdfc3e36fa01ae69741e1a635557f32f7ae3baf237f251a20','4a83ccd4c5750abec52f5f80d3d5b397c530fddb1a714bc73a3369c1b990125a')}
def read(stage,runner,filename,folder):
 path=folder/f'{stage.lower()}-run-{runner}.zip'
 assert hashlib.sha256(path.read_bytes()).hexdigest()==HASHES[stage+'-'+runner]
 with zipfile.ZipFile(path) as z: return json.loads(z.read(filename))
def verify(folder=HERE/'evidence'):
 result={}
 for r in 'AB':
  p=read('P5',r,'paired.json',folder);s=read('P6',r,'stability.json',folder)
  assert p['runner']==s['runner']==r
  assert p['sourceCommit']=='d0f3789cf597b4de49e97ddee10e56e2486a32b1'
  assert s['sourceCommit']=='0461aef7d7973aa0e762046d24b20af4ee0b7994'
  for x in (p,s): assert x['runnerTargetMet'] is True and all(x['gates'].values()) and x['releaseApproved'] is False
  for role,(archive,land,port) in ASSETS.items():
   assert p['assets'][role]['sha']=={'landscape':land,'portrait':port}
   assert [s['assets'][role][k] for k in ('archiveSha256','landscapeSha256','portraitSha256')]==[archive,land,port]
  rows={'baseline':[],'dom-coalesced':[]}
  assert len(p['trials'])==12
  for t in p['trials']:
   mode=t['mode'];assert t['returncode']==0
   assert t['runtime']['servedIndexSha256']==(CANDIDATE if mode=='dom-coalesced' else BASELINE)
   assert t['runtime']['harnessBlob']=='844507c238889116a903c12d7b0bc813d3de6209'
   assert {q['orientation'] for q in t['orientations']}=={'landscape','portrait'} and len(t['orientations'])==2
   for q in t['orientations']:
    assert q['completed'] and q['frames']>0 and 0<=q['dropped']<=q['frames']
    assert abs(q['dropPercent']-100*q['dropped']/q['frames'])<1e-8
    if mode=='dom-coalesced':
     assert q['p95Ms']<=(25 if q['orientation']=='landscape' else 50)
     if t['asset']=='edge': assert q['dropPercent']<=1
    rows[mode].append((t['asset'],q))
  counts={}
  for mode,v in rows.items():
   assert Counter((a,q['orientation']) for a,q in v)==Counter({(a,o):3 for a in ASSETS for o in ('landscape','portrait')})
   counts[mode]={'frames':sum(q['frames'] for a,q in v),'drops':sum(q['dropped'] for a,q in v),'trials':len(v),'edgeTrials':sum(a=='edge' for a,q in v),'maxLandscapeP95':max(q['p95Ms'] for a,q in v if q['orientation']=='landscape'),'maxPortraitP95':max(q['p95Ms'] for a,q in v if q['orientation']=='portrait')}
  native=p['nativeControls'];assert len(native)==4 and all(n['completed'] and n['frames']>0 and n['dropped']==0 for n in native)
  assert {(n['asset'],n['orientation']) for n in native}=={(a,o) for a in ASSETS for o in ('landscape','portrait')}
  st={}
  for mode,m in s['modes'].items():
   assert m['passed'] and len(m['cycles'])==10 and len(m['samples'])==9
   assert m['runtime']['servedIndexSha256']==(CANDIDATE if mode=='dom-coalesced' else BASELINE)
   assert Counter(c['film'] for c in m['cycles'])=={'dry':5,'edge':5}
   assert all(all(c[k] is True for k in ('manualScroll','seek','pause','reducedMotion','orientationSwitch','finaleAndReset','sourceFallback')) for c in m['cycles'])
   first=m['samples'][0];last=m['samples'][-1]
   for x in m['samples']:
    assert x['videoListenerTypes']==first['videoListenerTypes'] and x['state']['engineListeners']==1 and x['state']['engineFrame'] is None and not x['state']['playing'] and not x['state']['playPending']
   peak={k:max(x[k] for x in m['samples'])-first[k] for k in ('usedHeapBytes','nodes','documents','jsEventListeners')}
   assert peak==m['peakRetainedGrowth']
   assert {k:last[k]-first[k] for k in peak}==m['retainedGrowth']
   t=m['teardown'];assert t['missingMediaFallback'] and t['persistedPagehide']=={'playing':False,'disposed':False,'frame':None}
   assert t['nonPersistedPagehide']=={'engineDisposed':True,'frame':None,'engineListeners':0,'cinematicDisposed':True,'latest':None,'playPending':False,'paused':True,'source':False,'rendererDisposed':True,'rendererLatest':None}
   assert not t['postTeardown']['videoListenerTypes']
   st[mode]=peak
  assert set(st)=={'baseline','dom-coalesced'}
  b,c=st['baseline'],st['dom-coalesced']
  assert c['usedHeapBytes']<=max(0,b['usedHeapBytes'])+2097152
  for k in ('nodes','jsEventListeners'): assert c[k]<=max(0,b[k])+10
  assert c['documents']<=max(0,b['documents'])
  result[r]={'P5':counts,'nativeFrames':sum(n['frames'] for n in native),'P6':st,'cycles':sum(len(m['cycles']) for m in s['modes'].values())}
 return result
if __name__=='__main__':
 print(json.dumps(verify(),indent=2))
