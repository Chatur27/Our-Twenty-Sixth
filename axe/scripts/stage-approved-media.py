"""Stage reviewed Full HD cinematic assets, never update a production project or approve a release.
Usage: python scripts/stage-approved-media.py ARTIFACT_DIR REVIEW.json STAGING_DIR --commit SHA
The independent signed-off review document is an explicit human attestation, not a cryptographic signature.
"""
import argparse, hashlib, json, math, re, shutil, subprocess, tempfile
from pathlib import Path
from fractions import Fraction

def gate(evidence,review,commit):
    if not re.fullmatch(r'[0-9a-f]{40}',commit):raise ValueError('Exact source commit required')
    if evidence.get('schema')!=1 or evidence.get('commit')!=commit or evidence.get('brand')!='TIDELINE' or evidence.get('approved') is not False:raise ValueError('Invalid internal evidence identity')
    if review.get('schema')!=1 or review.get('commit')!=commit or review.get('brand')!='TIDELINE':raise ValueError('Review does not match render source')
    if not all(review.get(k) is True for k in ('referenceVisualReview','fullMotionReview','assetReview')):raise ValueError('Independent visual, motion and asset approval required')
    if not all(isinstance(review.get(k),str) and review[k].strip() for k in ('reviewer','reviewedAt','evidence')):raise ValueError('Missing review attribution')
    films=evidence.get('films')
    if not isinstance(films,list) or len(films)!=2 or {x.get('file') for x in films}!={'landscape.mp4','portrait.mp4'}:raise ValueError('Exactly two expected films required')
    for f in films:
        w,h=(1920,1080) if f['file']=='landscape.mp4' else (1080,1920)
        if (f.get('width'),f.get('height'),f.get('fps'),f.get('frames'))!=(w,h,24,279):raise ValueError('Not Full HD 24fps canonical sequence')
        if f.get('approved') is not False or not isinstance(f.get('duration'),(float,int)) or not math.isfinite(f['duration']) or abs(f['duration']-11.6)>.2:raise ValueError('Invalid internal film evidence')
        if not re.fullmatch(r'[0-9a-f]{64}',str(f.get('sha256',''))) or review.get('sha256',{}).get(f['file'])!=f['sha256']:raise ValueError('Review not bound to exact bytes')
    return films

def verify_file(folder,f):
    p=folder/f['file']
    if not p.is_file() or p.is_symlink() or p.stat().st_size!=f.get('bytes'):raise ValueError('Film missing or size mismatch')
    with p.open('rb') as s:
        if hashlib.file_digest(s,'sha256').hexdigest()!=f['sha256']:raise ValueError('Film checksum mismatch')
    result=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=codec_name,width,height,nb_read_frames,avg_frame_rate:format=duration','-of','json',str(p)]))
    v=result['streams'][0]
    if (v['codec_name'],v['width'],v['height'],int(v['nb_read_frames']),Fraction(v['avg_frame_rate']))!=('h264',f['width'],f['height'],279,Fraction(24)) or abs(float(result['format']['duration'])-11.6)>.2:raise ValueError('Actual decoded media differs from approved evidence')
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(p),'-f','null','-'],check=True)
    return p

def stage(folder,review_path,dest,commit):
    if dest.exists():raise FileExistsError('Refusing to overwrite existing staging directory')
    evidence=json.loads((folder/'film-evidence.json').read_text());review=json.loads(review_path.read_text());films=gate(evidence,review,commit)
    verified=[(f,verify_file(folder,f)) for f in films]
    dest.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent,prefix='axe-media-') as temp:
        root=Path(temp)/'package';(root/'media').mkdir(parents=True)
        names={'landscape.mp4':'tideline-wide.mp4','portrait.mp4':'tideline-tall.mp4'}
        for f,p in verified:
            target=root/'media'/names[f['file']];shutil.copyfile(p,target)
            with target.open('rb') as s:
                if hashlib.file_digest(s,'sha256').hexdigest()!=f['sha256']:raise ValueError('Staged copy mismatch')
        (root/'media-descriptor.json').write_text(json.dumps({'schema':1,'approved':True,'duration':11.6,'frameRate':24,'frameCount':279,'landscape':'media/tideline-wide.mp4','portrait':'media/tideline-tall.mp4'},indent=2)+'\n')
        (root/'review.json').write_text(json.dumps(review,indent=2)+'\n');(root/'film-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
        root.rename(dest)
    print('Reviewed assets staged only; customer registry and release gate remain unchanged.')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('artifact',type=Path);p.add_argument('review',type=Path);p.add_argument('destination',type=Path);p.add_argument('--commit',required=True);a=p.parse_args();stage(a.artifact,a.review,a.destination,a.commit)
