// Original deterministic mesh assets. Y up, +Z forward, units match choreography.js.
// The geometry stays inside the dev.4 clearance envelope; no video pixels are used.
const TAU=Math.PI*2;
const smooth=(a,b,x)=>{const t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t)};
function normalise(a){const l=Math.hypot(...a)||1;return a.map(v=>v/l)}
function surface(theta,r,side){
 let rr=r;for(let i=0;i<6;i++){let z=.02+1.02*rr*Math.cos(theta),w=.57+.48*smooth(-.95,.30,z),x=rr*Math.sin(theta)*w;const a=Math.atan2(x,z+.8601),flare=smooth(.10,.72,Math.hypot(x,z+.86));rr=r*(1+.029*Math.cos(a*23)*flare);}
 const z=.02+1.02*rr*Math.cos(theta),x=rr*Math.sin(theta)*(.57+.48*smooth(-.95,.30,z));const a=Math.atan2(x,z+.8601),flare=smooth(.10,.72,Math.hypot(x,z+.86));const y=-.30*(1-rr*rr)+.036*Math.cos(a*23)*flare*rr*rr+.004*Math.cos(a*69)*flare*rr;
 const t=.039+.013*smooth(.78,1,rr);return [x,y+side*t,z];
}
function meshNormals(pos,indices){const n=new Float32Array(pos.length);for(let j=0;j<indices.length;j+=3){const a=indices[j]*3,b=indices[j+1]*3,c=indices[j+2]*3;const ux=pos[b]-pos[a],uy=pos[b+1]-pos[a+1],uz=pos[b+2]-pos[a+2],vx=pos[c]-pos[a],vy=pos[c+1]-pos[a+1],vz=pos[c+2]-pos[a+2];const x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx;for(const k of [a,b,c]){n[k]+=x;n[k+1]+=y;n[k+2]+=z}}for(let j=0;j<n.length;j+=3){const a=normalise([n[j],n[j+1],n[j+2]]);n.set(a,j)}return n;}
export function scallopMesh(segments=256,rings=48){
 const p=[],idx=[];const add=(a)=>{p.push(...a);return p.length/3-1};
 const profile=[];for(let j=1;j<=rings;j++)profile.push([j/rings,1]);for(let j=1;j<=8;j++){const a=Math.PI*j/8;profile.push([1-.006*Math.sin(a),Math.cos(a)])}for(let j=rings-1;j>=1;j--)profile.push([j/rings,-1]);
 const top=add(surface(0,0,1));for(const [r,s] of profile)for(let i=0;i<segments;i++)add(surface(TAU*i/segments,r,s));const bottom=add(surface(0,0,-1));
 for(let i=0;i<segments;i++){const k=(i+1)%segments;idx.push(top,1+i,1+k);for(let j=0;j<profile.length-1;j++){const a=1+j*segments+i,b=1+j*segments+k,c=a+segments,d=b+segments;idx.push(a,c,b,b,c,d)}const a=1+(profile.length-1)*segments+i,b=1+(profile.length-1)*segments+k;idx.push(a,bottom,b)}
 // Ensure positive winding for the upper surface (angle advances +X from +Z).
 const pos=new Float32Array(p),indices=new Uint16Array(idx);let normals=meshNormals(pos,indices);if(normals[1]<0){for(let i=0;i<indices.length;i+=3){const tmp=indices[i];indices[i]=indices[i+1];indices[i+1]=tmp}normals=meshNormals(pos,indices)}return {positions:pos,normals,indices};
}
export function roundedBoxMesh(half,radius,center=[0,0,0],segments=24){
 const p=[],n=[],idx=[];const extent=half.map(v=>v+radius);for(let axis=0;axis<3;axis++)for(const sign of [-1,1]){const base=p.length/3,u=(axis+1)%3,v=(axis+2)%3;for(let j=0;j<=segments;j++)for(let i=0;i<=segments;i++){const raw=[0,0,0];raw[axis]=sign*extent[axis];raw[u]=(2*i/segments-1)*extent[u];raw[v]=(2*j/segments-1)*extent[v];const inner=raw.map((x,k)=>Math.max(-half[k],Math.min(half[k],x))),dir=normalise(raw.map((x,k)=>x-inner[k]));p.push(...inner.map((x,k)=>x+dir[k]*radius+center[k]));n.push(...dir)}for(let j=0;j<segments;j++)for(let i=0;i<segments;i++){const a=base+j*(segments+1)+i,b=a+1,c=a+segments+1,d=c+1;if(sign>0)idx.push(a,b,c,b,d,c);else idx.push(a,c,b,b,c,d)}}return {positions:new Float32Array(p),normals:new Float32Array(n),indices:new Uint16Array(idx)};
}
export function ellipsoidMesh(radius,center=[0,0,0],segments=64,rings=32){const p=[],n=[],idx=[];for(let j=0;j<=rings;j++){const phi=Math.PI*j/rings;for(let i=0;i<=segments;i++){const theta=TAU*i/segments,d=[Math.sin(phi)*Math.sin(theta),Math.cos(phi),Math.sin(phi)*Math.cos(theta)];p.push(...d.map((v,k)=>center[k]+v*radius[k]));n.push(...normalise(d.map((v,k)=>v/radius[k])))}}for(let j=0;j<rings;j++)for(let i=0;i<segments;i++){const a=j*(segments+1)+i,b=a+1,c=a+segments+1,d=c+1;if(j>0)idx.push(a,c,b);if(j<rings-1)idx.push(b,c,d)}return {positions:new Float32Array(p),normals:new Float32Array(n),indices:new Uint16Array(idx)};}
// Revolved stepped metal collar, with all geometry inside the original neck envelope.
export function neckMesh(segments=72){const profile=[[0,.360],[.085,.360],[.107,.367],[.113,.385],[.109,.403],[.093,.411],[.092,.450],[.112,.456],[.119,.466],[.119,.483],[.101,.490],[.100,.519],[.084,.535],[0,.535]];const p=[],n=[],idx=[];for(let j=0;j<profile.length;j++){const [r,y]=profile[j];const [r0,y0]=profile[Math.max(0,j-1)],[r1,y1]=profile[Math.min(profile.length-1,j+1)];const dr=r1-r0,dy=y1-y0;for(let i=0;i<=segments;i++){const a=TAU*i/segments;const c=Math.cos(a),s=Math.sin(a);p.push(r*c,y,r*s);n.push(...normalise([dy*c,-dr,dy*s]))}}for(let j=0;j<profile.length-1;j++)for(let i=0;i<segments;i++){const a=j*(segments+1)+i,b=a+1,c=a+segments+1,d=c+1;if(profile[j][0]!==0)idx.push(a,c,b);if(profile[j+1][0]!==0)idx.push(b,c,d)}return {positions:new Float32Array(p),normals:new Float32Array(n),indices:new Uint16Array(idx)};}
// Irregular baroque pearl shape, compressed into the existing conservative cap envelope.
export function pearlCapMesh(){const m=ellipsoidMesh([.23,.13,.20],[0,.64,0],96,48);for(let i=0;i<m.positions.length;i+=3){const x=m.positions[i]/.23,y=(m.positions[i+1]-.64)/.13,z=m.positions[i+2]/.20;const wave=.945+.028*Math.sin(5*x+3*z)+.016*Math.sin(8*z-4*y)+.009*Math.cos(9*x+5*y);m.positions[i]*=wave;m.positions[i+1]=.64+(m.positions[i+1]-.64)*wave;m.positions[i+2]*=wave;const n=normalise([m.normals[i]+.025*Math.cos(5*x+3*z),m.normals[i+1]+.018*Math.cos(8*z-4*y),m.normals[i+2]+.02*Math.sin(9*x+5*y)]);m.normals.set(n,i);}return m;}
export function createProductAssets(){return {shell:scallopMesh(),hinge:ellipsoidMesh([.20,.055,.095],[0,.018,-.85],48,20),glass:roundedBoxMesh([.29,.39,.18],.08),neck:neckMesh(),cap:pearlCapMesh(),label:roundedBoxMesh([.235,.18,.008],.014,[0,0,.261],16)};}

// Quantized positional weld audits hard/UV seams without changing the runtime vertex layout.
export function inspectMeshTopology(m){
 const unique=new Map(),verts=[],map=[];for(let i=0;i<m.positions.length;i+=3){const v=Array.from(m.positions.slice(i,i+3)),k=v.map(x=>Math.round(x*1e5)).join(',');if(!unique.has(k)){unique.set(k,verts.length);verts.push(v)}map.push(unique.get(k))}
 const edges=new Map();let volume=0,degenerate=0;
 for(let i=0;i<m.indices.length;i+=3){const ids=Array.from(m.indices.slice(i,i+3),n=>map[n]);if(new Set(ids).size<3){degenerate++;continue}
 for(let j=0;j<3;j++){const a=ids[j],b=ids[(j+1)%3],k=[Math.min(a,b),Math.max(a,b)].join(':');const r=edges.get(k)||[0,0];r[0]++;r[1]+=a<b?1:-1;edges.set(k,r)}
 const [a,b,c]=ids.map(n=>verts[n]);volume+=a[0]*(b[1]*c[2]-b[2]*c[1])+a[1]*(b[2]*c[0]-b[0]*c[2])+a[2]*(b[0]*c[1]-b[1]*c[0])}
 return {vertices:verts.length,degenerate,boundary:[...edges.values()].filter(e=>e[0]===1).length,nonmanifold:[...edges.values()].filter(e=>e[0]>2).length,wrongOrientation:[...edges.values()].filter(e=>e[1]!==0).length,volume:volume/6};
}
export function assertClosedMesh(m,name){const a=inspectMeshTopology(m);if(a.degenerate||a.boundary||a.nonmanifold||a.wrongOrientation||!(a.volume>0))throw Error('Invalid solid '+name+': '+JSON.stringify(a));return a}
