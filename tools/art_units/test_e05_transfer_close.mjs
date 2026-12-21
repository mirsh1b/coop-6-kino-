import assert from 'node:assert/strict';import {setup,palm,round,world,j} from './e05_transfer_metric_helpers.mjs';
let tests=0,poses=0,bad=[],grips={},gaps={},labels={},closestHead=Infinity,maxCord=.0,minCart=Infinity;
const ck=(c,why)=>{tests++;if(!c)bad.push(why);},same=(a,b)=>a.length===b.length&&a.every((x,j)=>Math.abs(x-b[j])<.0002);
for(const [i,sid] of ['E05.S04.P05','E05.S04.P06'].entries()){
 const h=await setup(sid);const {actors:a,pt,obj,cam,raw}=h;const unit=j('art/units/E05.json').shots,prev=j(unit['E05.S04.P0'+(3+i)].clip);
 function target(n,t,dist,max){(grips[n]??={max:0,n:0}).n++;grips[n].max=Math.max(grips[n].max,round(dist));ck(dist<max,[sid,n,t,round(dist)]);}
 function see(n,t,q){(labels[n]??=[]).push([t,...q]);ck(Math.abs(q[0])<.86&&Math.abs(q[1])<.85&&!q[2],[sid,n,t,...q]);}
 for(const [r,m]of Object.entries(raw.actors)){for(const n of ['root','neck','spine','drop'])ck(same(m[n][0].slice(1),prev.actors[r][n].at(-1).slice(1)),[sid,r,n+' start jump']);
  for(const s of ['l','r'])ck(same(m.feet[s][0].slice(1),prev.actors[r].feet[s].at(-1).slice(1)),[sid,r,'foot jump '+s]);}
 for(const [n,p]of Object.entries(prev.props)){if(!n.startsWith('transfer_origin_'))for(const k of Object.keys(p))ck(same(raw.props[n]?.[k][0].slice(1)||[],p[k].at(-1).slice(1)),[sid,n,'start jump '+k]);}
 ck(!h.sc.getObjectByName(i?'transfer_timebound':'transfer_duty_face'),[sid,'other seat data']);ck(!raw.props[i?'transfer_timebound':'transfer_duty_face'],[sid,'private transformation']);
 const ts=[...new Set(Array.from({length:69},(_,j)=>j*.25).concat([3.23,4.22,5.33,5.57,8.47,9.61,10.5,11.32,11.96,12.13,14.68]))].sort((a,b)=>a-b);
 for(const t of ts){h.present(t);poses++;
  let head=Math.min(...Object.values(a).map(z=>cam.position.distanceTo(world(z.bones.head))));closestHead=Math.min(closestHead,round(head));ck(head>.335,[sid,'near',t,round(head)]);
  for(const [r,s]of [['denis','vera'],['vera','archivist'],['archivist','denis']]){const one=world(a[r].group),two=world(a[s].group),dist=round(Math.hypot(one.x-two.x,one.z-two.z));gaps[r+'/'+s]=Math.min(gaps[r+'/'+s]||99,dist);ck(dist>.349,[sid,'body path',r,s,t,dist]);}
  for(let n=0;n<8;n++){const d=pt('transfer_cord'+n,0,0,.15).distanceTo(pt('transfer_cord'+(n+1)));maxCord=Math.max(maxCord,round(d));ck(d<.003,[sid,'loose break',n,t,round(d)]);}
  const cart=pt('review_trolley');for(const [r,ac]of Object.entries(a)){const g=world(ac.group),dd=Math.hypot(Math.max(0,Math.abs(g.x-cart.x)-.4),Math.max(0,Math.abs(g.z-cart.z)-.27));minCart=Math.min(minCart,round(dd));ck(dd>.169,[sid,'torso over trolley',r,t,round(dd)]);}
  if(t>=1.72&&t<=6.60)for(const [s,sgn]of [['l',1],['r',-1]])target('cart '+s,t,palm(a.denis,s).distanceTo(pt('review_trolley',sgn*.178,.265,.971)),.048);
  const tip=pt('transfer_cord8',0,0,.15);
  if(t>=3.23&&t<=5.57)target('cord',t,palm(a.vera,'l').distanceTo(tip),.04);
  if(t>=5.57)ck(tip.distanceTo(pt('transfer_cleat',4.205,1.027,1.130))<.007,[sid,'tip off fork',t]);
  ck(pt('review_blue_lid').distanceTo(pt('review_blue_case',0,.120,.108))<.001,[sid,'hinge off',t]);
  if(t>=8.47&&t<=12.13)target('lid lip',t,palm(a.vera,'r').distanceTo(pt('review_blue_lid',-.104,-.233,.018)),.041);
  if(t>=9.65&&t<=14.68)for(const [s,sgn]of [['l',1],['r',-1]])target('stub '+s,t,palm(a.denis,s).distanceTo(pt('transfer_card_blank',-.078,sgn*.048,.006)),.041);
  if(!i&&t>=11.5&&t<=12.75)see('extent',t,h.read('transfer_timebound',.012,-.004,.003,true));
  if(i&&t>=13.75&&t<=15.25)see('ledger',t,h.read('transfer_duty_face',.015,0,.002,true));
  for (const n of ['original','extract']){const tray=pt('transfer_tray_'+n),reel=pt('transfer_reel_'+n);ck(Math.hypot(reel.x-tray.x,reel.z-tray.z)<.001&&Math.abs(reel.y-tray.y-.011)<.001,[sid,n,'reel detached',t]);}
  if(t===17){for(const [r,pos]of Object.entries({denis:[3.77,-.73,108],vera:[3.77,.68,63],archivist:[3.57,.13,86]}))ck(same(raw.actors[r].root.at(-1).slice(1),pos),[sid,r,'next shot continuity']);ck(raw.props.review_blue_lid.transform.at(-1)[4]===-84,[sid,'lid terminal angle']);}
 }
}
console.log(JSON.stringify({poses,tests,grips,gaps,minCart,closestHead,maxCord,badCount:bad.length,bad:bad.slice(0,48),labels}));if(!process.env.M4_DEBUG)assert.equal(bad.length,0);
