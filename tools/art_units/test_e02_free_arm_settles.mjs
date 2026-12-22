/** Frame-step regression on the production, dressed IK and both legitimate cameras.
 * node tools/art_units/test_e02_free_arm_settles.mjs . [folder of original clips]
 * No renderer: projection means in frustum, not optical/artistic acceptance. */
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.'), before=process.argv[3]&&path.resolve(process.argv[3]);
const json=p=>JSON.parse(fs.readFileSync(path.join(root,p)));
const config={...json('art/catalog.json').shots,...json('art/units/E02.json').shots};
const scenes=json('story/episodes/E02.json').scenes;
const src=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("j('art/units/E05.json').shots[sid]",'sid');
const H=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64')),T=H.T;
const direction={
 'E02.S01.P01':{denis:'r',portera:'lr',porterb:'lr',porterc:'lr',asya:'lr'},
 'E02.S01.P03':{portera:'r',porterb:'l',portere:'r'},
 'E02.S02.P01':{denis:'lr',portera:'l',porterc:'r',portere:'r'},
 'E02.S02.P05':{timur:'r',denis:'r',vera:'lr'},
 'E02.S03.P01':{denis:'r',timur:'lr',porterb:'lr',portere:'lr'},
 'E02.S03.P03':{asya:'l'},
};
const counts={views:0,roleViews:0,armJoins:0,projectedJoins:0,frames:0,untouchedBones:0,lips:0};
const out=[],bad=[];
const world=(a,k)=>a.bones[k].getWorldPosition(new T.Vector3()),rot=(a,k)=>a.bones[k].getWorldQuaternion(new T.Quaternion());
const max=(x,y)=>Math.max(x,y);
for(const [base,cast] of Object.entries(direction))for(let seat=0;seat<2;seat++){
 const id=base.slice(0,-1)+(Number(base.at(-1))+seat),cfg=config[id],h=await H.setup(cfg),row=scenes[id.slice(0,7)].shots.find(s=>s.id===id),offset=row.atMs/1000;
 assert.equal(h.raw.clock,'shot');assert.equal(cfg.setup,'measured');const legacy=structuredClone(h.raw);
 for(const [role,sides] of Object.entries(cast)){
  const a=legacy.actors[role];
  for(const s of sides){assert.equal(a.hands[s].space,'local');delete a.hands[s];}
  if(!Object.keys(a.hands).length)delete a.hands;
 }
 if(before){const original=JSON.parse(fs.readFileSync(path.join(before,path.basename(cfg.clip))));
  // Some original compilations explicitly retained an empty hands dictionary.
  for(const [r,a] of Object.entries(original.actors))if(a.hands&&Object.keys(a.hands).length===0&&!legacy.actors[r].hands)legacy.actors[r].hands={};
  assert.deepEqual(legacy,original,'No change other than the previously absent hand scores');
 }
 const bc=H.readClip(legacy,H.curve),b=await H.setup(cfg);counts.views++;
 for(const [role,sides] of Object.entries(cast)){counts.roleViews++;
  const hero=h.actors[role],stock=b.actors[role],r0=h.raw.actors[role],all=r0.hands[sides[0]].keys;
  assert.equal((all.length-2)%13,0);const knots=[];
  for(let i=1;i<all.length-1;i+=13){const left=all[i][0],centre=all[i+6][0],right=all[i+12][0];knots.push([left,centre,right]);
   assert.equal(all[i][4],0);assert.equal(all[i+12][4],0);assert.ok(r0.root.some(row=>Math.abs(row[0]-centre)<1e-8));}
  function pose(a,c,t){
   const m=H.block(c,role,t,H.footing,H.still);
   H.perform(a,m,{speaker:role,mouth:.35+.21*Math.cos(t*7)},t,t+offset,cfg.setup,'base');
   return m;
  }
  function parity(t,inside){
   const m=pose(hero,h.c,t),o=pose(stock,bc,t);
   // Upper arms, fingers and shoulders of any hand used for work are untouched,
   // as are the head, feet, root and face including the speaking morphs.
   const eq=(n)=>{const d=world(hero,n).distanceTo(world(stock,n)),q=rot(hero,n).normalize().angleTo(rot(stock,n).normalize());assert.ok(d<1e-9&&q<2e-7,JSON.stringify({id,role,t,n,d,q}));counts.untouchedBones++;};
   for(const n of ['head','spine_02','foot_l','foot_r'])eq(n);
   for(const j of 'lr')if(!inside||!sides.includes(j))for(const part of ['lowerarm','hand','index_01'])eq(part+'_'+j);
   for(let j=0;j<hero.shape.length;j++){assert.deepEqual(hero.shape[j].morphTargetInfluences,stock.shape[j].morphTargetInfluences);counts.lips++;}
   assert.ok(m.pos.distanceTo(o.pos)<1e-12&&m.yaw===o.yaw);counts.frames++;
  }
  for(const [lo,c,hi] of knots){
   const mm={}; for(const side of sides)mm[side]={a:0,b:0,ja:0,jb:0,qa:0,qb:0,on:0};
   let previous=null;
   // Paired samples straddle each exact root boundary in one 1/60-s interval.
   const span=Math.ceil((hi-lo)*.5*60)+4;
   for(let j=-span;j<=span;j++){
    const t=c+(j+.5)/60;parity(t,true);
    H.frameCamera(h.cam,h.c,t,T,H.B);h.cam.updateMatrixWorld();const state={};
    for(const side of sides){
     const key='hand_'+side,n=world(hero,key),o=world(stock,key),q=rot(hero,key),p=rot(stock,key),pt=n.clone().project(h.cam),r=mm[side];
     if(Math.abs(pt.x)<1&&Math.abs(pt.y)<1&&pt.z>=-1&&pt.z<1)r.on++;
     if(previous){const z=previous[side],da=z.n.distanceTo(n),db=z.o.distanceTo(o);r.a=max(r.a,da);r.b=max(r.b,db);r.qa=max(r.qa,z.q.angleTo(q));r.qb=max(r.qb,z.p.angleTo(p));if(j===0){r.ja=da;r.jb=db;}}
     state[side]={n,o,q,p};
    }previous=state;
   }
   for(const [side,v] of Object.entries(mm)){counts.armJoins++;if(v.on)counts.projectedJoins++;
    if(!(v.b>.040&&v.a<.036&&v.a<v.b*.57&&v.ja<v.jb*.55&&v.qa<v.qb+.014))bad.push({id,role,side,c,...v});
    out.push({id,role,side,c,...v});
   }
  }
  for(let i=0;i<=(h.raw.duration*8);i++){const t=i/8;if(!knots.some(([l,c,r])=>t>l&&t<r))parity(t,false);}
 }
}
console.log(JSON.stringify({counts,rows:out,bad}));assert.deepEqual(bad,[],'Every directed wrist passes its own old/new bound');
