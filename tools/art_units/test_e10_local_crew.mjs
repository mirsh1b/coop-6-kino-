// Real GLBs, pose solver, property transforms and view projection. Not a substitute for paired A/V QA.
import fs from 'node:fs'; import path from 'node:path'; import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.');const read=p=>JSON.parse(fs.readFileSync(path.join(root,p),'utf8'));
const source=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("j('art/units/E05.json')","j('art/units/E10.json')").replace("?'everyday':'trainee'","?'everyday':(['denis','vera'].includes(person.role)?'elite':'trainee')");
const {setup,palm}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));let maxima={},clear={},failAt={},obj={},count=0;
for(const [i,s]of ['denis','vera'].entries()){
 const h=await setup('E10.S02.P0'+(3+i)),shots=read('art/units/E10.json').shots,old=read(shots['E10.S01.P0'+(7+i)].clip),next=read(shots['E10.S02.P0'+(7+i)].clip);
 assert.deepEqual(h.raw.camera[0].slice(1),old.camera.at(-1).slice(1));assert.deepEqual(h.raw.camera.at(-1).slice(1),next.camera[0].slice(1));
 assert.deepEqual(h.raw.props.contest_active_box.transform[0].slice(1),old.props.contest_active_box.transform.at(-1).slice(1));
 for(const actor of Object.keys(old.actors))assert.deepEqual(h.raw.actors[actor].root[0].slice(1),old.actors[actor].root.at(-1).slice(1));
 for(let j=0;j<=168;j++){const t=j/12;h.present(t);
  for(const [who,side,on,off,id,x,y,z]of [['gleb','r',3.9,6.35,'crew_pen',.012,-.016,.051],['marina','l',7.9,14,'contest_active_box',.207,.085,.15],['marina','r',7.9,14,'contest_active_box',-.207,.085,.15]]){
   if(t<on||t>off)continue;const goal=h.pt(id,x,y,z),dist=palm(h.actors[who],side).distanceTo(goal),k=who+side;
   if(dist>(maxima[k]||0)){maxima[k]=dist;failAt[k]=t;}count++;
   if((s==='denis'&&who==='gleb')||(s==='vera'&&who==='marina'&&t<11.8)){
    const uv=goal.clone().project(h.cam),hit=h.hit(goal,h.obj(id),false);if(Math.abs(uv.x)<.88&&Math.abs(uv.y)<.88&&!hit)clear[s]=(clear[s]||0)+1;else if(hit)obj[hit]=(obj[hit]||0)+1;
   }
  }
  if(j===0||j===84){const drawn=Array.from({length:10},(_,i)=>h.obj('crew_ink_'+i).visible);assert(drawn.every(x=>x===(j===84)));}
  if(j===48||j===57||j===66||j===75){const n=Array.from({length:10},(_,k)=>h.obj('crew_ink_'+k).visible).filter(Boolean).length;assert.equal(n,h.raw.props['crew_ink_0']?Object.entries(h.raw.props).filter(([id,p])=>id.startsWith('crew_ink_')&&(p.visible[1][0]+p.visible[2][0])/2<t).length:-1);}
 }
}
console.log(JSON.stringify({count,maxima,failAt,clear,obj}));assert(count>=350);assert(Math.max(...Object.values(maxima))<.055,'fingers must reach both physical props');assert(clear.denis>=12&&clear.vera>=18,'sign and lift must be readable from their assigned cameras');
