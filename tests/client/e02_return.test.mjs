import {test} from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import {readClip,sample} from '../../assets/visual/motion.mjs';
const root=new URL('../../',import.meta.url),j=p=>JSON.parse(fs.readFileSync(new URL(p,root))),shots=j('art/units/E02.json').shots,doc=j('story/episodes/E02.json').scenes['E02.S05'];
const get=(n,variant='R1')=>j(shots['E02.S05.P0'+n].performances[variant].clip),near=(a,b,tol=.001)=>assert.ok(a.every((v,i)=>Math.abs(v-b[i])<tol),JSON.stringify({a,b}));
test('release and hold routes are mutually exclusive in the actual chapter; per-seat unique durations are 19+8 seconds',()=>{
 assert.equal(doc.durationMs,27000);for(const flag of [false,true])for(const seat of ['vera','denis']){
 const visible=doc.shots.filter(s=>s.visibility===seat&&(!s.when||s.when.eq[1]===flag));assert.deepEqual(visible.map(q=>[q.atMs,q.durationMs]),[[0,19000],[19000,8000]]);
 for(const s of visible.filter(s=>s.variant&&shots[s.id])){const u=shots[s.id];assert.equal(u.clip,undefined);assert.equal(u.variantOnly,true);assert.deepEqual(Object.keys(u.performances),[s.variant]);assert.equal(readClip(j(u.performances[s.variant].clip),()=>{}).duration,19);}
 }});
test('R1 physically folds its original hand-held card, opens rear hinge to a genuine bench, docks marker, then releases the brake',()=>{
 for(const id of [1,2]){const c=get(id),p=c.props,prev=j(shots['E02.S04K.P0'+id].clip),s=(obj,t)=>sample(obj.transform,t);
 assert.notDeepEqual(get(1).camera,get(2).camera);assert.equal(c.duration,19);assert.ok(!p.s05_carbon);assert.ok(p.s05_fieldboard&&p.s05_marker);
 near(c.actors.denis.hands.r.keys[0].slice(1,4),prev.actors.denis.hands.r.keys.at(-1).slice(1,4));near(s(p.decision_note,0),s(prev.props.decision_note,12));
 assert.equal(sample(p.decision_note.morph.raise,1.85)[0],1);assert.equal(sample(p.decision_note.morph.fold,3.01)[0],1);assert.equal(sample(p.decision_note.visible,4)[0],0);
 assert.ok(s(p.s05_rear_left,5.55)[5]>55);assert.equal(s(p.s05_rear_left,9.19)[5],0);assert.equal(s(p.decision_leftdoor,2.52)[5],0);assert.equal(s(p.arrival_car,9.9)[0],.475);
 const car=s(p.arrival_car,19),origin=s(p.arrival_car,0),dx=car[0]-origin[0];assert.ok(dx< -10);near(s(p.street_bus,0),s(p.street_bus,19));for(const hand of ['l','r']){const f=c.actors.worker.feet[hand];assert.ok(Math.abs((f.at(-1)[1]-f[0][1])-dx)<.003);}
 for(const key of ['lf','lr','rf','rr']){const wheel=p['arrival_hub_'+key];assert.ok(Math.abs(s(wheel,19)[3]-s(wheel,0)[3]+dx/.33*180/Math.PI)<.001);}
 }});
test('hold route leaves covered rear door latched, moves the front door under the right performer, sends the bus ahead and closes on identical shared marks',{skip:!shots['E02.S05.P04']?'R2 preceding film not installed yet':false},()=>{
 for(let i=1;i<=2;i++){const c=get(i+2,'R2'),r=get(i),p=c.props,fit=s=>sample(p.decision_leftdoor.transform,s)[5];
 assert.notDeepEqual(c.camera,r.camera);assert.notDeepEqual(c.actors.vera.root,r.actors.vera.root);assert.equal(c.duration,19);
 for(let t=0;t<=19;t+=.25)assert.equal(sample(p.s05_rear_left.transform,t)[5],0);assert.ok(fit(5)>40);assert.equal(fit(8),0);
 const b=t=>sample(p.street_bus.transform,t)[0],car=t=>sample(p.arrival_car.transform,t)[0];assert.ok(b(6)-b(0)>4.4);assert.equal(car(0),car(9.9));assert.ok(car(14)<car(9.9)-3);
 for(const person of ['denis','vera','worker']){near(c.actors[person].root.at(-1),r.actors[person].root.at(-1));for(const side of ['r','l'])near(c.actors[person].feet[side].at(-1),r.actors[person].feet[side].at(-1));}
 for(const prop of ['s05_folder','s05_sleeve','room_docket','s05_fieldboard','s05_marker'])near(c.props[prop].transform.at(-1),r.props[prop].transform.at(-1));}
});
test('last eight seconds follow either branch without new timing, a second copy, foot teleport, wet palm, or hovering sheet',()=>{
 if(!shots['E02.S05.P06'])return;
 for(let i=1;i<=2;i++){const out=j(shots['E02.S05.P0'+(i+4)].clip),p=out.props,ss=(n,t)=>sample(p[n].transform,t);
 assert.equal(readClip(out,()=>{}).duration,8);assert.equal(shots['E02.S05.P0'+(i+4)].performances,undefined);assert.equal(shots['E02.S05.P0'+(i+4)].dressing.model.endsWith('_'+(i===1?'d':'v')+'.glb'),true);
 // The common film is independently deliverable. Check every installed pair, without
 // declaring an absent R2 predecessor complete. A one-seat-only delivery must still fail.
 const variants=['R1','R2'].filter((variant,k)=>{const a=!!shots['E02.S05.P0'+(1+k*2)],b=!!shots['E02.S05.P0'+(2+k*2)];assert.equal(a,b,'one-sided preceding branch');return a&&b;});assert.ok(variants.length);
 for(const variant of variants){const pre=get(i+(variant==='R2'?2:0),variant);
 for(const k of ['s05_sleeve','s05_folder','s05_marker','s05_fieldboard','room_docket'])near(pre.props[k].transform.at(-1).slice(1),p[k].transform[0].slice(1));
 for(const who of ['denis','vera']){near(pre.actors[who].root.at(-1).slice(1),out.actors[who].root[0].slice(1));for(const side of ['r','l'])near(pre.actors[who].feet[side].at(-1).slice(1),out.actors[who].feet[side][0].slice(1));}}
 assert.ok(ss('s05_sleeve',2.53)[2]-ss('s05_sleeve',0)[2]>.097);
 assert.ok(ss('s05_carbon',0)[1]-ss('s05_carbon',3.65)[1]>.19);
 assert.equal(sample(p.s05_carbon.morph.curl,3.25)[0],1);assert.ok(sample(p.s05_carbon.morph.curl,7.99)[0]<.05);
 const f=ss('s05_folder',8),sheet=ss('s05_carbon',8);assert.ok(sheet[2]-f[2]>.012&&sheet[2]-f[2]<.016);
 // The nearest point of each committed palm stays outside a 55x28mm wet central inscription. Grip is on folder or sleeve.
 for(let t=0;t<=8;t+=.125){const m=ss('s05_carbon',t);for(const side of ['r','l']){const h=sample(out.actors.denis.hands[side].keys,t);if(h[3]<.989)continue;const a=m[5]*Math.PI/180,dx=h[0]-m[0],dy=h[1]-m[1],x=dx*Math.cos(a)+dy*Math.sin(a),y=-dx*Math.sin(a)+dy*Math.cos(a);assert.ok(Math.abs(x)>.055||Math.abs(y)>.028||Math.abs(h[2]-m[2])>.044,'wet palm at '+t);}}
 const o=j(shots['E02.S05.P0'+(i===1?6:5)].clip);assert.notDeepEqual(out.camera,o.camera);assert.deepEqual(out.props.s05_carbon,o.props.s05_carbon);
 }});
