import {validateCinematicMedia} from './cinematic-media.js';
export const clamp = (x) => Math.max(0, Math.min(1, x));
export function validateProject(p) {
  if (!p || typeof p.id !== 'string' || !p.id || typeof p.brand !== 'string' || !p.brand || !Number.isFinite(p.duration) || p.duration <= 0) throw new Error('Invalid project identity or duration');
  if (!p.theme || !['background','accent','text'].every(k => /^#[0-9a-f]{6}$/i.test(p.theme[k]))) throw new Error('Invalid theme colours');
  if (!Array.isArray(p.chapters) || !p.chapters.length || p.chapters[0].at !== 0) throw new Error('Chapters must start at 0');
  p.chapters.forEach((c,i)=>{if (!Number.isFinite(c.at)||c.at<0||c.at>1||(i&&c.at<=p.chapters[i-1].at)||typeof c.title!=='string'||typeof c.description!=='string') throw new Error('Invalid chapter '+i);});
  if (!p.tracks || !Object.keys(p.tracks).length) throw new Error('Missing tracks');
  for (const [name, keys] of Object.entries(p.tracks)) {
    if (!Array.isArray(keys)||keys.length<2||keys[0][0]!==0||keys.at(-1)[0]!==1) throw new Error('Track must span [0,1]: '+name);
    keys.forEach((k,i)=>{if(!Array.isArray(k)||k.length!==2||!Number.isFinite(k[0])||!Number.isFinite(k[1])||k[0]<0||k[0]>1||(i&&k[0]<=keys[i-1][0])) throw new Error('Invalid keyframe: '+name);});
  }
  const media=validateCinematicMedia(p.media);if(media&&Math.abs(media.duration-p.duration)>.20)throw Error('Cinematic duration must match project');
  return p;
}
export function sampleTrack(keys, progress) {
  const p=clamp(progress); if(p<=keys[0][0])return keys[0][1];
  for(let i=1;i<keys.length;i++){const [b,y]=keys[i];if(p<=b){const [a,x]=keys[i-1];const t=(p-a)/(b-a);const eased=t*t*(3-2*t);return x+(y-x)*eased;}}
  return keys.at(-1)[1];
}
export function sampleProject(project,p){
  const progress=clamp(p); let chapter=0;
  for(let i=1;i<project.chapters.length;i++) if(project.chapters[i].at<=progress)chapter=i;
  return {progress,chapter,tracks:Object.fromEntries(Object.entries(project.tracks).map(([k,v])=>[k,sampleTrack(v,progress)]))};
}
