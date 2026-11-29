import {clamp,validateProject,sampleProject} from './timeline.js';
// Renderer contract: render(snapshot, project), optional resize() and dispose().
export class Engine {
  constructor(project, renderer, {clock=()=>performance.now(),request=cb=>requestAnimationFrame(cb),cancel=id=>cancelAnimationFrame(id),reducedMotion=false}={}){
    this.project=structuredClone(validateProject(project));this.renderer=renderer;this.clock=clock;this.request=request;this.cancel=cancel;this.frame=null;this.last=0;this.disposed=false;this.listeners=new Set();this.state={progress:0,playing:false,reducedMotion};this.emit();
  }
  snapshot(){return {...this.state,...sampleProject(this.project,this.state.progress)};}
  emit(){const s=this.snapshot();this.renderer.render(s,this.project);for(const fn of this.listeners)fn(s);}
  subscribe(fn){this.listeners.add(fn);fn(this.snapshot());return ()=>this.listeners.delete(fn);}
  seek(p){if(this.disposed||!Number.isFinite(p))return;this.state.progress=clamp(p);if(this.state.progress===1)this.stop(false);this.emit();}
  stop(emit=true){if(this.frame!==null)this.cancel(this.frame);this.frame=null;this.state.playing=false;if(emit&&!this.disposed)this.emit();}
  play(){if(this.disposed||this.state.playing||this.state.reducedMotion)return;if(this.state.progress===1)this.seek(0);this.state.playing=true;this.last=this.clock();this.emit();const tick=now=>{this.frame=null;if(!this.state.playing||this.disposed)return;const dt=Math.max(0,now-this.last);this.last=now;this.seek(this.state.progress+dt/(this.project.duration*1000));if(this.state.playing)this.frame=this.request(tick);};this.frame=this.request(tick);}
  restart(){if(this.disposed)return;this.stop(false);this.seek(0);}
  chapter(delta){this.stop(false);const i=this.snapshot().chapter;this.seek(this.project.chapters[Math.max(0,Math.min(this.project.chapters.length-1,i+delta))].at);}
  setReducedMotion(v){if(this.disposed)return;this.state.reducedMotion=!!v;if(v)this.stop(false);this.emit();}
  resize(){if(!this.disposed){this.renderer.resize?.();this.emit();}}
  dispose(){if(this.disposed)return;this.stop(false);this.listeners.clear();this.renderer.dispose?.();this.disposed=true;}
}
