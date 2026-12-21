// Pure production camera/IK test for the R2 edition. No live playback certification.
import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';
const root=path.resolve(process.argv[2]||'.');const src=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("j('art/units/E05.json')","j('art/units/E07.json')").replace("?'everyday':'trainee'","?'everyday':'patrol'");const {T,B,setup,world,palm,sample,round}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
const key=n=>'E07.S02.P'+String(n).padStart(2,'0'),strict=!process.env.INSPECT_DIAG;let shared=null;
for(const n of [3,4]){
 const h=await setup(key(n)),next=await setup(key(n+2)),c=h.raw,old=await setup(key(n-2));if(shared){assert.deepEqual(shared.actors,c.actors);assert.deepEqual(shared.props,c.props);}else shared=c;
 assert.equal(c.duration,17);assert(!c.actors.denis.hands&&!c.actors.lida.hands);
 for(const k of ['civic_wagon','civic_windows','civic_wheel_fl','civic_crate_b','civic_card_note','civic_wet_seal'])assert(c.props[k].transform.at(-1).slice(1).every((x,i)=>Math.abs(x-next.raw.props[k].transform[0][i+1])<.001),'splice '+k);
 assert.deepEqual(c.camera.at(-1).slice(1),next.raw.camera[0].slice(1));assert(c.props.civic_wet_seal.transform.every(v=>v.slice(1).every((x,i)=>x===c.props.civic_wet_seal.transform[0][i+1])));
 let cnt=0,poses=0,gap=0,seen=0,seals=0,driverHand=0,front=0,left=0,peakOffset=0;
 for(let f=0;f<=136;f++){
  const t=f/8;h.present(t);poses++;const actor=h.actors.gleb,car=world(h.obj('civic_wagon'));const opening=sample(old.c.props.get('civic_wagon').transform,t);
  peakOffset=Math.max(peakOffset,Math.abs(car.x-opening[0]));if(t>=4.95&&t<=13.45){
   const d=palm(actor,'r').distanceTo(h.pt('civic_rain_ctrl',0,-.014,.018));gap=Math.max(gap,d);cnt++;
  }
  const ld=palm(actor,'l').distanceTo(h.pt('civic_wagon',-.501,.718,.995));left=Math.max(left,ld);
  if(f%8===0&&t>=3&&t<=11){
   const r=n===3?h.read('civic_mirror',-1.06,.711,1.173,true):h.read('civic_rain_lip',.006,0,-.083,true);if(!r[2]&&Math.abs(r[0])<.9&&Math.abs(r[1])<.86)seen++;
  }
 }
 const msg={n,poses,contacts:cnt,contact:round(gap),wheel:round(left),angle:Math.min(...c.props.civic_rain_lip.transform.map(r=>r[5])),seen,peakOffset:round(peakOffset)};console.log(JSON.stringify(msg));
 if(strict){assert(gap<.012);assert(left<.026);assert(seen>=3,'significant optical time');assert(peakOffset>.8);assert(msg.angle<=-60);}
}
