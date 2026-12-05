"""Coalesce continuous progress paint only; never defer discrete state or user actions."""
def patch_dom(source,replace_once):
 source=replace_once(source,"let lastPaintKey='',lastControlKey='',lastPercent=-1,lastProgressValue=-1;","let lastPaintKey='',lastControlKey='',lastPercent=-1,lastProgressValue=-1,axeLastProgressPaint=-Infinity;")
 old="if(lastProgressValue!==progress||+$('progress').value!==progress){lastProgressValue=progress;$('progress').value=progress}if(lastPercent!==percent){lastPercent=percent;$('percent').value=percent+'%'}"
 new="const axeNow=performance.now(),axeDiscrete=[p.id,s.chapter,s.playing,s.reducedMotion,s.tracks.product>=.5].join(':')!==lastControlKey;const axeImmediate=!s.playing||s.reducedMotion||s.progress===1||axeDiscrete||!cinematic?.visible;if(axeImmediate||axeNow-axeLastProgressPaint>=50){axeLastProgressPaint=axeNow;"+old+"}"
 return replace_once(source,old,new)
