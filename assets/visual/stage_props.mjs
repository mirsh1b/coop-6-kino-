// Moving set dressing for the procedural office and yard takes. Stage owns the
// existing handoff frames; no duplicate character logic or campaign data here.
import * as T from './vendor/three.mjs';
import {V,B,H,world} from './stage_space.mjs';
import {aDoorSwing} from './stage_paths.mjs';
import {makeServicePassage} from './e01_passage.mjs';

// A real return on this photographed leaf, not a painted line on its face.
// The two links are rigid fixed-length bars in the horizontal plane. The
// elbow follows the hinge movement; neither bar stretches on a seek/replay.
export function makeExitAFitting(door,stage){
 const group=new T.Group(),leaf=new T.Group(),fixed=new T.Group();
 group.name='e01_a_closer_links';leaf.name='e01_a_closer_case';fixed.name='e01_a_closer_shoe';
 stage.add(group,fixed);door.add(leaf);
 const zinc=new T.MeshStandardMaterial({color:0x626664,metalness:.70,roughness:.36});
 const enamel=new T.MeshStandardMaterial({color:0x363d3e,metalness:.48,roughness:.47});
 const grey=new T.MeshStandardMaterial({color:0xb0aaa0,metalness:.78,roughness:.36});
 const stock=new T.BoxGeometry(1,1,1),round=new T.CylinderGeometry(1,1,1,12),unit=V(0,1,0);
 const item=(parent,name,g,mat)=>{const n=new T.Mesh(g,mat);n.name=name;n.castShadow=n.receiveShadow=true;parent.add(n);return n;};
 const box=(parent,name,p,size,mat)=>{const n=item(parent,name,stock,mat);n.position.copy(B(...p));n.scale.set(size[0],size[2],size[1]);return n;};
 // The existing set's lever stays the only working grip. These two collars
 // seat its spindle against the leaf instead of adding a second handle.
 box(leaf,'e01_a_escutcheon',[-1.012,-.041,.957],[.054,.012,.124],zinc);
 box(leaf,'e01_a_spindle',[-1.012,-.057,.960],[.041,.039,.037],grey);
 box(leaf,'e01_a_closer_body',[-.372,-.065,2.018],[.254,.075,.079],enamel);
 box(leaf,'e01_a_closer_plate',[-.373,-.041,2.013],[.292,.014,.101],zinc);
 box(fixed,'e01_a_frame_bracket',[3.163,3.555,2.165],[.174,.070,.034],zinc);
 const shoulder=item(group,'e01_a_closer_arm',stock,zinc),returnArm=item(group,'e01_a_closer_return',stock,grey),knuckle=item(group,'e01_a_closer_joint',round,enamel),pivot=item(group,'e01_a_closer_pin',round,grey);
 const spindle=B(-.312,-.109,2.085),shoe=B(3.163,3.543,2.142), a=V(),b=V(),q=V(),u=V(),p=V(),axis=V();
 const hinge=(n,from,to,w,h)=>{axis.subVectors(to,from);n.position.copy(from).lerp(to,.5);const length=axis.length();n.quaternion.setFromUnitVectors(unit,axis.multiplyScalar(1/length));n.scale.set(w,length,h);};
 return {show(on){group.visible=leaf.visible=fixed.visible=on;if(!on)return;
  a.copy(spindle);door.localToWorld(a);stage.worldToLocal(a);b.copy(shoe);
  // The drop at the frame shoe belongs to the socket, not to the swinging links.
  b.y=a.y;u.subVectors(b,a);const d=u.length();u.multiplyScalar(1/d);const L=.255,R=.300;
  const t=(L*L-R*R+d*d)/(2*d);p.set(-u.z,0,u.x);q.copy(a).addScaledVector(u,t).addScaledVector(p,Math.sqrt(Math.max(0,L*L-t*t)));
  hinge(shoulder,a,q,.020,.013);hinge(returnArm,q,b,.016,.010);
  knuckle.position.copy(q);knuckle.scale.set(.020,.024,.020);pivot.position.copy(b);pivot.position.y=(a.y+shoe.y)/2;pivot.scale.set(.012,shoe.y-a.y,.012);
 },dispose(){stock.dispose();round.dispose();for(const m of [zinc,enamel,grey])m.dispose();}};
}

export function stagePropMotion({printFeed, blueFrame, sheetFrame}) {
 return function paperAndProps(w,d,t,st){
 const o=w.n;
 // A measured last-shift take moves the actual printer leaf itself. E01's fallback handoff must not spawn a duplicate sheet.
 const objectOnlyReturn=d.setup==='measured'&&d.cast?.length===0&&d.clipUrl&&/^E10\.PR\.HH[ABCD]$/.test(d.shotId);
 if(d.set==='office'&&(d.setup==='return-printer'||objectOnlyReturn)){w.paper.visible=false;return;}
 if(o.bluecopy){o.bluecopy.o.visible=d.variant==='C';if(o.bluecopy.o.visible){const f=blueFrame(t);o.bluecopy.o.position.copy(f.origin);o.bluecopy.o.quaternion.copy(f.q).multiply(o.bluecopy.q);}}
 if(o.reel){const v=d.variant==='D'?H(t,8.35,12.95):0;o.reel.o.position.copy(o.reel.p).add(B(-.65*v,.04*v,0));o.reel.o.quaternion.setFromAxisAngle(B(0,1,0),-1.60*v).multiply(o.reel.q);if(o.reelhandle)o.reelhandle.o.position.copy(o.reelhandle.p).add(B(-.65*v,.04*v,0));}
 if(o.reelfill)o.reelfill.o.visible=d.variant!=='D';
 if(o.door){const active=d.set==='office'&&d.setup==='exit'&&d.shotId==='E01.S01.P05'&&d.variant==='A';
  o.door.o.quaternion.copy(o.door.q);o.door.o.rotateY(d.setup==='exit'?aDoorSwing(t):0);
  if(active&&!w.aFitting)w.aFitting=makeExitAFitting(o.door.o,w.scenery);
  w.aFitting?.show(active);
  const passage=d.set==='office'&&d.setup==='exit'&&d.shotId==='E01.S01.P05'&&d.variant==='B';
  if(passage&&!w.serviceB)w.serviceB=makeServicePassage(T,w.scenery,o.door.o);
  w.serviceB?.show(passage);
 }
 if(o.rail){o.rail.o.quaternion.copy(o.rail.q);}
 if(o.pool_cover){o.pool_cover.o.traverse(m=>{const map=m.morphTargetDictionary;if(map?.lift!==undefined){const held=['B','D'].includes(d.variant),amount=held?H(t,2.40,8.05):H(t,.6,3.95);m.morphTargetInfluences[map.lift]=amount*(held?.83:.28);m.morphTargetInfluences[map.loose]=(held?H(t,8.2,12.7):H(t,5,8))*(['D','C'].includes(d.variant)?.59:.15);}});}
 const office=d.set==='office',handover=st>=7.8&&d.setup!=='exit',kept=['A','B'].includes(d.variant),transfer=d.setup==='exit'&&(kept||t<1.6);
 if(o.sheet){o.sheet.o.position.copy(o.sheet.p);o.sheet.o.position.addScaledVector(printFeed,.134*H(st,.3,4.35));o.sheet.o.visible=!(handover||transfer||d.setup==='exit');
  if(d.setup==='exit'&&!kept&&t>=1.6){o.sheet.o.visible=true;o.sheet.o.position.copy(B(-.78,.29,.834));}}
 w.paper.visible=(office&&(handover||transfer))||(!office&&kept&&['square-left','square-right'].includes(d.setup));
 if(w.paper.visible&&office&&d.setup!=='exit'){const f=sheetFrame(st);w.paper.position.copy(f.origin);w.paper.quaternion.copy(f.q);}
 else if(w.paper.visible&&w.actors.denis){
    const x=w.actors.denis,hand=world(x.bones.hand_l);w.paper.position.copy(hand).add(V(.014,.073,.013));
    w.paper.quaternion.setFromEuler(new T.Euler(-.26,x.group.rotation.y+.04,-.075,'YXZ'));
 }
};
}

// A neutral location carries one folded-deck kit. Private role dressings keep
// the existing wheel/handle animation. Do not mount anything on another prop
// or alter the cached source: setupWorld passed us the cloned set instance.
export function bindCivicCartKit(scenery){
 const kit=scenery?.getObjectByName('s6_cart_joinery_unmounted');if(!kit)return false;
 const cart=scenery.getObjectByName('shelter_folded_platform');if(!cart){kit.visible=false;return false;}
 if(kit.parent===cart)return true;
 const boards=cart.children.find(o=>o.isMesh&&o.material?.name==='oak');
 if(!boards){kit.visible=false;return false;}
 boards.visible=false;cart.add(kit);kit.scale.setScalar(1);kit.visible=true;return true;
}
