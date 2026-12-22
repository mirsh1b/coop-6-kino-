/** Replays the shipped dressed civilian rig; not a visual or audio signoff. */
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.'),j=p=>JSON.parse(fs.readFileSync(path.join(root,p))),rawH=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("j('art/units/E05.json').shots[sid]",'sid'),H=await import('data:text/javascript;base64,'+Buffer.from(rawH).toString('base64')),T=H.T;
const art=j('art/units/E09.json').shots,opening=art['E09.S04.P03'],actor=opening.cast.find(x=>x.role==='adultb');
const row={...opening,cast:[actor],clip:opening.performances.IV.clip},h=await H.setup(row),a=h.actors.adultb;
const sourceDir=path.join(root,'assets/visual/clips'),seen=new Set();let clips=0,samples=0,minBelow=9,minFace=9,minBend=180,maxBend=0,maxReach=0;
function replay(c,t){const m=H.block(c,'adultb',t,H.footing,H.still);H.perform(a,m,{speaker:null,mouth:0},t,t,'measured','base');a.group.updateMatrixWorld(true);return m;}
const xyz=k=>H.world(a.bones[k]),rnd=x=>+x.toFixed(5);
const fails=[];for(const f of fs.readdirSync(sourceDir).filter(x=>x.endsWith('.json')).sort()){
 const raw=j('assets/visual/clips/'+f),who=raw.actors?.adultb;
 if(!who||!(who.drop||[]).some(v=>v[1]<=-.39)||!['l','r'].some(s=>!who.hands?.[s]&&!who.elbows?.[s]))continue;
 const clip=H.readClip(raw,H.curve);clips++;
 for(let i=0;i<=Math.ceil(raw.duration*5);i++){const t=Math.min(raw.duration,i/5),m=replay(clip,t);if(m.drop>-.39)continue;
  for(const s of ['l','r']){if(m.hands?.[s]||m.elbows?.[s])continue;
   const A=xyz('upperarm_'+s),B=xyz('lowerarm_'+s),C=xyz('hand_'+s),head=xyz('head'),hip=xyz('thigh_'+s),knee=xyz('calf_'+s);
   const elbowBelow=A.y-B.y,face=head.distanceTo(B),ang=T.MathUtils.radToDeg(A.clone().sub(B).angleTo(C.clone().sub(B))),reach=C.distanceTo(hip.clone().lerp(knee,s==='l'?.62:.54));
   minBelow=Math.min(minBelow,elbowBelow);minFace=Math.min(minFace,face);minBend=Math.min(minBend,ang);maxBend=Math.max(maxBend,ang);maxReach=Math.max(maxReach,reach);samples++;
   if(elbowBelow<.08||face<.25||ang<46||ang>164||reach>.15){if(fails.length<5)fails.push({f,t,s,elbowBelow,face,ang,reach});}
  }
 }
}
// Both roles and both ordinary/inside-Vera edits select the same actor; its
// body-space score must not change simply because the camera or POV changed.
for(const [i,tag] of [[1,'ID'],[2,'ID'],[3,'IV'],[4,'IV']]){
 const cfg=art['E09.S04.P'+String(i).padStart(2,'0')],raw=j(cfg.performances[tag].clip);assert(raw.actors.adultb);seen.add(cfg.performances[tag].clip);
 const c=H.readClip(raw,H.curve);replay(c,0);
 for(const side of ['l','r'])assert(xyz('lowerarm_'+side).y<xyz('upperarm_'+side).y-.13);
}
console.log(JSON.stringify({clips,samples,openingCameras:seen.size,minElbowBelowShoulderM:rnd(minBelow),minElbowHeadDistanceM:rnd(minFace),elbowInteriorRangeDeg:[rnd(minBend),rnd(maxBend)],maxWristToThighAxisM:rnd(maxReach),fails},null,1));
assert.equal(fails.length,0);assert(clips>=80&&samples>=8000);assert.equal(seen.size,4)
