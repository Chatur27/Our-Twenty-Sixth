"""Convert a user-provided, licensed Radiance HDR/EXR into the AXE radiance atlas.
Usage: python scripts/import-hdri.py studio.hdr --source 'Author / URL / licence' --exposure 1
Requires OpenCV, NumPy and SciPy. Rebuild standalone after replacing environment-map.js.
"""
import argparse,base64,json,os
from pathlib import Path
os.environ.setdefault('OPENCV_IO_ENABLE_OPENEXR','1')
import cv2,numpy as np
from scipy.ndimage import gaussian_filter
p=argparse.ArgumentParser();p.add_argument('file');p.add_argument('--source',required=True);p.add_argument('--exposure',type=float,default=1);p.add_argument('--output',default=str(Path(__file__).resolve().parent.parent/'assets'/'environment-map.js'));args=p.parse_args()
if not np.isfinite(args.exposure) or args.exposure<=0:raise ValueError('Exposure must be positive')
if Path(args.file).suffix.lower() not in ('.hdr','.exr'):raise ValueError('Only HDR/EXR sources accepted')
im=cv2.imread(args.file,cv2.IMREAD_UNCHANGED)
if im is None or im.ndim!=3 or im.shape[2]<3 or not np.issubdtype(im.dtype,np.floating):raise ValueError('Expected a linear floating-point radiance image')
if abs(im.shape[1]/im.shape[0]-2)>.05:raise ValueError('Expected a 2:1 equirectangular image')
im=np.maximum(np.nan_to_num(im[:,:,:3][:,:,::-1],nan=0,posinf=64,neginf=0)*args.exposure,0);w,h=256,128;im=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA);atlas=[]
for sigma in [0,2.5,12]:
 v=gaussian_filter(im,sigma=(sigma,sigma,0),mode=('nearest','wrap','nearest')) if sigma else im
 enc=np.rint(np.clip(np.log2(1+v)/np.log2(65),0,1)*255).astype('uint8');atlas.append(np.concatenate((enc,np.full((h,w,1),255,np.uint8)),axis=2))
data=base64.b64encode(np.concatenate(atlas).tobytes()).decode();meta={'kind':'imported-hdr','width':w,'height':h,'bands':3,'range':64,'source':args.source,'exposure':args.exposure}
Path(args.output).write_text('export const environmentMapInfo='+json.dumps(meta,ensure_ascii=True)+';\nexport function environmentMapPixels(){const s=atob('+json.dumps(data)+');return {...environmentMapInfo,data:Uint8Array.from(s,c=>c.charCodeAt(0))};}\n')
print('Wrote',args.output,'maximum input radiance',float(im.max()),'source',args.source)
