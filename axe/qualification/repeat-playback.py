"""Matched same-runner measurement, not physical-device certification."""
import json,os,subprocess,platform,statistics
from pathlib import Path
root=Path('/tmp/axe-ab');out=Path('/tmp/axe-repeatability');out.mkdir(exist_ok=True)
commits={'control':'69edf77d3fd772821270bc43a25f307ced229ac1','hdr':'33555bb33c628eea65d88cba2cf1a4212d9040b0'}
expected={'control':46489808661,'hdr':46660843878}
meta={'schema':1,'sourceCommit':os.environ.get('GITHUB_SHA'),'platform':platform.platform(),'cpu':Path('/proc/cpuinfo').read_text().split('model name',1)[-1].splitlines()[0],'logicalCpu':os.cpu_count(),'runId':os.environ.get('GITHUB_RUN_ID'),'sourceRuns':expected,'order':['control','hdr','hdr','control','control','hdr'],'runs':[],'limitations':'Software CI only. Same runner and browser build; load may vary. Each trial uses a fresh browser and the existing full-playback QA harness.'}
for label in commits:
 m=json.loads((root/label/'film-evidence.json').read_text());assert m['commit']==commits[label] and m['approved'] is False
 meta[label+'FilmEvidence']=m
for i,label in enumerate(meta['order']):
 path=out/f'{i+1}-{label}.json'
 env={**os.environ,'AXE_RENDERED_MEDIA_DIR':str(root/label),'AXE_RENDERED_COMMIT':commits[label],'AXE_MEDIA_QA_REPORT':str(path),'AXE_FULL_PLAYBACK':'1'}
 p=subprocess.run(['python','axe/tests/cinematic_browser.py'],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=190)
 (out/f'{i+1}-{label}.log').write_text(p.stdout)
 entry={'trial':i+1,'asset':label,'returncode':p.returncode,'orientations':[]}
 if p.returncode==0 and path.exists():
  result=json.loads(path.read_text());assert result['artifactCommit']==commits[label]
  for q in result['fullPlayback']:
   entry['orientations'].append({'orientation':'landscape' if q['viewport'][0]>q['viewport'][1] else 'portrait','frames':q['totalFrameCounterDelta'],'dropped':q['droppedDelta'],'dropPercent':q['droppedPercent'],'p95Ms':q['diagnostics']['modes']['film']['cadence']['p95Ms'],'completed':q['completed']})
 meta['runs'].append(entry)
 print('AXE_REPEAT_TRIAL',json.dumps(entry),flush=True)
 (out/'repeatability.json').write_text(json.dumps(meta,indent=2)+'\n')
summary={}
for label in commits:
 summary[label]={}
 for orient in ('landscape','portrait'):
  rows=[q for r in meta['runs'] if r['asset']==label for q in r['orientations'] if q['orientation']==orient]
  rates=[q['dropPercent'] for q in rows];total=sum(q['frames'] for q in rows);drops=sum(q['dropped'] for q in rows)
  summary[label][orient]={'trials':len(rows),'drops':drops,'frames':total,'aggregateDropPercent':100*drops/total if total else None,'medianDropPercent':statistics.median(rates) if rates else None,'worstDropPercent':max(rates) if rates else None,'allTrialsAtOrBelowOnePercent':len(rows)==3 and all(q['completed'] and q['dropPercent']<=1 for q in rows)}
meta['summary']=summary
meta['softwareTargetMet']=all(summary['hdr'][o]['allTrialsAtOrBelowOnePercent'] for o in ('landscape','portrait'))
meta['releaseApproved']=False
(out/'repeatability.json').write_text(json.dumps(meta,indent=2)+'\n')
print('AXE_REPEAT_SUMMARY',json.dumps(summary),flush=True)
print('AXE_SOFTWARE_TARGET_MET',meta['softwareTargetMet'])
if any(r['returncode']!=0 for r in meta['runs']):raise SystemExit('Functional failure in one or more trials')
