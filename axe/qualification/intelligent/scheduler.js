// Experimental standalone adaptive scheduler. Never loaded by the production page.
function createAdaptiveFrameScheduler({video,eligible,raf,caf,setTimer,clearTimer,clock,watchdogMs=100}){
 let counts={raf:0,video:0,watchdog:0,cancelled:0};
 function cancel(token){if(!token||token.done)return;token.done=true;if(token.raf!=null)caf(token.raf);if(token.video!=null)video.cancelVideoFrameCallback?.(token.video);if(token.timer!=null)clearTimer(token.timer);counts.cancelled++}
 function request(cb){
  const token={done:false,raf:null,video:null,timer:null};
  const fire=kind=>{if(token.done)return;token.done=true;if(token.raf!=null&&kind!=='raf')caf(token.raf);if(token.video!=null&&kind!=='video')video.cancelVideoFrameCallback?.(token.video);if(token.timer!=null)clearTimer(token.timer);counts[kind]++;cb(clock())};
  if(eligible()&&typeof video.requestVideoFrameCallback==='function'&&typeof video.cancelVideoFrameCallback==='function'){
   try{token.video=video.requestVideoFrameCallback(()=>fire('video'));token.timer=setTimer(()=>fire('watchdog'),watchdogMs);return token}catch(e){if(token.video!=null)video.cancelVideoFrameCallback(token.video);token.video=null}
  }
  token.raf=raf(()=>fire('raf'));return token;
 }
 return {request,cancel,reset(){counts={raf:0,video:0,watchdog:0,cancelled:0}},report(){return {...counts}}};
}
