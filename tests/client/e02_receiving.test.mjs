import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as T from '../../assets/visual/vendor/three.mjs';
import {readClip,sample,frameCamera} from '../../assets/visual/motion.mjs';
const root=new URL('../../',import.meta.url),file=p=>fs.readFileSync(new URL(p,root)),json=p=>JSON.parse(file(p)),unit=json('art/units/E02.json').shots;
const sid=i=>'E02.S03.P0'+i,item=i=>unit[sid(i)],raw=i=>json(item(i).clip),near=(a,b,tol=1e-4)=>{assert.equal(a.length,b.length);a.forEach((v,i)=>assert.ok(Math.abs(v-b[i])<=tol,[v,b[i],tol].join(' vs ')));};
const vec=(x,y,z)=>new T.Vector3(x,z,-y),at=(c,n,t)=>sample(c.props[n].transform,t);
function names(p){const b=file(p),l=b.readUInt32LE(12);assert.equal(b.readUInt32LE(8),b.length,p);const g=JSON.parse(b.subarray(20,20+l));return new Set(g.nodes.map(n=>n.name));}
test('six separate authorized grants decode with real model, cast, dressing and camera on the 48-second shared clock',()=>{
 const cams=json('tests/client/authoring/e02_s03_cameras.json').tracks;
 assert.deepEqual(Object.keys(unit).filter(k=>k.startsWith('E02.S03.')).sort(),Array.from({length:6},(_,i)=>sid(i+1)));
 for(let i=1;i<=6;i++){const c=raw(i),g=item(i),rt=readClip(c,()=>({})),a=names(g.model),d=names(g.dressing.model);
 assert.deepEqual(c.camera,cams[sid(i)].camera);assert.equal(c.duration,[19,19,13,13,16,16][i-1]);assert.equal(rt.actors.size,9);
 assert.deepEqual([...rt.actors.keys()].sort(),g.cast.map(q=>q.role).sort());for(const q of g.cast)assert.ok(file(q.model).length>3000);
 for(const key of rt.props.keys())assert.ok(a.has(key)||d.has(key),sid(i)+' '+key);
 if(i>=3){const own=i%2?'sq_phone_d':'sq_phone_v',other=i%2?'sq_phone_v':'sq_phone_d';assert.ok(d.has(own)&&rt.props.has(own));assert.ok(!d.has(other)&&!rt.props.has(other));assert.ok(rt.props.has('phone')&&a.has('phone'));assert.equal(d.has('sq_arrow'),i%2===1);assert.equal(d.has('sq_display'),i%2===0);}
 }
});
test('both seats see the same actors and freight; square cut is continuous for every shared track',()=>{
 for(const [a,b] of [[1,2],[3,4],[5,6]]){const c=raw(a),d=raw(b);assert.deepEqual(c.actors,d.actors);assert.notDeepEqual(c.camera,d.camera);
 for(const n of ['chair','trolley','truck','street_hub_lf','sq_wrap','sq_buckle'])assert.deepEqual(c.props[n],d.props[n]);}
 function continuous(a,b,exclude=[]){for(const k of Object.keys(a)){if(exclude.includes(k)||!(k in b))continue;
 if(Array.isArray(a[k])&&Array.isArray(a[k][0]))near(a[k].at(-1).slice(1),b[k][0].slice(1),.0002);
 else if(a[k]&&typeof a[k]==='object')continuous(a[k],b[k],exclude);}}
 for(const [a,b] of [[3,5],[4,6]]){const c=raw(a),d=raw(b);continuous(c.actors,d.actors);continuous(c.props,d.props);}
 for(const i of [1,2]){const old=json('assets/visual/clips/ce02s02p0'+(i+4)+'.json'),c=raw(i);continuous(old.actors,c.actors,['hands','elevation']);for(const n of ['truck','trolley','chair'])near(at(old,n,19),at(c,n,0));}
});
test('three passengers retain exact bed-relative feet, rail grip and positions across relocation; lift carries the cart with no fall through floor',()=>{
 const a=raw(2),b=raw(4),v=at(a,'truck',19),w=at(b,'truck',0),shift=(x,y,z)=>[x+w[0]-v[0],y+w[1]-v[1],z+w[2]-v[2]];
 for(const n of ['portera','porterc','porterd']){const p=a.actors[n],q=b.actors[n],t=p.root.at(-1),s=q.root[0];near([...shift(t[1],t[2],0).slice(0,2),t[3]],s.slice(1));for(const side of ['r','l'])near(shift(...p.feet[side].at(-1).slice(1)),q.feet[side][0].slice(1));for(const [side,h] of Object.entries(p.hands))near(shift(...h.keys.at(-1).slice(1,4)),q.hands[side].keys[0].slice(1,4));}
 const c=raw(3);readClip(c,()=>({}));for(let i=0;i<=130;i++){
 let t=i/10;near([at(c,'trolley',t)[2]],[.728+at(c,'sq_lift',t)[2]],.006);
 for(const [role,side,off] of [['porterb','r',-.36],['portere','l',.36]]){
 const q=at(c,'sq_board',t),h=sample(c.actors[role].hands[side].keys,t);near(h,[q[0]+1.21+off,q[1]+2.92,q[2]+.965,1],.003);}
 }
});
test('actual authored props, rather than only planning markers, remain framed on the private read and after the pan',()=>{
 for(const [i,n,start,end,base] of [[2,'sq_wrap',15.8,19,[0,0,0]],[3,'sq_arrow',5.9,9.5,[0,0,0]],[6,'sq_display',3.1,7.2,[.45,3.53,1.83]]]){
 const c=raw(i),rt=readClip(c,()=>({})),cam=new T.PerspectiveCamera(45,16/9,.025,100);
 for(let j=0;j<=Math.ceil((end-start)*12);j++){const t=Math.min(end,start+j/12),pos=at(c,n,t).slice(0,3).map((v,k)=>v+base[k]);frameCamera(cam,rt,t,T,vec);cam.updateMatrixWorld(true);const p=vec(...pos).project(cam);assert.ok(Math.abs(p.x)<.75&&Math.abs(p.y)<.72&&p.z>0&&p.z<1,[i,t,p.x,p.y,p.z]);}
 }
});

test('phone glass faces its holder on both square seats, not a second viewer',()=>{
 for(const i of [3,4,5,6]){const rawClip=raw(i),owner=i%2?'denis':'vera',id='sq_phone_'+owner[0],pv=owner==='denis'?[.97,1.41]:[2.36,1.70];
 for(let j=0;j<=rawClip.duration*4;j++){const t=j/4,[x,y]=sample(rawClip.actors[owner].root,t),v=at(rawClip,id,t),rad=v[5]*Math.PI/180;
 const dx=x-(v[0]+pv[0]),dy=y-(v[1]+pv[1]);assert.ok(Math.sin(rad)*dx-Math.cos(rad)*dy>.18,[i,t,dx,dy]);}}
});
