// The two independent holders approach different edges of the same original lead sheet.
// The clamp runs only on its specifically authored, lawful take. No camera or story state is read.
import * as T from './vendor/three.mjs';
export function refineCourtPage(actors,leaf,t,{H,world,frame,basis,solve,turnTip}){
 // After the giver withdraws, the holder settles the original page toward the
 // lower chest. Rotate about the held edge, not the page centre or the camera.
 const settle=H(t,57.88,59.72)*(1-H(t,69.0,76.0));
 if(settle>0){
  const grip=new T.Vector3(.033,0,.081).applyQuaternion(leaf.quaternion);
  const tilt=new T.Quaternion().setFromEuler(new T.Euler(-0.38*settle,0.45*settle,0.0*settle,'XYZ'));
  leaf.position.add(grip).sub(grip.clone().applyQuaternion(tilt));
  leaf.position.addScaledVector(new T.Vector3(0.0,-0.035,0.0),settle);
  leaf.quaternion.premultiply(tilt);leaf.updateMatrixWorld(true);
 }
 const giver=H(t,45.10,48.3)*(1-H(t,58.45,59.42)),receiver=H(t,52.85,54.24)*(1-H(t,87.4,90));
 for(const [role,side,w] of [['nina','l',giver],['adultb','r',receiver]]){
  if(w<=0)continue;const a=actors[role],b=a.bones,su='_'+side;
  const retreat=side==='l'?.150*H(t,57.57,58.43):.138*(1-H(t,54.25,56.30));
  const drop=side==='l'?.150*H(t,57.60,58.28):0;
  const pt=(u,h,v)=>{const p=leaf.localToWorld(side==='l'?new T.Vector3(.1152+v+retreat,h,-u-.024):new T.Vector3(u+.033,h,.081+v+retreat));p.y-=drop;return p;};
  const org=pt(0,0,0),dir=(x,y,z)=>pt(x,y,z).sub(org).normalize(),inward=dir(0,0,-1),normal=dir(0,1,0),across=dir(side==='l'?1:-1,0,0);
  const hand=b['hand'+su],arm=b['upperarm'+su],elbow=b['lowerarm'+su];
  const rest=frame(hand),cur=basis(world(b['middle_01'+su]).sub(world(hand)),world(b['index_01'+su]).sub(world(b['pinky_01'+su])));
  const wanted=basis(inward.clone().addScaledVector(normal,-.13),across.clone().addScaledVector(normal,side==='l'?.405:.38)).multiply(cur.invert()).multiply(rest);
  const wrist=side==='l'?pt(-.0094,.0007,.1225):pt(.0433,-.0327,.080);
  const dock=wrist.clone().addScaledVector(inward,-.24).addScaledVector(normal,-.095).addScaledVector(across,-.025);
  if(side==='r' && t < 54.24){
   // Swing the reach direction around the shoulder rather than through it.
   // Transport the elbow plane along that arc; blending pole points directly
   // through the reach axis used to flip the elbow while the hand approached.
   const a0=world(arm),from=world(hand).sub(a0),to=wrist.clone().sub(a0);
   const travel=from.clone().lerp(to,w);
   const length=T.MathUtils.lerp(from.length(),to.length(),w);
   from.normalize();to.normalize();
   const bend=(v,axis)=>v.addScaledVector(axis,-v.dot(axis)).normalize();
   const start=bend(world(elbow).sub(a0),from),end=bend(dock.clone().sub(a0),to);
   const swing=new T.Quaternion().setFromUnitVectors(from,to);
   const carried=start.clone().applyQuaternion(swing);
   const twist=Math.atan2(to.dot(carried.clone().cross(end)),carried.dot(end));
   const part=new T.Quaternion().slerp(swing,w),
         line=from.applyQuaternion(part),sideVec=start.applyQuaternion(part).applyAxisAngle(line,w*twist);
   // Do not swing the wrist above its target. Preserve the keyed approach
   // height while leaving clearance in front of the shoulder at mid-reach.
   const offset=line.clone().multiplyScalar(length);offset.y=travel.y;
   const projected=offset.clone().normalize();
   sideVec.applyQuaternion(new T.Quaternion().setFromUnitVectors(line,projected));
   solve(arm,elbow,hand,a0.clone().add(offset),a0.clone().add(sideVec));
  }else solve(arm,elbow,hand,world(hand).lerp(wrist,w),world(elbow).lerp(dock,w));
  hand.quaternion.copy(frame(hand.parent).invert().multiply(rest.slerp(wanted,w)));hand.updateWorldMatrix(true,true);
  for(const [k,f] of ['thumb','index','middle','ring','pinky'].entries()){
   const above=k===0?1:-1,one=b[f+'_01'+su],two=b[f+'_02'+su],three=b[f+'_03'+su],sgn=side==='l'?1:-1;
   const tip=pt([0,0,-.019,-.036,-.052][k]*sgn,k===0?(side==='l'?.0104:.0113):above*(k===1?.0045:.007),k>1?(k-1)*.006:(k===0&&side==='l'?-.008:0));
   const towards=inward.clone().addScaledVector(normal,-above*.48).addScaledVector(across,k===0?-.3:.04).normalize();
   const length=(side==='l'?[.0303,.0272,.0265,.023,.020]:[.027,.0245,.0233,.021,.018])[k];
   const first=world(one),mid=world(two),last=world(three),reach=first.distanceTo(mid)+mid.distanceTo(last);
   const target=k<2?tip.clone().addScaledVector(towards,-length):first.clone().addScaledVector(inward,reach*.82).addScaledVector(normal,-.018).addScaledVector(across,.003*(k-2));
   const pole=first.clone().addScaledVector(normal,above*.080).addScaledVector(across,k===0?.025:-.007);
   solve(one,two,three,world(three).lerp(target,w),pole);turnTip(a,f+'_03'+su,towards,w);
  }
 }
}
