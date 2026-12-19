import {test} from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';import {fileURLToPath} from 'node:url';
import * as T from '../../assets/visual/vendor/three.mjs';import {frameCamera,readClip,sample} from '../../assets/visual/motion.mjs';
const base=path.dirname(fileURLToPath(import.meta.url)),B=(x,y,z)=>new T.Vector3(x,z,-y),dir=path.join(base,'authoring');
const files=fs.readdirSync(dir).filter(x=>/^e02_s[0-9][0-9](?:_variants)?_cameras\.json$/.test(x)),all=Object.assign({},...files.map(f=>JSON.parse(fs.readFileSync(path.join(dir,f))).tracks));
const table=fs.readFileSync(path.join(base,'../../story/production/staging-E02.tsv'),'utf8').trim().split(/\r?\n/).slice(1).map(x=>x.split('\t'));
test('each authored take samples its entire editorial interval, honors the seat and keeps plausible camera conditions',()=>{
 for(const [id,s] of Object.entries(all)){const row=table.find(x=>x[0]===id);assert.ok(row,id);const n=(+row[3]-+row[2])/1000;
  assert.equal(s.seat,row[4]);assert.ok(s.focus.trim().length>20,id);assert.ok(s.camera.length>=3,id);assert.equal(s.camera[0][0],0,id);assert.equal(s.camera.at(-1)[0],n,id);
  const clip=readClip({version:1,clock:'shot',duration:n,camera:s.camera},()=>{}),cam=new T.PerspectiveCamera(45,16/9,.025,100);
  let last=null;for(let i=0;i<=Math.ceil(n*10);i++){const t=Math.min(n,i/10),v=sample(clip.camera,t);const [x,y,z,a,b,h,lens]=v;assert.ok(lens>=22&&lens<=72&&z>.25&&z<3.25,id);assert.ok(Math.hypot(x-a,y-b,z-h)>.35,id+': camera in subject');frameCamera(cam,clip,t,T,B);cam.updateMatrixWorld(true);
   if(last){const speed=cam.position.distanceTo(last.p)*10,angular=cam.quaternion.angleTo(last.q)*180/Math.PI*10;assert.ok(speed<=1.65,id+': '+t+'m/s '+speed);assert.ok(angular<44,id+': '+t+' deg/s '+angular);}last={p:cam.position.clone(),q:cam.quaternion.clone()};
   for(const [at,end,fx,fy,fz,key] of s.reads){if(t<at||t>end)continue;const screen=B(fx,fy,fz).project(cam);assert.ok(screen.z>0&&screen.z<1&&Math.abs(screen.x)<.80&&Math.abs(screen.y)<.79,id+': private mark '+key+' out of frame at '+t);}
  }
 }
});
test('paired points of view are authored from different physical positions, not a crop or a shared track',()=>{
 for(let i=0;i<table.length;i+=2){const [l,r]=[all[table[i][0]],all[table[i+1][0]]];if(!l&&!r)continue;assert.ok(l&&r);let separation=0;
 for(const part of [.1,.4,.7,.95]){const n=l.camera.at(-1)[0],a=sample(l.camera,n*part),b=sample(r.camera,n*part);separation+=Math.hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2]);}assert.ok(separation/4>.65,table[i][0]);
 }
});

test('all 34 projected views and every variant have a dedicated camera track',()=>{assert.equal(table.length,34);assert.deepEqual(Object.keys(all).sort(),table.map(r=>r[0]).sort());});
