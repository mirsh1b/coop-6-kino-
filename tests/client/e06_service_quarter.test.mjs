import {test} from 'node:test';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {T,B,read,readClip,frameCamera,curve,decode,glb,sample} from './authoring/posed_court.mjs';
import {surfaceTree,firstDistance,ancestry} from './authoring/stage_surface.mjs';
import {attachDressing} from '../../assets/visual/stage.mjs';
const base='assets/visual/e06_shelter.glb',anchor='assets/visual/e06_s02_transfer_context.glb',district='assets/visual/e06_shelter_district.glb';
const added=o=>ancestry(o,n=>n.startsWith('s90_')||n.startsWith('s6b_'));
const core=o=>ancestry(o,n=>n==='shelter_civic');
const bin=p=>{const b=read(p);return b.subarray(28+b.readUInt32LE(12));};
const close=13,near=.045,far=110;
test('expanded physical district leaves all existing stage, skin, prop and atlas streams untouched',()=>{
 const raw=bin(anchor);assert.ok(raw.equals(bin(district).subarray(0,raw.length)));
 const a=glb(anchor),b=glb(district);
 for(const field of ['nodes','meshes','materials','bufferViews','accessors','images','textures'])assert.deepEqual(b[field].slice(0,a[field].length),a[field]);
 for(const field of ['skins','animations','cameras'])assert.deepEqual(b[field],a[field]);
 assert.ok(b.nodes.slice(a.nodes.length).every(n=>n.name.startsWith('s6b_')));
 const names=new Set(b.nodes.slice(a.nodes.length).map(n=>n.name));
 for(const n of ['s6b_surface','s6b_railway','s6b_repair_hall','s6b_office_blocks','s6b_windbreak'])assert.ok(names.has(n));
 assert.ok(read(district).length-read(anchor).length<500000);
});
test('every lawful civic lens has real ground and open sky in 4:3, 16:9 and ultrawide',async()=>{
 const script=fileURLToPath(new URL('../integration/test_e06_service_quarter.py',import.meta.url));
 const {rows,projections}=JSON.parse(execFileSync(process.env.PYTHON||'python3',[script,'--inventory'],{encoding:'utf8'}));
 assert.equal(rows.length,41);assert.equal(new Set(rows.map(r=>r[0])).size,39);
 const hz=process.env.M1_E06_DISTRICT_DENSE==='1'?30:2,aspects=[4/3,16/9,43/18];
 const stock=await decode(base),fixed=await decode(district),world=surfaceTree(stock,core),extra=surfaceTree(fixed,added),probe=new T.Raycaster(),uv=new T.Vector2(),lightRay=new T.Ray();
 // This is the native exterior lighting pair for these public-relief/courtyard stages.
 const lamps=[B(-5.8,-2.5,6.1),B(3.5,3.1,4.7)];const report={hz,projections,poses:0,rays:0,underOld:0,underRemaining:0,newNear:0,openUpperSky:0,lightRays:0,blockedLight:0,shots:{}};
 let last,composite;const bad=[];
 for(const [id,path,dress] of rows.sort((a,b)=>a[2].localeCompare(b[2]))){
  if(dress!==last){const old=await decode(base),d=await decode(dress);attachDressing(old,d);attachDressing(await decode(district),d);composite=surfaceTree(old);last=dress;}
  const clip=readClip(JSON.parse(read(path)),curve),result=(report.shots[id]??={under:0,holes:0,near:0});
  for(const aspect of aspects){const cam=new T.PerspectiveCamera(42,aspect,near,far);
   for(let f=0;f<=Math.ceil(clip.duration*hz);f++){
    const t=Math.min(f/hz,clip.duration);frameCamera(cam,clip,t,T,B);cam.updateMatrixWorld(true);report.poses++;
    if(aspect===16/9){
     for(const actor of clip.actors.values()){
      const [x,y]=sample(actor.root,t);const z=(actor.drop?sample(actor.drop,t)[0]:0)+(actor.elevation?sample(actor.elevation,t)[0]:0)+1.55,head=B(x,y,z);
      for(const src of lamps){lightRay.origin.copy(src);lightRay.direction.subVectors(head,src).normalize();report.lightRays++;if(Number.isFinite(firstDistance(lightRay,extra,.001,src.distanceTo(head))))report.blockedLight++;}
     }
    }
    for(let i=0;i<11;i++)for(let j=0;j<7;j++){
     report.rays++;probe.setFromCamera(uv.set(.992*(2*i/10-1),.992*(2*j/6-1)),cam);const ray=probe.ray;
     // Count original ground misses against the permanent structural model
     // alone. Do not rely on a stationary bus, held prop or actor to hide them.
     const backing=firstDistance(ray,world,near,far),old=firstDistance(ray,composite,near,close);
     if(Number.isFinite(old)&&Number.isFinite(firstDistance(ray,extra,near,old-.01))){result.near++;report.newNear++;}
     if(Number.isFinite(backing))continue;
     const dst=firstDistance(ray,extra,near,far);
     if(ray.direction.y<=.015){report.underOld++;result.under++;if(!Number.isFinite(dst)){report.underRemaining++;result.holes++;if(bad.length<8)bad.push([id,t,aspect,i,j]);}}
     else if(ray.direction.y>.14&&!Number.isFinite(dst))report.openUpperSky++;
    }
   }
  }
 }
 if(process.env.M1_E06_DISTRICT_DUMP==='1')console.log(JSON.stringify(report));
 assert.equal(report.underRemaining,0,JSON.stringify(bad));assert.ok(report.underOld>4000);assert.ok(report.openUpperSky>1000);assert.equal(report.newNear,0);assert.equal(report.blockedLight,0);assert.ok(report.lightRays>5000);
});
