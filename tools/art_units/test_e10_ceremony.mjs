import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';const root=path.resolve(process.argv[2]||'.');
const src=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("j('art/units/E05.json')","j('art/units/E10.json')").replace("?'everyday':'trainee'","?'everyday':(['denis','vera'].includes(person.role)?'elite':'trainee')");
const {setup,palm}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));let n=0,max=0,clear={},why={};
for(const [i,s]of ['denis','vera'].entries()){const h=await setup('E10.S02.P'+(13+i)),next=JSON.parse(fs.readFileSync('assets/visual/clips/ce10s03p0'+(i+1)+'.json'));
 for(const [r,a] of Object.entries(h.raw.actors)){assert.deepEqual(a.root.at(-1).slice(1),next.actors[r].root[0].slice(1));for(const side of ['l','r'])assert.deepEqual(a.feet[side].at(-1).slice(1),next.actors[r].feet[side][0].slice(1));}
 assert.deepEqual(h.raw.camera.at(-1).slice(1),next.camera[0].slice(1));
 for(let j=0;j<=144;j++){const t=j/8;h.present(t);
 for(const side of ['l','r']){if(t<=11){const d=palm(h.actors.major,side).distanceTo(h.pt('ceremony_copy',side==='l'?.078:-.078,.031,.009));max=Math.max(max,d);n++;}}
 for(const [id,z,lo,hi]of [['ceremony_g06',.145,1.25,4.35],['ceremony_paper',.088,5.6,9.1],['ceremony_copy',0,10.6,12.25]]){if(t<lo||t>hi)continue;const q=h.read(id,0,0,z,true);if(Math.abs(q[0])<.90&&Math.abs(q[1])<.90&&q[2]==='')clear[s+id]=(clear[s+id]||0)+1;else (why[s+id]??={})[q[2]||'off']=(why[s+id]?.[q[2]||'off']||0)+1;}
 }}console.log(JSON.stringify({n,max,clear,why}));assert.equal(n,356);assert(max<.035);assert.equal(Object.keys(clear).length,6);
