// One finite, neutral dressing recipe. Both source names are the exterior
// architectural shells of set06, NOT an arbitrary lookup from a content field.
// Reuse the already authorised mesh/material/texture buffers, never another
// seat's URLs or dressing. No effect on sets without the explicit locator.
const marker='city_e02_s03_east_house_locator';
const parts=['ext_courtyard_rear_0','ext_courtyard_rear_1'];
// Two PUBLIC opaque door leaves on the receiving-square cut only. Keep the
// existing authored hinge, animation and visibility. Do not copy meshes from
// another seat or make an opening into a room which used to be obscured.
export function bindReceivingEntrance(scenery,extra) {
 if(!extra.getObjectByName('e02_receiving_architecture'))return false;
 const required=new Set(['lower','glass','trim','steel','darkmetal']);
 const pairs=['left','right'].map(side=>{
   const hinge=scenery.getObjectByName(side+'entry');
   const dressed=extra.getObjectByName('e02_receiving_'+side+'_leaf');
   if(!hinge?.isGroup||!dressed||hinge===dressed||!dressed.isGroup)throw Error('Неполная входная группа двора.');
   // Exactly the five neutral, solid parts of the old door; never hide a
   // dynamic label, role surface or neighbouring object.
   const old=hinge.children.slice(),seen=new Set(old.map(o=>o.material?.name));
   if(old.length!==5||seen.size!==5||[...required].some(k=>!seen.has(k))||
      old.some(o=>!o.isMesh||o.isSkinnedMesh||o.children.length))throw Error('Изменилась геометрия входной двери.');
   return {hinge,dressed,old};
 });
 for(const {hinge,dressed,old} of pairs){
  for(const q of old)q.visible=false;
  // Dressed geometry has the same metre-space hinge origin as the original.
  // Three.add reparents the fresh local clone, not the shared cached asset.
  hinge.add(dressed);
 }
 return true;
}
export function instanceE02PublicFacade(scenery,extra){
 if(bindReceivingEntrance(scenery,extra))return true;
 const anchor=extra.getObjectByName(marker);if(!anchor)return false;
 if(anchor.children.length)throw Error('Повторная сборка корпуса двора.');
 const shells=parts.map(name=>scenery.getObjectByName(name));
 if(shells.some(q=>!q?.isMesh||q.isSkinnedMesh||q.children.length||!q.geometry?.attributes?.position))throw Error('Не найдена нейтральная архитектура двора.');
 // The source exporter bakes these two neutral meshes into the original
 // courtyard's metre frame. Re-establish its common ground point before TRS.
 shells.forEach((source,i)=>{const copy=source.clone(false);copy.name='set_e02_s03_east_house_'+i;
  copy.position.x-=1.9;copy.position.y+=.05;copy.position.z+=17.1;anchor.add(copy);});
 const planted=extra.getObjectByName('city_e02_s03_yard_crowns');
 if(planted){const old=['set_leaf','set_leafhi'].map(n=>scenery.getObjectByName(n));if(old.some(q=>!q?.isMesh))throw Error('Не найдены четыре дерева двора.');
  for(const q of old)q.visible=false; // old solid crowns only, before defaults are recorded
 }
 return true;
}
