// Service annex across the station yard. Metre geometry, not an image pasted
// on the blind. The supply trays and bundled forms belong to this particular
// workplace. No foreign-room asset, narrative sheet, label or remote request.
import * as T from './vendor/three.mjs';
const G='patrol52_station_copy_annex', V=(x,y,z)=>new T.Vector3(x,z,-y);
function grain(kind){
 let seed=kind==='kraft'?769:167,n=128,a=new Uint8Array(n*n*4);
 const rand=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296);
 for(let y=0;y<n;y++)for(let x=0;x<n;x++){
  const p=(y*n+x)*4,v=kind==='kraft'?208+30*rand()+8*Math.sin(x*2*Math.PI/6.4)+5*Math.sin((x+y*2)*.34):198+18*rand()+19*Math.sin(y*.19+.9*Math.sin(x*.04))+11*Math.sin(y*.071);
  a[p]=Math.min(255,v);a[p+1]=Math.min(255,v+1);a[p+2]=Math.min(255,v);a[p+3]=255;
 }
 const tex=new T.DataTexture(a,n,n);tex.colorSpace=T.SRGBColorSpace;tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.magFilter=T.LinearFilter;tex.minFilter=T.LinearMipmapLinearFilter;tex.generateMipmaps=true;tex.needsUpdate=true;return tex;
}
export function attachStationCopyAnnex(scenery,extra){
 // Only the two grant-bearing station shells: opening uses its own neutral
 // desk dressing, never the closing shift's fixture or animated tray.
 const returning=!!extra.getObjectByName('return_output_tray');
 const opening=!returning&&!!extra.getObjectByName('p52_room_shell_staff_wall');
 if((!opening&&!returning)||!scenery.getObjectByName('sheet')||scenery.getObjectByName(G))return false;
 const group=new T.Group();group.name=G;scenery.add(group);
 const fibre=grain('kraft'),wood=grain('wood');
 const names={paint:[0xdedbc3,.87],kick:[0x53756f,.71],steel:[0x627571,.49,.25],dark:[0x263e40,.72],
  pale:[0xe6dfc9,.75],paper:[0xded0ac,.83],kraft:[0xbc9067,.95,0,fibre],tape:[0xc6aa73,.63],
  oak:[0x98704c,.74,0,wood],red:[0xb66e46,.67],blue:[0x587d8d,.69],lamp:[0xffefd2,.54]};
 const mats=Object.fromEntries(Object.entries(names).map(([k,[color,roughness,metalness=0,map=null]])=>[k,new T.MeshStandardMaterial({color,roughness,metalness,map})]));
 mats.lamp.emissive.setHex(0xffecc9);mats.lamp.emissiveIntensity=.85;
 mats.glass=new T.MeshStandardMaterial({color:0xbadad8,roughness:.16,metalness:.06,transparent:true,opacity:.08,depthWrite:false,side:T.DoubleSide});
 const box=new T.BoxGeometry(),cyl=new T.CylinderGeometry(1,1,1,12),batches=new Map(),tmp=new T.Object3D();
 function append(key,shape,point,size,spin=0,q=null){const id=key+'/'+shape;let batch=batches.get(id);if(!batch)batches.set(id,batch=[]);tmp.position.copy(point);tmp.scale.copy(size);tmp.quaternion.identity();if(q)tmp.quaternion.copy(q);else tmp.rotation.y=spin;tmp.updateMatrix();batch.push(tmp.matrix.clone());}
 const b=(m,x,y,z,dx,dy,dz,rot=0)=>append(m,'box',V(x,y,z),new T.Vector3(dx,dz,dy),rot);
 function tube(m,x,y,z,X,Y,Z,r){const v=V(x,y,z),w=V(X,Y,Z),axis=w.clone().sub(v);append(m,'round',v.add(w).multiplyScalar(.5),new T.Vector3(r,axis.length(),r),0,new T.Quaternion().setFromUnitVectors(new T.Vector3(0,1,0),axis.normalize()));}
 // Working wing, raised service slab and roof. The courtyard and original
 // residential outline stay visible on both sides and above the roof.
 const front=6.01,back=8.21,left=-3.27,right=.58;
 b('dark',-1.345,7.13,.53,3.98,2.38,1.06);b('pale',-1.345,7.13,1.09,3.97,2.37,.095);
 b('paint',-1.345,back,2.12,3.84,.12,2.04);b('kick',-1.345,back-.08,1.56,3.84,.055,.86);
 b('paint',left,7.11,2.10,.10,2.25,2.00);b('kick',right,7.11,2.10,.11,2.25,2);
 b('steel',-1.345,7.13,3.13,4.07,2.52,.11);b('dark',-1.345,5.91,3.059,4.04,.13,.066);
 b('kick',-1.345,front,1.33,3.94,.13,.44);b('pale',-1.345,front-.016,1.57,3.97,.16,.062);
 // A front glazed bay and a lifted service sash: a real sightline all the
 // way to the machinery, while jambs, transom and open lip cast a silhouette.
 for(const x of [left,-2.16,-.89,right]){b('steel',x,front,2.32,.052,.09,1.48);b('pale',x-.016,front-.051,2.32,.014,.026,1.42);}
 b('steel',-1.34,front,2.83,3.90,.08,.037);
 for(const [x,w]of [[-2.715,1.02],[-1.525,1.20],[-.155,1.40]]){b('glass',x,front+.024,2.19,w,.005,1.18);b('glass',x,front+.026,2.95,w,.005,.185);}
 // Rack in the middle distance: exposed front lips, support feet and back
 // diagonal. Cartons have closed lids, packing tape and folded overlaps.
 for(const x of [-2.95,-1.30])for(const y of [6.82,7.46]){b('steel',x,y,2.02,.044,.05,1.81);b('dark',x,y,1.15,.095,.085,.047);}
 tube('steel',-2.95,7.44,1.27,-1.30,7.44,2.87,.013);tube('steel',-1.30,7.44,1.27,-2.95,7.44,2.87,.013);
 for(const z of [1.32,1.87,2.39,2.89]){b('oak',-2.125,7.12,z,1.73,.71,.043);b('steel',-2.125,6.78,z-.028,1.76,.033,.059);}
 function carton(x,y,base,w,d,h){b('kraft',x,y,base+h/2,w,d,h);b('kraft',x,y,base+h+.008,w+.019,d+.015,.026);
  b('tape',x+w*.06,y,base+h+.023,w*.135,d+.017,.004);b('tape',x+w*.06,y-d/2-.002,base+h*.77,w*.135,.008,h*.42);
  b('pale',x-w*.20,y-d/2-.004,base+h*.58,w*.33,.006,h*.20);b('dark',x-w*.20,y-d/2-.008,base+h*.58,w*.17,.002,.006);}
 carton(-2.66,6.99,1.35,.49,.36,.33);carton(-2.09,7.10,1.35,.55,.44,.37);carton(-1.60,6.96,1.35,.32,.32,.25);
 carton(-2.62,7.03,1.90,.56,.41,.35);carton(-1.61,6.99,2.42,.49,.34,.26);
 // Clothbound machine manuals and boxed reams, not cutout rectangles.
 for(let i=0;i<7;i++){const x=-2.17+i*.117,h=.285+(i%3)*.035,m=['blue','red','kick','kraft'][i%4];
  b(m,x,7.04,1.92+h/2,.100,.315,h);b('paper',x,7.05,1.92+h-.013,.082,.28,.018);b('pale',x,6.877,2.05,.065,.005,.037);}
 for(let i=0;i<3;i++){b('pale',-2.60,7.02,2.445+i*.06,.53,.36,.051,(i-1)*.025);b('blue',-2.60,6.835,2.446+i*.06,.145,.007,.031);}
 // Counter, guillotine-free paper collator and roller binder: a raised
 // sloping feed throat, two steel drums, output wire and stacked flat reams.
 b('oak',-.34,7.06,1.80,1.63,.88,.084);b('dark',-.34,7.06,1.742,1.54,.80,.036);
 for(const x of [-1.04,.35])for(const y of [6.75,7.38])b('steel',x,y,1.434,.048,.045,.60);
 b('blue',-.49,7.10,1.965,.74,.50,.229);b('pale',-.49,7.10,2.093,.70,.47,.054);
 b('dark',-.49,6.851,2.052,.56,.018,.062);b('pale',-.49,6.737,1.979,.52,.201,.026);
 for(const x of [-.745,-.235]){b('steel',x,7.19,2.211,.035,.28,.219);tube('dark',x,7.205,2.25,x,7.30,2.40,.015);}
 for(const y of [7.17,7.25])tube('dark',-.74,y,2.254,-.24,y,2.254,.038);
 b('paper',-.49,7.25,2.27,.463,.222,.037);b('red',-.185,6.99,2.129,.077,.055,.021);
 // Wall board with genuine depths for spare spools, supply conduits, local task light.
 b('oak',-.28,8.113,2.385,1.37,.05,.79);b('dark',-.28,8.080,2.385,1.27,.027,.69);
 for(let i=0;i<4;i++){const x=-.76+i*.27,z=2.49-.045*(i%2);tube('steel',x,8.055,z,x,7.981,z,.032);tube(i%2?'tape':'blue',x,8.027,z,x,7.985,z,.087);tube('pale',x,7.981,z,x,7.974,z,.029);}
 tube('steel',.39,8.088,1.31,.39,8.088,2.88,.013);tube('steel',.39,8.088,2.88,-1.21,8.088,2.88,.013);
 b('steel',-.28,7.53,2.910,1.06,.22,.07);b('lamp',-.28,7.52,2.865,.98,.18,.018);
 // The opening is still daylight. Same roof, rack and machinery beyond
 // the slats; don't add a second practical-light pass in the opening.
 if(returning){
  const lamp=new T.PointLight(0xffe6c6,7.0,2.55,2);lamp.name='annex-worklamp';lamp.position.copy(V(-.54,7.24,2.65));group.add(lamp);
 }
 // Archive stamp parked on the near lip of the desktop, to the right of
 // the feed. Its pad is closed: no writing, record or alternate clue.
 // The return has different equipment and never gets this insert.
 let handle=null;
 if(opening){
  const x=-1.173,y=-.028,desk=.810;
  // Dark linoleum under a lipped steel work tray. Low brass-rubbed rims
  // separate it from the wood without another coincident top surface.
  b('dark',x,y,desk+.004,.337,.157,.008);
  b('steel',x,y,desk+.012,.326,.146,.009);
  b('kick',x,y,desk+.018,.316,.136,.004);
  for(const s of [-1,1]){
   b('steel',x,y+s*.071,desk+.022,.327,.005,.018);
   b('steel',x+s*.161,y,desk+.022,.005,.141,.018);
  }
  // The lens looks at the copier's rear, not its paper outlet. Fit the
  // existing service plate/scanner lid in its own 138-degree local frame;
  // no silhouette or label on the two private sides is borrowed.
  const a=138*Math.PI/180,cs=Math.cos(a),sn=Math.sin(a);
  const local=(u,v,h)=>[-1.85+cs*u-sn*v,.34+sn*u+cs*v,desk+h];
  const shell=(m,u,v,h,w,d,l)=>b(m,...local(u,v,h),w,d,l,a);
  // A stamped inspection cover, finger catches and folded louvres. Each
  // warm edge is paired with an actual recessed dark opening, not a grille
  // painted onto the client frame. They clear the existing feed and tray.
  shell('steel',-.012,.242,.135,.434,.009,.105);
  shell('dark',-.043,.249,.137,.265,.006,.064);
  for(let i=0;i<6;i++)shell('steel',-.043,.254,.114+i*.0094,.252,.007,.0031);
  shell('kick',.155,.250,.137,.054,.009,.068);
  shell('dark',.155,.255,.142,.030,.0035,.011);
  for(const u of [-.208,.187])for(const h of [.094,.177])tube('dark',...local(u,.247,h),...local(u,.250,h),.0032);
  // The raised scanner edge catches the blind light. Two low hinge shoes,
  // thin dark seal and flanking return trims express its layered housing.
  shell('dark',-.023,.059,.346,.421,.250,.004);
  shell('blue',-.023,.058,.352,.417,.246,.008);
  shell('steel',-.023,.183,.350,.416,.006,.004);
  for(const u of [-.174,.135]){
   shell('dark',u,.200,.309,.044,.035,.038);
   tube('steel',...local(u-.031,.207,.324),...local(u+.031,.207,.324),.008);
  }
  // Ink tin: removable enamel lid with a shallow crimp and two latch ears.
  const px=x+.082;
  b('dark',px,y,desk+.029,.127,.095,.017);
  b('blue',px,y,desk+.040,.129,.097,.012);
  b('kick',px,y,desk+.048,.113,.083,.005);
  b('steel',px-.011,y-.052,desk+.039,.041,.008,.012);
  const sx=x-.079,sy=y+.002;
  b('dark',sx,sy,desk+.027,.087,.063,.014);  // dry rubber face
  b('oak',sx,sy,desk+.041,.093,.069,.014);
  tube('steel',sx,sy,desk+.046,sx,sy,desk+.064,.019);
  // A single turned, rubbed pearwood handle. Profile, not a stack of
  // primitive spheres; 12 radial faces suffice at the opening lens.
  const profile=[[.011,0],[.014,.004],[.013,.018],[.010,.030],
    [.014,.043],[.023,.053],[.027,.065],[.025,.075],[.018,.081],[.001,.084]];
  handle=new T.LatheGeometry(profile.map(([r,h])=>new T.Vector2(r,h)),12);
  const grip=new T.Mesh(handle,mats.oak);grip.name='set_archive_stamp_grip';
  grip.position.copy(V(sx,sy,desk+.059));grip.castShadow=grip.receiveShadow=true;group.add(grip);
 }
 for(const [id,matrices]of batches){const [key,shape]=id.split('/'),o=new T.InstancedMesh(shape==='box'?box:cyl,mats[key],matrices.length);o.name='annex_'+key+'_'+shape;matrices.forEach((v,i)=>o.setMatrixAt(i,v));o.computeBoundingSphere();o.receiveShadow=true;o.castShadow=false;group.add(o);}
 const releaseWorkshop=returning?returnWorkshopDetails(scenery,wood,fibre):()=>{};
 group.userData.release=()=>{releaseWorkshop();handle?.dispose();for(const child of group.children)if(child.isInstancedMesh)child.dispose();box.dispose();cyl.dispose();for(const m of Object.values(mats))m.dispose();wood.dispose();fibre.dispose();};
 return true;
}
export function releaseStationCopyAnnex(scenery){scenery?.getObjectByName(G)?.userData.release?.();}

// E10.S07 only. Cut the veneer triangles, not a black decal or depth mask.
// Splitting the original indexed surface preserves its bevel, normals and UVs.
// The four rectangular pieces are disjoint, so no coincident interior faces.
function apertureInDoor(original,left,right,low,high){
 const geometry=new T.BufferGeometry(),pos=original.getAttribute('position'),norm=original.getAttribute('normal'),uv=original.getAttribute('uv'),ix=original.getIndex();
 const output=[[],[],[]],vertex=i=>[pos.getX(i),pos.getY(i),pos.getZ(i),norm.getX(i),norm.getY(i),norm.getZ(i),uv.getX(i),uv.getY(i)];
 const clip=(poly,axis,k,sign)=>{
  const out=[];for(let i=0;i<poly.length;i++){const a=poly[i],b=poly[(i+1)%poly.length],fa=(a[axis]-k)*sign,fb=(b[axis]-k)*sign;
   if(fa>=0)out.push(a);if((fa<0&&fb>0)||(fa>0&&fb<0)){const t=fa/(fa-fb);out.push(a.map((x,j)=>x+(b[j]-x)*t));}}
  return out;
 };
 const emit=poly=>{for(let j=2;j<poly.length;j++)for(const p of [poly[0],poly[j-1],poly[j]]){output[0].push(...p.slice(0,3));output[1].push(...p.slice(3,6));output[2].push(...p.slice(6));}};
 for(let i=0;i<(ix?.count??pos.count);i+=3){const a=[0,1,2].map(j=>vertex(ix?ix.getX(i+j):i+j));
  emit(clip(a,0,left,-1));emit(clip(a,0,right,1));
  const mid=clip(clip(a,0,left,1),0,right,-1);emit(clip(mid,1,low,-1));emit(clip(mid,1,high,1));}
 for(const [i,n] of ['position','normal','uv'].entries())geometry.setAttribute(n,new T.Float32BufferAttribute(output[i],i===2?2:3));
 geometry.computeBoundingBox();geometry.computeBoundingSphere();return geometry;
}

function returnWorkshopDetails(scenery,wood,fibre){
 const doorway=scenery.getObjectByName('door'),sheet=scenery.getObjectByName('sheet');
 const doorWood=doorway?.children.find(n=>n.material?.name==='veneer'),window=doorway?.children.find(n=>n.material?.name==='glass');
 if(!doorWood||!window||!sheet)return ()=>{};
 const group=new T.Group();group.name='return_workshop_detail';scenery.add(group);
 const palette={
  inside:[0xd6cbb0,.83],rail:[0x687775,.47,.23],seal:[0x353c3a,.82],
  blue:[0x596f75,.74],fibre:[0xc7ab85,.9,0,fibre],zinc:[0x88938b,.41,.42],
  shelf:[0xab8b66,.76,0,wood],shell:[0x929e9b,.60,.035],joint:[0x747c78,.74],
  rubber:[0x373d40,.93],graphite:[0x545e5d,.67],bezel:[0x414f51,.48,.12],
  screen:[0x88aa9a,.31,.05],signal:[0x6bbfa0,.39],amber:[0xbf914f,.62],
  paper:[0xe2dfd1,.94],card:[0xbfb5a4,.8],lamp:[0xffefd3,.45]};
 const mats=Object.fromEntries(Object.entries(palette).map(([k,[color,roughness,metalness=0,map=null]])=>[k,new T.MeshStandardMaterial({name:'return_detail_'+k,color,roughness,metalness,map})]));
 mats.lamp.emissive.setHex(0xffdfaa);mats.lamp.emissiveIntensity=1.1;mats.signal.emissive.setHex(0x397455);mats.signal.emissiveIntensity=.20;
 const glass=new T.MeshStandardMaterial({name:'return_clear_borrowed_light',color:0xb6d2d1,metalness:.08,roughness:.2,transparent:true,opacity:.105,depthWrite:false,side:T.FrontSide});
 const stockWood=doorWood.geometry,stockGlass=window.material;
 const aperture=apertureInDoor(stockWood,-.975,-.245,1.256,1.845);doorWood.geometry=aperture;window.material=glass;
 const geometries=[],batches=new Map(),tmp=new T.Object3D(),box=new T.BoxGeometry(),cyl=new T.CylinderGeometry(1,1,1,20);geometries.push(box,cyl);
 const add=(parent,key,material,geo,pos,scale,quaternion=null)=>{
   if(!batches.has(parent))batches.set(parent,new Map());const rows=batches.get(parent),id=key+'/'+material;
   if(!rows.has(id))rows.set(id,{geo,material,matrices:[]});tmp.position.copy(pos);tmp.quaternion.identity();if(quaternion)tmp.quaternion.copy(quaternion);
   tmp.scale.copy(scale);tmp.updateMatrix();rows.get(id).matrices.push(tmp.matrix.clone());
 };
 const b=(g,k,x,y,z,dx,dy,dz)=>add(g,'box',k,box,V(x,y,z),new T.Vector3(dx,dz,dy));
 const rod=(g,k,x,y,z,X,Y,Z,r)=>{const a=V(x,y,z),v=V(X,Y,Z).sub(a);add(g,'rod',k,cyl,a.clone().addScaledVector(v,.5),new T.Vector3(r,v.length(),r),new T.Quaternion().setFromUnitVectors(new T.Vector3(0,1,0),v.normalize()));};
 // Return through existing door glass into the immediately adjacent staff bay.
 // First surface previously hit the veneer 24mm behind its own opaque pane.
 // Its original steel ribs and door lock stay mounted on the existing hinge.
 const frame=new T.Group();frame.name='return_door_reveal';doorway.add(frame);
 for(const x of [-.983,-.237])b(frame,'rail',x,0,1.5505,.021,.074,.610);
 for(const z of [1.246,1.855])b(frame,'rail',-.61,0,z,.767,.074,.022);
 // World coordinates, fixed to the pre-existing x=3.685m inside wall.
 // Three depths: glass/reveal; mail cart near the return jamb; a wall of
 // service compartments with real open bays and hand-folded kraft packets.
 const corridor=new T.Group();corridor.name='return_dispatch_recess';group.add(corridor);
 const cb=(...a)=>b(corridor,...a),cr=(...a)=>rod(corridor,...a);
 cb('inside',3.667,5.205,1.70,.022,2.38,1.65);
 cb('blue',3.647,5.20,1.13,.020,2.35,.27);cb('rail',3.633,5.20,1.27,.032,2.37,.029);
 cb('seal',3.625,5.19,1.67,.054,1.47,.69);
 cb('shelf',3.603,5.19,1.67,.036,1.43,.662);
 for(const z of [1.343,1.548,1.752,1.969]){cb('shelf',3.455,5.19,z,.333,1.49,.031);cb('rail',3.284,5.19,z-.003,.014,1.492,.025);}
 for(const y of [4.446,4.933,5.432,5.938])cb('blue',3.445,y,1.653,.365,.023,.654);
 for(const [y,z,w,h] of [[4.67,1.36,.32,.073],[5.16,1.36,.29,.12],[5.70,1.36,.30,.064],[4.70,1.56,.26,.082],[5.69,1.56,.27,.11],[5.18,1.773,.31,.082]]){
   cb('fibre',3.435,y,z+h/2,.253,w,h);cb('card',3.433,y,z+h+.006,.267,w+.017,.013);
   cb('paper',3.301,y-w*.14,z+h*.50,.003,w*.34,h*.36);}
 // A backed staff light, restrained to the bay; real source does not wash out the office.
 cb('rail',3.610,5.215,2.143,.127,1.02,.051);
 cb('lamp',3.548,5.215,2.123,.042,.977,.018);
 const glow=new T.PointLight(0xffdfab,1.85,1.75,2);glow.name='return-sort-light';glow.position.copy(V(3.21,5.11,1.94));corridor.add(glow);
 cr('zinc',3.612,4.276,1.01,3.612,4.276,2.15,.011);cr('zinc',3.612,4.276,2.15,3.612,4.625,2.15,.011);
 // Low tray supports the film's actual sheet and does not move it. Side cheeks
 // lift the silhouette clear of the old folded housing, with a lowered return
 // through the centre so the fixed lens never loses the travelling paper.
 const machine=new T.Group();machine.name='return_desktop_feed';machine.position.copy(V(-1.85,.34,0));machine.rotation.y=138*Math.PI/180;group.add(machine);
 const mb=(...a)=>b(machine,...a),mr=(...a)=>rod(machine,...a);
 // A single, low cast hood, with a genuine return throat punched under its
 // leading lip. The front metal feed plate is separate from the far servicing
 // drawer. The latter is not another fictitious paper exit.
 // A left-hand clearance scallop leaves space to lift or set down adjacent
 // desk items; the higher right-hand chamber contains the control board.
 const relief=u=>{const t=Math.max(0,Math.min(1,(-u-.043)/.046));return .044*t*t*(3-2*t);};
 const profile=(name,k,l,r,outline,bevel=.0012)=>{
  const shape=new T.Shape();shape.moveTo(...outline[0]);
  for(const entry of outline.slice(1)){if(entry.length===2)shape.lineTo(...entry);else shape.quadraticCurveTo(...entry);}
  shape.closePath();const geom=new T.ExtrudeGeometry(shape,{depth:r-l,steps:name==='return_moulded_top'?24:1,bevelEnabled:bevel>0,bevelSize:bevel,bevelThickness:bevel,bevelSegments:2,curveSegments:5});
  geom.applyMatrix4(new T.Matrix4().set(0,0,1,l,0,1,0,0,-1,0,0,0,0,0,0,1));geometries.push(geom);
  if(name==='return_moulded_top'||name==='return_feed_side_L'){const a=geom.getAttribute('position');
   for(let i=0;i<a.count;i++){const y=a.getY(i),f=Math.min(1,Math.max(0,(y-.853)/.059));a.setY(i,y-relief(a.getX(i))*f);}
   a.needsUpdate=true;geom.computeVertexNormals();geom.computeBoundingSphere();}
  const piece=new T.Mesh(geom,mats[k]);piece.name=name;piece.castShadow=piece.receiveShadow=true;machine.add(piece);return piece;
 };
 function polymer(){
  let seed=4121;const n=128,a=new Uint8Array(n*n*4);
  for(let i=0;i<n*n;i++){seed=(Math.imul(seed,1664525)+1013904223)>>>0;const lum=177+(seed>>>28)*4;
   a.set([lum,lum,lum,255],i*4);}
  const tx=new T.DataTexture(a,n,n);tx.wrapS=tx.wrapT=T.RepeatWrapping;tx.minFilter=T.LinearMipmapLinearFilter;tx.magFilter=T.LinearFilter;
  tx.generateMipmaps=true;tx.repeat.set(4,4);tx.needsUpdate=true;return tx;
 }
 const plastic=polymer();mats.shell.color.setHex(0x697975);mats.shell.roughness=.82;mats.shell.roughnessMap=plastic;
 mats.shell.bumpMap=plastic;mats.shell.bumpScale=.00018;mats.graphite.roughness=.87;
 const side=[[-.184,.857],[.186,.857],[.215,.856,.217,.872],[.217,.905],[.217,.913,.203,.917],[-.098,.940],[-.148,.943,-.164,.932],[-.184,.914]];
 profile('return_feed_side_L','graphite',-.290,-.258,side);
 profile('return_feed_side_R','graphite',.258,.290,side);
 const hood=[[-.083,.9409],[-.083,.9422],[-.080,.9431,-.068,.9430],[-.048,.9424],
   [.145,.9240],[.191,.919,.201,.912],[.208,.908],[.208,.887],[.195,.886],[.185,.896],[-.021,.929],[-.031,.9410]];
 profile('return_moulded_top','shell',-.254,.254,hood,.00055);
 // The inner dark reveal and brushed aluminium output lip wrap an actually
 // empty paper-height opening. The sheet passes through it, not over a decal.
 mb('seal',.0875,-.060,.9412,.259,.041,.0015);
 mb('zinc',.085,-.080,.94135,.254,.005,.0013);
 mb('graphite',.0785,-.125,.9255,.241,.125,.005);
 for(const u of [-.218,.218]){mb('graphite',u,-.084,.935-relief(u),.016,.082,.016);mb('seal',u,-.122,.935-relief(u),.010,.009,.017);}
 // Continuous fine parting line around the enclosure and a service cassette
 // with its own inset handle on the operator-facing edge near the camera.
 mb('seal',0,.211,.879,.512,.006,.029);mb('joint',0,.215,.879,.500,.008,.024);
 mb('seal',0,.219,.880,.151,.006,.009);mb('zinc',0,.220,.873,.158,.008,.004);
 for(const u of [-.230,.230])mr('joint',u,.219,.879,u,.223,.879,.0029);
 for(const u of [-.270,.270])mb('seal',u,.020,.884,.032,.327,.002);
 // Back edge controls sit flush on the inclined panel rather than floats.
 const surface=v=>.9424-(v+.048)*.095;
 const fit=(key,x,v,w,d,h,lift=0)=>{
  const q=new T.Quaternion().setFromAxisAngle(new T.Vector3(1,0,0),-.0947);
  add(machine,'panel',key,box,V(x,v,surface(v)-relief(x)+h/2+lift),new T.Vector3(w,h,d),q);
 };
 fit('bezel',.173,.011,.113,.113,.0030);fit('screen',.173,.002,.088,.071,.0014,.0032);
 for(const [v,w]of [[-.014,.052],[.001,.040],[.017,.030]])fit('graphite',.164,v,w,.002,.0010,.0048);
 for(const u of [.139,.164,.190])mr('rubber',u,.055,surface(.055),u,.055,surface(.055)+.0035,.0063);
 mr('signal',.201,.082,surface(.082),.201,.082,surface(.082)+.0023,.0033);
 // Fine raised grip and staggered vent ends catch the broad light while the
 // top stays dull. A few dark submillimetre mould seams imply separate parts.
 fit('joint',-.151,.131,.133,.012,.0017);fit('joint',.054,.131,.189,.012,.0017);
 for(const u of [-.184,-.159,-.134,-.109,-.084,-.059,-.034,-.009])fit('joint',u,.094,.009,.040,.0014);
 for(const u of [-.133,.133]){
  mb('shell',u,-.268,.938,.014,.194,.013);mb('graphite',u,-.208,.947,.011,.039,.010);
  mr('zinc',u,-.341,.933,u,-.318,.941,.0024);
 }
 // Low metal axle and textured rubber collars stay below the paper. A pale
 // mould seam gives the actual motion a physical witness, including on seek.
 const drum=new T.Group();drum.name='return_feeder_surface';drum.position.copy(V(0,-.213,.9251));machine.add(drum);
 rod(drum,'zinc',-.169,0,0,.169,0,0,.0045);
 for(const u of [-.077,.077]){rod(drum,'rubber',u-.020,0,0,u+.020,0,0,.012);
  for(const off of [-.012,-.003,.009])rod(drum,'graphite',u+off,0,0,u+off+.0012,0,0,.0121);
  rod(drum,'joint',u-.020,0,.0117,u+.020,0,.0117,.00045);}
 for(const u of [-.155,.155]){mb('graphite',u,-.213,.912,.023,.036,.03);mr('zinc',u-.012,-.213,.925,u+.012,-.213,.925,.009);}
 // The secondary work surface lacked a readable task light. A hinged,
 // weighted desk lamp stands on the verified oak, with a cord ending in a
 // flush grommet. All bearings, shade and cable use real metre geometry.
 const lampGroup=new T.Group();lampGroup.name='return_task_lamp';group.add(lampGroup);
 const lbase=V(-.158,.315,.8103),pivot=V(-.125,.355,1.077),topMount=V(-.200,.322,1.287),neck=V(-.259,.292,1.278),axis=new T.Vector3(-.25,-.938,.236).normalize(),lip=neck.clone().addScaledVector(axis,.110);
 function lathe(parent,key,profile,pos,up=new T.Vector3(0,1,0),name='turned_hardware'){
  const geom=new T.LatheGeometry(profile.map(([r,y])=>new T.Vector2(r,y)),40);geometries.push(geom);
  const piece=new T.Mesh(geom,mats[key]);piece.name=name;piece.position.copy(pos);piece.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),up);piece.castShadow=piece.receiveShadow=true;parent.add(piece);return piece;}
 const vecRod=(key,a,b,r)=>{const axis=b.clone().sub(a);add(lampGroup,'rod',key,cyl,a.clone().addScaledVector(axis,.5),new T.Vector3(r,axis.length(),r),new T.Quaternion().setFromUnitVectors(new T.Vector3(0,1,0),axis.normalize()));};
 lathe(lampGroup,'rubber',[[.001,0],[.087,0],[.089,.003],[.088,.009],[.002,.010]],lbase);
 lathe(lampGroup,'blue',[[.001,.008],[.088,.008],[.090,.012],[.086,.017],[.075,.023],[.042,.026],[.014,.028],[.001,.028]],lbase);
 const basePin=V(-.131,.335,.840);
 lathe(lampGroup,'zinc',[[0,0],[.026,0],[.024,.013],[.016,.016],[.001,.016]],basePin);
 vecRod('blue',basePin,pivot,.009);vecRod('zinc',basePin.clone().add(new T.Vector3(.014,.009,0)),pivot.clone().add(new T.Vector3(.014,0,0)),.0033);
 vecRod('blue',pivot,topMount,.0078);vecRod('rail',pivot.clone().add(new T.Vector3(-.016,0,0)),topMount.clone().add(new T.Vector3(-.016,0,0)),.003);
 for(const q of [pivot,topMount]){vecRod('graphite',q.clone().add(new T.Vector3(0,0,-.013)),q.clone().add(new T.Vector3(0,0,.013)),.014);vecRod('zinc',q.clone().add(new T.Vector3(0,0,.012)),q.clone().add(new T.Vector3(0,0,.015)),.009);}
 vecRod('blue',topMount,neck,.011);vecRod('seal',neck,lip,.013);
 // Real curved shade, return lip and enamel lining around a diffused bulb.
 const up=axis.clone().negate();
 lathe(lampGroup,'blue',[[.077,0],[.080,.003],[.079,.007],[.072,.022],[.059,.048],[.042,.073],[.026,.092],[.024,.107],[.008,.111]],lip,up,'return_enamel_shade');
 lathe(lampGroup,'paper',[[.023,.095],[.038,.073],[.055,.046],[.070,.020],[.077,.003],[.077,0]],lip,up,'return_lamp_liner');
 lathe(lampGroup,'lamp',[[.001,0],[.017,.003],[.022,.008],[.022,.018],[.016,.025],[.008,.039],[.001,.04]],lip.clone().addScaledVector(up,.025),up,'return_lamp_bulb');
 const deskGlow=new T.SpotLight(0xffe6bf,1.45,.95,.88,.62,2);deskGlow.name='return-writing-pool';deskGlow.position.copy(lip);deskGlow.target.position.copy(lip).addScaledVector(axis,.50);lampGroup.add(deskGlow,deskGlow.target);
 const grommet=V(-.108,.515,.8104);lathe(lampGroup,'rubber',[[.002,0],[.017,0],[.017,.002],[.010,.0035],[.002,.003]],grommet);
 const cord=new T.CatmullRomCurve3([V(-.110,.369,.824),V(-.092,.394,.8134),V(-.083,.424,.8134),V(-.093,.470,.8134),V(-.106,.497,.8134),V(-.108,.515,.814)]),cg=new T.TubeGeometry(cord,24,.0020,7,false);geometries.push(cg);const wire=new T.Mesh(cg,mats.seal);wire.name='return_lamp_cord';lampGroup.add(wire);
 for(const [parent,rows]of batches)for(const [id,{geo,material,matrices}]of rows){const o=new T.InstancedMesh(geo,mats[material],matrices.length);o.name='return_finish_'+id.replace('/','_');matrices.forEach((v,i)=>o.setMatrixAt(i,v));o.computeBoundingSphere();o.castShadow=o.receiveShadow=true;parent.add(o);}
 const angle=138*Math.PI/180;
 // Stored on this cloned shot's own sheet only; fired by its normal pose path.
 // No incremental motor/independent clock: reversing and a fresh seek match.
 sheet.userData.returnFeeder=(xyz)=>{drum.rotation.x=(Math.sin(angle)*xyz[0]-Math.cos(angle)*xyz[1])/.012;};
 return ()=>{delete sheet.userData.returnFeeder;doorWood.geometry=stockWood;window.material=stockGlass;aperture.dispose();glass.dispose();plastic.dispose();
  for(const parent of [group,frame]){parent.traverse(o=>{if(o.isInstancedMesh)o.dispose();});parent.removeFromParent();}
  for(const g of geometries)g.dispose();for(const m of Object.values(mats))m.dispose();};
}
