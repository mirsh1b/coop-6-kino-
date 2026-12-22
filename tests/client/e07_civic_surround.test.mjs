import {test} from 'node:test';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {T,B,read,readClip,frameCamera,curve,decode,glb,sample,visual} from './authoring/posed_court.mjs';
import {surfaceTree,firstDistance,ancestry} from './authoring/stage_surface.mjs';
import {attachDressing} from '../../assets/visual/stage.mjs';
const base='assets/visual/e07_civic_link.glb',isNew=o=>ancestry(o,n=>n.startsWith('link7_'));
const permanent=new Set(['set_e07_garage','set_e07_viaduct']),structural=o=>ancestry(o,n=>permanent.has(n)),near=.045,far=110;
const src=read('assets/visual/stage.mjs').toString().replace(/(['"])\.\//g,'$1'+visual.href)+'\nexport {sceneLights};';
const {sceneLights}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
test('all published viewpoints keep the municipal street beyond the physical walk and garage without blocking subjects',async()=>{
 const script=fileURLToPath(new URL('../integration/test_e07_civic_surround.py',import.meta.url));const plan=JSON.parse(execFileSync(process.env.PYTHON||'python3',[script,'--inventory'],{encoding:'utf8'}));
 assert.equal(plan.rows.length,50);assert.equal(new Set(plan.rows.map(r=>r[0])).size,42);
 const original=await decode(base),core=surfaceTree(original,structural),extra=surfaceTree(original,isNew),raycaster=new T.Raycaster(),uv=new T.Vector2(),testRay=new T.Ray();
 const info=JSON.parse(read('art/units/E07.json')).shots,lamps={};for(const mood of new Set(plan.rows.map(r=>info[r[0]].set))){const lights=new T.Scene();sceneLights(lights,true,null,mood);lamps[mood]=lights.children.filter(o=>o.isDirectionalLight||o.isSpotLight||o.isPointLight).map(o=>o.position.clone());assert.equal(lamps[mood].length,2);}
 const hz=process.env.M1_E07_CIVIC_DENSE==='1'?30:2,aspects=[4/3,16/9,43/18];const a={hz,projections:plan.projections,poses:0,rays:0,oldLow:0,lowLeft:0,newNear:0,sky:0,actorTests:0,actorBlocks:0,lightTests:0,lightBlocks:0};const misses=[],bad=[],byScene={};let last,protectedTree,nativeStage;
 const segment=(from,to)=>{const d=from.distanceTo(to);if(d<=.005)return false;testRay.origin.copy(from);testRay.direction.subVectors(to,from).normalize();return Number.isFinite(firstDistance(testRay,extra,.002,d-.001));};
 for(const [id,path,dress] of plan.rows.sort((a,b)=>a[2].localeCompare(b[2]))){
  if(dress!==last){const stage=await decode(base);if(dress)attachDressing(stage,await decode(dress));nativeStage=stage;protectedTree=surfaceTree(stage,o=>!isNew(o));last=dress;}
  const clip=readClip(JSON.parse(read(path)),curve),st=byScene[id.slice(0,7)]??={old:0,missing:0};
  for(const asp of aspects){const cam=new T.PerspectiveCamera(42,asp,near,far);
   for(let f=0;f<=Math.ceil(clip.duration*hz);f++) {const t=Math.min(f/hz,clip.duration);frameCamera(cam,clip,t,T,B);cam.updateMatrixWorld(true);a.poses++;
    if(asp===16/9){
     for(const actor of clip.actors.values()){
      if(actor.visible&&sample(actor.visible,t)[0]<.5)continue;
      const [x,y]=sample(actor.root,t);const z=(actor.drop?sample(actor.drop,t)[0]:0)+(actor.elevation?sample(actor.elevation,t)[0]:0);const head=B(x,y,z+1.53);
      const targets=[head,B(x,y,z+.92)];for(const hand of Object.values(actor.hands||{}))if(hand.space==='world'){const p=sample(hand.keys,t);targets.push(B(...p.slice(0,3)));}
      for(const to of targets){a.actorTests++;if(segment(cam.position,to)){a.actorBlocks++;if(bad.length<8)bad.push(['subject',id,t,...to.toArray()]);}}
      for(const pos of lamps[info[id].set]){a.lightTests++;if(segment(pos,head))a.lightBlocks++;}
     }
    }
    for(let i=0;i<11;i++)for(let j=0;j<7;j++){
     a.rays++;raycaster.setFromCamera(uv.set(.992*(2*i/10-1),.992*(2*j/6-1)),cam);const ray=raycaster.ray,previous=firstDistance(ray,core,near,far),dist=firstDistance(ray,extra,near,far);
     if(Number.isFinite(dist)&&dist<8){const old=firstDistance(ray,protectedTree,near,8);if(Number.isFinite(old)&&dist+.02<old){a.newNear++;
      if(bad.length<8){const hits=raycaster.intersectObject(nativeStage,true);const label=(d,newOnly)=>{const h=hits.find(q=>Math.abs(q.distance-d)<.0008&&isNew(q.object)===newOnly);return h?[(h.object.parent?.name||'')+':'+h.object.name,h.point.toArray()]:null;};bad.push([id,t,asp,i,j,label(dist,true),label(old,false),dist,old]);}
     }}
     if(Number.isFinite(previous))continue;
     if(ray.direction.y>.015){if(ray.direction.y>.20&&!Number.isFinite(dist))a.sky++;continue;}
     a.oldLow++;st.old++;if(!Number.isFinite(dist)){a.lowLeft++;st.missing++;if(misses.length<10)misses.push([id,t,asp,i,j,ray.origin.toArray(),ray.direction.toArray()]);}
    }
   }
  }
 }
 if(process.env.M1_E07_CIVIC_DUMP==='1')console.log(JSON.stringify({...a,byScene,misses,bad}));
 assert.equal(a.lowLeft,0,JSON.stringify(misses));assert.ok(a.oldLow>800&&a.sky>40);assert.equal(a.newNear,0,JSON.stringify(bad));assert.equal(a.actorBlocks,0,JSON.stringify(bad));assert.equal(a.lightBlocks,0);
});
