/** Two legal takes, 321 real IK poses each. A joint plus a conservative 14mm contact
 * radius is checked against the actual inclined enamel and printed panel planes;
 * this is a geometric proxy, not a proof for every rendered clothing vertex. */
import fs from 'node:fs'; import path from 'node:path'; import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.');const source=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("j('art/units/E05.json').shots[sid]", "j('art/units/'+sid.slice(0,3)+'.json').shots[sid]").replace('const raw=j(row.clip);','const raw=j(row.clip || Object.values(row.performances)[0].clip);');
const {setup,T,B,world,bl}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64')); const V=new T.Vector3(), a=new T.Vector3(), ray=new T.Raycaster();

const cases=['E04.S03.P07','E04.S03.P09'];for(const id of cases){const h=await setup(id);let count=0,worst=-1,bad=0,who=null;
for(let i=0;i<=320;i++){const t=i/20;h.present(t);
 const ac=h.actors.timur;
 for(const [k,b] of Object.entries(ac.bones)){if(!b||!/(thumb|index|middle|ring|pinky|hand)/.test(k))continue;const [x,y,z]=bl(world(b));if(x< -2.695||x> -2.185||z<.148||z>1.376)continue;
 const py=Math.min((z<=1.264&&z>=.51)?2.681-.121*z:Infinity,2.688-.121*z),over=y+.014-py;count++;if(over>worst){worst=over;who={k,t,x,y,z,py}}if(over>.001)bad++;
}}
 console.log(JSON.stringify({id,sampledFingerMarkers:count,worstSignedDistanceM:+worst.toFixed(5),violations:bad}));
 assert.equal(bad,0,id+' fingers cross the front face');assert.ok(worst>-.025,id+' hands never reach the board');}
