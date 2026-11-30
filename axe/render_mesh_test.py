import os,ctypes as C,re,json,subprocess
from pathlib import Path
from PIL import Image
os.environ['EGL_PLATFORM']='surfaceless';os.environ['LIBGL_ALWAYS_SOFTWARE']='1'
E=C.CDLL('libEGL.so.1'); P=C.c_void_p; I=C.c_int; U=C.c_uint; F=C.c_float
def egl(name,ret,args):
 f=getattr(E,name); f.restype=ret; f.argtypes=args; return f
get=egl('eglGetDisplay',P,[P]); d=get(None); init=egl('eglInitialize',U,[P,C.POINTER(I),C.POINTER(I)]); a,b=I(),I(); assert init(d,C.byref(a),C.byref(b));print('EGL',a.value,b.value)
assert egl('eglBindAPI',U,[U])(0x30A0)
attrs=(I*13)(0x3033,1,0x3040,4,0x3024,8,0x3023,8,0x3022,8,0x3025,24,0x3038);config=P();n=I();assert egl('eglChooseConfig',U,[P,C.POINTER(I),C.POINTER(P),I,C.POINTER(I)])(d,attrs,C.byref(config),1,C.byref(n)) and n.value
w,h=(540,960) if os.environ.get('AXE_PORTRAIT')=='1' else (960,540);ifhd=os.environ.get('AXE_FULL_HD')=='1';w,h=(w*2,h*2) if ifhd else (w,h); sattrs=(I*5)(0x3057,w,0x3056,h,0x3038); surf=egl('eglCreatePbufferSurface',P,[P,P,C.POINTER(I)])(d,config,sattrs);cattrs=(I*3)(0x3098,2,0x3038);ctx=egl('eglCreateContext',P,[P,P,P,C.POINTER(I)])(d,config,None,cattrs);assert surf and ctx; assert egl('eglMakeCurrent',U,[P,P,P,P])(d,surf,surf,ctx)
proc=egl('eglGetProcAddress',P,[C.c_char_p]);
def gl(name,ret,*args): return C.CFUNCTYPE(ret,*args)(proc(name.encode()))
cs=gl('glCreateShader',U,U);ss=gl('glShaderSource',None,U,I,C.POINTER(C.c_char_p),P);compile=gl('glCompileShader',None,U);geti=gl('glGetShaderiv',None,U,U,C.POINTER(I));log=gl('glGetShaderInfoLog',None,U,I,P,P)
def shader(k,src):
 s=cs(k); text=C.c_char_p(src.encode());ss(s,1,C.byref(text),None);compile(s);ok=I();geti(s,0x8B81,C.byref(ok));buf=C.create_string_buffer(4000);log(s,len(buf),None,buf);print('shader',k,ok.value,buf.value.decode());assert ok.value;return s
import time,base64,numpy as np
root=Path(__file__).parent
source="""import {vertex} from './renderers/webgl.js';import {environmentFragment,meshVertex,meshFragment} from './renderers/mesh.js';import {createProductAssets,scallopMesh} from './assets/geometry.js';import {samplePose} from './core/choreography.js';import {labelPixels} from './assets/labels.js';import {environmentMapPixels} from './assets/environment-map.js';import {causticMapPixels} from './assets/caustic-map.js';const enc=x=>Buffer.from(x.buffer,x.byteOffset,x.byteLength).toString('base64');console.log(JSON.stringify({vertex,environmentFragment,meshVertex,meshFragment,env:{...environmentMapPixels(),data:enc(environmentMapPixels().data)},caustic:{...causticMapPixels(),data:enc(causticMapPixels().data)},label:{...labelPixels('TIDELINE'),data:enc(labelPixels('TIDELINE').data)},assets:Object.fromEntries(Object.entries({...createProductAssets(),shellLOD:scallopMesh(160,32)}).map(([n,m])=>[n,{p:enc(m.positions),n:enc(m.normals),i:enc(m.indices),count:m.indices.length}])),poses:[0,1.4,2.4,5,6.6,7.4,7.8,8.2,9.2,11.6].map(t=>samplePose(t/11.6))}));"""
data=json.loads(subprocess.check_output(['node','--input-type=module','-e',source],cwd=root));
def make(v,f):
 pr=gl('glCreateProgram',U)();attach=gl('glAttachShader',None,U,U);attach(pr,shader(0x8B31,v));attach(pr,shader(0x8B30,f));gl('glLinkProgram',None,U)(pr);ok=I();gl('glGetProgramiv',None,U,U,C.POINTER(I))(pr,0x8B82,C.byref(ok));assert ok.value;return pr
bg=make(data['vertex'],data['environmentFragment']);mp=make(data['meshVertex'],data['meshFragment']);use=gl('glUseProgram',None,U);ul=lambda pr,x:gl('glGetUniformLocation',I,U,C.c_char_p)(pr,x.encode());attr=lambda pr,x:gl('glGetAttribLocation',I,U,C.c_char_p)(pr,x.encode());enable=gl('glEnableVertexAttribArray',None,U);disable=gl('glDisableVertexAttribArray',None,U);attrib=gl('glVertexAttribPointer',None,U,I,U,U,I,P);bind=gl('glBindBuffer',None,U,U);draw=gl('glDrawArrays',None,U,I,I);elements=gl('glDrawElements',None,U,I,U,P);read=gl('glReadPixels',None,I,I,I,I,U,U,P);gen=gl('glGenBuffers',None,I,C.POINTER(U));upload=gl('glBufferData',None,U,C.c_ssize_t,P,U);u1=gl('glUniform1f',None,I,F);u2=gl('glUniform2f',None,I,F,F);u3=gl('glUniform3f',None,I,F,F,F);u4=gl('glUniform4f',None,I,F,F,F,F)
def buffer(target,raw):
 b=U();gen(1,C.byref(b));bind(target,b.value);storage=C.create_string_buffer(raw);upload(target,len(raw),C.cast(storage,P),0x88E4);return b.value
full=buffer(0x8892,np.array([-1,-1,3,-1,-1,3],dtype='float32').tobytes());meshes={n:(buffer(0x8892,base64.b64decode(m['p'])),buffer(0x8892,base64.b64decode(m['n'])),buffer(0x8893,base64.b64decode(m['i'])),m['count']) for n,m in data['assets'].items()}
tex=U();gl('glGenTextures',None,I,C.POINTER(U))(1,C.byref(tex));gl('glBindTexture',None,U,U)(0x0DE1,tex.value);gl('glPixelStorei',None,U,I)(0x0CF5,1);lbl=data['label'];raw=C.create_string_buffer(base64.b64decode(lbl['data']));gl('glTexImage2D',None,U,I,I,I,I,I,U,U,P)(0x0DE1,0,0x1909,lbl['width'],lbl['height'],0,0x1909,0x1401,C.cast(raw,P));
for k,v in [(0x2801,0x2601),(0x2800,0x2601),(0x2802,0x812F),(0x2803,0x812F)]:gl('glTexParameteri',None,U,U,I)(0x0DE1,k,v)
capture=U();gl('glGenTextures',None,I,C.POINTER(U))(1,C.byref(capture));gl('glActiveTexture',None,U)(0x84C1);gl('glBindTexture',None,U,U)(0x0DE1,capture.value);gl('glTexImage2D',None,U,I,I,I,I,I,U,U,P)(0x0DE1,0,0x1908,w,h,0,0x1908,0x1401,None)
for k,v in [(0x2801,0x2601),(0x2800,0x2601),(0x2802,0x812F),(0x2803,0x812F)]:gl('glTexParameteri',None,U,U,I)(0x0DE1,k,v)
envtex=U();gl('glGenTextures',None,I,C.POINTER(U))(1,C.byref(envtex));gl('glActiveTexture',None,U)(0x84C2);gl('glBindTexture',None,U,U)(0x0DE1,envtex.value);ev=data['env'];eraw=C.create_string_buffer(base64.b64decode(ev['data']));gl('glTexImage2D',None,U,I,I,I,I,I,U,U,P)(0x0DE1,0,0x1908,ev['width'],ev['height']*ev['bands'],0,0x1908,0x1401,C.cast(eraw,P))
for k,v in [(0x2801,0x2601),(0x2800,0x2601),(0x2802,0x812F),(0x2803,0x812F)]:gl('glTexParameteri',None,U,U,I)(0x0DE1,k,v)
ctex=U();gl('glGenTextures',None,I,C.POINTER(U))(1,C.byref(ctex));gl('glActiveTexture',None,U)(0x84C3);gl('glBindTexture',None,U,U)(0x0DE1,ctex.value);ca=data['caustic'];craw=C.create_string_buffer(base64.b64decode(ca['data']));gl('glTexImage2D',None,U,I,I,I,I,I,U,U,P)(0x0DE1,0,0x1908,ca['width'],ca['height'],0,0x1908,0x1401,C.cast(craw,P))
for k,v in [(0x2801,0x2601),(0x2800,0x2601),(0x2802,0x2901),(0x2803,0x2901)]:gl('glTexParameteri',None,U,U,I)(0x0DE1,k,v)
gl('glActiveTexture',None,U)(0x84C0);gl('glViewport',None,I,I,I,I)(0,0,w,h);gl('glDepthFunc',None,U)(0x0203);gl('glClearColor',None,F,F,F,F)(0,0,0,1)
for pose in data['poses']:
 tm=pose['t'];smooth=os.environ.get('AXE_SMOOTH')=='1';prod=max(0,min(1,(tm-9.6)/.4));start=time.perf_counter();gl('glDisable',None,U)(0x0B71);gl('glClear',None,U)(0x4000|0x0100)
 def params(pr):
  gl('glUniform1i',None,I,I)(ul(pr,'causticMap'),3);u2(ul(pr,'res'),w,h);u3(ul(pr,'cameraPose'),*pose['camera']);u3(ul(pr,'targetPose'),*pose['target']);u1(ul(pr,'lidAngle'),pose['lid']);u1(ul(pr,'prod'),prod);u1(ul(pr,'tm'),tm);u1(ul(pr,'horizon'),pose['horizon']);u1(ul(pr,'environmentQuality'),0 if smooth else 1);u3(ul(pr,'tint'),1,.45,.51);u4(ul(pr,'bottlePose'),*pose['bottle']);u4(ul(pr,'scene'),0,0,pose['horizon'],pose['depth'])
 use(bg);params(bg);loc=attr(bg,'a');bind(0x8892,full);enable(loc);attrib(loc,2,0x1406,0,0,None);draw(4,0,3);disable(loc);gl('glEnable',None,U)(0x0B71);use(mp);params(mp);gl('glUniform1i',None,I,I)(ul(mp,'labelMap'),0);gl('glUniform1i',None,I,I)(ul(mp,'sceneColor'),1);u1(ul(mp,'hasSceneColor'),0);gl('glUniform1i',None,I,I)(ul(mp,'environmentMap'),2);u1(ul(mp,'hasEnvironmentMap'),1)
 def part(name,i):
  pb,nb,ib,count=meshes[name];u1(ul(mp,'part'),i)
  for b,k in [(pb,'position'),(nb,'normal')]:
   loc=attr(mp,k);bind(0x8892,b);enable(loc);attrib(loc,3,0x1406,0,0,None)
  bind(0x8893,ib);elements(4,count,0x1403,None)
 part('shellLOD' if smooth else 'shell',0);part('shellLOD' if smooth else 'shell',1);part('hinge',0)
 if pose['visible']:
  part('neck',3);part('cap',4)
  if not smooth:
   gl('glActiveTexture',None,U)(0x84C1);gl('glBindTexture',None,U,U)(0x0DE1,capture.value);gl('glCopyTexSubImage2D',None,U,I,I,I,I,I,I,I)(0x0DE1,0,0,0,0,0,w,h);u1(ul(mp,'hasSceneColor'),1)
  part('glass',2);part('label',5);gl('glActiveTexture',None,U)(0x84C0)
 for k in ['position','normal']:disable(attr(mp,k))
 buf=(C.c_ubyte*(w*h*4))();read(0,0,w,h,0x1908,0x1401,C.cast(buf,P));err=gl('glGetError',U)();assert err==0,err;print(f'{tm:04.1f} {w}x{h} gl_error={err} draw+read={(time.perf_counter()-start)*1000:.1f}ms',flush=True);im=Image.frombytes('RGBA',(w,h),bytes(buf)).transpose(Image.Transpose.FLIP_TOP_BOTTOM).convert('RGB');im.save(root/('mesh_'+('portrait_' if h>w else '')+f'{tm:04.1f}.png'))
