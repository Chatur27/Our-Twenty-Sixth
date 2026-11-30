"""Original periodic refractive caustic asset. No external source imagery.
Trace vertical light through a periodic height field (Snell's law) and bilinearly
splat rays at a virtual receiver. Four temporal phases stored in RGBA.
"""
import base64, hashlib
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
N=128; S=768; PERIOD=4.0; ETA=1/1.333; DEPTH=1.15
x,y=np.meshgrid(np.arange(S)*PERIOD/S,np.arange(S)*PERIOD/S)
rng=np.random.default_rng(90217)
# Integer wavevectors / harmonic frequencies guarantee spatial and temporal wrapping.
ks=[(1,2),(2,-1),(3,1),(-2,3),(4,-3),(5,2),(-3,5),(7,-4),(6,7),(-9,5),(10,3),(-7,11)]
phases=rng.uniform(0,2*np.pi,len(ks)); layers=[]
for phase in range(4):
 t=phase*np.pi/2; gx=np.zeros_like(x); gy=gx.copy()
 for i,(a,b) in enumerate(ks):
  kx=2*np.pi*a/PERIOD; ky=2*np.pi*b/PERIOD; k=np.hypot(kx,ky)
  amp=.19/(1+(k/2.8)**1.7); angle=kx*x+ky*y+phases[i]+(1+i%2)*t
  gx+=amp*kx*np.cos(angle); gy+=amp*ky*np.cos(angle)
 normal=np.sqrt(1+gx*gx+gy*gy); nx=-gx/normal; ny=1/normal; nz=-gy/normal
 # incident vector (0,-1,0); refract to water, receiver below.
 k=1-ETA*ETA*(1-ny*ny); f=ETA*ny-np.sqrt(np.maximum(k,0)); tx=f*nx; ty=-ETA+f*ny; tz=f*nz
 sx=((x-tx*DEPTH/ty)%PERIOD)*N/PERIOD; sy=((y-tz*DEPTH/ty)%PERIOD)*N/PERIOD
 ix=np.floor(sx).astype(int); iy=np.floor(sy).astype(int); fx=sx-ix; fy=sy-iy; grid=np.zeros((N,N))
 for dx,dy,w in [(0,0,(1-fx)*(1-fy)),(1,0,fx*(1-fy)),(0,1,(1-fx)*fy),(1,1,fx*fy)]:np.add.at(grid,((iy+dy)%N,(ix+dx)%N),w)
 grid=gaussian_filter(grid,.75,mode='wrap')/(S/N)**2
 # Encode excess irradiance with a bounded compressive curve.
 intensity=1-np.exp(-np.maximum(grid-.65,0)*.48)
 layers.append(np.round(intensity*255).astype(np.uint8))
raw=np.stack(layers,axis=-1).tobytes(); digest=hashlib.sha256(raw).hexdigest(); b64=base64.b64encode(raw).decode()
out=Path(__file__).resolve().parents[1]/'assets'/'caustic-map.js';out.write_text(f'// Original Snell-law photon-splat asset; regenerate with scripts/bake-caustics.py.\nexport const causticMapDigest="{digest}";\nconst causticB64="{b64}";\nexport function causticMapPixels(){{const b=atob(causticB64);return {{width:{N},height:{N},data:Uint8Array.from(b,c=>c.charCodeAt(0))}};}}\n');print(digest, len(raw),out)
