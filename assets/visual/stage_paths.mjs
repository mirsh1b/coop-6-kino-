// Fixed walking paths, foot travel and station blocking for procedural scenes.
// This module returns the same commanded poses and owns no scene, tickets, or renderer.
import * as T from './vendor/three.mjs';
import {V,B,clamp,H,mix,PI} from './stage_space.mjs';

export function curve(points){
 const pts=points.map(p=>B(p[0],p[1],0)),c=new T.CatmullRomCurve3(pts,false,'centripetal');const len=c.getLength();
 return {len,at:s=>c.getPointAt(clamp(s/len)),forward:s=>c.getTangentAt(clamp(s/len)).normalize()};
}
const paths={
 entryD:curve([[-2.67,1.33],[-2.10,1.22],[-1.85,1.14],[-1.69,1.11]]),
 exitD:curve([[-1.69,1.11],[-1.14,.99],[-.05,.94],[.85,1.44],[1.75,2.36],[2.30,3.55],[2.35,4.18]]),
 exitV:curve([[.30,2.35],[.65,2.66],[.98,2.91],[1.25,3.16]]),
 passV:curve([[1.25,3.16],[1.55,3.27],[1.98,3.32],[2.40,3.67],[2.60,4.30]]),
 yardA:curve([[-.10,2.14],[-.30,1.97],[-.44,1.80]]),yardC:curve([[-.44,1.80],[.38,2.04],[1.35,2.10],[2.24,1.91],[2.67,1.41],[3.02,1.17]]),yardD:curve([[-.84,1.46],[-1.40,1.62],[-2.11,1.70],[-2.37,1.94]]),dragD:curve([[-2.37,1.94],[-2.65,1.96],[-3.02,1.98]]),
};
export function footing(path,p,settle=false){
 const s=clamp(p)*path.len,pos=path.at(s),forward=path.forward(s);let yaw=Math.atan2(forward.x,forward.z);
 const stride=.93; const feet={};
 // Only procedural walks opt in: original measured clip paths retain their
 // exact previously calibrated support marks and lift.
 const gaitWeight=settle?H(s,0,.34)*H(path.len-s,0,.36):1;const stepPitch={};
 for(let i=0;i<2;i++){
  const side=i===0?'l':'r',phase=i===0?.0:.5;
  const n=s/stride+phase,idx=Math.floor(n),f=n-idx,t=clamp((f-.52)/.48),soft=t*t*(3-2*t);
  // Station stays fixed during support. A free foot travels to the next mark.
  const station=clamp(((idx-phase+.22)+soft)*stride,0,path.len);
  const a=path.at(station),dir=path.forward(station);const lateral=V(dir.z,0,-dir.x).multiplyScalar((i===0?1:-1)*.142);
  feet[side]=a.add(lateral);feet[side].y=.074+.075*Math.sin(PI*t)*gaitWeight;
  // Mid-flight ankle flexes before the next plant; never rotate a support foot.
  if(settle)stepPitch[side]=.19*Math.sin(2*PI*t)*Math.sin(PI*t)*gaitWeight;
 }
 return {pos,yaw,feet,travel:s,pelvis:.019*Math.sin((s/stride)*4*PI-.7)*gaitWeight,...(settle?{gaitWeight,stepPitch,walkLean:.052*gaitWeight,walkSway:.016*Math.sin(s/stride*2*PI)*gaitWeight}:{})};
}
const walk=(path,p)=>footing(path,p,true);
export function still(x,y,yaw){return {pos:B(x,y,0),yaw,travel:0,pelvis:0};}
// Two office turns at an existing stop, not a new walk or a root path.
// The next stance owns its old exact marks. Bring each foot to it while
// the opposite foot bears weight, with the original shot clock untouched.
function plantedTurn(from,to,t,start,finish,feet){
 const turn=H(t,start,finish),ag=from.yaw+Math.atan2(Math.sin(to.yaw-from.yaw),Math.cos(to.yaw-from.yaw))*turn;
 const mark=(m,k)=>m.feet?.[k]||m.pos.clone().add(V(k==='l'?.139:-.139,.075,k==='l'?-.035:.035).applyAxisAngle(V(0,1,0),m.yaw));
 const steps={};
 for(const [k,lo,hi,lift] of feet){
  const u=clamp((t-lo)/(hi-lo)),stride=u*u*(3-2*u);
  const a=mark(from,k).lerp(mark(to,k),stride);a.y+=lift*Math.sin(Math.PI*u)**1.5;steps[k]=a;
 }
 return {pos:from.pos,yaw:ag,feet:steps,pelvis:mix(from.pelvis,to.pelvis,turn),
  turnArm:mix(Math.sin(from.travel/.93*2*PI)*(from.gaitWeight??1),Math.sin(to.travel/.93*2*PI)*(to.gaitWeight??1),turn)};
}
// Only the photographed A exit. The handle is already part of set01's moving
// leaf: local centre (-1.07,-.078,.96) from the authored right-side hinge.
// A real pull takes the latch off the stop; the leaf coasts after the release.
const exitAApproach=curve([[.30,2.35],[.78,2.58],[1.24,2.89],[1.40,3.04],[1.61,3.26]]);
const exitAYield=curve([[1.61,3.26],[1.51,3.02],[1.55,2.77],[1.80,2.51],[2.13,2.30],[2.51,2.13],[2.84,2.04]]);
const exitAFollow=curve([[2.84,2.04],[2.63,2.22],[2.51,2.45],[2.49,2.90],[2.54,3.30],[2.60,3.78],[2.65,4.34]]);
const exitATravel=(t,a,b)=>{const u=clamp((t-a)/(b-a)),r=.16;return u<r?u*u/(2*r*(1-r)):u>1-r?1-(1-u)*(1-u)/(2*r*(1-r)):(u-r/2)/(1-r);};
const exitAClear=curve([[-1.69,1.11],[-1.14,.99],[-.05,.94],[.85,1.44],[1.75,2.36],[2.30,3.55],[2.31,4.19],[2.17,4.79],[2.13,5.18]]);
export function aDoorSwing(t){return H(t,1.6,3.6)*(1-H(t,9.45,10.6))*1.47;}
function exitA(role,t){
 if(role==='denis'){
  const start=still(-1.69,1.11,.12);if(t<.35)return start;
  if(t<1.46)return plantedTurn(start,walk(exitAClear,0),t,.35,1.46,[['l',.37,.85,.034],['r',.88,1.43,.037]]);
  return walk(exitAClear,H(t,2.12,9.35));
 }
 if(role!=='vera')return null;
 const approach=()=>walk(exitAApproach,1), yieldStart=()=>walk(exitAYield,0);
 const m=t<.40?plantedTurn(still(.30,2.35,-.63),walk(exitAApproach,0),t,0,.4,[['r',.008,.18,.022],['l',.19,.395,.029]]):
  t<1.6?walk(exitAApproach,exitATravel(t,.40,1.60)):
  t<2.62?plantedTurn(approach(),yieldStart(),t,1.99,2.62,[['r',2.00,2.27,.030],['l',2.30,2.60,.035]]):
  t<4.71?walk(exitAYield,exitATravel(t,2.62,4.71)):
  t<6.28?plantedTurn(walk(exitAYield,1),walk(exitAFollow,0),t,4.71,6.28,[['r',4.73,5.35,.034],['l',5.38,6.24,.042]]):walk(exitAFollow,H(t,6.92,10.15));
 const hold=H(t,.86,1.53)*(1-H(t,2.43,2.84));
 if(hold>0){const release=H(t,2.02,2.43),rad=aDoorSwing(t),pivot=B(3.02,3.67,0);
  const at=(x,y,z)=>B(x,y,z).applyAxisAngle(V(0,1,0),rad).add(pivot);
  const v=at(-1.125-.47*release,-.112-.12*release,.972-.07*release);
  m.elbows={l:at(-1.54,-.27,1.02)};m.drop=-.070*hold;m.spine=[.093*hold,0,0];
  m.hands={l:{space:'world',values:[v.x,-v.z,v.y,hold],pad:'palm_locked',grip:hold*.58*(1-release)}};}
 return m;
}
export function motion(role,set,setup,t,st,variant){
 if(set==='office'){
  if(setup==='exit'){
   if(variant==='A'||variant==='B'){const authored=exitA(role,t);if(authored)return authored;}
   if(role==='denis')return walk(paths.exitD,H(t,2.2,8.0));
   if(role==='vera'){
    if(t<3.70)return walk(paths.exitV,H(t,.25,3.7));
    if(t<4.76)return plantedTurn(walk(paths.exitV,1),walk(paths.passV,0),t,3.70,4.76,
     [['r',3.71,4.04,.029],['l',4.08,4.70,.052]]);
    return walk(paths.passV,H(t,6.80,10.15));
   }
  }
  if(role==='denis'){
    if(setup==='printer'){
     if(st<4.90)return walk(paths.entryD,H(st,.4,4.9));
     if(st<5.84)return plantedTurn(walk(paths.entryD,1),still(-1.69,1.11,.12),st,4.90,5.84,
      [['l',4.93,5.30,.036],['r',5.35,5.77,.048]]);
    }
    return still(-1.69,1.11,.12);
  }
  if(role==='vera')return still(.30,2.35,-.63);
 }else{
  const west=['A','C'].includes(variant);
  if(role==='denis')return still(west?.37:.16,west?1.87:1.91,west?-.68:-.15);
  if(role==='vera')return still(west?1.1:.88,west?2.73:1.88,west?-1.31:-.22);
  if(role==='anton'){
    if(variant==='C'){const m=walk(paths.yardC,H(t,.45,6.20));m.yaw=mix(mix(m.yaw,2.90,H(t,4.2,6.85)),5.11,H(t,9.25,12.25));return m;}
    if(variant==='D'){const m=walk(t<7.05?paths.yardD:paths.dragD,t<7.05?H(t,.35,6.6):H(t,8.35,12.95));m.yaw=mix(m.yaw,2.85,H(t,3.9,6.5));if(t>=7.05){const foot=(side,a,b)=>{const shift=.325*a+.325*b;return B(-2.37+(side==='l'?-.135:.135)-shift,1.94+(side==='l'?.045:-.035)+.04*shift/.65,.074+.043*(Math.sin(PI*a)+Math.sin(PI*b)));};m.feet={l:foot('l',H(t,8.31,9.75),H(t,10.95,12.12)),r:foot('r',H(t,9.61,10.94),H(t,12.06,13.07))};}
    m.drop=-.205*H(t,4.6,6.95);m.spine=[.20*H(t,4.6,6.95),0,0];return m;}
    return still(west?-.37:-.56,west?1.45:1.90,west?.54:-.15);
  }
 }
 return still(0,0,0);
}
