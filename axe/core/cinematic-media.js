// Optional approved, same-origin rendered films. The project timeline remains authoritative.
// A missing/failed film never replaces the live renderer. No external services or autoplay audio.
export function validateCinematicMedia(media){
 if(media==null)return null;
 const validFile=x=>typeof x==='string'&&/^media\/[a-z0-9][a-z0-9_/-]*\.(mp4|webm)$/i.test(x)&&!x.includes('..');
 if(!media||media.schema!==1||!Number.isFinite(media.duration)||media.duration<=0||!validFile(media.landscape)||!validFile(media.portrait)||media.approved!==true)throw Error('Invalid or unapproved cinematic media');
 return media;
}
export function cinematicSource(media,width,height){const m=validateCinematicMedia(media);return m?(width>=height?m.landscape:m.portrait):null;}
export function cinematicTime(progress,duration){return Math.max(0,Math.min(Math.max(0,duration-.015),Math.max(0,Math.min(1,progress))*duration));}
export class CinematicMedia {
 constructor(video,{onVisible=()=>{},onError=()=>{},onRefresh=()=>{}}={}){
  this.video=video;this.onVisible=onVisible;this.onError=onError;this.onRefresh=onRefresh;this.source=null;this.latest=null;this.failed=new Set();this.visible=false;this.disposed=false;this.playPending=false;this.requested=null;this.generation=0;
  video.muted=true;video.playsInline=true;video.preload='auto';video.loop=false;
  this.handlers={loadedmetadata:()=>this.refresh(),loadeddata:()=>this.refresh(),seeked:()=>{this.requested=null;this.refresh()},playing:()=>this.refresh(),waiting:()=>{this.show(false);this.onRefresh()},error:()=>this.fail()};for(const [event,fn] of Object.entries(this.handlers))video.addEventListener(event,fn);
 }
 show(v){if(this.visible!==v){this.visible=v;this.video.hidden=!v;this.onVisible(v)}}
 stop(){this.video.pause();this.show(false)}
 fail(){if(this.source)this.failed.add(this.source);this.stop();this.onError(this.source);this.onRefresh()}
 select(source){if(source===this.source)return;this.stop();this.source=source;this.requested=null;this.generation++;this.playPending=false;this.video.removeAttribute('src');if(source&&!this.failed.has(source))this.video.src=source;this.video.load()}
 render(s,project,width,height,enabled){if(this.disposed)return false;const source=enabled?cinematicSource(project.media,width,height):null;this.latest={s,source,project};this.select(source);return this.refresh()}
 refresh(){if(this.disposed||!this.latest)return false;const {s,source,project}=this.latest;const v=this.video;if(!source||source!==this.source||this.failed.has(source)||v.readyState<2||!Number.isFinite(v.duration)||v.duration<=0){this.stop();return false}
  // Reject media with a mismatched duration instead of stretching an incompatible edit.
  if(Math.abs(v.duration-project.media.duration)>.20){this.fail();return false}
  const target=cinematicTime(s.progress,v.duration);const delta=Math.abs(v.currentTime-target);const playing=s.playing&&!s.reducedMotion;
  if(!playing){v.pause();if(delta>.045&&!v.seeking&&(this.requested===null||Math.abs(this.requested-target)>.015)){this.requested=target;v.currentTime=target;this.show(false);this.onRefresh();return false}}
  else{if(delta>.20&&!v.seeking){this.requested=target;v.currentTime=target}if(v.paused&&!v.seeking&&!this.playPending){this.playPending=true;const generation=this.generation;Promise.resolve(v.play()).catch(()=>{if(!this.disposed&&this.generation===generation)this.fail()}).finally(()=>{if(this.disposed||this.generation!==generation)return;this.playPending=false;if(!this.latest?.s.playing||this.latest.s.reducedMotion)v.pause()})}}
  const ready=!v.seeking&&v.readyState>=2&&delta<=(playing?.24:.055);this.show(ready);if(!ready)this.onRefresh();return ready;
 }
 dispose(){if(this.disposed)return;this.disposed=true;this.generation++;this.playPending=false;this.stop();for(const [event,fn] of Object.entries(this.handlers))this.video.removeEventListener(event,fn);this.video.removeAttribute('src');this.video.load();this.latest=null;}
}
