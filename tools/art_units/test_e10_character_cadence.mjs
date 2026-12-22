// The same entry acting is projected through two lenses. Verify planted marks,
// equivalent beats, free limb motion and held prop ownership on the actual rig.
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {armPair,foot} from './rig_pose_metrics.mjs';

const root=path.resolve(process.argv[2]||'.'), baseline=process.argv[3]||null;
const code=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("j('art/units/E05.json').shots[sid]",'sid');
const {setup,block,footing,still,palm,sample,T,perform,frameCamera,applyProps,B}=await import('data:text/javascript;base64,'+Buffer.from(code).toString('base64'));
const art=JSON.parse(fs.readFileSync(path.join(root,'art/units/E10.json'))).shots;
const rows=[['room/staff','timur',''],['room/field/denis/timur','timur','r'],['room/field/denis/asya','asya','r'],
  ['room/field/denis/lida','lida','r'],['room/field/vera/lida','lida','l']];
const out=[], issues=[];
for(const [key,person,held] of rows){
  for(const idx of [1,2]){
    const id='E10.S04.P0'+idx, row=art[id].callTakes[key], h=await setup(row);
    const ac=h.actors[person], r=h.raw.actors[person], left='l', right='r';
    const prior=baseline?await setup({...row,clip:path.relative(root,path.join(baseline,path.basename(row.clip)))}):null;
    const old=baseline?JSON.parse(fs.readFileSync(path.join(baseline,path.basename(row.clip)))):null;
    const free=held==='l'?'r':'l';
    assert.equal(r.hands[free].space,'local');
    const end=r.hands[free].keys.at(-1)[0];
    assert.ok(end>=7.0&&end<7.6&&r.hands[free].keys.at(-1).at(-1)===0);
    if(old){
      const o=prior.raw.actors[person];
      const normalized=structuredClone(h.raw);
      normalized.actors[person].feet=o.feet;
      normalized.actors[person].hands=o.hands;
      if(o.drop)normalized.actors[person].drop=o.drop;
      if(!o.hands)delete normalized.actors[person].hands;
      assert.deepEqual(normalized,old,'only this character’s legs and free arm may change');
      if(o.drop)for(const t of [0,6.3,7.63,9.3,12])assert.ok(Math.abs(sample(r.drop,t)[0]-sample(o.drop,t)[0])<1e-6,'preserve measured pelvis outside the crossing');
      for(const [side,v] of Object.entries(o.hands||{}))assert.deepEqual(r.hands[side],v);
      for(const k of [left,right]){
        for(const t of [0,end,Math.max(end+.1,7.8),8,9.3,12]){
          const a=sample(r.feet[k],t),b=sample(o.feet[k],t);
          assert.ok(Math.hypot(...a.map((v,i)=>v-b[i]))<1e-6,`same previous/next authored step ${id} ${key} ${k} ${t}`);
        }
      }
    }
    const bounds={foot:0,footT:null,footEntry:0,footEntryT:null,grip:0,freeOpen:180,freeFlex:0,plantSlip:0,airPair:0,frustumEyes:0,activeFree:0,frames:0};
    const priorBounds={foot:0,footT:null,footEntry:0,footEntryT:null,plantSlip:0,freeOpen:180,freeFlex:0,frustumEyes:0};
    const steps=[],pivots=[];let last=null,lastOld=null,newAir={l:null,r:null},oldAir={l:null,r:null};
    for(let i=0;i<=720;i++){
      const t=i/60,m=block(h.c,person,t,footing,still);
      perform(ac,m,{speaker:null,mouth:0},t,t,'measured','base');frameCamera(h.cam,h.c,t,T,B);h.cam.updateMatrixWorld();bounds.frames++;
      const open=armPair(ac)[free==='l'?'left':'right'];
      const head=ac.bones.head.getWorldPosition(new T.Vector3()).project(h.cam);
      if(Math.abs(head.x)<.97&&Math.abs(head.y)<.97&&head.z>-1&&head.z<1)bounds.frustumEyes++;
      if(prior){
        const pm=block(prior.c,person,t,footing,still),pa=prior.actors[person];
        perform(pa,pm,{speaker:null,mouth:0},t,t,'measured','base');frameCamera(prior.cam,prior.c,t,T,B);prior.cam.updateMatrixWorld();
        const head=pa.bones.head.getWorldPosition(new T.Vector3()).project(prior.cam);
        const pf={l:foot(pa,'l',pm.feet.l),r:foot(pa,'r',pm.feet.r)},op=armPair(pa)[free==='l'?'left':'right'];
        if(Math.abs(head.x)<.97&&Math.abs(head.y)<.97&&head.z>-1&&head.z<1)priorBounds.frustumEyes++;
        const e=Math.max(pf.l.contactError,pf.r.contactError);
        if(e>priorBounds.foot){priorBounds.foot=e;priorBounds.footT=t;}
        if(t<=end&&e>priorBounds.footEntry){priorBounds.footEntry=e;priorBounds.footEntryT=t;}
        if(m.hands[free].values[3]>.3){priorBounds.freeOpen=Math.min(priorBounds.freeOpen,op.elbowOpen);priorBounds.freeFlex=Math.max(priorBounds.freeFlex,op.wristFlex);}
        if(lastOld&&t<=end)for(const side of [left,right])if(pm.feet[side].y<.079&&lastOld.pm.feet[side].y<.079&&lastOld.pm.feet[side].distanceTo(pm.feet[side])<1e-5){
          priorBounds.plantSlip=Math.max(priorBounds.plantSlip,lastOld.pf[side].anchor.distanceTo(pf[side].anchor));
        }
        lastOld={pm,pf};
      }
      const f={l:foot(ac,'l',m.feet.l),r:foot(ac,'r',m.feet.r)};
      const e=Math.max(f.l.contactError,f.r.contactError);
      if(e>bounds.foot){bounds.foot=e;bounds.footT=t;}
      if(t<=end&&e>bounds.footEntry){bounds.footEntry=e;bounds.footEntryT=t;}
      for(const k of [left,right]){
        const a=m.feet[k].y>.092;
        if(a&&newAir[k]===null)newAir[k]=t;
        if(!a&&newAir[k]!==null){if(t<=end+.001)steps.push([k,newAir[k],t]);newAir[k]=null;}
        if(old){
          const y=sample(prior.raw.actors[person].feet[k],t)[2]>.092;
          if(y&&oldAir[k]===null)oldAir[k]=t;
          if(!y&&oldAir[k]!==null){if(t<=end+.001)pivots.push([k,oldAir[k],t]);oldAir[k]=null;}
        }
        if(last&&t<=end&&m.feet[k].y<.079&&last.m.feet[k].y<.079&&last.m.feet[k].distanceTo(m.feet[k])<1e-5){
          bounds.plantSlip=Math.max(bounds.plantSlip,last.f[k].anchor.distanceTo(f[k].anchor));
        }
      }
      if(t<=end&&m.feet.l.y>.092&&m.feet.r.y>.092)bounds.airPair++;
      if(m.hands[free].values[3]>.3){
        bounds.activeFree++;bounds.freeOpen=Math.min(bounds.freeOpen,open.elbowOpen);bounds.freeFlex=Math.max(bounds.freeFlex,open.wristFlex);
      }
      if(held&&t>=9.5){applyProps(h.ctx,h.c,t,T,B);h.sc.updateWorldMatrix(true,true);bounds.grip=Math.max(bounds.grip,palm(ac,held).distanceTo(h.pt('call_phone_receiver',-.019,.025,-.004)));}
      last={m,f};
    }
    if(!(bounds.airPair===0&&bounds.foot<.055&&bounds.plantSlip<.011&&bounds.freeOpen>46&&bounds.freeFlex<75&&bounds.grip<.038&&bounds.activeFree>=4&&(!prior||bounds.frustumEyes>=Math.floor(priorBounds.frustumEyes*.90))&&steps.length>=1))issues.push([id,key,bounds]);
    out.push({id,key,person,steps,pivots,bounds,priorBounds});
  }
}
for(const [key] of rows){
 const pair=out.filter(x=>x.key===key);
 assert.ok(pair.some(x=>x.bounds.frustumEyes>=20),'at least one authored lens has the actor in its frustum');
 assert.deepEqual(pair[0].steps,pair[1].steps,'same world blocking through both seats');
}
console.log(JSON.stringify(out));
if(issues.length){console.error(JSON.stringify(issues));process.exitCode=1;}
