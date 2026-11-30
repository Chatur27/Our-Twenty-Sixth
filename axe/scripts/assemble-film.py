"""Assemble independent render shards, reject gaps/overlaps, verify the decoded film.
Internal QA only: this script cannot grant media or release approval."""
import argparse, hashlib, json, math, shutil, subprocess, tempfile
from pathlib import Path

def collect(root, orientation, width, height, fps, duration):
    expected = round(duration*fps)+1
    frames = {}
    manifests = sorted(root.glob(orientation+'-*/render-manifest.json'))
    if not manifests:
        raise ValueError('No render manifests for '+orientation)
    for path in manifests:
        m = json.loads(path.read_text())
        if (m.get('schema'),m.get('film'),m.get('width'),m.get('height'),m.get('fps')) != (1,True,width,height,fps):
            raise ValueError('Incompatible render shard '+str(path))
        if abs(m['duration']-duration)>1e-6 or m['brand']!='TIDELINE':
            raise ValueError('Different timeline or brand')
        ids=m['frames']; times=m['times']
        if not ids or len(ids)!=len(times) or ids!=list(range(ids[0],ids[-1]+1)):
            raise ValueError('Noncontiguous shard')
        for i,t in zip(ids,times):
            if type(i) is not int or i<0 or i>=expected or i in frames:
                raise ValueError('Duplicate or invalid frame '+str(i))
            if not math.isfinite(t) or abs(t-duration*i/(expected-1))>1e-6:
                raise ValueError('Wrong frame timestamp')
            f=path.parent/f'frame_{i:05d}.png'
            if not f.is_file() or f.stat().st_size<33:
                raise ValueError('Missing frame '+str(f))
            with f.open('rb') as stream: header=stream.read(24)
            if header[:8]!=b'\x89PNG\r\n\x1a\n' or tuple(int.from_bytes(header[k:k+4],'big') for k in (16,20))!=(width,height):
                raise ValueError('Wrong PNG dimensions '+str(f))
            frames[i]=f
    if set(frames)!=set(range(expected)):
        raise ValueError('Incomplete sequence; missing '+str(sorted(set(range(expected))-set(frames))))
    return frames

def assemble(root,out,orientation,width,height,fps,duration):
    frames=collect(root,orientation,width,height,fps,duration)
    out.mkdir(parents=True,exist_ok=True)
    dest=out/(orientation+'.mp4')
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)
        for i,f in frames.items(): shutil.copyfile(f,p/f'frame_{i:05d}.png')
        subprocess.run(['ffmpeg','-v','error','-y','-framerate',str(fps),'-i',str(p/'frame_%05d.png'),'-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','19','-g',str(max(1,fps//2)),'-keyint_min',str(max(1,fps//2)),'-sc_threshold','0','-movflags','+faststart',str(dest)],check=True)
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=width,height,codec_name,nb_read_frames:format=duration','-of','json',str(dest)]))
    v=probe['streams'][0]; actual=float(probe['format']['duration'])
    if (v['width'],v['height'],v['codec_name'],int(v['nb_read_frames']))!=(width,height,'h264',len(frames)) or abs(actual-duration)>.20:
        raise ValueError('Film probe failed '+str(probe))
    # Decode every frame, not merely the metadata.
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(dest),'-f','null','-'],check=True)
    return {'file':dest.name,'width':width,'height':height,'fps':fps,'frames':len(frames),'duration':actual,'bytes':dest.stat().st_size,'sha256':hashlib.file_digest(dest.open('rb'),'sha256').hexdigest(),'approved':False}

def main():
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('out',type=Path);p.add_argument('--fps',type=int,required=True);p.add_argument('--width',type=int,required=True);p.add_argument('--height',type=int,required=True);p.add_argument('--duration',type=float,default=11.6);p.add_argument('--commit',required=True);a=p.parse_args()
    if not 1<=a.fps<=60 or a.width%2 or a.height%2 or min(a.width,a.height)<16 or not math.isfinite(a.duration) or a.duration<=0:raise ValueError('Invalid film settings')
    report={'schema':1,'commit':a.commit,'brand':'TIDELINE','approved':False,'purpose':'internal motion QA','films':[assemble(a.root,a.out,'landscape',a.width,a.height,a.fps,a.duration),assemble(a.root,a.out,'portrait',a.height,a.width,a.fps,a.duration)]}
    (a.out/'film-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
