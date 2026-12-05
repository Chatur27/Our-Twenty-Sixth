"""Browser-local instrumentation for diagnostic runs only (not acceptance)."""
PROBE=r"""()=>{
 const v=document.querySelector('#cinematic-film'),input=document.querySelector('#progress'),out=document.querySelector('#percent');
 const counts={emits:0,progressWrites:0,percentWrites:0,scrollWrites:0,liveRenders:0,waiting:0,seeking:0,ratechange:0};
 const undo=[];const watch=(el,key)=>{let p=el,d;while(p&&!(d=Object.getOwnPropertyDescriptor(p,'value')))p=Object.getPrototypeOf(p);if(!d?.get||!d?.set)throw Error('missing value setter');Object.defineProperty(el,'value',{configurable:true,get(){return d.get.call(this)},set(x){counts[key]++;d.set.call(this,x)}});undo.push(()=>delete el.value)};
 watch(input,'progressWrites');watch(out,'percentWrites');
 const emit=engine.emit,scroll=window.scrollTo,r=renderer,render=r?.render;
 engine.emit=function(...a){counts.emits++;return emit.apply(this,a)};window.scrollTo=function(...a){counts.scrollWrites++;return scroll.apply(this,a)};if(r)r.render=function(...a){counts.liveRenders++;return render.apply(this,a)};
 for(const e of ['waiting','seeking','ratechange']){const fn=()=>counts[e]++;v.addEventListener(e,fn);undo.push(()=>v.removeEventListener(e,fn))}
 window.__axeIntelligentProbe={reset(){for(const k in counts)counts[k]=0;window.__axeAdaptive?.reset()},read(){return {...counts,scheduler:window.__axeAdaptive?.report()??null,visible:!v.hidden,suspended:r?.suspended??null,progress:+input.value,scrollY}},restore(){for(const fn of undo)fn();engine.emit=emit;window.scrollTo=scroll;if(r)r.render=render;delete window.__axeIntelligentProbe}};
}"""
METRICS=('LayoutCount','RecalcStyleCount','LayoutDuration','RecalcStyleDuration','ScriptDuration','TaskDuration','JSHeapUsedSize','Nodes','Frames')
def snapshot(session):
 return {x['name']:x['value'] for x in session.send('Performance.getMetrics')['metrics'] if x['name'] in METRICS}
def difference(before,after):
 return {k:after[k]-before[k] for k in before.keys()&after.keys()}
def browser_info(browser):
 try:
  session=browser.new_browser_cdp_session()
  try:
   data=session.send('SystemInfo.getInfo')
   return {'gpu':data.get('gpu',{}),'modelName':data.get('modelName'),'limitations':'Browser feature status, not measured physical GPU timing.'}
  finally:session.detach()
 except Exception as e:return {'unavailable':str(e)}
