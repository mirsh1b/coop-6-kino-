// Actual scene graph and optical interpolation for a released prop-only room;
// no WebGL claim: equivalent two-seat A/V playback is still acceptance work.
import assert from 'node:assert/strict';import fs from 'node:fs';import {pathToFileURL} from 'node:url';import path from 'node:path';import {spawnSync} from 'node:child_process';
const root=path.resolve(process.argv[2]||'.'),vs=path.join(root,'assets/visual'),prefix=pathToFileURL(vs+'/').href;
const {validateStageTicket,worldKey}=await import(prefix+'stage.mjs'),{readClip,frameCamera}=await import(prefix+'motion.mjs'),T=await import(prefix+'vendor/three.mjs');const curves=()=>null,B=(x,y,z)=>new T.Vector3(x,z,-y);
for(const q of [null,{}, {modelUrl:'x',setup:'measured',clipUrl:'x'},{modelUrl:'x',cast:[],setup:'measured'},{modelUrl:'x',cast:[],setup:'unexpected',clipUrl:'x'}])assert.throws(()=>validateStageTicket(q));
assert.doesNotThrow(()=>validateStageTicket({modelUrl:'x',cast:[{role:'denis'}]}));
const result=spawnSync('python3',['-B','-c',`import json
from pathlib import Path
from server.campaign import Campaign
from server.rules import initial_world
c=Campaign.from_disk(Path('.'));w=initial_world();w['visited']=['E10.S03','E10.S04'];w['status']['anton']='dead';w['flags'].update({'E10.C03.denis':'D1','E10.C03.vera':'V3','family':'anton','caller':'denis'})
print(json.dumps([c.project('E10.S04',s,w,{},lambda p:p)['shots'][1]['visual'] for s in ('denis','vera')]))`],{cwd:root,encoding:'utf8'});assert.equal(result.status,0,result.stderr);
for(const d of JSON.parse(result.stdout)){validateStageTicket(d);assert.equal(d.cast.length,0);assert(d.modelUrl.endsWith('e10_family_anton.glb'));assert(worldKey(d).includes('e10_family_anton.glb'));const b=fs.readFileSync(path.join(root,d.modelUrl));const g=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)));assert(g.meshes.length>4);const clip=readClip(JSON.parse(fs.readFileSync(path.join(root,d.clipUrl))),curves),cam=new T.PerspectiveCamera();assert.equal(clip.actors.size,0);assert(clip.props.size>0);frameCamera(cam,clip,0,T,B);const p=cam.position.clone();frameCamera(cam,clip,9,T,B);assert(cam.position.distanceTo(p)>.025);}
console.log('PASS: two authentic zero-cast tickets, actual GLB nodes, measured lens movement, five missing/invalid tickets rejected.');
