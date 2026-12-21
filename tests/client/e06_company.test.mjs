// The same numeric tracks/real skeletons used by High. Not a game/sound acceptance test.
import {test} from 'node:test';import assert from 'node:assert/strict';
import {T,read,readClip,sample,block,curve,footing,still,actorFrom,perform,B,applyProps,frameCamera,decode} from './authoring/posed_court.mjs';
import {attachDressing} from '../../assets/visual/stage.mjs';
const a=JSON.parse(read('art/units/E06.json')).shots,geoms=new Map();
const geo=p=>{if(!geoms.has(p))geoms.set(p,decode(p));return geoms.get(p)};
const wp=o=>o.getWorldPosition(new T.Vector3()), palm=(a,s)=>wp(a.bones['hand_'+s]).lerp(wp(a.bones['middle_01_'+s]),.68);
const stable=a=>[...Object.values(a.bones).flatMap(b=>b.matrixWorld.elements),...a.shape.flatMap(b=>[...b.morphTargetInfluences])];
const cm=d=>+(100*d).toFixed(2);
const isskin=o=>o.isSkinnedMesh&&o.visible;
const each=async(id)=>{
 const v=a['E06.S03.P0'+id],raw=JSON.parse(read(v.clip)),c=readClip(raw,curve),scene=new T.Scene(),sc=(await geo(v.model)).clone(true),w={scenery:sc,actors:{},n:{}},cam=new T.PerspectiveCamera(42,16/9,.06,110);
 scene.add(sc,cam);attachDressing(sc,await geo(v.dressing.model));
 for(const d of v.cast){const o=actorFrom(await geo(d.model),d.role,new T.Texture());w.actors[d.role]=o;for(const [k,meshes]of Object.entries(o.uniforms))for(const m of meshes)m.visible=k===(['denis','vera'].includes(d.role)?'patrol':'trainee');scene.add(o.group);}
 const loss=id>4,an=w.actors.anton,as=w.actors.asya,wo=w.actors.worker;
 const pose=(t,ctx={})=>{for(const [r,a] of Object.entries(w.actors)){perform(a,block(c,r,t,footing,still),ctx,t,t,'measured',loss?'R3':'R2');a.group.updateMatrixWorld(true);}applyProps(w,c,t,T,B);frameCamera(cam,c,t,T,B);scene.updateMatrixWorld(true);};
 let same,healthy,root=0,st=0,contact={},mins=[],optic=[];
 for(const t of [...new Set([0,2.4,3.55,4.6,...Array.from({length:109},(_,i)=>i/4),8.2,11.3,14.4,16.3,18.3,20.7,22.3,24.3,26.4,27])].sort((a,b)=>a-b)){
  pose(t);st++;if(t===22.3)same=stable(an);if(t===27)healthy=stable(an);
  for(const [role,o] of Object.entries(w.actors)){
   const b=block(c,role,t,footing,still);for(const [side,h] of Object.entries(b.hands))if(h.values[3]>.989){
    if(loss&&role==='anton'&&t>1.9)continue; // IK targets on the tilted performer are pre-tableau, not intentionally fixed world contacts.
    const d=palm(o,side).distanceTo(B(...h.values));const key=role+':'+side;const z=contact[key]??={n:0,max:0};z.n++;if(d>z.max){z.max=d;z.t=t;}
   }
  }
  if([4.6,8.2,14.4,22.3].includes(t)){
   let low=Infinity,hi=-Infinity;const pt=new T.Vector3();an.mesh.traverseVisible(o=>{if(!isskin(o))return;o.skeleton.update();const p=o.geometry.getAttribute('position');for(let i=0;i<p.count;i+=4){o.getVertexPosition(i,pt).applyMatrix4(o.matrixWorld);low=Math.min(low,pt.y);hi=Math.max(hi,pt.y);}});mins.push([t,cm(low),cm(hi)]);
  }
  if([2.4,4.6,8.2,11.3,14.4,18.3,22.3,24.3].includes(t)){
   const pts=t===2.4?[['deck',sc.getObjectByName('shelter_folded_platform'),B(.42,-.33,.79)],['patient',an.bones.head,null]]:t<20?[['patient',an.bones.head,null],['support',t<11?as.bones.hand_r:wo.bones.hand_r,null]]:[['patient',an.bones.head,null],['helper',as.bones.head,null]];
   const occ=[];scene.traverseVisible(o=>{if(o.isMesh&&!(o.material?.transparent&&o.material.opacity<.65)){if(o.isSkinnedMesh){o.skeleton.update();o.computeBoundingSphere();if(o.boundingBox)o.computeBoundingBox();}occ.push(o);}});
   for(const [k,o,local] of pts){const p=local?o.localToWorld(local):wp(o),uv=p.clone().project(cam),vec=p.clone().sub(cam.position);const ray=new T.Raycaster(cam.position.clone(),vec.clone().normalize(),.06,vec.length()-.14),hit=ray.intersectObjects(occ,false)[0];
    const ownFace=k==='patient'&&hit&&/^actor03_(?:face|hair|eyes|teeth|eyebrows)$/.test(hit.object.name)&&vec.length()-hit.distance<.36;
    const valid=Math.abs(uv.x)<.95&&Math.abs(uv.y)<.95&&uv.z>0&&uv.z<1&&(!hit||!!ownFace);
    optic.push([t,k,valid,hit?.object?.name||'',+uv.x.toFixed(2),+uv.y.toFixed(2)]);}
  }
 }
 // Dedicated phase holds survive waiting, hostile timestamp order and stale speech envelopes.
 pose(22.3);const lock=stable(an);pose(27,{waiting:true,idleMs:41377,speaker:'anton',mouth:.9});const hold=stable(an);
 if(loss){assert.deepEqual(hold,lock);pose(0);const opening=stable(an);pose(26);assert.deepEqual(stable(an),lock);pose(0);assert.deepEqual(stable(an),opening);assert.notDeepEqual(opening,hold);}else assert.notDeepEqual(hold,lock);
 assert.equal(!!w.n.quiet_fabric_wrap.o.visible,!loss);
 const ref=JSON.parse(read(a['E06.S03.P0'+(id%2?7:8)].clip));
 for(const role of ['denis','vera','worker','asya','porterb','adulta','adultb']){const left=raw.actors[role].root.at(-1),right=ref.actors[role].root[0];assert(Math.hypot(left[1]-right[1],left[2]-right[2])<.00001,role);}
 assert.deepEqual(raw.camera.at(-1).slice(1),ref.camera[0].slice(1));
 const helperStats=Object.fromEntries(Object.entries(contact).map(([k,z])=>[k,[z.n,cm(z.max),z.t]]));
 console.log(JSON.stringify({id,states:st,helperStats,skinHeightCm:mins,visible:optic.filter(a=>a[2]).length,total:optic.length,optic}));
 return {loss,mins,contact,optic};
};
for(const id of [3,4,5,6])test('E06 authorized full-size staging '+id,async()=>{const {contact,mins,optic}=await each(id);assert(contact['asya:r'].n>20&&contact['worker:r'].n>20);assert(mins.length===4&&mins.every(q=>q[1]>=-.2&&q[1]<=2),'measured clothing/boots intersect or float at late pose');
 for(const k of ['worker:r','asya:r','porterb:r','timur:l'])assert(contact[k].max<.015,'support '+k);
 assert(optic.some(x=>x[2]&&x[1]==='patient')&&optic.some(x=>x[2]&&x[1]==='deck'),'no usable principal sightline');});
test('numeric tableau is opt-in and rejects invalid timing or tilt',()=>{
 const r=JSON.parse(read(a['E06.S03.P01'].clip));for(const q of [-1,28,Infinity,'22'])assert.throws(()=>readClip({...r,actors:{anton:{...r.actors.anton,freezeAt:q}}},curve));
 for(const q of [[[0,96,.1]],[[28,10,.1]],[[1,10,.81]],[[1,2]]])assert.throws(()=>readClip({...r,actors:{anton:{...r.actors.anton,tableau:q}}},curve));
 const c=readClip(r,curve),b=block(c,'anton',22.3,footing,still);assert.equal(b.tableau,undefined);assert.equal(b.heldPhase,undefined);
});
