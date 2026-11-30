// Canonical 11.6s reference choreography. World units: Y up, +Z toward viewer.
// Shell is stationary in world space. The bottle clears the front rim before sinking.
const easeRange=(x,a,b)=>{const t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t)};
export function samplePose(progress){
 const t=Math.max(0,Math.min(1,progress))*11.6;
 const lid=1.75*easeRange(t,1.15,2.55);
 const raise=easeRange(t,5.35,5.85),turn=easeRange(t,5.85,6.55),land=easeRange(t,6.55,7.12),exit=easeRange(t,7.25,7.82),sink=easeRange(t,7.82,9.15);
 // Center the full-scale bottle in the closed cavity. It remains physically present
 // throughout the opening; depth occlusion replaces the old visibility jump.
 const bottle=[0,.0325+.6925*raise-.165*land-1.72*sink,.025+.195*raise+1.43*exit,Math.PI/2*(1-turn)];
 const horizon=easeRange(t,5.75,7.15),dive=easeRange(t,7.75,9.0);
 const overhead= easeRange(t,1.35,2.55)*(1-horizon);
 const camera=[0,4.8+.45*overhead-3.75*horizon-2.35*dive,2.5+3.2*horizon-2.3*dive];
 const target=[0,.03+.25*overhead+.36*horizon-1.24*dive,.04-.28*overhead+1.36*dive];
 return {t,lid,bottle,visible:true,camera,target,depth:dive,horizon,scale:.64,waterLevel:-.18};
}
// Independent shape-distance approximation used for collision regression. Same shell surface
// definition as the renderer; evaluate body, neck and cap sample points in world coordinates.
function shellDistance(x,y,z){const a=Math.atan2(x,z+.8601),width=.57+.48*easeRange(z,-.95,.30),rr=Math.hypot(x/width,(z-.02)/1.02),flare=easeRange(Math.hypot(x,z+.86),.10,.72),flute=Math.cos(a*23)*flare,edge=1+.029*flute;const sy=-.30*(1-rr*rr)+.036*flute*rr*rr+.004*Math.cos(a*69)*flare*rr;const thickness=.039+.013*easeRange(rr,.78,1);const d0=Math.abs(y-sy)-thickness,d1=(rr-edge)*.62;return Math.hypot(Math.max(d0,0),Math.max(d1,0))+Math.min(Math.max(d0,d1),0)-.009;}
export function shellClearance(p,x,y,z){const angle=p.lid,c=Math.cos(angle),s=Math.sin(angle),q=z+.85;const ly=c*y-s*q,lz=s*y+c*q-.85;return Math.min(shellDistance(x,y,z),shellDistance(x,-ly+.065,lz));}
// Samples a conservative union of boxes enclosing the actual body, neck, cap and label.
export function bottleClearance(p){let d=Infinity;const [bx,by,bz,a]=p.bottle,c=Math.cos(a),s=Math.sin(a),sc=p.scale;
 for(const [cy,ex,ey,ez] of [[0,.37,.47,.26],[.45,.145,.095,.145],[.64,.23,.13,.20],[0,.25,.195,.29]])for(let i=0;i<=6;i++)for(let j=0;j<=8;j++)for(let k=0;k<=6;k++){const x=(i/3-1)*ex*sc,y=(cy+(j/4-1)*ey)*sc,z=(k/3-1)*ez*sc;d=Math.min(d,shellClearance(p,bx+x,by+c*y+s*z,bz-s*y+c*z));}return d;}
