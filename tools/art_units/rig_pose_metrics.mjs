/** Diagnostic measurements from posed Three.js bones. Nothing is clamped or applied at runtime. */
import * as T from '../../assets/visual/vendor/three.mjs';
const world=o=>o.getWorldPosition(new T.Vector3());
const angle=(a,b)=>a.lengthSq()<1e-14||b.lengthSq()<1e-14?null:T.MathUtils.radToDeg(a.angleTo(b));
const delta=(a,b)=>a.clone().sub(b);
const signed=(a,b,axis)=>T.MathUtils.radToDeg(Math.atan2(axis.dot(a.clone().cross(b)),a.dot(b)));
const project=(v,axis)=>v.addScaledVector(axis,-v.dot(axis)).normalize();
export function arm(actor, side){
 const bones=actor.bones;
 const [s,e,w,f,i,p]=['upperarm','lowerarm','hand','middle_01','index_01','pinky_01'].map(k=>world(bones[k+'_'+side]));
 const upper=delta(e,s),fore=delta(w,e),lead=delta(f,w);
 const axis=fore.clone().normalize(),up=project(delta(e,s),axis),palmCross=project(delta(i,p),axis);
 const local=v=>actor.group.worldToLocal(v.clone());
 const s0=local(s),e0=local(e),w0=local(w);
 return {elbowOpen:angle(delta(s,e),fore),wristFlex:angle(fore,lead),wristRoll:signed(up,palmCross,axis),
   inward:(side==='l'?1:-1)*(s0.x-e0.x),wristAcross:(side==='l'?-1:1)*w0.x,
   shoulder:s,elbow:e,wrist:w,palm:w.clone().lerp(f,.68),upperM:upper.length(),foreM:fore.length()};
}
export function armPair(actor){
 const left=arm(actor,'l'),right=arm(actor,'r');
 return {left,right,palmSeparation:left.palm.distanceTo(right.palm)};
}
export function foot(actor,side,target){
 const anchor=world(actor.bones['foot_'+side]);
 return {anchor,contactError:target?anchor.distanceTo(target):null};
}
/** A diagnostic flag, not a medical range or a verdict without a scene-specific target. */
export function flags({left,right,palmSeparation},limits={}){
 const min=limits.elbowOpen??32,max=limits.wristFlex??70,gap=limits.freePalmGap??0;
 return ['left','right'].flatMap((side,i)=>{
  const a=i?right:left;
  const out=[];
  if(a.elbowOpen===null||a.wristFlex===null)out.push(side+':degenerate');
  else{
   if(a.elbowOpen<min)out.push(side+':compressed-elbow');
   if(a.wristFlex>max)out.push(side+':wrist-bend');
  }
  return out;
 }).concat(palmSeparation<gap?'palms:near':[]);
}
