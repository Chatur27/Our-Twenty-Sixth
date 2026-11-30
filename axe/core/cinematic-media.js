// Optional approved, same-origin rendered films. The project timeline remains authoritative.
// A missing/failed film never replaces the live renderer. No external services or autoplay audio.
export function validateCinematicMedia(media){
 if(media==null)return null;
 const validFile=x=>typeof x==='string'&&/^media\/[a-z0-9][a-z0-9_/-]*\.(mp4|webm)$/i.test(x)&&!x.includes('..');
 if(!media||media.schema!==1||!Number.isFinite(media.duration)||media.duration<=0||!validFile(media.landscape)||!validFile(media.portrait)||media.approved!==true)throw Error('Invalid or unapproved cinematic media');
 if(media.frameRate!==undefined||media.frameCount!==undefined){if(!Number.isInteger(media.frameRate)||media.frameRate<1||media.frameRate>60||!Number.isInteger(media.frameCount)||media.frameCount!==Math.round(media.duration*media.frameRate)+1)throw Error('Invalid cinematic frame timing')}
 return media;
}
export function cinematicSource(media,width,height){const m=validateCinematicMedia(media);return m?(width>=height?m.landscape:m.portrait):null;}
export function cinematicTime(progress,duration,timing=null){const p=Math.max(0,Math.min(1,progress));if(timing?.frameRate&&timing?.frameCount){const last=(timing.frameCount-1)/timing.frameRate;return Math.max(0,Math.min(duration-.001,last*p+(p===1?.004:0)))}return Math.max(0,Math.min(Math.max(0,duration-.015),p*duration));}
export function cinematicFrameReady(progress,time,target,timing=null){if(timing?.frameRate&&timing?.frameCount&&progress>=1){const last=(timing.frameCount-1)/timing.frameRate;return time>=last-.001&&time<last+1/timing.frameRate+.001}return Math.abs(time-target)<=.045}

export class CinematicMedia {
 constructor(video,{onVisible=()=>{},onError=()=>{},onRefresh=()=>{}}={}){
  this.video=video;this.onVisible=onVisible;this.onError=onError;this.onRefresh=onRefresh;this.source=null;this.latest=null;this.failed=new Set();this.visible=false;this.disposed=false;this.playPending=false;this.requested=null;this.generation=0;this.metrics={sourceChanges:0,visibilityChanges:0,hardSeeks:0,waitingEvents:0};
  video.muted=true;video.playsInline=true;video.preload='metadata';video.loop=false;
  this.handlers={loadedmetadata:()=>this.refresh(),loadeddata:()=>this.refresh(),seeked:()=>{this.requested=null;this.refresh()},playing:()=>this.refresh(),waiting:()=>{this.metrics.waitingEvents++;this.show(false);this.onRefresh()},error:()=>this.fail()};for(const [event,fn] of Object.entries(this.handlers))video.addEventListener(event,fn);
 }
 show(v){if(this.visible!==v){this.visible=v;this.metrics.visibilityChanges++;this.video.hidden=!v;this.onVisible(v)}}
 rate(v){if('playbackRate' in this.video&&Math.abs(this.video.playbackRate-v)>.005)this.video.playbackRate=v}
 stop(){this.video.pause();this.rate(1);this.show(false)}
 diagnostics(){return {...this.metrics,source:this.source,visible:this.visible}}
 fail(){if(this.source)this.failed.add(this.source);this.stop();this.onError(this.source);this.onRefresh()}
 select(source){if(source===this.source)return;this.stop();this.source=source;this.metrics.sourceChanges++;this.requested=null;this.generation++;this.playPending=false;this.video.removeAttribute('src');this.video.preload=source?'auto':'metadata';if(source&&!this.failed.has(source))this.video.src=source;this.video.load()}
 render(s,project,width,height,enabled){if(this.disposed)return false;const source=enabled?cinematicSource(project.media,width,height):null;this.latest={s,source,project};this.select(source);return this.refresh()}
 refresh(){if(this.disposed||!this.latest)return false;const {s,source,project}=this.latest;const v=this.video;if(!source||source!==this.source||this.failed.has(source)||v.readyState<2||!Number.isFinite(v.duration)||v.duration<=0){this.stop();return false}
  // Reject media with a mismatched duration instead of stretching an incompatible edit.
  const timing=project.media;const encoded=timing.frameRate?timing.frameCount/timing.frameRate:timing.duration;
  if(Math.abs(v.duration-encoded)>(timing.frameRate?.02:.20)){this.fail();return false}
  const target=cinematicTime(s.progress,v.duration,timing);const delta=Math.abs(v.currentTime-target);const playing=s.playing&&!s.reducedMotion;const frameReady=cinematicFrameReady(s.progress,v.currentTime,target,timing);const baseRate=timing.frameRate?(timing.frameCount-1)/timing.frameRate/timing.duration:1;
  if(!playing){v.pause();this.rate(1);if(!frameReady&&!v.seeking&&(this.requested===null||Math.abs(this.requested-target)>.015)){this.requested=target;this.metrics.hardSeeks++;v.currentTime=target;this.show(false);this.onRefresh();return false}}
  else{if(delta>.28&&!v.seeking){this.rate(1);this.requested=target;this.metrics.hardSeeks++;v.currentTime=target}else if(!v.seeking){this.rate(Math.max(.92,Math.min(1.08,baseRate+(Math.abs(target-v.currentTime)>.045?(target-v.currentTime)*.55:0))))}if(v.paused&&!v.seeking&&!this.playPending){this.playPending=true;const generation=this.generation;Promise.resolve(v.play()).catch(()=>{if(!this.disposed&&this.generation===generation)this.fail()}).finally(()=>{if(this.disposed||this.generation!==generation)return;this.playPending=false;if(!this.latest?.s.playing||this.latest.s.reducedMotion)v.pause()})}}
  const ready=!v.seeking&&v.readyState>=2&&(playing?delta<=(this.visible?.28:.16):frameReady);this.show(ready);if(!ready)this.onRefresh();return ready;
 }
 dispose(){if(this.disposed)return;this.disposed=true;this.generation++;this.playPending=false;this.stop();for(const [event,fn] of Object.entries(this.handlers))this.video.removeEventListener(event,fn);this.video.removeAttribute('src');this.video.load();this.latest=null;}
}
