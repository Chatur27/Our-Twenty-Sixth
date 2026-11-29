// Original deterministic mesh assets. Y up, +Z forward, units match choreography.js.
// The geometry stays inside the dev.4 clearance envelope; no video pixels are used.
const TAU=Math.PI*2;
const smooth=(a,b,x)=>{const t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t)};
function normalise(a){const l=Math.hypot(...a)||1;return a.map(v=>v/l)}
function surface(theta,r,side){
 let rr=r;for(let i=0;i<6;i++){let z=.02+1.02*rr*Math.cos(theta),w=.57+.48*smooth(-.95,.30,z),x=rr*Math.sin(theta)*w;const a=Math.atan2(x,z+.8601),flare=smooth(.10,.72,Math.hypot(x,z+.86));rr=r*(1+.041*Math.cos(a*23)*flare);}
 const z=.02+1.02*rr*Math.cos(theta),x=rr*Math.sin(theta)*(.57+.48*smooth(-.95,.30,z));const a=Math.atan2(x,z+.8601),flare=smooth(.10,.72,Math.hypot(x,z+.86));const y=-.30*(1-rr*rr)+.058*Math.cos(a*23)*flare*rr*rr+.006*Math.cos(a*69)*flare*rr;
 const t=.039+.013*smooth(.78,1,rr);return [x,y+side*t,z];
}
function meshNormals(pos,indices){const n=new Float32Array(pos.length);for(let j=0;j<indices.length;j+=3){const a=indices[j]*3,b=indices[j+1]*3,c=indices[j+2]*3;const ux=pos[b]-pos[a],uy=pos[b+1]-pos[a+1],uz=pos[b+2]-pos[a+2],vx=pos[c]-pos[a],vy=pos[c+1]-pos[a+1],vz=pos[c+2]-pos[a+2];const x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx;for(const k of [a,b,c]){n[k]+=x;n[k+1]+=y;n[k+2]+=z}}for(let j=0;j<n.length;j+=3){const a=normalise([n[j],n[j+1],n[j+2]]);n.set(a,j)}return n;}
export function scallopMesh(segments=256,rings=48){
 const p=[],idx=[];const add=(a)=>{p.push(...a);return p.length/3-1};
 const profile=[];for(let j=1;j<=rings;j++)profile.push([j/rings,1]);for(let j=1;j<=8;j++){const a=Math.PI*j/8;profile.push([1-.006*Math.sin(a),Math.cos(a)])}for(let j=rings-1;j>=1;j--)profile.push([j/rings,-1]);
 const top=add(surface(0,0,1));for(const [r,s] of profile)for(let i=0;i<segments;i++)add(surface(TAU*i/segments,r,s));const bottom=add(surface(0,0,-1));
 for(let i=0;i<segments;i++){const k=(i+1)%segments;idx.push(top,1+i,1+k);for(let j=0;j<profile.length-1;j++){const a=1+j*segments+i,b=1+j*segments+k,c=a+segments,d=b+segments;idx.push(a,c,b,b,c,d)}const a=1+(profile.length-1)*segments+i,b=1+(profile.length-1)*segments+k;idx.push(a,b,bottom)}
 // Ensure positive winding for the upper surface (angle advances +X from +Z).
 const pos=new Float32Array(p),indices=new Uint16Array(idx);let normals=meshNormals(pos,indices);if(normals[1]<0){for(let i=0;i<indices.length;i+=3){const tmp=indices[i];indices[i]=indices[i+1];indices[i+1]=tmp}normals=meshNormals(pos,indices)}return {positions:pos,normals,indices};
}
export function roundedBoxMesh(half,radius,center=[0,0,0],segments=24){
 const p=[],n=[],idx=[];const extent=half.map(v=>v+radius);for(let axis=0;axis<3;axis++)for(const sign of [-1,1]){const base=p.length/3,u=(axis+1)%3,v=(axis+2)%3;for(let j=0;j<=segments;j++)for(let i=0;i<=segments;i++){const raw=[0,0,0];raw[axis]=sign*extent[axis];raw[u]=(2*i/segments-1)*extent[u];raw[v]=(2*j/segments-1)*extent[v];const inner=raw.map((x,k)=>Math.max(-half[k],Math.min(half[k],x))),dir=normalise(raw.map((x,k)=>x-inner[k]));p.push(...inner.map((x,k)=>x+dir[k]*radius+center[k]));n.push(...dir)}for(let j=0;j<segments;j++)for(let i=0;i<segments;i++){const a=base+j*(segments+1)+i,b=a+1,c=a+segments+1,d=c+1;if(sign>0)idx.push(a,b,c,b,d,c);else idx.push(a,c,b,b,c,d)}}return {positions:new Float32Array(p),normals:new Float32Array(n),indices:new Uint16Array(idx)};
}
export function ellipsoidMesh(radius,center=[0,0,0],segments=64,rings=32){const p=[],n=[],idx=[];for(let j=0;j<=rings;j++){const phi=Math.PI*j/rings;for(let i=0;i<=segments;i++){const theta=TAU*i/segments,d=[Math.sin(phi)*Math.sin(theta),Math.cos(phi),Math.sin(phi)*Math.cos(theta)];p.push(...d.map((v,k)=>center[k]+v*radius[k]));n.push(...normalise(d.map((v,k)=>v/radius[k])))}}for(let j=0;j<rings;j++)for(let i=0;i<segments;i++){const a=j*(segments+1)+i,b=a+1,c=a+segments+1,d=c+1;if(j>0)idx.push(a,b,c);if(j<rings-1)idx.push(b,d,c)}return {positions:new Float32Array(p),normals:new Float32Array(n),indices:new Uint16Array(idx)};}
export function createProductAssets(){return {shell:scallopMesh(),hinge:ellipsoidMesh([.20,.055,.095],[0,.018,-.85],48,20),glass:roundedBoxMesh([.29,.39,.18],.08),neck:roundedBoxMesh([.12,.07,.12],.025,[0,.45,0],12),cap:ellipsoidMesh([.23,.13,.20],[0,.64,0]),label:roundedBoxMesh([.235,.18,.008],.014,[0,0,.261],16)};}
