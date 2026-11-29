"""Convert a user-provided, licensed Radiance HDR/EXR into the AXE radiance atlas.
Usage: python scripts/import-hdri.py studio.hdr --source 'Author / URL / licence' --exposure 1
Requires OpenCV, NumPy and SciPy. Rebuild standalone after replacing environment-map.js.
"""
import argparse,base64,json,os,hashlib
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
 enc=np.rint(np.clip(np.log2(1+v)/np.log2(65),0,1)*255).astype('uint8');atlas.append(enc)
# Deterministic LZSS: literal blocks (1–128 bytes) or a back-reference (3–130 bytes).
# RGB-only storage; the JS decoder restores opaque RGBA synchronously, offline.
def pack(data):
 out=bytearray();last={};literal=bytearray();i=0
 def flush():
  if literal:out.append(len(literal)-1);out.extend(literal);literal.clear()
 while i<len(data):
  n=0;k=data[i:i+3];j=last.get(k,-1)
  if len(k)==3 and j>=0 and 0<i-j<=65535:
   while n<130 and i+n<len(data) and data[j+n]==data[i+n]:n+=1
  if n>=4:
   flush();d=i-j;out.extend((128+n-3,d&255,d>>8))
   for q in range(i,i+n):
    if q+3<=len(data):last[data[q:q+3]]=q
   i+=n
  else:
   literal.append(data[i]);last[k]=i;i+=1
   if len(literal)==128:flush()
 flush();return bytes(out)
raw=np.concatenate(atlas).tobytes();packed=pack(raw);data=base64.b64encode(packed).decode();meta={'kind':'imported-hdr','width':w,'height':h,'bands':3,'range':64,'source':args.source,'exposure':args.exposure,'sourceSha256':hashlib.sha256(Path(args.file).read_bytes()).hexdigest(),'rgbSha256':hashlib.sha256(raw).hexdigest(),'encoding':'axe-lzss-rgb-v1'}
chunks=[data[i:i+8192] for i in range(0,len(data),8192)]
js='export const environmentMapInfo='+json.dumps(meta,ensure_ascii=True)+';\nconst envPacked='+(' +\n'.join(json.dumps(c) for c in chunks))+';\n'
js+='''export function environmentMapPixels(){const src=atob(envPacked),rgb=new Uint8Array(environmentMapInfo.width*environmentMapInfo.height*environmentMapInfo.bands*3);let i=0,j=0;while(i<src.length){const token=src.charCodeAt(i++);if(token<128){const n=token+1;if(i+n>src.length||j+n>rgb.length)throw Error('HDR literal overflow');for(let k=0;k<n;k++)rgb[j++]=src.charCodeAt(i++);}else{const n=token-128+3;if(i+2>src.length)throw Error('HDR reference truncation');const d=src.charCodeAt(i++)+(src.charCodeAt(i++)<<8);if(d<1||d>j||j+n>rgb.length)throw Error('HDR reference overflow');for(let k=0;k<n;k++){rgb[j]=rgb[j-d];j++;}}}if(j!==rgb.length)throw Error('Incomplete HDR atlas');const data=new Uint8Array(rgb.length/3*4);for(let k=0,l=0;k<rgb.length;k+=3,l+=4){data[l]=rgb[k];data[l+1]=rgb[k+1];data[l+2]=rgb[k+2];data[l+3]=255;}return {...environmentMapInfo,data};}\n'''
Path(args.output).write_text(js)
print('Wrote',args.output,'maximum input radiance',float(im.max()),'source',args.source,'packed bytes',len(packed),'unpacked RGB bytes',len(raw))
