// Distance from actual posed thumb/index skin to each of the two proper faces.
// Historical centre-of-palm targets do not describe an opposed edge pinch.
const seen=new WeakMap();
export function opposingPadGap(h,role,H){
 const a=h.actors[role],su=role==='nina'?'_l':'_r',leaf=h.obj('night_nina_page');
 let info=seen.get(a);
 if(!info){let skin;a.mesh.traverse(o=>{if(o.isSkinnedMesh&&o.visible&&/skin$/i.test(o.material.name))skin=o;});
  if(!skin)throw Error('No visible gripper skin: '+role);
  const attr=skin.geometry.attributes,bones=skin.skeleton.bones;let pads=[[],[]];
  for(let i=0;i<attr.position.count;i++){let best=-1,name='';for(let j=0;j<4;j++){const w=attr.skinWeight.getComponent(i,j);if(w>best){best=w;name=bones[attr.skinIndex.getComponent(i,j)].name;}}
   if(name==='thumb_03'+su)pads[0].push(i);if(name==='index_03'+su)pads[1].push(i);}
  info={skin,pads};seen.set(h.actors[role],info);
 }
 const {skin,pads}=info;skin.skeleton.update();leaf.updateMatrixWorld(true);
 const inv=leaf.matrixWorld.clone().invert(),v=new H.T.Vector3();
 return Math.max(...pads.map((id,k)=>Math.min(...id.map(i=>{
  skin.getVertexPosition(i,v).applyMatrix4(skin.matrixWorld).applyMatrix4(inv);
  return Math.hypot(Math.max(0,Math.abs(v.x)-.1205),v.y-(k===0?.0025:-.0025),Math.max(0,Math.abs(v.z)-.0865));
 }))));
}
