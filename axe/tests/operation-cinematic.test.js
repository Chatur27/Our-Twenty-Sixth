import test from 'node:test';import assert from 'node:assert/strict';
import ocean from '../projects/ocean-lab/project.js';
import {ExperienceRegistry} from '../core/experience-registry.js';
import {PerformanceMonitor,summarizeFrameTimes} from '../core/performance.js';
import {CinematicMedia} from '../core/cinematic-media.js';
test('performance monitor distinguishes cadence and CPU submission, excludes paused gaps',()=>{
 let now=0;const m=new PerformanceMonitor(()=>now);
 for(const start of [0,16,33,73]){now=start;const t=m.begin('live',true);now+=2;m.end(t)}
 now=90;m.begin('live',false);now=1000;const token=m.begin('film',true);now+=1;m.end(token);
 const r=m.report({getVideoPlaybackQuality(){return {totalVideoFrames:100,droppedVideoFrames:2}}});
 assert.equal(r.modes.live.cadence.samples,3);assert.equal(r.modes.live.cadence.p95Ms,40);assert.equal(r.modes.live.cpuSubmission.p95Ms,2);assert.equal(r.modes.film.cadence.samples,0);assert.equal(r.video.dropRate,2);
 m.reset();assert.deepEqual(m.report().modes,{});assert.equal(summarizeFrameTimes([NaN,-1,0]).meanFps,null);
});
test('one core supports storefront and invitation fixture without sharing project data or renderer',()=>{
 const seen=[],disposed=[];const r=new ExperienceRegistry();
 for(const family of ['storefront','invitation'])r.registerFamily(family,{createRenderer:(_ctx,p)=>({render:s=>seen.push([family,p.brand,s.progress]),dispose:()=>disposed.push(family)})});
 const invite={id:'invite-demo',brand:'Fictional invitation',duration:5,theme:{background:'#112233',accent:'#ffeebb',text:'#ffffff'},chapters:[{at:0,title:'Open',description:'Fictional event'}],tracks:{door:[[0,0],[1,1]]}};
 r.register('storefront',ocean).register('invitation',invite);
 invite.brand='changed';const clone=r.get('invite-demo');clone.project.brand='changed again';
 const a=r.create(ocean.id,null),b=r.create('invite-demo',null);b.seek(.5);assert.equal(a.state.progress,0);assert.deepEqual(seen.at(-1),['invitation','Fictional invitation',.5]);assert.equal(b.snapshot().tracks.door,.5);assert.equal(r.list().length,2);assert.throws(()=>r.register('invitation',invite));a.dispose();b.dispose();assert.deepEqual(disposed,['storefront','invitation']);
});
test('late rejection from old film source does not fail or pause new portrait source',async()=>{
 const pending=[];let source='';const v={hidden:true,paused:true,readyState:2,duration:11.6,currentTime:0,seeking:false,addEventListener(){},removeEventListener(){},set src(s){source=s},get src(){return source},removeAttribute(){source=''},load(){this.currentTime=0},pause(){this.paused=true},play(){this.paused=false;return new Promise((resolve,reject)=>pending.push({resolve,reject}))}};
 const c=new CinematicMedia(v);const project={media:{schema:1,approved:true,duration:11.6,landscape:'media/wide.mp4',portrait:'media/tall.mp4'}};const state={progress:0,playing:true,reducedMotion:false};
 c.render(state,project,1000,600,true);c.render(state,project,400,800,true);assert.equal(pending.length,2);pending[0].reject(Error('old source'));await new Promise(resolve=>setImmediate(resolve));assert.equal(v.src,'media/tall.mp4');assert.equal(v.paused,false);assert.equal(c.failed.size,0);pending[1].resolve();await new Promise(resolve=>setImmediate(resolve));assert.equal(c.playPending,false);c.dispose();
});
