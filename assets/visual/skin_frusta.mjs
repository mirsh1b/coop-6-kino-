// High geometry stays intact. Bound the exact vertex skinning used by Three:
// each nonnegative weighted point is a convex combination of joint-space balls.
// A moving shadow is culled against the light camera, never the main camera.
const cache=new WeakMap();
const vals=(a,i)=>[a.getX(i),a.getY(i),a.getZ(i),a.getW(i)];
// Gershgorin bound on the largest eigenvalue of A^T A. Also safe with shear.
function norm3(m){const e=m.elements;let best=0;for(let i=0;i<3;i++){let sum=0;for(let j=0;j<3;j++){let v=0;for(let k=0;k<3;k++)v+=e[4*i+k]*e[4*j+k];sum+=Math.abs(v);}best=Math.max(best,sum);}return Math.sqrt(best)*(1+1e-12);}
function affine(m){const e=m?.elements;return e?.length===16&&e.every(Number.isFinite)&&e[3]===0&&e[7]===0&&e[11]===0&&e[15]===1;}
function basis(T,o){const g=o.geometry,sk=o.skeleton,bind=o.bindMatrix;
 if(o.bindMode!=='attached'||!g||!sk||!affine(bind))return null;
 const old=cache.get(g);if(old&&old.bind.equals(bind)&&old.refs.length===sk.boneInverses.length&&old.refs.every((m,i)=>m.equals(sk.boneInverses[i])))return old.radius;
 const p=g.attributes.position,w=g.attributes.skinWeight,j=g.attributes.skinIndex,mo=g.morphAttributes.position||[];
 if(!p||!w||!j||w.itemSize!==4||j.itemSize!==4||w.count!==p.count||j.count!==p.count||mo.length&&!g.morphTargetsRelative||mo.some(a=>a.count!==p.count)||!sk.boneInverses.every(affine))return null;
 const mats=sk.boneInverses.map(m=>new T.Matrix4().multiplyMatrices(m,bind)),scales=mats.map(norm3),rad=mats.map(()=>-1),pv=new T.Vector3(),v=new T.Vector3(),delta=new T.Vector3();
 for(let i=0;i<p.count;i++){pv.fromBufferAttribute(p,i);let morph=0;for(const m of mo)morph+=delta.fromBufferAttribute(m,i).length();const ws=vals(w,i),js=vals(j,i);if(!ws.every(x=>Number.isFinite(x)&&x>=0)||Math.abs(ws.reduce((a,b)=>a+b,0)-1)>1e-6)return null;
  for(let k=0;k<4;k++)if(ws[k]){const n=js[k];if(!Number.isInteger(n)||!mats[n])return null;const length=v.copy(pv).applyMatrix4(mats[n]).length()+morph*scales[n];if(!Number.isFinite(length))return null;rad[n]=Math.max(rad[n],length);}}
 cache.set(g,{bind:bind.clone(),refs:sk.boneInverses.map(m=>m.clone()),radius:rad});return rad;
}
function prepare(T,a){const joints=new Map(),parts=[],center=new T.Vector3(),inv=new T.Matrix4();
 a.mesh.traverse(o=>{if(!o.isSkinnedMesh)return;o.frustumCulled=false;const rad=basis(T,o);if(!rad)return;
  // Unknown displacement is not bounded by the glTF geometry.
  const mats=Array.isArray(o.material)?o.material:[o.material];if(o.customDepthMaterial||o.customDistanceMaterial||mats.some(m=>m?.displacementMap||m?.isShaderMaterial||m?.onBeforeCompile!==T.Material.prototype.onBeforeCompile))return;
  const links=[];for(let i=0;i<rad.length;i++)if(rad[i]>=0){const bone=o.skeleton.bones[i];if(!bone)return;let joint=joints.get(bone);if(!joint){joint={bone,scale:0,x:0,y:0,z:0};joints.set(bone,joint);}links.push([joint,rad[i]]);}
  if(links.length)parts.push([o,links]);
 });if(!parts.length)return null;
 function fail(){for(const [o]of parts)o.frustumCulled=false;return false;}
 return ()=>{for(const joint of joints.values()){const m=joint.bone.matrixWorld;if(!affine(m))return fail();const e=m.elements;joint.x=e[12];joint.y=e[13];joint.z=e[14];joint.scale=norm3(m);}
  let enabled=false;for(const [o,links]of parts){const m=o.matrixWorld,mo=o.morphTargetInfluences;let visible=true;for(let node=o;node;node=node.parent)if(!node.visible){visible=false;break;}
   if(!visible||(mo&&!mo.every(q=>Number.isFinite(q)&&Math.abs(q)<=1))||!affine(m)||Math.abs(m.determinant())<1e-12){o.frustumCulled=false;continue;}
   // Three normally computes a skin's sphere on its first visible draw and
   // uses its centre as a transparent/opaque depth-sort key. Never replace
   // that centre; retaining exact draw order matters for coplanar garments.
   if(!o.boundingSphere)o.computeBoundingSphere();const sphere=o.boundingSphere;
   center.copy(sphere.center).applyMatrix4(m);let radius=0;
   for(const [joint,rad]of links){radius=Math.max(radius,Math.hypot(joint.x-center.x,joint.y-center.y,joint.z-center.z)+rad*joint.scale);}
   // Cover normalized weight rounding and shader Float32, even with translated rigs.
   const slack=.002+1e-5*(1+radius+Math.abs(center.x)+Math.abs(center.y)+Math.abs(center.z)+Math.abs(m.elements[12])+Math.abs(m.elements[13])+Math.abs(m.elements[14]));
   inv.copy(m).invert();sphere.radius=(radius+slack)*norm3(inv)+.00001;o.frustumCulled=Number.isFinite(sphere.radius);enabled||=o.frustumCulled;
  }return enabled;
 };
}
export function bindCrowdFrusta(T,actors){if(actors.length<4)return null;const updates=actors.map(a=>prepare(T,a)).filter(Boolean);return updates.length?()=>{for(const update of updates)update();}:null;}
