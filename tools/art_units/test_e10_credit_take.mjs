// E10 eight true frames, animated public props and optical separation from authorized overlays; not moving two-client audio playback.
import assert from 'node:assert/strict';import fs from 'node:fs'; import path from 'node:path'; import {pathToFileURL} from 'node:url';
const root=path.resolve(process.argv[2]||'.'),base=path.join(root,'assets/visual'),prefix=pathToFileURL(base+'/').href;
const T=await import(prefix+'vendor/three.mjs');const {GLTFLoader}=await import(prefix+'vendor/gltf.mjs');const {readClip,block,applyProps,frameCamera}=await import(prefix+'motion.mjs');
const source=fs.readFileSync(path.join(base,'stage.mjs'),'utf8').replace(/(['"])\.\//g,'$1'+prefix)+'\nexport {curve,footing,still,actorFrom,perform};';const {curve,footing,still,actorFrom,perform,attachDressing}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
const J=s=>JSON.parse(fs.readFileSync(path.join(root,s)));
async function clean(file){
 const raw=fs.readFileSync(path.join(root,file)),old=raw.readUInt32LE(12),j=JSON.parse(raw.subarray(20,20+old));delete j.images;delete j.textures;delete j.samplers;for(const m of j.materials||[])for(const v of [m,m.pbrMetallicRoughness||{}])for(const k of Object.keys(v))if(k.toLowerCase().includes('texture'))delete v[k];
 const s=Buffer.from(JSON.stringify(j)),n=(s.length+3)&~3,head=Buffer.alloc(20+n,32);raw.copy(head,0,0,20);head.writeUInt32LE(n,12);s.copy(head,20);const full=Buffer.concat([head,raw.subarray(20+old)]);full.writeUInt32LE(full.length,8);return (await new GLTFLoader().parseAsync(full.buffer.slice(full.byteOffset,full.byteOffset+full.byteLength),'')).scene;
}
const B=(x,y,z)=>new T.Vector3(x,z,-y),w=o=>o.getWorldPosition(new T.Vector3()),pal=(a,k)=>w(a.bones['hand_'+k]).lerp(w(a.bones['middle_01_'+k]),.68);
const grants=J('art/units/E10.json').shots,raw=[];
const fixtures=[['credit_folder',B(.27,0,.026)],['credit_radio',B(.011,-.072,.106)],['credit_box',B(-.011,-.160,.205)],['credit_own_memory',B(0,0,.026)]];
for(let idx=0;idx<8;idx++){
 const id='E10.S08.P'+String(idx+1).padStart(2,'0'),g=grants[id],r=J(g.clip),c=readClip(r,curve),scene=new T.Scene(),scenery=await clean(g.model),actors={};raw.push(r);attachDressing(scenery,await clean(g.dressing.model));scene.add(scenery);
 for(const a of g.cast){actors[a.role]=actorFrom(await clean(a.model),a.role,new T.Texture());scene.add(actors[a.role].group);}
 const camera=new T.PerspectiveCamera(54,16/9,.05,110),ww={scenery,actors,n:{}},ray=new T.Raycaster(),o={focus:[],close:[],miss:[],sample:0};
 const node=k=>scenery.getObjectByName(k),page=Math.floor(idx/2),[fixture,target]=fixtures[page];
 for(let i=0;i<57;i++){
  const t=i/8;o.sample++;for(const a of Object.values(actors)){perform(a,block(c,a.role,t,footing,still),{speaker:null,mouth:0},t+page*7,t,'measured','base');a.group.updateWorldMatrix(true,true);}
  for(const id of c.props.keys())node(id).visible=true;
  applyProps(ww,c,t,T,B);frameCamera(camera,c,t,T,B);camera.updateMatrixWorld(true);scene.updateMatrixWorld(true);
  const object=node(fixture),p=object.localToWorld(target.clone()),ndc=p.clone().project(camera),v=w(camera),dir=p.clone().sub(v);ray.set(v,dir.clone().normalize());ray.near=camera.near;ray.far=dir.length()-.05;
  const hit=ray.intersectObjects(scenery.children,true).find(h=>{for(let obj=h.object;obj;obj=obj.parent)if(!obj.visible||obj===object)return false;return !h.object.material.transparent;});
  if(ndc.x>.14&&ndc.x<.88&&Math.abs(ndc.y)<.81&&!hit)o.focus.push(t);
  const role='lida',side=['r','l','r',null][page],c0=block(c,role,t,footing,still),spot=side?c0.hands[side].values:null;
  if(spot&&spot[3]>.95){
   const palm=pal(actors[role],side),actual=(page===1?node('credit_dial').localToWorld(B(.017,0,.034)):page===2?object.localToWorld(B(0,-.213,.145)):object.localToWorld(B(.321,.104,.018)));
   o.close.push([t,palm.distanceTo(actual),palm.distanceTo(B(...spot))]);
  }
 }
 const mx=index=>[...o.close].sort((a,b)=>b[index]-a[index])[0]||null;
 const stats={sample:o.sample,focus:o.focus.length,near:mx(1),IK:mx(2)};console.log(id,JSON.stringify(stats));
 if(!process.env.M5_NOTE_ONLY){assert(stats.focus>=22,'physical focus under the title sits to the right of text');if(page<3){assert(stats.near[1]<.026,'visible hand should meet the physical object');assert(stats.IK[2]<.026);}}
}
for(const [d,v] of [[0,1],[2,3],[4,5],[6,7]]){assert.deepEqual(raw[d].actors,raw[v].actors);assert.notDeepEqual(raw[d].camera,raw[v].camera);}
for(const pair of [[0,2],[1,3],[2,4],[3,5],[4,6],[5,7]]){
 const [x,y]=pair,a=raw[x],b=raw[y],delta=(x,y)=>Math.max(...x.map((v,i)=>Math.abs(v-y[i])));
 for(const [k,v] of Object.entries(a.actors))if(b.actors[k]){
  assert(delta(v.root.at(-1).slice(1),b.actors[k].root[0].slice(1))<.0002);
  for(const s of ['l','r'])assert(delta(v.feet[s].at(-1).slice(1),b.actors[k].feet[s][0].slice(1))<.0002);
 }
 for(const s of ['credit_folder','credit_box','credit_radio','credit_dial','credit_second'])assert(delta(a.props[s].transform.at(-1).slice(1),b.props[s].transform[0].slice(1))<.0002,s);
}
