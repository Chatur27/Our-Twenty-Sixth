"""Run isolated DOM candidate tests against the exact frozen HTML; no browser-performance claims."""
from pathlib import Path
import argparse
import hashlib
import subprocess
from dom import patch_dom, ANCHORS

def run(source):
    raw = Path(source).read_bytes()
    sha = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    if sha != "285da99ac3a889b8bdfc5305bc8fee9a46ebb947":
        raise AssertionError("unexpected runtime blob: " + sha)
    original = raw.decode("utf-8")
    modified = patch_dom(original)
    for old, _ in ANCHORS:
        assert original.count(old) == 1
    try:
        patch_dom(original.replace(ANCHORS[0][0], "", 1))
    except ValueError:
        pass
    else:
        raise AssertionError("missing anchor accepted")
    start = modified.index("function createAxeProgressGate(")
    end = modified.index("function mount(key){", start)
    extracted = modified[start:end]
    setup = r"""
const assert=require('node:assert/strict');
let now=0;const performance={now:()=>now};
const document={hidden:false};let cinematic={visible:true};
const el=new Map();const $=id=>{if(!el.has(id))el.set(id,{value:'',dataset:{},attrs:{},setAttribute(k,v){this.attrs[k]=v;},removeAttribute(k){delete this.attrs[k];}});return el.get(id);};
const engine={project:{id:'one',brand:'A',chapters:[{title:'a',description:'a'},{title:'b',description:'b'},{title:'c',description:'c'}],product:{name:'p',description:'d'}}};
const scroll=[];const syncScroll=(p,playing)=>scroll.push([p,playing]);
"""
    tests = r"""
let checks=0;function check(x,msg){assert.ok(x,msg);checks++;}
function tick(t,p,over={}){now=t;paint({progress:p,chapter:0,playing:true,reducedMotion:false,tracks:{product:0},...over});}
function progress(p){check(+$('progress').value===p,'range '+p);check($('percent').value===Math.round(p/10)+'%','percent '+p);}
tick(0,.1);progress(100);
tick(16,.11);progress(100);check(scroll.at(-1)[0]===.11,'continuous scroll unchanged');
tick(49,.12);progress(100);
tick(50,.13);progress(130);
tick(51,.14,{playing:false});progress(140);check($('play').textContent==='▶ Play','pause label');
tick(52,.7,{playing:false});progress(700);
tick(53,.25,{playing:false});progress(250);
tick(54,0,{playing:false});progress(0);
tick(55,.1);progress(100);
tick(56,.29,{chapter:1});progress(290);check($('chapter').textContent==='02 / 03','chapter label');
tick(57,.8,{chapter:1,tracks:{product:.7}});progress(800);check($('stage').dataset.finale==='true'&&!$('info').hidden,'finale');
tick(58,1,{chapter:2,playing:false,tracks:{product:1}});progress(1000);
tick(59,.2,{reducedMotion:true,playing:false});progress(200);check($('play').disabled,'reduced motion button');
tick(60,.21);progress(210);
tick(61,.22);progress(210);
axeProgressGate.invalidate();tick(62,.23);progress(230);
cinematic.visible=false;tick(63,.24);progress(240);
tick(64,.25);progress(250);
cinematic.visible=true;tick(65,.26);progress(260);
document.hidden=true;tick(66,.27);progress(270);
document.hidden=false;tick(67,.28);progress(280);
tick(68,.15);progress(150);
tick(1,.16);progress(160);
engine.project.id='two';tick(2,.17);progress(170);
check($('object-nav').attrs['aria-current']==='step','accessible nav semantics');
console.log('AXE_DOM_COMPAT_PASS '+checks+' checks');
"""
    subprocess.run(["node", "-e", setup + extracted + tests], check=True)
    print("AXE_DOM_ANCHOR_PASS six exact anchors; altered input rejected")

if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("source", nargs="?", default="axe/index.html")
    run(parser.parse_args().source)
