// Select a true skin point on the distal index pad from the supplied production
// rig instead of pretending that the wrist or the last bone origin is a finger.
// Distal candidates must be genuinely weighted to that finger's last joint.
export function indexPad(a,side='r'){
 const name='index_03_'+side,b=a.bones[name],base=b.getWorldPosition(b.position.clone()),dir=a.tips[name].clone().applyQuaternion(b.getWorldQuaternion(b.quaternion.clone())).normalize(),options=[];
 a.mesh.traverse(o=>{if(!o.isSkinnedMesh||!o.visible)return;const ix=o.skeleton.bones.findIndex(x=>x.name===name);if(ix<0)return;
 const s=o.geometry.getAttribute('skinIndex'),w=o.geometry.getAttribute('skinWeight');if(!s||!w)return;
 o.skeleton.update();for(let i=0;i<s.count;i++){let weight=0;for(let j=0;j<4;j++)if(s.getComponent(i,j)===ix)weight+=w.getComponent(i,j);if(weight<.55)continue;
 const pt=o.localToWorld(o.getVertexPosition(i,b.position.clone()));const delta=pt.sub(base),along=delta.dot(dir);const perp=delta.addScaledVector(dir,-along).length();if(perp<.010&&along>0&&along<.038)options.push({o,i,along,perp});}});
 if(!options.length)throw Error('No actual skin weighted to distal index');options.sort((x,y)=>y.along-x.along||x.perp-y.perp);
 const select=options.slice(0,Math.min(3,options.length));return {count:options.length,surface(){const v=b.position.clone().set(0,0,0);for(const q of select)v.add(q.o.localToWorld(q.o.getVertexPosition(q.i,b.position.clone())));return v.multiplyScalar(1/select.length);}};
}
