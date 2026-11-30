// Export the same world-space geometry, timeline and label masks to the offline renderer.
import {writeFileSync} from 'node:fs';
import {createProductAssets,roundedBoxMesh} from '../assets/geometry.js';
import {samplePose} from '../core/choreography.js';
import {labelPixels} from '../assets/labels.js';
const brand=process.argv[3]||'TIDELINE';
const fps=Number(process.argv[4]||24);if(!Number.isInteger(fps)||fps<1||fps>60)throw Error('Invalid FPS');
const meshes=createProductAssets();
// Inner wall and enclosed liquid fit strictly inside the existing outer glass envelope.
meshes.glassInner=roundedBoxMesh([.272,.355,.163],.064,[0,.012,0]);
meshes.liquid=roundedBoxMesh([.267,.215,.158],.060,[0,-.115,0]);
const frames=Math.round(11.6*fps)+1;
const output={schema:1,brand,fps,duration:11.6,meshes:Object.fromEntries(Object.entries(meshes).map(([name,m])=>[name,{positions:Array.from(m.positions),normals:Array.from(m.normals),indices:Array.from(m.indices)}])),poses:Array.from({length:frames},(_,i)=>samplePose(i/(frames-1))),label:{...labelPixels(brand),data:Array.from(labelPixels(brand).data)}};
writeFileSync(process.argv[2]||'cinematic-scene.json',JSON.stringify(output));
console.log(`Exported ${Object.keys(meshes).length} meshes and ${frames} poses`);
