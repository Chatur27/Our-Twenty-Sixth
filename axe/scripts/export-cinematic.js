// Export the same world-space geometry, timeline and label masks to the offline renderer.
import {writeFileSync,readFileSync} from 'node:fs';
import {createProductAssets,roundedBoxMesh,assertClosedMesh} from '../assets/geometry.js';
import {samplePose,cameraProjection} from '../core/choreography.js';
import {labelPixels} from '../assets/labels.js';
const brand=process.argv[3]||'TIDELINE';
const fps=Number(process.argv[4]||24);if(!Number.isInteger(fps)||fps<1||fps>60)throw Error('Invalid FPS');
const maskPath=process.argv[5];if(!['TIDELINE','EMBER'].includes(brand)&&!maskPath)throw Error('New offline brands require an explicit label-mask JSON file; no substitute brand allowed');const mask=maskPath?JSON.parse(readFileSync(maskPath,'utf8')):labelPixels(brand);if(!Number.isInteger(mask.width)||!Number.isInteger(mask.height)||mask.width<1||mask.height<1||mask.width>2048||mask.height>2048||!mask.data||mask.data.length!==mask.width*mask.height||Array.from(mask.data).some(x=>!Number.isInteger(x)||x<0||x>255))throw Error('Invalid label mask');const meshes=createProductAssets();
// Inner wall and enclosed liquid fit strictly inside the existing outer glass envelope.
meshes.glassInner=roundedBoxMesh([.272,.355,.163],.064,[0,.012,0]);
meshes.liquid=roundedBoxMesh([.267,.215,.158],.060,[0,-.115,0]);
const topology=Object.fromEntries(Object.entries(meshes).map(([name,m])=>[name,assertClosedMesh(m,name)]));
const frames=Math.round(11.6*fps)+1;
const output={schema:1,brand,fps,duration:11.6,topology,meshes:Object.fromEntries(Object.entries(meshes).map(([name,m])=>[name,{positions:Array.from(m.positions),normals:Array.from(m.normals),indices:Array.from(m.indices)}])),poses:Array.from({length:frames},(_,i)=>{const p=samplePose(i/(frames-1));return {...p,shots:{landscape:cameraProjection(p,16/9),portrait:cameraProjection(p,9/16)}}}),label:{...mask,data:Array.from(mask.data)}};
writeFileSync(process.argv[2]||'cinematic-scene.json',JSON.stringify(output));
console.log(`Exported ${Object.keys(meshes).length} meshes and ${frames} poses`);
