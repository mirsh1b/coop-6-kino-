// Numerical, per-ticket cinematic tracks only. No campaign graph, media lookup
// or network access. Coordinates in authored tracks are Blender metres, Z-up.
const linear=new WeakSet();
const clamp=(v,l=0,h=1)=>Math.max(l,Math.min(h,v)),rads=x=>x*Math.PI/180;
// Secondary acting is a pure sample of the same film/idle clock as the rig.
// A stable role key gives even background players different rhythms; nothing is
// carried between frames, so a back-seek, alternate lens or skipped frame agrees.
const actorRhythms=new Map();
const smooth=u=>{u=clamp(u);return u*u*(3-2*u);};
function unit(key,slot,salt=0){
 let x=(key^Math.imul(slot+1,0x9e3779b1)^Math.imul(salt+1,0x85ebca6b))>>>0;
 x=Math.imul(x^(x>>>16),0x7feb352d);x=Math.imul(x^(x>>>15),0x846ca68b);
 return ((x^(x>>>16))>>>0)/4294967296;
}
function actorRhythm(role){let r=actorRhythms.get(role);if(r)return r;
 let key=2166136261;for(let i=0;i<role.length;i++)key=Math.imul(key^role.charCodeAt(i),16777619)>>>0;
 r={key,breath:3.3+1.25*unit(key,0),blink:3.45+1.60*unit(key,1),gaze:2.1+1.9*unit(key,2),shift:5.8+2.7*unit(key,3),phase:unit(key,4)};
 actorRhythms.set(role,r);return r;
}
function asymmetricPulse(t,at,close,open){const d=t-at;
 return d<0?smooth((d+close)/close):1-smooth(d/open);
}
function blinkAt(clock,r,side){
 const time=clock+r.phase*r.blink+side*.009,slot=Math.floor(time/r.blink),u=time-slot*r.blink;
 const at=r.blink*(.26+.48*unit(r.key,slot,1));
 const primary=asymmetricPulse(u,at,.061+.018*unit(r.key,slot,2),.108+.035*unit(r.key,slot,3));
 // A rare second blink rather than blinking in pairs on every cycle.
 const repeat=unit(r.key,slot,4)>.82?asymmetricPulse(u,at+.255,.056,.112)*.86:0;
 return Math.max(primary,repeat);
}
function heldLook(clock,r,settle=.17){
 const t=clock+r.phase*r.gaze,slot=Math.floor(t/r.gaze),u=t-slot*r.gaze;
 const transition=smooth(u/settle),xy=salt=>2*((1-transition)*unit(r.key,slot-1,salt)+transition*unit(r.key,slot,salt))-1;
 return [xy(5),xy(6)];
}
export function secondaryActing(role,clock,voice=0){
 const r=actorRhythm(role);clock=Number.isFinite(clock)?Math.max(0,clock):0;voice=clamp(Number.isFinite(voice)?voice:0);
 const t=clock+r.phase*r.breath,u=t/r.breath-Math.floor(t/r.breath);
 const breath=(u<.37?smooth(u/.37):1-smooth((u-.37)/.63))-.5;
 const weight=Math.sin(clock*2*Math.PI/r.shift+r.phase*2*Math.PI);
 const [lookX,lookY]=heldLook(clock,r),[headX,headY]=heldLook(clock-.085,r,.40),pulse=.5+.5*Math.sin(clock*11.7+r.phase*5+.42*Math.sin(clock*5.4));
 const restL=.16+.045*unit(r.key,0,9),restR=restL-.026;
 return {breath:breath*.024,bob:breath*.0032,weight,lookX,lookY,
  neckPitch:.021*headY+.009*weight,headYaw:.032*headX,headRoll:.013*weight-.006*headX,
  // Mouth amplitude is still exclusively the caller's authorized speech envelope.
  jaw:.48*voice,round:.24*voice*(.22+.78*pulse),brow:.035+.055*Math.max(0,lookY)+.13*voice,
  blinkL:restL+(1-restL)*blinkAt(clock,r,0),blinkR:restR+(1-restR)*blinkAt(clock,r,1),
  press:(.075+.065*(1-weight))*(1-voice),corner:.025+.033*Math.max(0,weight),
  outerBrow:.043+.065*Math.max(0,lookY)+.09*voice};
}
// Two visible conversation actions on the opening office scene's existing
// shared 15.450–17.883 and 18.450–22.232s cues. No private dialogue drives
// whole-body geometry. These anticipations, strokes and settles are authored
// film time (the same pose from either lens) and never touch the held left hand.
export function openingConversation(role,setup,sec){
 if(!['printer','partner','record','radio'].includes(setup))return null;
 const rise=(a,b)=>smooth((sec-a)/(b-a)),beat=(a,b,c,d)=>rise(a,b)*(1-rise(c,d));
 if(role==='vera'){
  const glance=beat(14.96,15.42,17.67,18.42),ask=beat(15.23,15.83,16.58,17.21),again=beat(16.50,16.87,17.69,18.23);
  return {gesture:Math.max(ask,.70*again),headYaw:-.17*glance,headPitch:-.035*glance+.045*again,eye:-.21*beat(14.78,15.06,17.67,18.27),lean:.038*glance,shift:.019*glance};
 }
 if(role==='denis'){
  const glance=beat(17.91,18.58,21.93,22.64),first=beat(18.47,19.01,19.81,20.36),again=beat(20.24,20.91,21.72,22.47);
  return {gesture:Math.max(.82*first,again),headYaw:.18*glance,headPitch:.036*first-.062*again,eye:.24*beat(17.72,17.97,21.96,22.47),lean:.044*glance,shift:-.024*glance};
 }
 return null;
}
function validate(arr,width,name){if(!Array.isArray(arr)||!arr.length||arr.length>192)throw Error('Пустой/слишком длинный трек: '+name);
 let last=-Infinity;for(const k of arr){if(k.length!==width||k.some(x=>!Number.isFinite(x)||Math.abs(x)>20000)||k[0]<last)throw Error('Повреждены отметки '+name);last=k[0];}return arr;}
function part(arr,sec){let i=0;while(i<arr.length-1&&arr[i+1][0]<=sec)i++;let j=Math.min(arr.length-1,i+1),len=arr[j][0]-arr[i][0];let f=len?clamp((sec-arr[i][0])/len):0;if(!linear.has(arr))f=f*f*(3-2*f);return [i,j,f];}
export function sample(arr,sec){const [i,j,f]=part(arr,sec);return arr[i].slice(1).map((a,k)=>a+(arr[j][k+1]-a)*f);}
export function readClip(raw,makeCurve){
 if(raw?.version!==1||!['shot','scene','take'].includes(raw.clock)||!Number.isFinite(raw.duration)||raw.duration<=0)throw Error('Повреждена постановочная запись.');
 const actors=new Map(),props=new Map();validate(raw.camera,8,'объектив');if(raw.cameraRoll)validate(raw.cameraRoll,2,'горизонт');
 if(Object.keys(raw.actors||{}).length>20||Object.keys(raw.props||{}).length>55)throw Error('Слишком много объектов в записи.');
 for(const [id,a] of Object.entries(raw.actors||{})){
  if(!/^[a-z][a-z0-9_]{0,30}$/.test(id))throw Error('Неизвестный актёр.');
  if(a.costume!==undefined&&a.costume!=='everyday')throw Error('Неизвестный сценический костюм.');
  // A local, authored tableau can settle a posed figure on its side and, independently,
  // hold its exact phase. No role, story condition, network field or extra asset is implied.
  if(a.tableau){validate(a.tableau,3,'наклон позы');if(a.tableau.some(k=>k[0]<0||k[0]>raw.duration||Math.abs(k[1])>95||Math.abs(k[2])>.8))throw Error('Неверная поза.');}
  if(a.freezeAt!==undefined&&(!Number.isFinite(a.freezeAt)||a.freezeAt<0||a.freezeAt>raw.duration))throw Error('Неверная остановка позы.');
  validate(a.root,4,id);const seg=[];for(let i=0;i<a.root.length-1;i++){const A=a.root[i],B=a.root[i+1];seg.push(Math.hypot(B[1]-A[1],B[2]-A[2])>.025?makeCurve([[A[1],A[2]],[B[1],B[2]]]):null);}
  for(const name of ['spine','neck'])if(a[name])validate(a[name],4,name);
  if(a.shoulderLead){const h=a.shoulderLead;
   if(!['l','r'].includes(h.focus)||a.hands?.[h.focus]?.space!=='world')throw Error('Для плеча нет собственной мировой цели.');
   for(const side of ['l','r']){const k=validate(h[side],3,'подвод плеча');
    if(k.some(([t,mm,up])=>t<0||t>raw.duration||Math.abs(mm)>35||Math.abs(up)>12))throw Error('Недопустимый сдвиг плеча.');}}
  if(a.elbows){for(const [side,v] of Object.entries(a.elbows)){if(!['r','l'].includes(side))throw Error('Неизвестный локоть.');validate(v,4,'опора локтя');}}
  if(a.feet){for(const [side,v] of Object.entries(a.feet)){if(!['r','l'].includes(side))throw Error('Неизвестная стопа.');validate(v,4,'опорная стопа');}}if(a.drop)validate(a.drop,2,'опора');if(a.elevation)validate(a.elevation,2,'высота ступени');if(a.visible)validate(a.visible,2,'видимость роли');for(const h of Object.values(a.hands||{})){if(!['local','world'].includes(h.space))throw Error('Система кисти.');validate(h.keys,5,'кисть');if(h.grip)validate(h.grip,2,'пальцы');
   // An authored local finger shape on a specific contact, not a global pose.
   if(h.digitPose!==undefined){const q=h.digitPose;
    if(!q||h.pad!=='palm_locked'||!q.joints||Array.isArray(q.joints)||typeof q.joints!=='object'||!Object.keys(q.joints).length||Object.keys(q.joints).length>15||Object.entries(q.joints).some(([n,v])=>!/^(thumb|index|middle|ring|pinky)_0[123]$/.test(n)||!Array.isArray(v)||v.length!==3||v.some(x=>!Number.isFinite(x)||Math.abs(x)>45)))throw Error('Неверные фаланги хвата.');
    validate(q.weight,2,'форма хвата');if(q.weight.some(([t,k])=>t<0||t>raw.duration||k<0||k>1))throw Error('Неверная доля хвата.');}
   // Switch the contact solver only at an explicitly keyed fully free hand.
   // No discontinuity in a live hold, before a backward seek, or on old clips.
   if(h.palmLockFrom!==undefined&&!(h.pad==='palm'&&Number.isFinite(h.palmLockFrom)&&h.palmLockFrom>=0&&h.palmLockFrom<=raw.duration&&h.keys.some((k,i)=>i>0&&i<h.keys.length-1&&k[0]===h.palmLockFrom&&h.keys[i-1][4]===0&&k[4]===0&&h.keys[i+1][4]===0)))throw Error('Нужна свободная кисть до смены хвата.');}
  if(raw.baked){for(const k of Object.values(a.feet||{}))linear.add(k);for(const h of Object.values(a.hands||{})){linear.add(h.keys);if(h.grip)linear.add(h.grip);if(h.digitPose)linear.add(h.digitPose.weight);}for(const n of ['drop','elevation'])if(a[n])linear.add(a[n]);}
  actors.set(id,{...a,seg});}
 for(const [id,p] of Object.entries(raw.props||{})){if(!/^[a-z][a-z0-9_]{0,32}$/.test(id))throw Error('Неизвестный реквизит.');
 if(p.courtEdge!==undefined&&(id!=='night_nina_page'||p.courtEdge!==true||raw.clock!=='take'||raw.duration!==135||!p.transform||!actors.get('nina')?.hands?.l||!actors.get('adultb')?.hands?.r))throw Error('Неверные точки передачи листа.');
 if(p.edgePinch!==undefined){
  if(id!=='sheet'||!p.transform||!Array.isArray(p.edgePinch)||(p.edgePinch.length<1||p.edgePinch.length>2)||new Set(p.edgePinch.map(x=>x?.actor)).size!==p.edgePinch.length||p.edgePinch.some(g=>!g||!actors.get(g.actor)?.hands?.[g.hand]||!['l','r'].includes(g.hand)||!Number.isFinite(g.x)||Math.abs(g.x)>.09))throw Error('Неверные точки хвата листа.');
 }
 if(p.holdChain&&(!Array.isArray(p.holdChain)||p.holdChain.length>5))throw Error('Слишком много передач.');for(const hold of (p.holdChain||[])){if(!actors.has(hold.actor)||!['l','r'].includes(hold.hand)||!['palm','device'].includes(hold.socket||'device'))throw Error('Не задан участник передачи.');validate(hold.weight,2,'передача');if(hold.offset&&(!Array.isArray(hold.offset)||hold.offset.length!==3||hold.offset.some(x=>!Number.isFinite(x)||Math.abs(x)>.5)))throw Error('Неверное смещение хвата.');}
 if(p.held){if(p.held.socket&&!['palm','device'].includes(p.held.socket))throw Error('Неизвестный хват.');if(!actors.has(p.held.actor)||!['l','r'].includes(p.held.hand))throw Error('Не задан держатель предмета.');validate(p.held.weight,2,'хват');}
 if(p.worn!==undefined){const h=p.worn,vec=(a,max)=>a===undefined||(Array.isArray(a)&&a.length===3&&a.every(x=>Number.isFinite(x)&&Math.abs(x)<=max));
  if(!h||typeof h!=='object'||Array.isArray(h)||Object.keys(h).some(k=>!['actor','bone','offset','rotation'].includes(k))||!actors.has(h.actor)||['constructor','prototype','__proto__'].includes(h.actor)||!['lowerarm_r','upperarm_l'].includes(h.bone)||!vec(h.offset,.45)||!vec(h.rotation,180)||['held','holdChain','transform'].some(k=>Object.hasOwn(p,k)))throw Error('Неверное крепление костюма в плане.');}
 if(p.transform)validate(p.transform,8,id);if(p.visible)validate(p.visible,2,id);for(const q of Object.values(p.morph||{}))validate(q,2,id); props.set(id,p);}
 return {clock:raw.clock,duration:raw.duration,camera:raw.camera,cameraRoll:raw.cameraRoll,actors,props};
}
export function trackTime(c,ms,ctx){return clamp((c.clock==='take'?ctx.takeTimeMs:c.clock==='scene'?ctx.sceneTimeMs:ms)/1000||0,0,c.duration);}
export function block(c,role,t,footing,still){const a=c.actors.get(role);if(!a)return null;
 const phase=a.freezeAt!==undefined&&t>=a.freezeAt?a.freezeAt:null;if(phase!==null)t=phase;
 const [i,j,f]=part(a.root,t),A=a.root[i],D=a.root[j],path=a.seg[i];
 const yaw=rads(A[3]+((((D[3]-A[3]+540)%360)-180)||0)*f);
 const m=path?footing(path,f):still(A[1],A[2],yaw);m.yaw=yaw;
 const get=(k,z)=>a[k]?sample(a[k],t):z;m.elevation=get('elevation',[0])[0];m.visible=get('visible',[1])[0]>.5;m.drop=get('drop',[0])[0];m.spine=get('spine',[0,0,0]).map(rads);m.neck=get('neck',[0,0,0]).map(rads);
 if(phase!==null)m.heldPhase=phase;if(a.tableau)m.tableau=sample(a.tableau,t);
 m.hands={};for(const [id,h] of Object.entries(a.hands||{})){m.hands[id]={space:h.space,pad:h.palmLockFrom!==undefined&&t>=h.palmLockFrom?'palm_locked':h.pad||null,values:sample(h.keys,t),grip:h.grip?sample(h.grip,t)[0]:0};if(h.digitPose)m.hands[id].digitPose={joints:h.digitPose.joints,weight:sample(h.digitPose.weight,t)[0]};}
 if(a.shoulderLead){const h=a.shoulderLead;m.shoulderLead={focus:h.focus,l:sample(h.l,t),r:sample(h.r,t)};}
 if(a.elbows){m.elbows={};for(const [side,table] of Object.entries(a.elbows)){const [x,y,z]=sample(table,t);m.elbows[side]=m.pos.clone().set(x,z,-y);}}
 if(a.feet){m.feet={};for(const [side,table] of Object.entries(a.feet)){const [x,y,z]=sample(table,t);const f=m.pos.clone();f.set(x,z,-y);m.feet[side]=f;}m.fixedFeet=true;if(c.clock==='take')m.pelvis=0;}
 return m;
}
export function applyProps(w,c,t,T,B){for(const [id,p] of c.props){
 let entry=w.n[id];if(!entry){let o=w.scenery.getObjectByName(id);if(!o)throw Error('В декорации нет обязательного подвижного узла.');entry=w.n[id]={o,p:o.position.clone(),q:o.quaternion.clone(),s:o.scale.clone()};}
 const o=entry.o;
 // A scene-local powered feed follows the approved sheet track until its drive stops.
 if(o.userData?.returnFeeder&&p.transform)o.userData.returnFeeder(sample(p.transform,Math.min(t,4.35)));
 if(p.transform){const [x,y,z,rx,ry,rz,k]=sample(p.transform,t);o.position.copy(entry.p).add(B(x,y,z));o.quaternion.setFromEuler(new T.Euler(rads(rx),rads(rz),-rads(ry),'YZX')).multiply(entry.q);if(k!==1)o.scale.copy(entry.s||new T.Vector3(1,1,1)).multiplyScalar(k);else if(entry.s)o.scale.copy(entry.s);}
 // Grip weights describe this film time, not an incremental chase per rendered frame.
 // A track with no moving base starts at its authored mount, even on pause or seek.
 if(!p.transform&&(p.held||p.holdChain)){o.position.copy(entry.p);o.quaternion.copy(entry.q);}
 for(const h of (p.holdChain|| (p.held?[p.held]:[]))){const hold=clamp(sample(h.weight,t)[0]),a=w.actors[h.actor];
  if(hold>0&&a){const suffix='_'+h.hand,hand=a.bones['hand'+suffix],kn=a.bones['middle_01'+suffix],sgn=h.hand==='r'?1:-1;
   const q=a.group.getWorldQuaternion(new T.Quaternion()),pos=hand.getWorldPosition(new T.Vector3()).lerp(kn.getWorldPosition(new T.Vector3()),.74);
   pos.add(new T.Vector3(.006*sgn,h.socket==='palm'?-.004:.040,h.socket==='palm'?.007:.008).applyQuaternion(q));const targetQ=q.clone().multiply(new T.Quaternion().setFromEuler(new T.Euler(-.08,Math.PI-.19*sgn,.06*sgn,'YXZ')));
   if(h.offset)pos.add(B(...h.offset).applyQuaternion(targetQ));
   o.position.lerp(pos,hold);o.quaternion.slerp(targetQ.multiply(entry.q),hold);
  }}
 // Cloth/kit mounts follow this authorized performer's posed joint in THIS frame.
 // Offsets are physical metres in the glTF bone axes, never rig-scale units.
 let wearerVisible=true;if(p.worn){const h=p.worn,a=Object.hasOwn(w.actors,h.actor)?w.actors[h.actor]:null;wearerVisible=a?.group?.visible===true;
  if(wearerVisible){const bone=Object.hasOwn(a.bones,h.bone)?a.bones[h.bone]:null;if(!bone?.isBone){o.visible=false;throw Error('В загруженном костюме нет опорного сустава.');}
   const q=bone.getWorldQuaternion(new T.Quaternion()),pos=bone.getWorldPosition(new T.Vector3()).add(new T.Vector3(...(h.offset||[0,0,0])).applyQuaternion(q));
   const [x,y,z]=(h.rotation||[0,0,0]).map(rads);q.multiply(new T.Quaternion().setFromEuler(new T.Euler(x,y,z,'XYZ'))).multiply(entry.q);
   o.position.copy(o.parent?o.parent.worldToLocal(pos):pos);o.quaternion.copy(o.parent?o.parent.getWorldQuaternion(new T.Quaternion()).invert().multiply(q):q);
  }}
 if(p.worn)o.visible=wearerVisible&&(!p.visible||sample(p.visible,t)[0]>.5);else if(p.visible)o.visible=sample(p.visible,t)[0]>.5;else if(o.userData?.stageGrantOnly===true)o.visible=true;
 // No double radio in the parked car. perform() resets mounted accessories
 // each frame; hiding a loose replacement leaves the original dock intact.
 if(o.visible&&o.userData?.stageReplaces==='vera:radio')for(const mesh of w.actors?.vera?.mounted||[])mesh.visible=false;
 for(const [key,track] of Object.entries(p.morph||{})){let seen=false;const val=sample(track,t)[0];o.traverse(ch=>{const ix=ch.morphTargetDictionary?.[key];if(ix!==undefined){ch.morphTargetInfluences[ix]=val;seen=true;}});if(!seen)throw Error('В декорации нет обязательной формы.');}
}}
export function frameCamera(cam,c,t,T,B){const [x,y,z,a,b,h,lens]=sample(c.camera,t);cam.position.copy(B(x,y,z));cam.fov=T.MathUtils.radToDeg(2*Math.atan((36/(16/9))/(2*lens)));cam.lookAt(B(a,b,h));if(c.cameraRoll)cam.rotateZ(rads(sample(c.cameraRoll,t)[0]));cam.updateProjectionMatrix();}
