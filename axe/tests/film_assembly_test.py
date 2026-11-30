"""Exercise actual PNG shard checks, H.264 encoding and full decode."""
import importlib.util,json,struct,zlib,tempfile
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'scripts'/'assemble-film.py'
spec=importlib.util.spec_from_file_location('assembly',p);a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)
def png(width,height):
 def chunk(kind,data):return struct.pack('!I',len(data))+kind+data+struct.pack('!I',zlib.crc32(kind+data)&0xffffffff)
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('!2I5B',width,height,8,2,0,0,0))+chunk(b'IDAT',zlib.compress((b'\0'+bytes([35,72,100])*width)*height))+chunk(b'IEND',b'')
with tempfile.TemporaryDirectory() as td:
 root=Path(td);fps=12;duration=.5;n=7
 for o,w,h in [('landscape',32,16),('portrait',16,32)]:
  for shard,ids in enumerate([list(range(3)),list(range(3,n))]):
   folder=root/f'{o}-{shard}';folder.mkdir();(folder/'render-manifest.json').write_text(json.dumps(dict(schema=1,film=True,width=w,height=h,fps=fps,duration=duration,brand='TIDELINE',frames=ids,times=[duration*i/(n-1) for i in ids])))
   for i in ids:(folder/f'frame_{i:05d}.png').write_bytes(png(w,h))
  assert len(a.collect(root,o,w,h,fps,duration))==n
  evidence=a.assemble(root,root/'out',o,w,h,fps,duration);assert evidence['frames']==n and not evidence['approved']
 bad=root/'landscape-1'/'frame_00003.png';bad.unlink()
 try:a.collect(root,'landscape',32,16,fps,duration)
 except ValueError:pass
 else:raise AssertionError('Missing frame accepted')
 print('Assembly: both orientations encoded and fully decoded; missing frame rejected')
