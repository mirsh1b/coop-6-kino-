import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {Vector3} from '../../assets/visual/vendor/three.mjs';
import {readClip,sample,block} from '../../assets/visual/motion.mjs';
const root=new URL('../../',import.meta.url),file=p=>fs.readFileSync(new URL(p,root)),json=p=>JSON.parse(file(p)),unit=json('art/units/E02.json').shots,base=json('art/catalog.json').shots;
const glb=p=>{const b=file(p),n=b.readUInt32LE(12);assert.equal(b.readUInt32LE(8),b.length);const j=JSON.parse(b.subarray(20,20+n));for(const q of [...j.buffers,...(j.images||[])])assert.ok(!q.uri);return j;};
const shots=Array.from({length:6},(_,i)=>'E02.S02.P0'+(i+1)),item=i=>unit[shots[i-1]]||base[shots[i-1]],raw=i=>json(item(i).clip),near=(a,b,tol=1e-4)=>{assert.equal(a.length,b.length);a.forEach((v,i)=>assert.ok(Math.abs(v-b[i])<=tol,[v,b[i],tol].join(' vs ')));};
test('two 19s edits across two seats extend this scene by 38 unique staged seconds; no duplicate private keys',()=>{
 assert.deepEqual(Object.keys(unit).filter(k=>k.startsWith('E02.S02.')).sort(),shots.slice(2));assert.ok(shots.slice(2).every(k=>!base[k]));
 const authored=json('tests/client/authoring/e02_s02_cameras.json').tracks;
 for(let i=1;i<=6;i++){const c=raw(i),runtime=readClip(c,()=>({}));assert.equal(c.duration,i<=2?16:19);assert.deepEqual(c.camera,authored[shots[i-1]].camera);for(const n of Object.keys(c.actors))assert.ok(item(i).cast.some(a=>a.role===n));assert.ok(runtime.actors.size>=7);}
});
test('the real GLB prop roots resolve in each authorized pair, with truly different private contents',()=>{
 const yard=glb(item(1).model),baseNames=new Set(yard.nodes.map(x=>x.name));
 const dress={};for(const i of [3,4]){const layer=glb(item(i).dressing.model);dress[i]={nodes:new Set(layer.nodes.map(n=>n.name)),materials:new Set(layer.materials.map(m=>m.name))};
 for(const n of Object.keys(raw(i).props))assert.ok(baseNames.has(n)||dress[i].nodes.has(n),n);for(const n of Object.keys(raw(i+2).props))assert.ok(baseNames.has(n)||dress[i].nodes.has(n),n);}
 assert.ok(dress[3].materials.has('phosphor'));assert.ok(!dress[4].materials.has('phosphor'));
 assert.ok(dress[4].nodes.has('street_red_echo'));assert.ok(!dress[3].nodes.has('street_red_echo'));assert.notEqual(item(3).dressing.model,item(4).dressing.model);
});
test('shared world stays continuous through both edits; independent lenses cannot teleport a runner, foot, board or truck',()=>{
 for(const [a,b] of [[1,3],[2,4],[3,5],[4,6]]){const first=raw(a),next=raw(b);
 for(const [id,x] of Object.entries(first.actors)){near(x.root.at(-1).slice(1),next.actors[id].root[0].slice(1));for(const k of ['l','r'])near(x.feet[k].at(-1).slice(1),next.actors[id].feet[k][0].slice(1),.0002);}
 for(const id of Object.keys(first.props)){if(!first.props[id].transform)continue;near(sample(first.props[id].transform,first.duration),next.props[id].transform[0].slice(1));}}
 for(const [a,b] of [[3,4],[5,6]]){assert.deepEqual(raw(a).actors,raw(b).actors);assert.notDeepEqual(raw(a).camera,raw(b).camera);}
});
test('palm targets stay on specific opposite edges, wheel hubs follow real displacement, feet do not walk through the bed',()=>{
 const c=raw(5);readClip(c,()=>({}));const board=c.props.fallen.transform;
 for(let i=0;i<60;i++){const t=7+i*.11;const [dx,dy,dz,theta]=sample(board,t),a=theta*Math.PI/180;
 for(const [actor,hand,ox,oy] of [['asya','r',-.283,.116],['timur','l',.28,-.132]]){const [x,y,z,weight]=sample(c.actors[actor].hands[hand].keys,t);assert.ok(weight>=.99);near([x,y,z],[-.70+dx+ox,-.51+dy+oy*Math.cos(a)-.014*Math.sin(a),.07+dz+oy*Math.sin(a)+.014*Math.cos(a)],.0024);}}
 const first=raw(3);readClip(first,()=>({}));for(let j=0;j<=60;j++){const t=j*.28,[x,y,z]=sample(first.props.truck.transform,t);for(const id of ['lf','lr','rf','rr']){const h=sample(first.props['street_hub_'+id].transform,t);near(h.slice(0,3),[x,y,z]);assert.ok(Math.abs(h[4]*Math.PI/180*.366-x)<.0001);}
 for(const n of ['portera','porterc','porterd']){const a=first.actors[n];for(const k of ['r','l']){const [fx,fy,fz]=sample(a.feet[k],t),init=a.feet[k][0].slice(1);
 // Compare the actual runtime sampling, not just author-defined endpoints.
 assert.ok(Math.abs(fz-(.803+z))<.0005);assert.ok(Math.abs(fx-init[0]-x)<.0025);assert.ok(Math.abs(fy-init[1]-y)<.0008);}}}
});

test('the portable display remains in front of its holder through every turn, and the enamel settles on the wet surface',()=>{
 for(const idx of [3,5]){const rawClip=raw(idx),rt=readClip(rawClip,pts=>({pts})),actor=rawClip.actors.denis;
 for(let j=0;j<=228;j++){const t=j/12,[x,y]=sample(actor.root,t),w=block(rt,'denis',t,()=>({pos:new Vector3()}),()=>({pos:new Vector3()})),[dx,dy]=sample(rawClip.props.street_reader.transform,t);
 const forward=(dx-x)*Math.sin(w.yaw)-(dy-y)*Math.cos(w.yaw);assert.ok(forward>.300&&forward<.325,[idx,t,forward]);}}
 const cl=raw(4),low=sample(cl.props.fallen.transform,10);assert.ok(.07+low[2]-.021<.025);
});
