// Exercise actual skinned skeletons even when a particular campaign would only grant one of them.
import fs from 'node:fs'; import path from 'node:path'; import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.'),read=p=>JSON.parse(fs.readFileSync(path.join(root,p),'utf8'));
const source=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("j('art/units/E05.json')","j('art/units/E10.json')").replace("?'everyday':'trainee'","?'everyday':(['denis','vera'].includes(person.role)?'elite':'trainee')");
const {setup,palm}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));let n=0,dist={},many={},at={},cover={},tick={};
for(const [i,s]of ['denis','vera'].entries()){
 const h=await setup('E10.S02.P0'+(5+i)),shots=read('art/units/E10.json').shots,old=read(shots['E10.S01.P0'+(7+i)].clip),next=read(shots['E10.S02.P0'+(7+i)].clip);
 assert.deepEqual(h.raw.camera[0].slice(1),old.camera.at(-1).slice(1));assert.deepEqual(h.raw.camera.at(-1).slice(1),next.camera[0].slice(1));assert.deepEqual(h.raw.props.contest_active_box.transform[0].slice(1),old.props.contest_active_box.transform.at(-1).slice(1));
 assert(!h.actors.reserve_lead);assert.deepEqual(h.raw.props.contest_dry_box.transform[0].slice(1),old.props.contest_dry_box.transform.at(-1).slice(1));
 for(let t=0;t<=14;t+=.125){h.present(t);
  for(const [name,side,node,x,y,z]of t>=6.3?['denis','timur','asya','lida','hall_receiver'].flatMap(n=>[['l',.207],['r',-.207]].map(([side,x])=>[n,side,'contest_active_box',x,.085,.15])):t>=2.55&&t<=5.4?[['major','r','shift_counterweight',0,0,.03]]:[]){
   const goal=h.pt(node,x,y,z),d=palm(h.actors[name],side).distanceTo(goal);if(d>(dist[name]||0)){dist[name]=d;at[name]=t;}n++;
   if(s==='vera'&&name==='denis'&&t>=6.6&&t<=10.25||s==='denis'&&name==='major'&&t>=3.2&&t<=4.75){const uv=goal.clone().project(h.cam),hit=h.hit(goal,h.obj(node),false);if(Math.abs(uv.x)<.86&&Math.abs(uv.y)<.86&&!hit)many[s]=(many[s]||0)+1;else if(hit)cover[hit]=(cover[hit]||0)+1;}
  }
 }
}
console.log(JSON.stringify({n,dist,at,many,cover}));assert(n>1200);assert(Math.max(...Object.values(dist))<.055,'contact lost on one actual carrier or cover');assert(many.vera>=14&&many.denis>=7);
