import {test} from 'node:test';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {T,B,read,readClip,frameCamera,curve,decode,glb,sample,visual} from './authoring/posed_court.mjs';
import {surfaceTree,firstDistance,ancestry} from './authoring/stage_surface.mjs';
import {attachDressing} from '../../assets/visual/stage.mjs';
const base='assets/visual/e05_reading.glb',isNew=o=>ancestry(o,n=>n.startsWith('lib5_'));
const permanent=new Set(['architecture','parquet','hallway','arch_reveals','mullions','outside_depth']);
const structural=o=>ancestry(o,n=>permanent.has(n)),near=.045,far=110;
const src=read('assets/visual/stage.mjs').toString().replace(/(['"])\.\//g,'$1'+visual.href)+'\nexport {sceneLights};';
const {sceneLights}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
test('new surfaces share existing room PBR; windows, book stacks, timed props and labels are not replaced',()=>{
 const doc=glb(base),meta=doc.asset.extras.p52ReadingSouthWing;
 assert.equal(doc.nodes.length-meta.sizes.nodes,5);assert.deepEqual(new Set(doc.nodes.slice(meta.sizes.nodes).map(n=>n.name)),new Set(['lib5_joinery','lib5_file_index','lib5_court_ground','lib5_court_wings','lib5_header_letters']));
 assert.equal(doc.materials.length,meta.sizes.materials);assert.equal(doc.images.length,meta.sizes.images);
 const active=new Set();for(const mesh of doc.meshes.slice(meta.sizes.meshes))for(const p of mesh.primitives)active.add(doc.materials[p.material].name);
 for(const name of ['chalk','sage','walnut','oak','patina','glass','gilt'])assert.ok(active.has(name));
});
test('shipping room has a physical backdrop for all ninety-two lawful shots, without blocking a near performance or a practical light',async()=>{
 const script=fileURLToPath(new URL('../integration/test_e05_reading_reverse.py',import.meta.url));const plan=JSON.parse(execFileSync(process.env.PYTHON||'python3',[script,'--inventory'],{encoding:'utf8'}));
 assert.equal(plan.rows.length,96);assert.equal(new Set(plan.rows.map(r=>r[0])).size,92);
 const original=await decode(base),core=surfaceTree(original,structural),extra=surfaceTree(original,isNew),raycaster=new T.Raycaster(),uv=new T.Vector2(),testRay=new T.Ray();
 const lights=new T.Scene();sceneLights(lights,true,null,'reading_hall');const lamps=lights.children.filter(o=>o.isDirectionalLight||o.isSpotLight||o.isPointLight).map(o=>o.position.clone());assert.equal(lamps.length,4);
 const hz=process.env.M1_E05_ROOM_DENSE==='1'?30:2,aspects=[4/3,16/9,43/18];const a={hz,projections:plan.projections,poses:0,rays:0,oldMisses:0,remaining:0,southMisses:0,windowMisses:0,nearNew:0,actorTests:0,actorObstructed:0,lightTests:0,lightObstructed:0};const misses=[],bad=[],byScene={};let last,protectedTree,nativeStage;const overlap=[];
 const segment=(from,to)=>{const d=from.distanceTo(to);if(d<=.005)return false;testRay.origin.copy(from);testRay.direction.subVectors(to,from).normalize();return Number.isFinite(firstDistance(testRay,extra,.002,d-.001));};
 for(const [id,path,dress] of plan.rows.sort((a,b)=>a[2].localeCompare(b[2]))){
  if(dress!==last){const stage=await decode(base);if(dress)attachDressing(stage,await decode(dress));nativeStage=stage;protectedTree=surfaceTree(stage,o=>!isNew(o)&&!ancestry(o,n=>n==='outside_depth'));last=dress;}
  const clip=readClip(JSON.parse(read(path)),curve),st=byScene[id.slice(0,7)]??={old:0,missing:0};
  for(const asp of aspects){const cam=new T.PerspectiveCamera(42,asp,near,far);
   for(let f=0;f<=Math.ceil(clip.duration*hz);f++) {const t=Math.min(f/hz,clip.duration);frameCamera(cam,clip,t,T,B);cam.updateMatrixWorld(true);a.poses++;
    if(asp===16/9){
     for(const actor of clip.actors.values()){
      if(actor.visible&&sample(actor.visible,t)[0]<.5)continue;
      const [x,y]=sample(actor.root,t);const z=(actor.drop?sample(actor.drop,t)[0]:0)+(actor.elevation?sample(actor.elevation,t)[0]:0);const head=B(x,y,z+1.53);
      const targets=[head,B(x,y,z+.92)];for(const hand of Object.values(actor.hands||{}))if(hand.space==='world'){const p=sample(hand.keys,t);targets.push(B(...p.slice(0,3)));}
      for(const to of targets){a.actorTests++;if(segment(cam.position,to)){a.actorObstructed++;if(bad.length<4)bad.push([id,t,...to.toArray()]);}}
      for(const pos of lamps){a.lightTests++;if(segment(pos,head))a.lightObstructed++;}
     }
    }
    for(let i=0;i<11;i++)for(let j=0;j<7;j++){
     a.rays++;raycaster.setFromCamera(uv.set(.992*(2*i/10-1),.992*(2*j/6-1)),cam);const ray=raycaster.ray,previous=firstDistance(ray,core,near,far),dist=firstDistance(ray,extra,near,far);
     if(Number.isFinite(dist)&&dist<6){const old=firstDistance(ray,protectedTree,near,6);if(Number.isFinite(old)&&dist+.016<old){a.nearNew++;
      if(overlap.length<30){const hits=raycaster.intersectObject(nativeStage,true);const label=d=>{const h=hits.find(q=>Math.abs(q.distance-d)<.0008);return h?[(h.object.parent?.name||'')+':'+h.object.name,h.point.toArray()]:null;};overlap.push([id,t,asp,i,j,label(dist),label(old),dist,old]);}
     }}
     if(Number.isFinite(previous))continue;
     // Count the room and east-opening losses separately by their exit plane.
     const ds=(-3.85+ray.origin.z)/-ray.direction.z,de=(4.46-ray.origin.x)/ray.direction.x;
     const south=ray.direction.z>0&&ds>=0&&(ray.direction.x<=0||de<=0||ds<=de);if(south)a.southMisses++;else a.windowMisses++;
     a.oldMisses++;st.old++;if(!Number.isFinite(dist)){a.remaining++;st.missing++;if(misses.length<10)misses.push([id,t,asp,i,j,ray.origin.toArray(),ray.direction.toArray()]);}
    }
   }
  }
 }
 if(process.env.M1_E05_ROOM_DUMP==='1')console.log(JSON.stringify({...a,byScene,misses,bad,overlap}));
 assert.equal(a.remaining,0,JSON.stringify(misses));assert.ok(a.southMisses>200&&a.windowMisses>200);assert.equal(a.nearNew,0);assert.equal(a.actorObstructed,0,JSON.stringify(bad));assert.equal(a.lightObstructed,0);assert.ok(a.actorTests>5000&&a.lightTests>5000);
});
