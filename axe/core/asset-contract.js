// Asset contract for the existing six-role shell choreography. Not a universal glTF renderer.
export const requiredAssetRoles=['shell','hinge','glass','neck','cap','label'];
export function validateAssetPack(pack){
 if(!pack||pack.schema!==1||pack.coordinateSystem!=='Y-up+Z-forward'||pack.approved!==true||!pack.meshes)throw Error('Asset pack missing approval or coordinate contract');
 for(const k of Object.keys(pack.meshes))if(![...requiredAssetRoles,'shellLOD'].includes(k))throw Error('Unknown asset role '+k);
 for(const k of requiredAssetRoles)if(!pack.meshes[k])throw Error('Missing asset role '+k);
 const out={};for(const [name,m] of Object.entries(pack.meshes)){
  if(!m||!m.positions||!m.normals||!m.indices||m.positions.length<9||m.positions.length%3||m.normals.length!==m.positions.length||m.positions.length/3>65535||m.indices.length<3||m.indices.length%3||m.indices.length>600000)throw Error('Invalid mesh dimensions '+name);
  for(let i=0;i<m.positions.length;i+=3){const p=[m.positions[i],m.positions[i+1],m.positions[i+2]],n=[m.normals[i],m.normals[i+1],m.normals[i+2]];if(!p.every(v=>Number.isFinite(v)&&Math.abs(v)<10)||!n.every(Number.isFinite)||Math.abs(Math.hypot(...n)-1)>.025)throw Error('Invalid vertex '+name)}
  for(const x of m.indices)if(!Number.isInteger(x)||x<0||x>=m.positions.length/3)throw Error('Invalid index '+name);
  out[name]={positions:new Float32Array(m.positions),normals:new Float32Array(m.normals),indices:new Uint16Array(m.indices)};
 }
 // Do not use the built-in low-poly shell for an imported model: it would change its silhouette.
 if(!out.shellLOD)out.shellLOD=out.shell;return out;
}
