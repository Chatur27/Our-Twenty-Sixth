import os,ctypes as C,re,math,time,json,subprocess,base64
from pathlib import Path
import numpy as np
from PIL import Image
os.environ['EGL_PLATFORM']='surfaceless';os.environ['LIBGL_ALWAYS_SOFTWARE']='1'
E=C.CDLL('libEGL.so.1'); P=C.c_void_p; I=C.c_int; U=C.c_uint; F=C.c_float
def egl(name,ret,args):
 f=getattr(E,name); f.restype=ret; f.argtypes=args; return f
d=egl('eglGetDisplay',P,[P])(None);a,b=I(),I();assert egl('eglInitialize',U,[P,C.POINTER(I),C.POINTER(I)])(d,C.byref(a),C.byref(b));assert egl('eglBindAPI',U,[U])(0x30A0)
attrs=(I*11)(0x3033,1,0x3040,4,0x3024,8,0x3023,8,0x3022,8,0x3038);cfg=P();n=I();assert egl('eglChooseConfig',U,[P,C.POINTER(I),C.POINTER(P),I,C.POINTER(I)])(d,attrs,C.byref(cfg),1,C.byref(n)) and n.value
w,h=(1080,1920) if os.environ.get('AXE_PORTRAIT')=='1' else (1920,1080);sattrs=(I*5)(0x3057,w,0x3056,h,0x3038);surf=egl('eglCreatePbufferSurface',P,[P,P,C.POINTER(I)])(d,cfg,sattrs);cattrs=(I*3)(0x3098,2,0x3038);ctx=egl('eglCreateContext',P,[P,P,P,C.POINTER(I)])(d,cfg,None,cattrs);assert surf and ctx;assert egl('eglMakeCurrent',U,[P,P,P,P])(d,surf,surf,ctx)
proc=egl('eglGetProcAddress',P,[C.c_char_p]);def_dummy=0
def gl(name,ret,*args):return C.CFUNCTYPE(ret,*args)(proc(name.encode()))
def shader(k,src):
 s=gl('glCreateShader',U,U)(k);t=C.c_char_p(src.encode());gl('glShaderSource',None,U,I,C.POINTER(C.c_char_p),P)(s,1,C.byref(t),None);gl('glCompileShader',None,U)(s);ok=I();gl('glGetShaderiv',None,U,U,C.POINTER(I))(s,0x8B81,C.byref(ok));buf=C.create_string_buffer(8192);gl('glGetShaderInfoLog',None,U,I,P,P)(s,len(buf),None,buf);assert ok.value,buf.value.decode();return s
modules=json.loads(subprocess.check_output(['node','--input-type=module','-e',"import * as shaders from './renderers/cinematic-shaders.js'; import {causticMapPixels} from './assets/caustic-map.js';import {samplePose} from './core/choreography.js';const m=causticMapPixels(); console.log(JSON.stringify({...shaders,map:{...m,data:Buffer.from(m.data).toString('base64')},poses:[0,2.4,5,7.4,7.8,8.2,8.5,9.2,11.6].map(t=>samplePose(t/11.6))}))"],cwd=Path(__file__).parent))
vs='attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}'
fs=modules['environmentFragment']
mp=gl('glCreateProgram',U)();gl('glAttachShader',None,U,U)(mp,shader(0x8B31,modules['meshVertex']));gl('glAttachShader',None,U,U)(mp,shader(0x8B30,modules['meshFragment']));gl('glLinkProgram',None,U)(mp);ml=I();gl('glGetProgramiv',None,U,U,C.POINTER(I))(mp,0x8B82,C.byref(ml));assert ml.value;print('Integrated mesh shaders compiled and linked')
pr=gl('glCreateProgram',U)();attach=gl('glAttachShader',None,U,U);attach(pr,shader(0x8B31,vs));attach(pr,shader(0x8B30,fs));gl('glLinkProgram',None,U)(pr);ok=I();gl('glGetProgramiv',None,U,U,C.POINTER(I))(pr,0x8B82,C.byref(ok));assert ok.value;gl('glUseProgram',None,U)(pr);loc=gl('glGetAttribLocation',I,U,C.c_char_p)(pr,b'a');verts=(F*6)(-1,-1,3,-1,-1,3);gl('glEnableVertexAttribArray',None,U)(loc);gl('glVertexAttribPointer',None,U,I,U,U,I,P)(loc,2,0x1406,0,0,C.cast(verts,P));gl('glViewport',None,I,I,I,I)(0,0,w,h)
ul=lambda x:gl('glGetUniformLocation',I,U,C.c_char_p)(pr,x.encode());gl('glUniform2f',None,I,F,F)(ul('res'),w,h)
tex=U();gl('glGenTextures',None,I,C.POINTER(U))(1,C.byref(tex));gl('glBindTexture',None,U,U)(0x0DE1,tex.value);m=modules['map'];raw=C.create_string_buffer(base64.b64decode(m['data']));gl('glTexImage2D',None,U,I,I,I,I,I,U,U,P)(0x0DE1,0,0x1908,m['width'],m['height'],0,0x1908,0x1401,C.cast(raw,P))
for k,v in [(0x2801,0x2601),(0x2800,0x2601),(0x2802,0x2901),(0x2803,0x2901)]:gl('glTexParameteri',None,U,U,I)(0x0DE1,k,v)
gl('glUniform1i',None,I,I)(ul('causticMap'),0);gl('glUniform1f',None,I,F)(ul('environmentQuality'),1.)
for pose in modules['poses']:
 t=pose['t'];prod=max(0,min(1,(t-9.6)/.4));gl('glUniform1f',None,I,F)(ul('tm'),t);gl('glUniform1f',None,I,F)(ul('horizon'),pose['horizon']);gl('glUniform1f',None,I,F)(ul('lidAngle'),pose['lid']);gl('glUniform1f',None,I,F)(ul('prod'),prod);gl('glUniform3f',None,I,F,F,F)(ul('cameraPose'),*pose['camera']);gl('glUniform3f',None,I,F,F,F)(ul('targetPose'),*pose['target']);start=time.perf_counter();gl('glDrawArrays',None,U,I,I)(4,0,3);buf=(C.c_ubyte*(w*h*4))();gl('glReadPixels',None,I,I,I,I,U,U,P)(0,0,w,h,0x1908,0x1401,C.cast(buf,P));err=gl('glGetError',U)();assert err==0;arr=np.frombuffer(buf,np.uint8).reshape(h,w,4);assert arr[:,:,:3].std()>2;print(f'{t:04.1f}s | {w}x{h} | GL error {err} | variance {arr[:,:,:3].std():.1f} | {(time.perf_counter()-start)*1000:.0f} ms');
 if os.environ.get('AXE_CAPTURE')=='1': Image.fromarray(arr[::-1,:,:3]).save(Path(__file__).with_name(f'env_{w}x{h}_{t:04.1f}.png'))
