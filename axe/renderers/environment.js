// Shared linear-light environmental model. No external assets; synthetic sky, not photographed HDRI.
export const environmentGLSL = `
const float AXE_WL=-.18;
float axeHash(vec2 x){return fract(sin(dot(x,vec2(127.1,311.7)))*43758.5453);}
float axeNoise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(axeHash(i),axeHash(i+vec2(1.,0.)),f.x),mix(axeHash(i+vec2(0.,1.)),axeHash(i+1.),f.x),f.y);}
// Height and analytic derivatives. Taper wave displacement around the stationary shell.
vec3 axeWaves(vec2 p){vec3 w=vec3(0.);float a=dot(p,vec2(1.8,1.25))+tm*.73;w+=vec3(sin(a),cos(a)*1.8,cos(a)*1.25)*.044;
float b=dot(p,vec2(-2.7,3.7))-tm*1.13;w+=vec3(sin(b),cos(b)*-2.7,cos(b)*3.7)*.019;
float c=dot(p,vec2(6.4,-3.8))+tm*1.45;w+=vec3(sin(c),cos(c)*6.4,cos(c)*-3.8)*.008;
if(environmentQuality>.5){float d=dot(p,vec2(10.2,9.3))-tm*1.9;w+=vec3(sin(d),cos(d)*10.2,cos(d)*9.3)*.0035;
float e=dot(p,vec2(-17.1,12.9))+tm*2.2;w+=vec3(sin(e),cos(e)*-17.1,cos(e)*12.9)*.0015;}
float shelterExp=exp(-dot(p,p)*1.25);float shelter=1.-.82*shelterExp;vec2 ds=2.05*p*shelterExp;return vec3(w.x*shelter,w.yz*shelter+w.x*ds);}
float axeLevel(vec2 p){return AXE_WL+axeWaves(p).x;}
vec3 axeSky(vec3 d){float y=max(0.,d.y);float h=clamp(horizon,0.,1.);vec3 zen=mix(vec3(.11,.31,.38),vec3(.39,.32,.41),h);vec3 rim=mix(vec3(.20,.38,.39),vec3(.78,.36,.32),h);vec3 c=mix(rim,zen,pow(y,.45));float sun=clamp(dot(d,normalize(vec3(-.48,.61,.63))),0.,1.);c+=vec3(1.2,.74,.49)*pow(sun,18.)+vec3(3.2,2.3,1.5)*pow(sun,320.);return c;}
vec3 axeStudio(vec3 d,float rough){vec3 c=axeSky(d);float r=clamp(rough,.04,1.);float width=mix(9.,2.,r);float a=exp(-width*((d.x+.57)*(d.x+.57))-3.*((d.y-.45)*(d.y-.45)));float b=exp(-width*1.8*((d.x-.70)*(d.x-.70))-1.9*((d.y-.15)*(d.y-.15)));return c*.72+vec3(2.0,1.65,1.50)*a+vec3(1.1,1.65,1.72)*b;}
// Periodic, original light focusing atlas baked with Snell-law photon splats.
float axeCausticFrame(vec2 uv,float t){vec4 v=texture2D(causticMap,fract(uv));float f=fract(t);float i=mod(floor(t),4.);if(i<1.)return mix(v.r,v.g,f);if(i<2.)return mix(v.g,v.b,f);if(i<3.)return mix(v.b,v.a,f);return mix(v.a,v.r,f);}
float axeCaustic(vec2 p){vec2 uv=p*.42+vec2(tm*.021,-tm*.012);float t=tm*.64;float a=axeCausticFrame(uv,t);if(environmentQuality<.5)return a;float b=axeCausticFrame(vec2(uv.y,-uv.x)*1.73+vec2(.31,.17),t+1.35);return clamp(a*.79+b*.32,0.,1.);}
vec3 axeVolume(vec3 col,float travel){vec3 trans=exp(-vec3(.33,.115,.081)*max(travel,0.));return col*trans+vec3(.008,.125,.155)*(1.-trans);}
// Four fixed, bounded corrections of ray/height-field intersection. Grazing rays fade to horizon.
float axeIntersect(vec3 ro,vec3 rd){float dy=rd.y; if(abs(dy)<.014)return -1.;float t=(AXE_WL-ro.y)/dy;if(t<-.5||t>95.)return -1.;t=max(0.,t);for(int i=0;i<4;i++){if(environmentQuality<.5&&i>=2)break;vec3 p=ro+rd*t;vec3 w=axeWaves(p.xz);float err=p.y-AXE_WL-w.x;float deriv=dy-dot(w.yz,rd.xz);if(abs(deriv)>.035)t=max(0.,t-clamp(err/deriv,-.6,.6));}vec3 endP=ro+rd*t;return abs(endP.y-axeLevel(endP.xz))<.035&&t<95.?t:-1.;}
vec3 axeSurface(vec2 p,vec3 rd,float travel){vec3 w=axeWaves(p);vec3 n=normalize(vec3(-w.y,1.,-w.z));float nv=clamp(dot(n,-rd),0.,1.);float fr=.0204+.9796*pow(1.-nv,5.);vec3 refr=refract(rd,n,1./1.333);float ca=axeCaustic(p+refr.xz*.45);float contact=exp(-dot(p,p)*1.55);float patches=.28+.72*axeNoise(p*.77);float crest=clamp(w.x*9.+.5,0.,1.);float resolved=exp(-travel*.045);vec3 base=mix(vec3(.001,.013,.021),vec3(.008,.073,.067),patches)*(.53+.64*crest)+vec3(.31,.62,.48)*pow(ca,1.35)*resolved*.62;base*=1.-.49*contact;vec3 reflection=axeSky(reflect(rd,n));float grazing=pow(1.-nv,2.);reflection*=.8+.20*patches;float sparkle=max(0.,dot(reflect(rd,n),normalize(vec3(-.48,.61,.63))));float glint=pow(sparkle,mix(14.,72.,resolved))*resolved;vec3 col=mix(base,reflection,fr)+vec3(1.1,.86,.69)*glint+vec3(.10,.17,.14)*pow(max(0.,w.y*.9+w.z*.25),2.)*grazing;return mix(col,axeSky(vec3(rd.x,0.,rd.z)),1.-exp(-travel*.009));}
vec3 axeUnder(vec3 ro,vec3 rd,float t){float up=max(0.,rd.y);vec3 deep=mix(vec3(.002,.025,.052),vec3(.025,.26,.31),pow(up,.7));float travel=t>0.?t:9.;vec3 pt=ro+rd*6.;// Approximate light shafts from varying surface transmission, anchored in world coordinates.
float rayA=axeNoise(vec2(pt.x*.83+pt.z*.23,pt.z*.29+tm*.035));float rayB=environmentQuality>.5?axeNoise(vec2(pt.x*2.4+pt.z*.82,pt.z*.47-tm*.04)):rayA;float rays=pow(max(0.,rayA*.72+rayB*.28),3.);deep+=vec3(.12,.41,.36)*rays*smoothstep(-.35,.68,rd.y)*exp(-max(0.,AXE_WL-ro.y)*.16);if(t>0.){vec3 surfaceP=ro+rd*t;vec3 w=axeWaves(surfaceP.xz);vec3 n=normalize(vec3(-w.y,1.,-w.z));vec3 tr=refract(rd,-n,1.333);float incidence=clamp(dot(rd,n),0.,1.);float window=smoothstep(.66,.86,incidence)*step(.0001,dot(tr,tr));float fr=.0204+.9796*pow(1.-incidence,5.);vec3 through=axeSky(normalize(tr+vec3(.00001,0.,0.)))*vec3(.35,.70,.76);vec3 reflected=vec3(.007,.07,.10)+vec3(.18,.34,.32)*axeCaustic(surfaceP.xz);vec3 water=mix(reflected,through,window*(1.-fr)*.78);water+=vec3(.07,.22,.18)*axeCaustic(surfaceP.xz+vec2(.12,-.08));float visibility=exp(-t*.15)*smoothstep(.025,.15,rd.y);deep=mix(deep,axeVolume(water,t),.85*visibility);}
// Sparse suspended points, faded at distance. Screen-space samples anchored to a ray plane.
vec2 grid=rd.xy*vec2(52.,46.)+vec2(0.,tm*.14);vec2 cell=floor(grid);vec2 f=fract(grid)-vec2(axeHash(cell),axeHash(cell+17.));float size=.020+.025*axeHash(cell+31.);float mote=(1.-smoothstep(size,size+.025,length(f)))*step(.90,axeHash(cell+5.));deep+=vec3(.14,.22,.20)*mote*.20;return deep;}
// Avoid calculating the opposite side of the water plane for rays outside the crossing band.
vec3 axeAbove(vec3 ro,vec3 rd){if(rd.y>=0.)return axeSky(rd);vec3 hc=axeSky(vec3(rd.x,0.,rd.z));if(rd.y>=-.025)return hc;float t=axeIntersect(ro,rd);return t>=0.?mix(hc,axeSurface((ro+rd*t).xz,rd,t),smoothstep(.025,.14,-rd.y)):hc;}
vec3 axeBelow(vec3 ro,vec3 rd){float t=rd.y>.025?axeIntersect(ro,rd):-1.;return axeUnder(ro,rd,t);}
vec3 axeEnvironment(vec3 ro,vec3 rd){float signedY=ro.y-axeLevel(ro.xz);if(signedY>=.024)return axeAbove(ro,rd);if(signedY<=-.024)return axeBelow(ro,rd);return mix(axeBelow(ro,rd),axeAbove(ro,rd),smoothstep(-.024,.024,signedY));}
// Segment optical length below the same local surface used by the background.
float axeWetPath(vec3 a,vec3 b){float da=a.y-axeLevel(a.xz),db=b.y-axeLevel(b.xz);float fraction=0.;if(da<0.&&db<0.)fraction=1.;else if(da*db<0.)fraction=clamp(-min(da,db)/max(abs(da-db),.00001),0.,1.);return length(b-a)*fraction;}
vec3 axeGrade(vec3 c){c=max(c,vec3(0.));c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);return pow(clamp(c,0.,1.),vec3(1./2.2));}
`;
