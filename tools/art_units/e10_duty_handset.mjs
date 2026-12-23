import fs from 'node:fs'; import path from 'node:path'; import assert from 'node:assert/strict';
// The four neutral work-side optics only. The home insert and other legal callers use their own authored material.
// Default: read-only numerical regression. --bake --rows-stdin accepts fresh generator output (not a player save).
const root=path.resolve(process.argv[2]||'.'),rawid='room/field/denis/denis';
const shots=process.argv.includes('--rows-stdin')?JSON.parse(fs.readFileSync(0,'utf8')):JSON.parse(fs.readFileSync(path.join(root,'art/units/E10.json'))).shots;
const src=fs.readFileSync(root+'/tools/art_units/e05_transfer_metric_helpers.mjs','utf8').replace("j('art/units/E05.json').shots[sid]","sid.row").replace("?'everyday':'trainee'","?'everyday':'elite'");
const {T,setup,world,B,sample,block,footing,still,perform}=await import('data:text/javascript;base64,'+Buffer.from(src.replace("t,t,'measured','base'","t,t+sid.offset,'measured','base'")).toString('base64')),v=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),up=v(0,1,0),b3=p=>[p.x,-p.z,p.y],round=x=>Number(x.toFixed(7)),dir=p=>p.clone().setY(0).normalize(),mm=d=>Math.round(d*1e4)/10,cl=x=>Math.max(0,Math.min(1,x)),sm=x=>{x=cl(x);return x*x*(3-2*x)},acou=B(-.104,.014,-.014),mic=B(.104,.014,-.014),shaft=B(0,.016,.018),ax=v(1),tmp=v();
function design(h){const a=h.actors.denis,face=a.mesh.getObjectByName('actor01_face'),pos=face.geometry.attributes.position,skin=face.geometry.attributes.skinWeight,joints=face.geometry.attributes.skinIndex,head=[],lip=[];
 // Identify the lateral head surface and lip-morph region on the actual skinned caller. No claim to identify an ear canal.
 const morph=face.geometry.morphAttributes.position[face.morphTargetDictionary.lipRound];for(let i=0;i<pos.count;i++){if(morph&&v().fromBufferAttribute(morph,i).lengthSq()>1e-8)lip.push(i);if([0,1,2,3].some(j=>skin.getComponent(i,j)>.7&&face.skeleton.bones[joints.getComponent(i,j)]?.name==='head'))head.push(i);}
 const A=()=>world(a.bones.head),point=i=>face.getVertexPosition(i,v()).applyMatrix4(face.matrixWorld),bone=k=>world(a.bones[k]),fingers={};a.mesh.traverseVisible(m=>{if(!m.isSkinnedMesh)return;let at=m.geometry.attributes;for(let i=0;i<at.position.count;i++){for(let j=0;j<4;j++){if(at.skinWeight.getComponent(i,j)<=.68)continue;let nm=m.skeleton.bones[at.skinIndex.getComponent(i,j)].name;if(['index_03_r','thumb_03_r'].includes(nm))(fingers[nm]??=[]).push([m,i]);}}});
 h.present(0);const R=dir(bone('upperarm_r').sub(bone('upperarm_l'))),F=up.clone().cross(R).normalize(),aim=A().addScaledVector(R,.11).addScaledVector(up,.058).addScaledVector(F,-.016);
 assert.ok(head.length&&lip.length&&fingers.index_03_r?.length&&fingers.thumb_03_r?.length);
 const earIndex=head.reduce((best,i)=>point(i).distanceToSquared(aim)<point(best).distanceToSquared(aim)?i:best);
 return {a,face,bone,fingers,sample(t){h.present(t);let ear=point(earIndex),mouth=v();for(let i of lip)mouth.add(point(i));mouth.divideScalar(lip.length);
 const r=dir(bone('upperarm_r').sub(bone('upperarm_l'))),front=up.clone().cross(r).normalize();return {ear,mouth,r,front};}};}
// Signed Euclidean distance to the finite 16-sided grip in the shipped neutral dressing.
const halfFace=Math.PI/16,period=2*halfFace;
function shaftDistance(p){
 const dy=p.y-shaft.y,dz=p.z-shaft.z,rho=Math.hypot(dy,dz),ang=Math.atan2(dy,dz);
 const phase=ang-period*Math.floor(ang/period)-halfFace;
 const normal=rho*Math.cos(phase)-.019*Math.cos(halfFace),along=Math.abs(rho*Math.sin(phase))-.019*Math.sin(halfFace);
 const Y=Math.hypot(Math.max(0,normal),Math.max(0,along))+Math.min(0,normal),X=Math.abs(p.x)-.093;
 return Math.hypot(Math.max(0,X),Math.max(0,Y))+Math.min(Math.max(X,Y),0);
}
function verifyGripMesh(h){
 const obj=h.obj('call_phone_receiver'),I=obj.matrixWorld.clone().invert(),ends=[new Set(),new Set()];
 obj.traverse(m=>{if(!m.isMesh)return;for(let i=0;i<m.geometry.attributes.position.count;i++){
  const p=m.getVertexPosition(i,v()).applyMatrix4(m.matrixWorld).applyMatrix4(I),dy=p.y-shaft.y,dz=p.z-shaft.z;
  if(Math.abs(Math.abs(p.x)-.093)<1e-5&&Math.abs(Math.hypot(dy,dz)-.019)<1e-5){
   const ang=Math.atan2(dy,dz)/period;assert.ok(Math.abs(ang-Math.round(ang))<.0002);
   ends[Number(p.x>0)].add((Math.round(ang)+16)%16);
  }
 }});
 assert.deepEqual(ends.map(a=>a.size),[16,16],'unexpected receiver mesh: do not certify a proxy without its matching source');
}
function measure(h,d,t){let {ear,mouth}=d.sample(t);const rec=h.obj('call_phone_receiver'),I=rec.matrixWorld.clone().invert();let gaps={};for(const [k,sites]of Object.entries(d.fingers)){let nearest=Infinity;for(let [m,i] of sites){m.getVertexPosition(i,tmp).applyMatrix4(m.matrixWorld).applyMatrix4(I);nearest=Math.min(nearest,shaftDistance(tmp));}gaps[k]=mm(nearest);}
 return {t,ear:mm(ear.distanceTo(rec.localToWorld(acou.clone()))),lip:mm(mouth.distanceTo(rec.localToWorld(mic.clone()))),...gaps};}
for (const n of [1,2,5,6]) {
 const id='E10.S04.P0'+n, row=(shots[id].callTakes||shots[id])[rawid];assert.equal(row.clip,'assets/visual/clips/e10_call_room_field_denis_denis_0'+n+'.json');
 const h=await setup({row,offset:n>=5?30:0}), d=design(h);
 verifyGripMesh(h);
 if(process.argv.includes('--bake')){assert.ok(!h.raw.actors.denis.elbows?.r,'bake only the fresh source track');bake(h,d,n);continue;}
 const dt=Number(process.argv.find(q=>q.startsWith('--step='))?.slice(7)||.05);assert.ok(dt>0&&dt<=.25);
 const reports={},seconds=[],extents=(field,k,value,t)=>{const a=(reports[field]??={});if(!(k in a)||value>a[k].value)a[k]={value:+value.toFixed(3),t:+t.toFixed(3)}};
 let prev=null;
 for(let i=0;i<=Math.ceil(h.raw.duration/dt);i++){
  let t=Math.min(h.raw.duration,i*dt),sec=n>2?30+t:t,frame=measure(h,d,t),shoulder=d.bone('upperarm_r'),el=d.bone('lowerarm_r'),wr=d.bone('hand_r');
  if(sec>=9.3&&sec<=43.2){extents('controlled','thumb gap mm',frame.thumb_03_r,t);extents('controlled','index gap mm',frame.index_03_r,t);extents('controlled','thumb deep mm',-frame.thumb_03_r,t);extents('controlled','index deep mm',-frame.index_03_r,t);}
  if(sec>=30&&sec<=40.5||sec>=11.95&&sec<=12.0){
   extents('sustained','cup-side mm',frame.ear,t);extents('sustained','mouthpiece-lip mm',frame.lip,t);extents('sustained','index gap mm',frame.index_03_r,t);extents('sustained','thumb gap mm',frame.thumb_03_r,t);
   extents('sustained','index deep mm',-frame.index_03_r,t);extents('sustained','thumb deep mm',-frame.thumb_03_r,t);
   extents('sustained','elbow bend deg',180-shoulder.clone().sub(el).angleTo(wr.clone().sub(el))*180/Math.PI,t);
  }
  if(prev&&sec>8&&sec<44){extents('movement','elbow m/s',el.distanceTo(prev.el)/(t-prev.t),t);extents('movement','wrist m/s',wr.distanceTo(prev.wr)/(t-prev.t),t);}
  prev={el,wr,t};seconds.push(sec);
 }
 if(process.argv.includes('--check')){
  assert.ok(dt<=.05,'sample the native solver at 20 Hz or above');
  assert.ok(reports.sustained['cup-side mm'].value<25,'receiver fails to reach the side of the head');
  for(const finger of ['index','thumb']){
   assert.ok(reports.sustained[finger+' gap mm'].value<3&&reports.sustained[finger+' deep mm'].value<3,'lost sustained shaft contact');
   assert.ok(reports.controlled[finger+' gap mm'].value<14&&reports.controlled[finger+' deep mm'].value<9,'raised or buried pad in pickup/return');
  }
  assert.ok(reports.sustained['elbow bend deg'].value<145,'hand folded against the shoulder');
 }
 console.log(JSON.stringify({shot:'E10.S04.P0'+n,samples:seconds.length,extrema:reports}));
}
function bake(h,d,n){
 const raw=h.raw, orig=structuredClone(raw),hand=raw.actors.denis.hands.r, keys=[],poles=[],grips=[],rec=[],cords=Array.from({length:16},()=>[]),D=Math.PI/180,r2d=180/Math.PI;
 const rcv='call_phone_receiver',track=orig.props[rcv].transform,sourceHand=orig.actors.denis.hands.r,prevAngles=[null,null,null],lastYaw=[],baseTime=n>2?30:0;
 let lastGoal=null;let times=track.map(q=>q[0]);const shift=(x,last)=>last===null||last===undefined?x:x+360*Math.round((last-x)/360);
 for(const t of times){const second=t+baseTime,{r,front,ear}=d.sample(t),A=d.a,old=sample(track,t),z=sm((second-8.5)/3.45)*(1-sm((second-40.8)/2.5));
  const axis=front.clone().multiplyScalar(.73).addScaledVector(up,-.68).addScaledVector(r,.1).normalize();
  const face=r.clone().addScaledVector(axis,-r.dot(axis)).normalize(),cross=axis.clone().cross(face).normalize(),q=new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(axis,face,cross));
  const qo=new T.Quaternion().setFromEuler(new T.Euler(old[3]*D,old[5]*D,-old[4]*D,'YZX')),qnew=qo.clone().slerp(q,z);
  const oldpos=B(...old),newpos=oldpos.clone().lerp(ear.clone().addScaledVector(r,.012).sub(acou.clone().applyQuaternion(q)),z),e=new T.Euler().setFromQuaternion(qnew,'YZX');
  // On return the original direct interpolation folds the wrist back onto the shoulder.
  // Lower the receiver forward, around that shoulder; both endpoints and the time of docking remain intact.
  const around=sm((second-41.0)/.85)*(1-sm((second-42.45)/.7));
  newpos.addScaledVector(front,.055*around).addScaledVector(r,.012*around);
  const angles=[e.x*r2d,-e.z*r2d,e.y*r2d].map((x,i)=>prevAngles[i]=shift(x,prevAngles[i]));
  rec.push(z?[t,...b3(newpos),...angles,old[6]].map(round):[t,...old]);
  const sl=shaft.clone().applyQuaternion(qnew).add(newpos),axW=ax.clone().applyQuaternion(qnew),shoulder=d.bone('upperarm_r'),hold=sample(sourceHand.keys,t);
  const grip=sample(sourceHand.grip,t)[0],el0=d.bone('lowerarm_r'),el=el0.clone().lerp(shoulder.clone().addScaledVector(r,.25).addScaledVector(front,.14).addScaledVector(up,-.22),z);
  const mkp=B(-.019,.025,-.004).applyQuaternion(qnew).add(newpos),base=sl.clone().addScaledVector(r,.042).addScaledVector(up,-.037),oldTarget=B(...hold),follow=oldTarget.clone().sub(oldpos).applyQuaternion(qo.clone().invert()).applyQuaternion(qnew).add(newpos),vgoal=follow.clone().lerp(base,z);
  const originalBlock=block(h.c,'denis',t,footing,still),evaluate=target=>{let m={...originalBlock,hands:{...originalBlock.hands,r:{...originalBlock.hands.r,values:[...b3(target),hold[3]],grip:grip*(1-z)+.76*z}},elbows:{...originalBlock.elbows,r:el}};
   perform(A,m,{speaker:null,mouth:0},t,second,'measured','base');A.group.updateMatrixWorld(true);
   const contacts=[];for(let key of ['index_03_r','thumb_03_r']){let min=Infinity,best;for(let [m,id] of d.fingers[key]){const p=m.getVertexPosition(id,tmp).applyMatrix4(m.matrixWorld).sub(sl),along=p.dot(axW),off=p.clone().addScaledVector(axW,-along),X=Math.abs(along)-.093,Y=off.length()-.019,sd=Math.hypot(Math.max(0,X),Math.max(0,Y))+Math.min(Math.max(X,Y),0);if(sd<min){min=sd;best=(X<Y?off.normalize():axW.clone().multiplyScalar(Math.sign(along)));}}contacts.push([min,best]);}
   return contacts;
  };
  if(z>.000001){
   // Fit both distal pad surfaces to the 19mm shaft. The previous frame only selects a smooth authoring solution; playback is seekable absolute keys.
   let best=null,loss=Infinity;const anchor=lastGoal?lastGoal.clone().applyQuaternion(qnew).add(newpos):follow.clone(),bound=pos=>pos.clone().sub(mkp).clampLength(0,.0735).add(mkp);
   const fit=pos=>{let [a,b]=evaluate(pos),score=a[0]**2+b[0]**2+.005*pos.distanceToSquared(anchor);
    if(score<loss){loss=score;best=pos.clone();}return [a,b];};
   for(let seed of [anchor,vgoal,sl.clone().addScaledVector(r,.037).addScaledVector(front,.042)]){
    let pt=bound(seed);for(let j=0;j<7;j++){const [[sd,nx],[sd2,ny]]=fit(pt),c=nx.dot(ny),e0=.0002-sd,e1=.0002-sd2,g=1.09,det=g*g-c*c,delta=nx.clone().multiplyScalar((g*e0-c*e1)/det).addScaledVector(ny,(g*e1-c*e0)/det).clampLength(0,.022);pt=bound(pt.addScaledVector(delta,.84));}}
   for(const step of [.010,.005,.002,.001]){let p=best.clone();for(let direction of [r,front,up])for(let sign of [1,-1])fit(bound(p.clone().addScaledVector(direction,sign*step)));}
   vgoal.copy(follow.clone().lerp(best,Math.min(1,z*4)));lastGoal=vgoal.clone().sub(newpos).applyQuaternion(qnew.clone().invert());
  }else lastGoal=null;
  keys.push([t,...b3(vgoal),hold[3]].map(round));poles.push([t,...b3(el)].map(round));grips.push([t,grip*(1-z)+.76*z].map(round));
  // Preserve the anchored end and all sixteen already-authored slack shapes, moving only
  // the terminal disturbance proportionally along the physical cord, never spinning across a wrap.
  const ends=Array.from({length:16},(_,i)=>h.pt('call_cable_'+i)),last=h.pt('call_cable_15',0,0,1),delta=B(.108,.004,-.019).applyQuaternion(qnew).add(newpos).sub(last).multiplyScalar(Math.min(1,z*4));ends.push(last);
  for(let i=0;i<16;i++){let p=ends[i].clone().addScaledVector(delta,i/16),p2=ends[i+1].clone().addScaledVector(delta,(i+1)/16),dv=p2.sub(p),mag=dv.length(),yaw=shift(Math.atan2(dv.x,dv.z)*r2d,lastYaw[i]);lastYaw[i]=yaw;const o=sample(orig.props['call_cable_'+i].transform,t);
    cords[i].push(z?[t,...b3(p),Math.acos(Math.max(-1,Math.min(1,dv.y/mag)))*r2d,0,yaw,mag+(i===15?0:.0011)].map(round):[t,...o.slice(0,5),shift(o[5],yaw),o[6]]);}
 }
 hand.keys=keys;hand.grip=grips;raw.actors.denis.elbows={...raw.actors.denis.elbows,r:poles};raw.props[rcv].transform=rec;cords.forEach((g,i)=>raw.props['call_cable_'+i].transform=g);
 let f=path.join(root,h.row.clip);fs.writeFileSync(f+'.new',JSON.stringify(raw)+'\n');fs.renameSync(f+'.new',f);
}
