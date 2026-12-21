// E09 isolated checks of production bones, new covariant props and off-site eyes; not moving two-client audio playback.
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
const grants=J('art/units/E09.json').shots,raw={};
for(const n of ['07','08','03','04','05','06']){
 const g=grants['E09.S01.P'+n],r=raw[n]=J(g.clip),c=readClip(r,curve),scene=new T.Scene(),scenery=await clean(g.model),actors={};attachDressing(scenery,await clean(g.dressing.model));scene.add(scenery);
 for(const a of g.cast){actors[a.role]=actorFrom(await clean(a.model),a.role,new T.Texture());scene.add(actors[a.role].group);}
 const camera=new T.PerspectiveCamera(54,16/9,.05,110),ww={scenery,actors,n:{}},ray=new T.Raycaster(),rec={samples:0};
 const node=k=>scenery.getObjectByName(k);
 const visible=(p,to)=>{let ndc=p.clone().project(camera),eye=w(camera),dir=p.clone().sub(eye);ray.set(eye,dir.clone().normalize());ray.near=camera.near;ray.far=dir.length()-.05;
  const hit=ray.intersectObjects(scenery.children,true).find(h=>{for(let obj=h.object;obj;obj=obj.parent)if(!obj.visible||obj===to)return false;return !h.object.material.transparent;});
  return Math.abs(ndc.x)<.88&&Math.abs(ndc.y)<.86&&!hit;};
 const K=['callFace','callHands','folderView','folderErr','tallyView','tallyErr','lampView','micA','micB','reach'];
 for(const k of K)rec[k]=[];
 for(let i=0;i<=c.duration*8;i++){
  const t=i/8;rec.samples++;
  for(const [k,a] of Object.entries(actors)){perform(a,block(c,k,t,footing,still),{speaker:null,mouth:0},t,t,'measured','base');a.group.updateWorldMatrix(true,true);}
  applyProps(ww,c,t,T,B);frameCamera(camera,c,t,T,B);camera.updateMatrixWorld(true);scene.updateMatrixWorld(true);
  if(n==='07'||n==='08'){
   if(t>=1&&t<=7.9){rec.callFace.push(visible(w(actors.timur.bones.head)));rec.callHands.push(visible(pal(actors.timur,'l'))||visible(pal(actors.timur,'r')));}
   for(const s of ['l','r'])if(t>=2.1&&t<=8.4){
    const target=block(c,'timur',t,footing,still).hands[s].values;
    rec.reach.push([t,pal(actors.timur,s).distanceTo(B(...target))]);
   }
  }else if(n==='03'||n==='04'){
   const f=node('p09_folio_leaf'),book=node('p09_counter_book'),handle=f.localToWorld(B(.297,-.061,.014));
   if(t>=2.35&&t<=10.49)rec.folderErr.push([t,pal(actors.older,'l').distanceTo(handle)]);
   if(t>=2.35&&t<=8)rec.folderView.push(visible(handle,f));
   if(t>=3&&t<=8.5)rec.tallyView.push(visible(w(book),book)||visible(w(node('p09_communal_display')),node('p09_communal_display')));
   if(t>=4.5&&t<=7.9)rec.tallyErr.push([t,pal(actors.asya,'r').distanceTo(book.localToWorld(B(.045,-.025,.024)))]);
  }else{
   if(t>=2&&t<=4.2)rec.lampView.push(visible(w(node('p09_lamp_glow')),node('p09_lamp_body')));
   if(t>=3.5&&t<=5.7){
    const d=node('p09_mic_a'),v=node('p09_mic_b');
    rec.micA.push(visible(d.localToWorld(B(.00,-.025,.157)),d));rec.micB.push(visible(v.localToWorld(B(.03,-.025,.157)),v));
    for(const [k,s] of [['denis','r'],['vera','l']])rec.reach.push([t,pal(actors[k],s).distanceTo(B(...block(c,k,t,footing,still).hands[s].values))]);
   }
  }
 }
 const mx=k=>[...rec[k]].sort((a,b)=>b[1]-a[1])[0]||null,count=k=>rec[k].filter(Boolean).length;
 console.log(n,JSON.stringify({samples:rec.samples,reach:mx('reach'),callFace:count('callFace'),callHands:count('callHands'),folderView:count('folderView'),folderErr:mx('folderErr'),tallyView:count('tallyView'),tallyErr:mx('tallyErr'),lamp:count('lampView'),micA:count('micA'),micB:count('micB')}));
 if(!process.env.M5_NOTE_ONLY){
  if(n==='07'||n==='08'){assert(count('callFace')>=13);assert(count('callHands')>=13);assert(mx('reach')[1]<.027);}
  if(n==='03'||n==='04'){assert(mx('folderErr')[1]<.027);assert(mx('tallyErr')[1]<.035);}
  if(n==='03')assert(count('folderView')>=15);
  if(n==='04')assert(count('tallyView')>=18);
  if(n==='05'){assert(count('lampView')>=3);assert(count('micA')>=5);}
  if(n==='06')assert(count('micB')>=4);
  if(n==='05'||n==='06')assert(mx('reach')[1]<.028);
 }
}
for(const [d,v] of [['07','08'],['03','04'],['05','06']]){assert.deepEqual(raw[d].actors,raw[v].actors);assert.deepEqual(raw[d].props,raw[v].props);assert.notDeepEqual(raw[d].camera,raw[v].camera);}
for(const pair of [['07','03'],['08','04'],['03','05'],['04','06']]){
 const [x,y]=pair,a=raw[x],b=raw[y],delta=(x,y)=>Math.max(...x.map((v,i)=>Math.abs(v-y[i])));
 assert(delta(a.camera.at(-1).slice(1),b.camera[0].slice(1))<.0002);
 for(const [k,v] of Object.entries(a.actors))if(b.actors[k]){
  assert(delta(v.root.at(-1).slice(1),b.actors[k].root[0].slice(1))<.0002);
  for(const s of ['l','r'])assert(delta(v.feet[s].at(-1).slice(1),b.actors[k].feet[s][0].slice(1))<.0002);
 }
}
