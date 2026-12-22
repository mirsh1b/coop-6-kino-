// Posed distal pad triangles/vertices against the unchanged, physically mounted
// number plaque. Independent of display/camera; never an A/V signoff.
import path from 'node:path';import fs from 'node:fs';import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.'),old=process.argv.includes('--before');
const text=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("const row=j('art/units/E05.json').shots[sid],sc=","const base=j('art/catalog.json').shots[sid],row={...base,...base.performances.Nsafe_Tpre},sc=");
const H=await import('data:text/javascript;base64,'+Buffer.from(text).toString('base64')),h=await H.setup('E08.T01.K'),a=h.actors.timur,T=H.T,face=a.mesh.getObjectByName('actor07_face'),d=H.j;
const joints=['thumb','index','middle','ring','pinky'];function skinIds(names){const v=face.geometry.attributes,bi=new Set(names.map(n=>face.skeleton.bones.findIndex(b=>b.name===n)));const arr=[];for(let i=0;i<v.position.count;i++)for(let k=0;k<4;k++)if(bi.has(v.skinIndex.getComponent(i,k))&&v.skinWeight.getComponent(i,k)>=.42){arr.push(i);break;}return arr;}
const fingertip=skinIds(['index_03_l']);const whole=skinIds(['hand_l',...joints.flatMap(n=>[1,2,3].map(j=>n+'_0'+j+'_l'))]);const rightDigits=joints.map(n=>skinIds([n+'_03_r']));
function skin(i){return face.localToWorld(face.getVertexPosition(i,new T.Vector3()));}
function dir(b,c){return H.world(a.bones[c]).sub(H.world(a.bones[b])).normalize();}
function ang(a,b){return a.angleTo(b)*180/Math.PI;}
function P(v){return [v.x,-v.z,v.y];}
const rr=(x)=>+x.toFixed(3);

const marks=[];let worst=0,owner=null;for(const t of [45,46,47,48,49,50,51,52,53,54,55,55.26,56]){h.present(t);a.mesh.traverse(o=>{if(o.isSkinnedMesh)o.skeleton.update()});const pix=rightDigits.flat().map(id=>skin(id).project(h.cam)).map(v=>[(v.x+1)*480,(1-v.y)*270]);const x0=Math.min(...pix.map(p=>p[0])),x1=Math.max(...pix.map(p=>p[0])),y0=Math.min(...pix.map(p=>p[1])),y1=Math.max(...pix.map(p=>p[1]));worst=Math.max(worst,y1);if(t===55.26)owner={x0,x1,y0,y1};marks.push([t,...[x0,x1,y0,y1].map(rr)]);}
console.log(JSON.stringify({referencePixels:[960,540],topOfActualCaptionAtOwnerPose:470,owner,maximumYAtSamples:worst,marks}));assert(owner.y1<453&&owner.y0>270,'free fingers hidden by captions at reported frame');assert(worst<470,'fingers enter lower caption band during early gesture');
