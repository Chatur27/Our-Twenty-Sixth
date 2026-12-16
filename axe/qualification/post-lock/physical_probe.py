"""P8 desktop pilot, derived from the frozen harness without editing it."""
import argparse
import datetime
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCK = HERE.parent / "runtime-lock"
sys.path.insert(0, str(LOCK))
from materialize import check_frozen, extract_originals, materialize, sha

EXPECTED = {
    "baseline": "842b3fac104833a488e1558296869948ad8f64602df120b2a6deab4f781838b2",
    "dom-coalesced": "38c8a3d0997ee29b0addb51e20a126d17d83a7b67257ca6191473bf6c15ee1ac",
}

def once(source, old, new):
    if source.count(old) != 1:
        raise ValueError("Frozen harness anchor missing or ambiguous")
    return source.replace(old, new, 1)

def derive(source):
    source = once(source,
        "args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'];opts={'args':args};custom=os.environ.get('CHROMIUM_PATH');",
        "opts={'headless':False,'channel':os.environ['AXE_BROWSER_CHANNEL']};custom=None;")
    source = once(source, "b=pw.chromium.launch(**opts);page=b.new_page",
        "b=pw.chromium.launch(**opts);cdp=b.new_browser_cdp_session();gpu=cdp.send('SystemInfo.getInfo')['gpu'];hardware={'browserVersion':b.version,'devices':[{k:d.get(k) for k in ('vendorId','deviceId','vendorString','deviceString','driverVersion')} for d in gpu.get('devices',[])],'featureStatus':gpu.get('featureStatus',{}),'glRenderer':gpu.get('auxAttributes',{}).get('glRenderer','')};cdp.detach();page=b.new_page")
    source = once(source, "result={'status':'pass'", "result={'hardware':hardware,'status':'pass'")
    compile(source, "physical_browser.py", "exec")
    return source

def assess(report, mode):
    if report['status'] != 'pass' or not report['webgl']:
        raise ValueError("Browser function/WebGL gate failed")
    h = report['hardware']
    renderer = h['glRenderer'].lower()
    feature = h['featureStatus'].get('webgl', '').lower()
    hardware_candidate = bool(renderer and h['devices'] and feature.startswith('enabled')
        and not any(s in renderer for s in ('swiftshader','llvmpipe','software','basic render','warp','lavapipe')))
    rows = report['fullPlayback']
    if len(rows) != 2 or {tuple(row['viewport']) for row in rows} != {(960,540),(390,844)}:
        raise ValueError("Missing or repeated orientations")
    measurements = []
    for row in rows:
        frames, drops = row['totalFrameCounterDelta'], row['droppedDelta']
        p95 = row['diagnostics']['modes']['film']['cadence']['p95Ms']
        if not row['completed'] or not 0 <= drops <= frames or frames <= 0 or not isinstance(p95,(int,float)) or not 0 < p95 < float('inf'):
            raise ValueError("Incomplete or invalid playback")
        landscape = row['viewport'][0] > row['viewport'][1]
        rate = 100*drops/frames
        measurements.append({'orientation':'landscape' if landscape else 'portrait',
            'frames':frames,'drops':drops,'droppedPercent':rate,'p95Ms':p95,
            'p95Gate':p95 <= (25 if landscape else 50),'dropGate':rate <= 1})
    return hardware_candidate, measurements

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--browser', choices=('chrome','msedge'), default='msedge')
    ap.add_argument('--device-label', required=True, help='Non-identifying model/CPU label')
    ap.add_argument('--output', type=Path, required=True, help='New evidence directory outside source')
    ap.add_argument('--preflight-only', action='store_true')
    args = ap.parse_args()
    output = args.output.resolve()
    if output.is_relative_to(ROOT) or output.exists():
        ap.error('Output must be a new directory outside axe source')
    output.mkdir(parents=True)
    evidence = {'schema':1,'phase':'P8','scope':'desktop pilot, portrait viewport is NOT a physical phone',
        'startedUtc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'deviceLabel':args.device_label,'host':{'os':platform.system(),'release':platform.release(),
        'machine':platform.machine(),'cpu':platform.processor(),'logicalCpus':os.cpu_count()},
        'browserChannel':args.browser,'preflightOnly':args.preflight_only,'releaseApproved':False,
        'physicalAttestationRequired':True,'physicalMobileRequired':True,'trials':[]}
    summary = output/'summary.json'
    def save():
        summary.write_text(json.dumps(evidence,indent=2)+'\n',encoding='utf-8')
    try:
        check_frozen(ROOT)
        with tempfile.TemporaryDirectory(prefix='axe-p8-') as td:
            tmp = Path(td)
            evidence['assets'] = {role:extract_originals(LOCK/'originals',tmp/role,role) for role in ('dry','edge')}
            runtime = {}
            for mode in EXPECTED:
                runtime[mode]=materialize(ROOT,tmp/mode,mode)
                if runtime[mode]['servedIndexSha256'] != EXPECTED[mode]:
                    raise ValueError('Locked served SHA mismatch')
                derived = derive((tmp/mode/'tests/cinematic_browser.py').read_text(encoding='utf-8'))
                path = tmp/mode/'tests/physical_browser.py'
                path.write_bytes(derived.encode('utf-8'))
                runtime[mode]['derivedHarnessSha256'] = sha(path.read_bytes())
            evidence['runtime'] = runtime
            evidence['status'] = 'PREFLIGHT_PASS_NO_HARDWARE_MEASURED'
            save()
            if args.preflight_only:
                return 0
            for round_no in range(1,4):
                modes = list(EXPECTED) if round_no % 2 else list(reversed(EXPECTED))
                for role in ('dry','edge'):
                    for mode in modes:
                        name=f'{round_no}-{role}-{mode}'
                        reportfile=output/(name+'.json')
                        env={**os.environ,'AXE_BROWSER_CHANNEL':args.browser,'AXE_RENDERED_MEDIA_DIR':str(tmp/role),
                            'AXE_RENDERED_COMMIT':evidence['assets'][role]['commit'],'AXE_FULL_PLAYBACK':'1',
                            'AXE_MEDIA_QA_REPORT':str(reportfile)}
                        trial={'round':round_no,'asset':role,'mode':mode,'report':reportfile.name}
                        try:
                            result=subprocess.run([sys.executable,str(tmp/mode/'tests/physical_browser.py')],
                                env=env,capture_output=True,text=True,timeout=240)
                            (output/(name+'.log')).write_text(result.stdout+'\n'+result.stderr,encoding='utf-8')
                            trial['returncode']=result.returncode
                            if result.returncode: raise ValueError('Browser test exit nonzero')
                            report=json.loads(reportfile.read_text(encoding='utf-8'))
                            trial['hardwareCandidate'],trial['measurements']=assess(report,mode)
                            trial['reportSha256']=sha(reportfile.read_bytes())
                            trial['passed']=trial['hardwareCandidate'] and (mode=='baseline' or all(
                                m['p95Gate'] and (role!='edge' or m['dropGate']) for m in trial['measurements']))
                        except Exception as exc:
                            trial['passed']=False
                            trial['error']=str(exc)
                        evidence['trials'].append(trial)
                        evidence['status']='DESKTOP_PILOT_IN_PROGRESS'
                        save()
            check_frozen(ROOT)
            passed=len(evidence['trials'])==12 and all(t['passed'] for t in evidence['trials'])
            evidence['status']='DESKTOP_PILOT_GATES_PASS_ATTESTATION_AND_MOBILE_PENDING' if passed else 'DESKTOP_PILOT_FAILED'
            return 0 if passed else 1
    except Exception as exc:
        evidence['status']='FAILED'
        evidence['error']=str(exc)
        raise
    finally:
        save()
        print(summary)

if __name__ == '__main__':
    sys.exit(main())
