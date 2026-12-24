import test from 'node:test';
import assert from 'node:assert/strict';
import * as T from '../../assets/visual/vendor/three.mjs';
import {createActors,updateActors} from '../../client/bonus/motion.mjs';

const world=(o)=>o.getWorldPosition(new T.Vector3());
const rounded=(a)=>a.map(x=>Math.round(x*1e8)/1e8);
function signature(actors){const s=[];for(const a of Object.values(actors)){
  a.root.traverse(o=>s.push(...rounded(o.matrixWorld.elements)));
}return JSON.stringify(s);}

test('standalone adult movement is deterministic and independent of seek direction',()=>{
  const scene=new T.Scene(),a=createActors(T,scene);assert.deepEqual(Object.keys(a),['a','b']);
  const frames=[0,1.6,2.1,2.36,3.8,4.05,5.5,5.76,7.2,7.46,8.8,10,12];
  const saved=new Map();for(const t of frames){updateActors(a,t);saved.set(t,signature(a));}
  for(const t of [...frames].reverse()){updateActors(a,t);assert.equal(signature(a),saved.get(t));}
  updateActors(a,NaN);assert.equal(signature(a),saved.get(0));
  updateActors(a,99);assert.equal(signature(a),saved.get(12));
});

test('both adult feet stay planted, foam block has fixed local pose, crouch stays nonfatal',()=>{
  const scene=new T.Scene(),actors=createActors(T,scene);
  const poses={};for(const [id,a] of Object.entries(actors)){
    poses[id]={boots:a.legs.map(l=>world(l.boot)),prop:[...a.prop.position.toArray(),...a.prop.quaternion.toArray()],hip:a.pelvis.position.y};
    assert.equal(a.prop.parent,a.arms.r.hand);
  }
  for(let i=0;i<=120;i++){
    updateActors(actors,i/10);
    for(const [id,a] of Object.entries(actors)){
      a.root.traverse(o=>assert(o.matrixWorld.elements.every(Number.isFinite)));
      assert.deepEqual([...a.prop.position.toArray(),...a.prop.quaternion.toArray()],poses[id].prop);
      a.legs.forEach((l,k)=>assert(world(l.boot).distanceTo(poses[id].boots[k])<1e-8));
      const b=new T.Box3().setFromObject(a.root);assert(b.min.y>-.025,`floor intersection ${id} at ${i/10}: ${b.min.y}`);
      assert(b.max.y<2.10 && b.max.y>1.1);assert(a.pelvis.position.y>.50);
      assert(Math.abs(a.root.position.x)===2.3);
    }
    const p=new T.Box3().setFromObject(actors.a.root),q=new T.Box3().setFromObject(actors.b.root);assert(!p.intersectsBox(q));
  }
  assert(actors.b.pelvis.position.y<poses.b.hip-.35);assert(actors.a.pelvis.position.y>.9);
});
