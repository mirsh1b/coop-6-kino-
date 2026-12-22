import {test} from 'node:test';
import assert from 'node:assert/strict';
import {T,B,read,readClip,frameCamera,curve,decode,sample,visual} from './authoring/posed_court.mjs';
import {surfaceTree,firstDistance} from './authoring/stage_surface.mjs';
import {attachDressing} from '../../assets/visual/stage.mjs';
const src=read('assets/visual/stage.mjs').toString().replace(/(['"])\.\//g,'$1'+visual.href)+'\nexport {sceneLights};';
const {sceneLights}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));

test('the return to the same court keeps its buildings without screening the ensemble',async()=>{
 const rows=JSON.parse(read('art/catalog.json')).shots,ids=['E02.S02.P01','E02.S02.P02'];
 const base=await decode(rows[ids[0]].model),before=surfaceTree(base,o=>!/rain|ripple|puddle/i.test(o.name));
 attachDressing(base,await decode(rows[ids[0]].dressing.model));const extra=surfaceTree(base.getObjectByName('shot_dressing'));
 const lamps=new T.Scene();sceneLights(lamps,true,null,rows[ids[0]].set);
 const sources=lamps.children.filter(o=>o.isDirectionalLight||o.isSpotLight||o.isPointLight);assert.equal(sources.length,2);
 const raycaster=new T.Raycaster(),uv=new T.Vector2(),ray=new T.Ray(),near=.045,far=110;
 const info={poses:0,rays:0,underOld:0,underLeft:0,newNear:0,actorTests:0,actorBlocks:0,lightTests:0,lightBlocks:0,sky:0};
 function cut(from,to){const d=from.distanceTo(to);if(d<=.005)return false;ray.origin.copy(from);ray.direction.subVectors(to,from).normalize();return Number.isFinite(firstDistance(ray,extra,.002,d-.001));}
 for(const id of ids){
  const row=rows[id];assert.equal(row.dressing.model,'assets/visual/e02_s01_city_context.glb');
  const clip=readClip(JSON.parse(read(row.clip)),curve);
  for(const a of [4/3,16/9,43/18]){const cam=new T.PerspectiveCamera(42,a,near,far);
   for(let f=0;f<=Math.ceil(clip.duration*30);f++){const t=Math.min(f/30,clip.duration);frameCamera(cam,clip,t,T,B);cam.updateMatrixWorld(true);info.poses++;
    if(a===16/9)for(const actor of clip.actors.values()){
     if(actor.visible&&sample(actor.visible,t)[0]<.5)continue;const [x,y]=sample(actor.root,t);const z=(actor.drop?sample(actor.drop,t)[0]:0)+(actor.elevation?sample(actor.elevation,t)[0]:0);
     const head=B(x,y,z+1.53),targets=[head,B(x,y,z+.92)];
     for(const hand of Object.values(actor.hands||{}))if(hand.space==='world')targets.push(B(...sample(hand.keys,t).slice(0,3)));
     for(const q of targets){info.actorTests++;if(cut(cam.position,q))info.actorBlocks++;}
     for(const q of sources){info.lightTests++;if(cut(q.position,head))info.lightBlocks++;}
    }
    for(let i=0;i<11;i++)for(let j=0;j<7;j++){
     info.rays++;raycaster.setFromCamera(uv.set(.992*(2*i/10-1),.992*(2*j/6-1)),cam);const sight=raycaster.ray;
     const old=firstDistance(sight,before,near,far),next=firstDistance(sight,extra,near,far);
     if(old<15&&next+.015<old)info.newNear++;if(Number.isFinite(old))continue;
     if(sight.direction.y>.015){if(sight.direction.y>.20&&!Number.isFinite(next))info.sky++;continue;}
     info.underOld++;if(!Number.isFinite(next))info.underLeft++;
    }
   }
  }
 }
 if(process.env.M1_E02_RETURN_DUMP==='1')console.log(JSON.stringify(info));
 assert.ok(info.underOld>100&&info.sky>10);assert.equal(info.underLeft,0);assert.equal(info.newNear,0);assert.equal(info.actorBlocks,0);assert.equal(info.lightBlocks,0);
});
