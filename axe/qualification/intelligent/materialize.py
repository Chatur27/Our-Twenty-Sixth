"""Build one-factor experiments in disposable sites from the exact frozen runtime."""
from pathlib import Path
from dom import patch_dom
from compositor import patch_compositor
HERE=Path(__file__).resolve().parent
MODES=('baseline','frame-driven','dom-coalesced','compositor-probe')
def replace_once(source,old,new):
 assert source.count(old)==1,('source anchor mismatch',old)
 return source.replace(old,new,1)
def materialize(source,mode):
 assert mode in MODES
 if mode=='baseline':return source
 if mode=='dom-coalesced':return patch_dom(source,replace_once)
 if mode=='compositor-probe':return patch_compositor(source,replace_once)
 helper=(HERE/'scheduler.js').read_text()
 anchor='function mount(key){'
 setup="""const axeAdaptiveScheduler=createAdaptiveFrameScheduler({video:$('cinematic-film'),eligible:()=>cinematic?.visible===true&&!$('cinematic-film').paused&&!$('cinematic-film').seeking&&$('cinematic-film').readyState>=2&&!document.hidden&&!motion.matches,raf:cb=>requestAnimationFrame(cb),caf:id=>cancelAnimationFrame(id),setTimer:(cb,ms)=>setTimeout(cb,ms),clearTimer:id=>clearTimeout(id),clock:()=>performance.now()});window.__axeAdaptive=axeAdaptiveScheduler;
"""
 source=replace_once(source,anchor,helper+'\n'+setup+anchor)
 return replace_once(source,"engine=axeExperiences.create(projects[key].id,null,{reducedMotion:motion.matches});","engine=axeExperiences.create(projects[key].id,null,{reducedMotion:motion.matches,request:axeAdaptiveScheduler.request,cancel:axeAdaptiveScheduler.cancel});")
