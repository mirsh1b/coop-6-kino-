// E04.S01-only dressing. Replace the blind inserts on *this* cloned instance;
// the shared road model, other scenes and role-specific objects remain untouched.
import * as T from './vendor/three.mjs';
const bays=[-7.35,-2.12,.92],abs=Math.abs;
function filtered(object,remove){
 const current=object.geometry,p=current.attributes.position,idx=current.index,keep=[];
 if(!idx||Array.isArray(object.material))throw Error('Неверная геометрия витрины.');
 for(let k=0;k<idx.count;k+=3){const ids=[idx.getX(k),idx.getX(k+1),idx.getX(k+2)];
  if(!ids.every(i=>remove(p.getX(i),-p.getZ(i),p.getY(i))))keep.push(...ids);}
 if(keep.length===idx.count||!keep.length)throw Error('Не найдена замена старой панели.');
 const g=current.clone();g.setIndex(keep);g.clearGroups();object.geometry=g;object.userData.rainOwnedGeometry=true;
}
function mapped(o,m,pitch){
 const src=o.geometry,geo=src.clone(),p=geo.attributes.position,n=geo.attributes.normal,uv=new Float32Array(p.count*2);
 for(let i=0;i<p.count;i++){
  const x=p.getX(i),y=-p.getZ(i),z=p.getY(i);
  if(abs(n.getY(i))>.65){uv[i*2]=(x*.978+y*.208)/pitch+.291;uv[i*2+1]=(-x*.208+y*.978)/pitch+.731;}
  else{uv[i*2]=(abs(n.getX(i))>abs(n.getZ(i))?y:x)/pitch;uv[i*2+1]=z/pitch;}
 }
 geo.setAttribute('uv',new T.BufferAttribute(uv,2));o.geometry=geo;o.material=m;o.userData.rainOwnedGeometry=true;
}
export function attachRainShop(scenery,extra){
 if(!extra.getObjectByName('e04_rain_shop_front'))return false;
 const mats=new Map();extra.traverse(o=>{if(o.isMesh)for(const m of [].concat(o.material))mats.set(m.name,m)});
 const get=n=>{const o=scenery.getObjectByName(n);if(!o?.isMesh)throw Error('Неполная проекция дождливой улицы.');return o;};
 // Remove only the original front's three wall boxes. Its back and side walls,
 // working door and public sign stay exactly where the original author put them.
 filtered(get('set_wall'),(x,y,z)=>y>=3.488&&y<=3.647);
 filtered(get('set_frost'),(x,y,z)=>y>=3.37&&y<=3.412&&z>=.445&&z<=1.82&&bays.some(a=>abs(a-x)<.59));
 filtered(get('set_darkmetal'),(x,y,z)=>y>=3.405&&y<=3.536&&z>=.38&&z<=1.9&&bays.some(a=>abs(a-x)<.65));
 // Original metal separator fronted the old stickers, not the new sash.
 filtered(get('set_steel'),(x,y,z)=>y>=3.355&&y<=3.390&&z>=.42&&z<=1.9&&bays.some(a=>abs(a-x)<.026));
 for(const [name,mat,repeat] of [['set_wet','rain_aggregate',3],['set_puddle','rain_water',3],['set_sect','rain_paver',1.8],['set_kerb','rain_granite',1.8]]){
  if(!mats.has(mat))throw Error('Нет материала мостовой.');mapped(get(name),mats.get(mat),repeat);
 }
 const receiver=scenery.getObjectByName('e04_receiver'),detail=extra.getObjectByName('e04_receiver_relief');
 if(!receiver?.userData.stageGrantOnly||!detail)throw Error('Нет штатного держателя трубки.');
 // GLTFLoader uses a group for the three source materials. Hide only that
 // primitive's cuboid, then install a bevelled shell in its unchanged envelope.
 receiver.traverse(o=>{if(o.isMesh&&o.material.name==='rubber')o.visible=false;});
 receiver.add(detail);
 mapped(get('cab_part_34'),mats.get('cab_seat_weave'),.185);
 mapped(get('cab_part_13'),mats.get('cab_dash_grain'),.064);
 return true;
}
