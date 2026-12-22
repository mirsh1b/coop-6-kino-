// The optical check uses the shipped scene graph and lens. It is not a two-client A/V signoff.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
const root=path.resolve(process.argv[2]||'.'),src=path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs');
const source=fs.readFileSync(src,'utf8').replace("const row=j('art/units/E05.json').shots[sid],sc=","const base=j('art/catalog.json').shots[sid];const row={...base,...base.performances.Nsafe_Tpre},sc=")
 .replace("'everyday':'trainee'","'everyday':(['denis','vera'].includes(person.role)?'patrol':'trainee')");
const {setup,world,round,j}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
const ref=j('assets/visual/clips/e08_t01_m_2.json');
const report={observations:[],poseCount:0,checks:0,minOtherHeadM:Infinity,transfer:{frames:0,clearCenters:0,clearSurface:0,probes:0},failed:[]};
function ck(ok,why){report.checks++;if(!ok)report.failed.push(why);}
for(const [ch,wearer,subject]of [['K','denis','timur'],['V','vera','nina']]){
 const h=await setup('E08.T01.'+ch),prev=j('assets/visual/clips/e08_t01_'+ch.toLowerCase()+'_1.json');
 assert.deepEqual(h.raw.actors,ref.actors);assert.deepEqual(h.raw.props,ref.props);
 const next=j('assets/visual/clips/e08_t01_'+ch.toLowerCase()+'_3.json');
 assert.deepEqual(h.raw.camera[0],prev.camera.at(-1));
 assert.deepEqual(h.raw.camera.at(-1),next.camera[0]);
 const marks=ch==='K'?new Map([[48,'head'],[54,'head'],[61,'head'],[68,'sign'],[72,'sign'],[78,'head'],[87,'head']]):
                        new Map([[48,'head'],[52,'head'],[56,'page'],[57.5,'page'],[60,'page'],[69,'head'],[77,'head'],[88,'head']]);
 for(let f=0;f<=180;f++){
  const t=45+f*.25;h.present(t);report.poseCount++;
  const mount=h.actors[wearer],p=world(mount.group),c=h.cam.position;
  const d=Math.hypot(c.x-p.x,c.z-p.z);
  ck(d>.244&&d<.260,[ch,t,'detached',round(d)]);
  for(const [role,a]of Object.entries(h.actors)){
   if(role===wearer)continue;const dst=world(a.bones.head).distanceTo(c);
   report.minOtherHeadM=Math.min(report.minOtherHeadM,round(dst));
   ck(dst>.331,[ch,t,'head',role,round(dst)]);
  }
  for(const x of [-1.84,1.94])ck(Math.abs(c.x-x)>.10||Math.abs(c.z+4.15)>.10,[ch,t,'canopy post']);
  // A prop centre alone can hide a clipped edge or a foreground post.
  // Three visible surface probes include the centre and tolerate the engaged hands.
  if(ch==='V'&&t>=56&&t<=62.25){
   const coords=[[0,0],[-.09,-.061],[-.09,.061],[.09,-.061],[.09,.061]];
   const target=h.obj('night_nina_page');
   const probes=coords.map(([x,y])=>{const p=h.pt('night_nina_page',x,y,.003),q=p.clone().project(h.cam),hit=h.hit(p,target,true);
    return {clear:!hit&&Math.abs(q.x)<.80&&Math.abs(q.y)<.94&&q.z>-1&&q.z<1,hit};});
   const clear=probes.filter(p=>p.clear).length;
   ck(probes[0].clear&&clear>=3,[ch,t,'handoff centre or readable surface',probes]);
   ck(!probes.some(p=>p.hit?.startsWith('night_canopy')),[ch,t,'canopy blocks transfer']);
   report.transfer.frames++;report.transfer.clearCenters+=Number(probes[0].clear);
   report.transfer.clearSurface+=clear;report.transfer.probes+=probes.length;
  }
  if(!marks.has(t))continue;
  const mode=marks.get(t),a=h.actors[subject],name=mode==='sign'?'take_old_sign':'night_nina_page';
  const point=mode==='head'?world(a.bones.head):mode==='sign'?h.pt(name,-2.622,5.19,1.322):h.pt(name);
  const target=mode==='head'?a.group:h.obj(name),v=point.clone().project(h.cam),hit=h.hit(point,target,true);
  const visible=!hit&&Math.abs(v.x)<.80&&Math.abs(v.y)<.94&&v.z>-1&&v.z<1;
  report.observations.push([ch,t,mode,round(v.x),round(v.y),hit??'',visible]);
 }
}
console.log(JSON.stringify(report));assert.equal(report.failed.length,0);
for(const c of ['K','V'])assert(report.observations.filter(x=>x[0]===c&&x.at(-1)).length>=5,c+' unreadable');
assert.equal(report.transfer.frames,26);
