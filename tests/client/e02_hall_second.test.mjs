import {test} from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';
import {readClip,sample} from '../../assets/visual/motion.mjs';
const root=new URL('../../',import.meta.url),file=p=>fs.readFileSync(new URL(p,root)),json=p=>JSON.parse(file(p)),unit=json('art/units/E02.json').shots,raw=i=>json(unit['E02.S04.P0'+i].clip);
const near=(a,b,tol=.001)=>{assert.equal(a.length,b.length);for(let i=0;i<a.length;i++)assert.ok(Math.abs(a[i]-b[i])<tol,[a,b,i]);};
test('middle pair adds 17 unique seconds after the first 18; all ten actual performers and mechanical shapes decode on both clients',()=>{
 for(const i of [3,4]){const sid='E02.S04.P0'+i,s=unit[sid],c=raw(i),rt=readClip(c,()=>({})),b=file(s.dressing.model),g=JSON.parse(b.subarray(20,20+b.readUInt32LE(12))),names=new Map(g.nodes.map(n=>[n.name,n]));
 assert.equal(b.readUInt32LE(8),b.length);assert.equal(c.duration,17);assert.equal(rt.actors.size,10);assert.deepEqual(c.camera,json('tests/client/authoring/e02_s04_cameras.json').tracks[sid].camera);
 const m=g.meshes[names.get('desk_cable').mesh];assert.deepEqual(m.extras.targetNames,['part','open','hang']);assert.ok(g.accessors[m.primitives[0].attributes.POSITION].count>=1160);assert.equal(m.primitives[0].targets.length,3);assert.ok(names.has('desk_reel')&&names.has('desk_plug')&&names.has('room_docket')&&names.has('room_book'));
 assert.equal(rt.props.has('sq_phone_d'),i===3);assert.equal(rt.props.has('sq_phone_v'),i===4);
 }
 const a=raw(3),b=raw(4);for(const n of ['desk_reel','desk_cable','desk_plug','room_docket','room_clipboard','room_crate'])assert.deepEqual(a.props[n],b.props[n]);for(const n in a.actors){assert.deepEqual(a.actors[n].root,b.actors[n].root);assert.deepEqual(a.actors[n].feet,b.actors[n].feet);}
});
test('existing cast starts on its previous feet; cable plug follows its physically unspooled endpoint, and the separated sheet leaves behind the clipboard',()=>{
 for(const i of [3,4]){const c=raw(i),prev=raw(i-2);for(const [n,p] of Object.entries(prev.actors)){near(p.root.at(-1).slice(1),c.actors[n].root[0].slice(1));for(const side of ['r','l'])near(p.feet[side].at(-1).slice(1),c.actors[n].feet[side][0].slice(1));}
 const cable=c.props.desk_cable;for(const t of [0,4.15,5.95,9.17,17]){const end=t===0?[-.132,-.010,-.056]:t===4.15?[-.272,-.058,-.118]:t===5.95?[-.421,-.105,-.145]:[-.042,-.030,-.414],r=sample(cable.transform,t),ang=r[5]*Math.PI/180;near(sample(c.props.desk_plug.transform,t).slice(0,3),[r[0]+end[0]*Math.cos(ang)-end[1]*Math.sin(ang),r[1]+end[0]*Math.sin(ang)+end[1]*Math.cos(ang),r[2]+end[2]]);}
 const q=t=>sample(c.props.room_docket.transform,t),k=t=>sample(c.props.room_clipboard.transform,t);for(const t of [0,6.45,9.6,10.8])near(q(t).slice(0,2),k(t).slice(0,2));assert.ok(Math.hypot(q(17)[0]-k(17)[0],q(17)[1]-k(17)[1])>.70);
 }
});
