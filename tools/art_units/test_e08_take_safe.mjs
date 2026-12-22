import {opposingPadGap} from './e08_paper_pads.mjs';
import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';import {pathToFileURL} from 'node:url';
const root=path.resolve(process.argv[2]||'.'),src=path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs');
const source=fs.readFileSync(src,'utf8').replace("const row=j('art/units/E05.json').shots[sid],sc=","const [k,v]=sid.split('/');const base=j('art/catalog.json').shots[k];const row={...base,...base.performances[v]},sc=").replace("raw.actors[person.role]?.costume==='everyday'?'everyday':'trainee'","raw.actors[person.role]?.costume==='everyday'?'everyday':(['denis','vera'].includes(person.role)?'elite':'trainee')");
const {setup,palm,round,world,B,T}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
const segments=['Npre_Tpre','Nsafe_Tpre','Nsafe_Tsafe'];const ranges=[[0,45],[45,90],[90,135]];
let poses=0,tests=0,gap=Infinity,near=Infinity,contacts={},clues=[],bad=[],boundaries={},lensAngles=[];const pairs={};
const ck=(c,why)=>{tests++;if(!c)bad.push(why);};
function qdist(a,b){return a.distanceTo(b);}
for(const mode of ['M','R']){
 let prior=null;let old=null;
 for(const i of [0,1,2]){
  if(process.env.M4_SEG&&i!==Number(process.env.M4_SEG)-1)continue;
  const h=await setup('E08.T01.'+mode+'/'+segments[i]);const [lo,hi]=ranges[i],m=h.actors;
  const cameraRole=mode==='M'?'timur':'asya';
  function measure(name,t,v,w,lim){const d=round(qdist(v,w));(contacts[name]??={max:0,n:0}).n++;contacts[name].max=Math.max(contacts[name].max,d);ck(d<=lim,[mode,t,name,d]);}
  const finalFrame=i===2?135:hi;
  const samples=[...new Set(Array.from({length:91},(_,j)=>lo+j*.5).concat([hi,...[56.4,57.6,58.4,109,127].filter(q=>q>=lo&&q<=hi)]))];
  for(const t of samples){
   h.present(t);poses++;const key=Object.entries(m);
   ck(h.raw.clock==='take'&&h.raw.duration===135&&h.raw.camera[0][0]===lo&&h.raw.camera.at(-1)[0]===hi,[mode,'bad clock',i]);
   for(const [role,z]of key){const dc=h.cam.position.distanceTo(world(z.bones.head));
    if(role!==cameraRole){near=Math.min(near,round(dc));ck(dc>.32,[mode,t,'other head',role,round(dc)]);}
   }
   for(let p=0;p<key.length;p++)for(let q=p+1;q<key.length;q++){
    const [r,ac]=key[p],[s,bc]=key[q],x=world(ac.group),y=world(bc.group);
    const d=round(Math.hypot(x.x-y.x,x.z-y.z));gap=Math.min(gap,d);const k=r+'/'+s;pairs[k]=Math.min(pairs[k]??10,d);
    ck(d>.321,[mode,t,'bodies',r,s,d]);
   }
   measure('lamp',t,palm(m.asya,'r'),h.pt('night_hand_lamp',0,0,-.021),.055);
   for(const [s,dx] of [['l',.259],['r',-.259]])measure('chair '+s,t,palm(m.worker,s),h.pt('night_empty_chair',dx,.303,.99),.065);
   if(h.c.props.get('night_nina_page')?.courtEdge&&t<=57.61){const g=opposingPadGap(h,'nina',{T});ck(g<(t<48.3?.060:.003),[mode,t,'opposed giver skin',g]);}else if(t<=57.61)measure('nina page',t,palm(m.nina,'l'),h.pt('night_nina_page',.052,.044,-.004),t===0?.080:.060);
   if(h.c.props.get('night_nina_page')?.courtEdge&&t>=56.41){const g=opposingPadGap(h,'adultb',{T});ck(g<(t>87.4?.060:.003),[mode,t,'opposed receiver skin',g]);}else if(t>=56.41)measure('adult hand page',t,palm(m.adultb,'r'),h.pt('night_nina_page',.061,-.028,-.004),.060);
   for(const [nm,rad,dx,dy]of [['fl',.083,.26,-.247],['fr',.083,-.26,-.247],['rl',.132,.26,.235],['rr',.132,-.26,.235]]){
    const c=h.pt('night_side_'+nm),d=h.pt('night_empty_chair',dx,dy,rad);ck(c.distanceTo(d)<.003&&Math.abs(c.y-rad)<.001,[mode,t,'wheel detach',nm,round(c.distanceTo(d))]);
   }
   ck(!h.sc.getObjectByName('night_window_e')&&!h.sc.getObjectByName('night_window_w')&&!h.sc.getObjectByName('night_nina_graph'),[mode,t,'ungranted projection']);
   const wearer=world(m[cameraRole].group);const cam=h.cam.position,horiz=round(Math.hypot(cam.x-wearer.x,cam.z-wearer.z));ck(horiz>.258&&horiz<.310,[mode,t,'detached camera',horiz]);
   if(t===lo&&prior){const cv=round(prior.distanceTo(cam));boundaries[mode+':'+t]={cam:cv,pose:0};ck(cv<.0002,[mode,t,'cut camera',cv]);
     for(const [r,q]of key)for(const k of ['head','hand_l','hand_r','foot_l','foot_r']){
      const d=round(old[r][k].distanceTo(world(q.bones[k])));boundaries[mode+':'+t].pose=Math.max(boundaries[mode+':'+t].pose,d);ck(d<.003,[mode,t,'cut pose',r,k,d]);
     }
   }
   if(t===hi){prior=cam.clone();old=Object.fromEntries(key.map(([r,q])=>[r,Object.fromEntries(['head','hand_l','hand_r','foot_l','foot_r'].map(k=>[k,world(q.bones[k])]))]));}
  }
 }
}
console.log(JSON.stringify({poses,tests,gap,near,contacts,boundaries,badCount:bad.length,bad:bad.slice(0,40),badBy:bad.reduce((x,k)=>(x[k[2]]=(x[k[2]]||0)+1,x),{}),pairMin:Object.entries(pairs).filter(([,v])=>v<.35)}));if(!process.env.M4_DEBUG)assert.equal(bad.length,0);
