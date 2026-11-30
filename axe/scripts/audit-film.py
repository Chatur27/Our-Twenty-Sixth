"""Decode and flag luminance discontinuities. These indicators are not artistic approval."""
import argparse, hashlib, json, math, statistics, subprocess
from pathlib import Path
from fractions import Fraction
def inspect(path,expected=None):
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,codec_name,avg_frame_rate:format=duration','-of','json',str(path)]))
    v=meta['streams'][0];fps=float(Fraction(v['avg_frame_rate']));w,h=(96,54) if v['width']>=v['height'] else (54,96);size=w*h
    raw=subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(path),'-vf',f'scale={w}:{h},format=gray','-f','rawvideo','-pix_fmt','gray','-'])
    if len(raw)%size or not raw:raise ValueError('Incomplete decode')
    frames=[raw[i:i+size] for i in range(0,len(raw),size)];luma=[sum(x)/(size*255) for x in frames];mad=[sum(abs(a-b) for a,b in zip(x,y))/(size*255) for x,y in zip(frames,frames[1:])]
    if expected is not None and len(frames)!=expected:raise ValueError('Unexpected frame count')
    with path.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
    return {'file':path.name,'sha256':sha,'frames':len(frames),'fps':fps,'width':v['width'],'height':v['height'],'duration':float(meta['format']['duration']),'darkFrames':[i for i,x in enumerate(luma) if x<.025],'nearStaticPairs':[i+1 for i,x in enumerate(mad) if x<.002],'abruptTransitionFlags':[{'frame':i+1,'seconds':round((i+1)/fps,4),'normalizedMeanAbsDifference':round(x,5)} for i,x in enumerate(mad) if x>.20],'maximumAdjacentDifference':round(max(mad,default=0),5),'meanLumaRange':[round(min(luma),5),round(max(luma),5)],'approved':False}
def main():
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('--report',type=Path,required=True);a=p.parse_args();m=json.loads((a.folder/'film-evidence.json').read_text());out=[]
    for f in m['films']:
        q=inspect(a.folder/f['file'],f['frames'])
        if q['sha256']!=f['sha256']:raise ValueError('Checksum mismatch')
        out.append(q)
    report={'schema':1,'renderCommit':m['commit'],'approved':False,'limitations':'Heuristic low-resolution luma comparisons only: flags require visual inspection; intentional cuts, refractive water crossings and static shots can trigger flags. No physical-device or artistic quality claim.','films':out}
    a.report.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
