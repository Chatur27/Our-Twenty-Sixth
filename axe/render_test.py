import os,ctypes as C,re,json,subprocess
from pathlib import Path
from PIL import Image
os.environ['EGL_PLATFORM']='surfaceless';os.environ['LIBGL_ALWAYS_SOFTWARE']='1'
E=C.CDLL('libEGL.so.1'); P=C.c_void_p; I=C.c_int; U=C.c_uint; F=C.c_float
def egl(name,ret,args):
 f=getattr(E,name); f.restype=ret; f.argtypes=args; return f
get=egl('eglGetDisplay',P,[P]); d=get(None); init=egl('eglInitialize',U,[P,C.POINTER(I),C.POINTER(I)]); a,b=I(),I(); assert init(d,C.byref(a),C.byref(b));print('EGL',a.value,b.value)
assert egl('eglBindAPI',U,[U])(0x30A0)
attrs=(I*11)(0x3033,1,0x3040,4,0x3024,8,0x3023,8,0x3022,8,0x3038);config=P();n=I();assert egl('eglChooseConfig',U,[P,C.POINTER(I),C.POINTER(P),I,C.POINTER(I)])(d,attrs,C.byref(config),1,C.byref(n)) and n.value
w,h=(540,960) if os.environ.get('AXE_PORTRAIT')=='1' else (960,540);ifhd=os.environ.get('AXE_FULL_HD')=='1';w,h=(w*2,h*2) if ifhd else (w,h); sattrs=(I*5)(0x3057,w,0x3056,h,0x3038); surf=egl('eglCreatePbufferSurface',P,[P,P,C.POINTER(I)])(d,config,sattrs);cattrs=(I*3)(0x3098,2,0x3038);ctx=egl('eglCreateContext',P,[P,P,P,C.POINTER(I)])(d,config,None,cattrs);assert surf and ctx; assert egl('eglMakeCurrent',U,[P,P,P,P])(d,surf,surf,ctx)
proc=egl('eglGetProcAddress',P,[C.c_char_p]);
def gl(name,ret,*args): return C.CFUNCTYPE(ret,*args)(proc(name.encode()))
cs=gl('glCreateShader',U,U);ss=gl('glShaderSource',None,U,I,C.POINTER(C.c_char_p),P);compile=gl('glCompileShader',None,U);geti=gl('glGetShaderiv',None,U,U,C.POINTER(I));log=gl('glGetShaderInfoLog',None,U,I,P,P)
def shader(k,src):
 s=cs(k); text=C.c_char_p(src.encode());ss(s,1,C.byref(text),None);compile(s);ok=I();geti(s,0x8B81,C.byref(ok));buf=C.create_string_buffer(4000);log(s,len(buf),None,buf);print('shader',k,ok.value,buf.value.decode());assert ok.value;return s
html=Path(__file__).with_name('index.html').read_text();v=re.search(r"const vertex='(.*?)';",html).group(1);f=re.search(r'const fragment=`(.*?)`;',html,re.S).group(1); pr=gl('glCreateProgram',U)();attach=gl('glAttachShader',None,U,U);attach(pr,shader(0x8B31,v));attach(pr,shader(0x8B30,f));gl('glLinkProgram',None,U)(pr);ok=I();gl('glGetProgramiv',None,U,U,C.POINTER(I))(pr,0x8B82,C.byref(ok));assert ok.value;gl('glUseProgram',None,U)(pr);loc=gl('glGetAttribLocation',I,U,C.c_char_p)(pr,b'a');verts=(F*6)(-1,-1,3,-1,-1,3);gl('glEnableVertexAttribArray',None,U)(loc);gl('glVertexAttribPointer',None,U,I,U,U,I,P)(loc,2,0x1406,0,0,C.cast(verts,P));gl('glViewport',None,I,I,I,I)(0,0,w,h)
ul=lambda x:gl('glGetUniformLocation',I,U,C.c_char_p)(pr,x.encode());gl('glUniform2f',None,I,F,F)(ul('res'),w,h);gl('glUniform3f',None,I,F,F,F)(ul('tint'),1,.45,.51);gl('glUniform1f',None,I,F)(ul('quality'),1.); draw=gl('glDrawArrays',None,U,I,I);read=gl('glReadPixels',None,I,I,I,I,U,U,P)
times=[0,1.4,2.4,5,6.6,7.4,7.8,8.2,9.2,11.6]
poses=json.loads(subprocess.check_output(['node','--input-type=module','-e',"import {samplePose} from './core/choreography.js'; console.log(JSON.stringify("+json.dumps(times)+".map(t=>samplePose(t/11.6))))"],cwd=Path(__file__).parent))
for tm,pose in zip(times,poses):
 name=f'{tm:04.1f}';prod=max(0,min(1,(tm-9.6)/.4));gl('glUniform4f',None,I,F,F,F,F)(ul('scene'),0,0,pose['horizon'],pose['depth']);gl('glUniform1f',None,I,F)(ul('tm'),tm);gl('glUniform1f',None,I,F)(ul('prod'),prod);gl('glUniform1f',None,I,F)(ul('lidAngle'),pose['lid']);gl('glUniform1f',None,I,F)(ul('bottleVisible'),float(pose['visible']));gl('glUniform4f',None,I,F,F,F,F)(ul('bottlePose'),*pose['bottle']);gl('glUniform3f',None,I,F,F,F)(ul('cameraPose'),*pose['camera']);gl('glUniform3f',None,I,F,F,F)(ul('targetPose'),*pose['target']);draw(4,0,3); buf=(C.c_ubyte*(w*h*4))();read(0,0,w,h,0x1908,0x1401,C.cast(buf,P)); err=gl('glGetError',U)();print(name,'gl error',err);assert err==0;Image.frombytes('RGBA',(w,h),bytes(buf)).transpose(Image.Transpose.FLIP_TOP_BOTTOM).convert('RGB').save(Path(__file__).with_name('gl_'+('portrait_' if h>w else '')+name+'.png'))
