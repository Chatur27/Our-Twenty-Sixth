// Bounded, local-only performance telemetry. No collection, upload or user identifiers.
const AXE_PERF_LIMIT=1200;
function axePerfPercentile(sorted,p){return sorted.length?sorted[Math.max(0,Math.ceil(sorted.length*p)-1)]:null}
const axePerfRound=n=>n==null?null:Math.round(n*100)/100;
export function summarizeFrameTimes(samples){
 const s=samples.filter(x=>Number.isFinite(x)&&x>0).sort((a,b)=>a-b);
 return {samples:s.length,p50Ms:axePerfRound(axePerfPercentile(s,.5)),p95Ms:axePerfRound(axePerfPercentile(s,.95)),p99Ms:axePerfRound(axePerfPercentile(s,.99)),meanFps:s.length?axePerfRound(1000*s.length/s.reduce((a,b)=>a+b,0)):null,over33ms:s.filter(x=>x>1000/30).length,over50ms:s.filter(x=>x>50).length};
}
export class PerformanceMonitor{
 constructor(clock=()=>performance.now()){this.clock=clock;this.reset()}
 reset(){this.active=false;this.last=null;this.mode=null;this.buckets=Object.create(null);this.started=this.clock()}
 begin(mode,playing){const t=this.clock();if(!playing){this.last=null;this.mode=null;return null}const k=String(mode);const b=this.buckets[k]??={intervals:[],submissions:[]};if(this.last!==null&&this.mode===k){const dt=t-this.last;if(dt>0){b.intervals.push(dt);if(b.intervals.length>AXE_PERF_LIMIT)b.intervals.shift()}}this.last=t;this.mode=k;return {t,k}}
 end(token){if(!token)return;const dt=this.clock()-token.t;if(!Number.isFinite(dt)||dt<=0)return;const b=this.buckets[token.k];if(!b)return;b.submissions.push(dt);if(b.submissions.length>AXE_PERF_LIMIT)b.submissions.shift()}
 report(video){let playback=null;try{const q=video?.getVideoPlaybackQuality?.();if(q)playback={totalFrames:q.totalVideoFrames,droppedFrames:q.droppedVideoFrames,dropRate:q.totalVideoFrames?axePerfRound(q.droppedVideoFrames/q.totalVideoFrames*100):null}}catch{}return {schema:1,elapsedMs:axePerfRound(this.clock()-this.started),modes:Object.fromEntries(Object.entries(this.buckets).map(([k,b])=>[k,{cadence:summarizeFrameTimes(b.intervals),cpuSubmission:summarizeFrameTimes(b.submissions)}])),video:playback,limitations:'Cadence is browser callback timing, not measured GPU duration. Video counters are cumulative for current media. Physical-device claims require recorded device details.'}}
}
