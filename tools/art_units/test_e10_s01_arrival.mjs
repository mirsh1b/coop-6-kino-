import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';import {pathToFileURL} from 'node:url';
const root=path.resolve(process.argv[2]||'.'),src=path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs');
const source=fs.readFileSync(src,'utf8').replace("j('art/units/E05.json')","j('art/units/E10.json')").replace("raw.actors[person.role]?.costume==='everyday'?'everyday':'trainee'","raw.actors[person.role]?.costume==='everyday'?'everyday':(['denis','vera'].includes(person.role)?'elite':'trainee')");
const {setup,palm,round,world}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
let poses=0,tests=0,gap=Infinity,near=Infinity,contacts={},clues=[],bad=[],joins={};const pairs={};
const ck=(c,why)=>{tests++;if(!c)bad.push(why);};
for(const [seat,seq]of [[0,[1,3,7]],[1,[2,4,8]]]){
 let prior=null;let old=null;
 for(const [idx,n]of seq.entries()){
  if(process.env.M4_SEG&&idx!==Number(process.env.M4_SEG)-1)continue;
  const h=await setup('E10.S01.P0'+n),m=h.actors;
  const [lo,hi]=[[0,10],[10,26],[26,38]][idx];
  function measure(name,t,v,w,lim){const d=round(v.distanceTo(w));(contacts[name]??={max:0,n:0}).n++;contacts[name].max=Math.max(contacts[name].max,d);ck(d<=lim,[n,t,name,d]);}
  const xs=[...new Set(Array.from({length:Math.round((hi-lo)/.25)+1},(_,j)=>lo+j*.25).concat([10.57,11.3,15.92,29.42,32.31,14.52].filter(q=>q>=lo&&q<=hi)))].sort((a,b)=>a-b);
  ck(!h.sc.getObjectByName(seat?'contest_receipt_d':'contest_register_v'),[n,'other seat data']);
  if(n!==3)ck(!h.sc.getObjectByName('contest_receipt_d'),[n,'verified record exposed too early']);
  for(const t of xs){
   h.present(t);poses++;const key=Object.entries(m).filter(([r,q])=>q.group.visible);
   const bodies=Object.fromEntries(key.map(([r,q])=>[r,world(q.group)]));
   ck(m.reserve_lead.group.visible===(t>=11.35),[n,t,'reserve preempted']);
   for(const [r,a] of key){const hd=world(a.bones.head),nc=hd.distanceTo(h.cam.position);near=Math.min(near,round(nc));ck(nc>.355,[n,t,'camera',r,round(nc)]);
    const x=bodies[r].x,y=-bodies[r].z;for(const [nm,u,v,w,d]of [['copies',2.55,1.52,2.24,.91],['intake',-2.65,2.7,2.05,.86],['public',-.15,4.34,1.72,.69]]){
     const dist=Math.hypot(Math.max(0,Math.abs(x-u)-w*.5),Math.max(0,Math.abs(y-v)-d*.5));
     ck(dist>.160,[n,t,'table overlap',r,nm,round(dist)]);
    }
   }
   for(let p=0;p<key.length;p++)for(let q=p+1;q<key.length;q++){
    const [r]=key[p],[s]=key[q],x=bodies[r],y=bodies[s];
    const d=round(Math.hypot(x.x-y.x,x.z-y.z));gap=Math.min(gap,d);const k=r+'/'+s;pairs[k]=Math.min(pairs[k]??10,d);ck(d>.353,[n,t,'bodies',r,s,d]);
   }
   if(t>=10.57&&t<=15.92)for(const [s,k] of [['l',1],['r',-1]])measure('box '+s,t,palm(m.denis,s),h.pt('contest_active_box',k*.208,.098,.157),.042);
   if(t>=29.42&&t<=32.31)measure('paper',t,palm(m.major,'l'),h.pt('contest_public_leaf',-.057,-.030,.006),.042);
   if(t<26.4)ck(!h.obj('contest_public_leaf').visible,[n,t,'unauthorized leaf']);
   const b=h.pt('contest_active_box'),x=h.pt('contest_dry_box'),lip=h.pt('contest_buffer');
   ck(Math.abs(b.x-x.x)>.395||Math.abs(b.z-x.z)>.301,[n,t,'boxes intersect']);
   if(b.y<.949+1e-6&&b.x<2.31)ck(Math.abs(b.x-lip.x)>.47,[n,t,'box moved through support']);
   const tkey=seat+':'+t;
   if(t===lo&&prior){const cv=round(prior.distanceTo(h.cam.position));joins[tkey]={camera:cv,pose:0};ck(cv<.0002,[n,t,'cut camera',cv]);
     for(const [r,q]of key)if(old[r])for(const k of ['head','hand_l','hand_r','foot_l','foot_r']){
      const d=round(old[r][k].distanceTo(world(q.bones[k])));joins[tkey].pose=Math.max(joins[tkey].pose,d);ck(d<.026,[n,t,'cut pose',r,k,d]);
     }
   }
   if(t===hi){prior=h.cam.position.clone();old=Object.fromEntries(key.map(([r,q])=>[r,Object.fromEntries(['head','hand_l','hand_r','foot_l','foot_r'].map(k=>[k,world(q.bones[k])]))]));}
   if(n===1&&t<=1.5){const x=h.read('contest_active_box',-.065,-.028,.24,true);clues.push([n,t,'wet rim',x]);ck(Math.abs(x[0])<.77&&Math.abs(x[1])<.82&&!x[2],[n,t,'unreadable rim',x]);}
   if(n===2&&t<=.75){const x=h.read('contest_number_glass',.86,4.771,1.55,true);clues.push([n,t,'031 on glazing',x]);ck(Math.abs(x[0])<.77&&Math.abs(x[1])<.82&&!x[2],[n,t,'unreadable glazed number',x]);}
   if(n===3&&t>=17&&t<=19){const x=h.read('contest_receipt_d',0,0,.0013,true);clues.push([n,t,'record',x]);ck(Math.abs(x[0])<.81&&Math.abs(x[1])<.86&&!x[2],[n,t,'unreadable record',x]);}
   if(n===4&&t>=21&&t<=23){const x=h.read('contest_register_v',.022,0,.0013,true);clues.push([n,t,'queue register',x]);ck(Math.abs(x[0])<.81&&Math.abs(x[1])<.86&&!x[2],[n,t,'unreadable register',x]);}
   if(n===7&&t>=30&&t<=32.0){const x=h.read('contest_public_leaf',.035,.010,.003,true);clues.push([n,t,'second prepared sheet',x]);ck(Math.abs(x[0])<.81&&Math.abs(x[1])<.86&&!x[2],[n,t,'unreadable second sheet',x]);}
  }
 }
}
console.log(JSON.stringify({poses,tests,gap,near,contacts,joins,clues,badCount:bad.length,bad:bad.slice(0,46),badBy:bad.reduce((x,k)=>(x[k[2]]=(x[k[2]]||0)+1,x),{}),pairs:Object.entries(pairs).filter(([,v])=>v<.39)}));if(!process.env.M4_DEBUG)assert.equal(bad.length,0);
