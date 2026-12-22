/** Two existing consecutive role views, using the shipped arm solver and physical moving hinge.
 * Run node tools/art_units/test_e02_door_support.mjs . [folder containing the four original clips]
 * No renderer or artistic sign-off. Numeric optical hit counts are for manual review only. */
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
import {armPair,foot} from './rig_pose_metrics.mjs';
const root=path.resolve(process.argv[2]||'.'), before=process.argv[3]&&path.resolve(process.argv[3]);
const cfg=JSON.parse(fs.readFileSync(path.join(root,'art/units/E02.json'))).shots;
const src=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("j('art/units/E05.json').shots[sid]",'sid');
const H=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
function localGrip(prev,t){
 const blend=(a,b,u)=>a+(b-a)*u;
 if(!prev)return [-.012,.797,.252];
 const up=H.sample([[0,0],[5.75,0],[6.65,1],[12,1]],t)[0],slide=H.sample([[0,0],[6.37,0],[7.35,1],[10.9,1],[11.96,0],[12,0]],t)[0];
 return [blend(-.046,-.012-.047*slide,up),blend(.650,.797+.010*slide,up),blend(.153,.252+.057*slide,up)];
}
async function load(id,previous,base){
 const row=cfg[id],x={...row,...(!previous?row.performances.R2:{})};
 if(base)x.clip=path.relative(root,path.join(base,path.basename(x.clip)));
 return H.setup(x);
}
function pose(h,t,prev){
 const role='vera',a=h.actors[role],m=H.block(h.c,role,t,H.footing,H.still);
 H.perform(a,m,{},t,t,'measured',prev?'base':'R2');
 H.applyProps(h.ctx,h.c,t,H.T,H.B);h.sc.updateWorldMatrix(true,true);
 const l=armPair(a).left,r=armPair(a).right,gt=h.pt('decision_leftdoor',...localGrip(prev,t)),ground=Math.max(foot(a,'l',m.feet.l).contactError,foot(a,'r',m.feet.r).contactError);
 const rightGoal=H.B(...m.hands.r.values.slice(0,3)),leftGoal=H.B(...m.hands.l.values.slice(0,3));
 return {w:m.hands.l.values[3],rw:m.hands.r.values[3],pad:m.hands.l.pad,l,r,el:l.elbowOpen,dist:l.palm.distanceTo(gt),line:l.palm.distanceTo(leftGoal),right:r.palm.distanceTo(rightGoal),ground,gt};
}
function assertParity(h,old,prev){
 const out=structuredClone(h.raw),v=out.actors.vera;
 for(const k of ['spine','drop']){assert.deepEqual(v[k].map(a=>a[0]),old.raw.actors.vera[k].map(a=>a[0]));v[k]=old.raw.actors.vera[k];}
 if(prev)delete v.hands.l.palmLockFrom;
 assert.deepEqual(out,old.raw,'Only selected support key values and the free-hand change of mode may change');
}
const result=[];
for(let i=1;i<=2;i++){
 let prevPalm,prevBasePalm;
 for(const prev of [true,false]){
  const id='E02.'+(prev?'S04R.P0'+i:'S05.P0'+(i+2)),h=await load(id,prev),old=before?await load(id,prev,before):null,dt=h.raw.duration;
  if(old)assertParity(h,old,prev);
  let mx=0,base=0,key=0,oldKey=0,other=0,oldOther=0,solid=0,steps=0,minEl=180,maxEl=0,first,baseFirst,plant=0,oldPlant=0,last,oldLast,seen=0,optical=[];
  for(let n=0;n<=dt*60;n++){
   const t=n/60,x=pose(h,t,prev),y=old?pose(old,t,prev):null;
   if(prev&&t<1.75)assert.equal(x.pad,'palm');
   if(prev&&t>=1.75)assert.equal(x.pad,'palm_locked');
   if(n===0){first=x.l.palm.clone();baseFirst=y?.l.palm.clone();}
   const grip=x.w>=.99&&(prev?t>=5:t<8.25);
   if(grip){
    mx=Math.max(mx,x.dist);key=Math.max(key,x.line);plant=Math.max(plant,x.ground);solid++;minEl=Math.min(minEl,x.el);maxEl=Math.max(maxEl,x.el);
    if(y){base=Math.max(base,y.dist);oldKey=Math.max(oldKey,y.line);oldPlant=Math.max(oldPlant,y.ground);}
    if(n%12===0){
     H.frameCamera(h.cam,h.c,t,H.T,H.B);h.cam.updateMatrixWorld();let p=x.gt.clone().project(h.cam);
     if(Math.abs(p.x)<1&&Math.abs(p.y)<1&&p.z>=-1&&p.z<1){seen++;optical.push(t);}
    }
   }
   if(x.rw>=.99){other=Math.max(other,x.right);if(y)oldOther=Math.max(oldOther,y.right);}
   if(y&&((prev&&t<2.4)||(!prev&&t>=11.2))){assert.ok(x.l.palm.distanceTo(y.l.palm)<1e-10&&x.r.palm.distanceTo(y.r.palm)<1e-10);}
   last=x;oldLast=y;steps++;
  }
  if(prev){prevPalm=last.l.palm.clone();prevBasePalm=oldLast?.l.palm.clone();}
  let seam=prev?null:first.distanceTo(prevPalm),baseSeam=prev||!old?null:baseFirst.distanceTo(prevBasePalm);
  if(!prev)assert.ok(seam<.001);
  assert.ok(solid>300&&mx<.009&&key<.0015&&minEl>52&&maxEl<172&&plant<.035,JSON.stringify({id,solid,mx,key,minEl,maxEl,plant}));
  if(old){assert.ok(mx<base*.3&&other<oldOther+.0001&&plant<oldPlant+.001,JSON.stringify({id,mx,base,other,oldOther,plant,oldPlant}));if(!prev)assert.ok(seam<baseSeam*.1);}
  if(prev){
   const b=structuredClone(h.raw);b.actors.vera.hands.l.palmLockFrom=6;
   assert.throws(()=>H.readClip(b,H.curve));b.actors.vera.hands.l.palmLockFrom=1.75;H.readClip(b,H.curve);
  }
  result.push({id,steps,solid,mx,base,key,oldKey,other,oldOther,plant,oldPlant,minEl,maxEl,seam,baseSeam,seen,firstVisible:optical[0],lastVisible:optical.at(-1)});
 }
}
console.log(JSON.stringify(result));
