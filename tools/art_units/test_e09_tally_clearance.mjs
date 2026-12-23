// Posed skin against the actual metal/wood tally-stand model, not just roots.
// A source-space regression, not live audio, timing or artistic acceptance.
import fs from 'node:fs'; import path from 'node:path'; import {pathToFileURL} from 'node:url'; import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.'),visual=path.join(root,'assets/visual'),prefix=pathToFileURL(visual+'/').href;
const read=p=>JSON.parse(fs.readFileSync(path.join(root,p)));
const {GLTFLoader}=await import(prefix+'vendor/gltf.mjs'),T=await import(prefix+'vendor/three.mjs'),{block,readClip}=await import(prefix+'motion.mjs');
const source=fs.readFileSync(path.join(visual,'stage.mjs'),'utf8').replace(/(['"])\.\//g,'$1'+prefix)+'\nexport {curve,footing,still,actorFrom,perform,dressVisible};';
const {curve,footing,still,actorFrom,perform,dressVisible}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
function parse(file){let b=fs.readFileSync(path.join(root,file)),n=b.readUInt32LE(12);return [b,n,JSON.parse(b.subarray(20,20+n))];}
async function actorMesh(file){let [b,n,g]=parse(file);delete g.images;delete g.textures;delete g.samplers;
 for(const m of g.materials)for(const obj of [m,m.pbrMetallicRoughness||{}])for(const k in obj)if(k.toLowerCase().includes('texture'))delete obj[k];
 const j=Buffer.from(JSON.stringify(g)),nn=(j.length+3)&~3,h=Buffer.alloc(20+nn,32);b.copy(h,0,0,20);h.writeUInt32LE(nn,12);j.copy(h,20);
 const full=Buffer.concat([h,b.subarray(20+n)]);full.writeUInt32LE(full.length,8);return (await new GLTFLoader().parseAsync(full.buffer.slice(full.byteOffset,full.byteOffset+full.byteLength),'')).scene;}
const visitor=process.argv.includes('--visitor'),who=visitor?'adulta':'asya',scene=visitor?'E09.S03.P01':'E09.S02D.P01';
const shots=read('art/units/E09.json').shots,raw=id=>read(shots[id].clip||Object.values(shots[id].performances)[0].clip),v=new T.Vector3(),a=actorFrom(await actorMesh(visitor?'assets/visual/actor14.glb':'assets/visual/actor08.glb'),who,new T.Texture());
const boxes=(()=>{const [b,n,g]=parse(shots[scene].dressing.model),mesh=g.meshes.find(m=>m.name==='print_tally_surface'),result=[];
 for(const p of mesh.primitives){const acc=g.accessors[p.attributes.POSITION],view=g.bufferViews[acc.bufferView];assert.equal(acc.type,'VEC3');assert.equal(acc.count%24,0);
  for(let i=0;i<acc.count;i+=24){const box=new T.Box3();for(let j=0;j<24;j++){const pos=28+n+view.byteOffset+(acc.byteOffset||0)+12*(i+j);box.expandByPoint(new T.Vector3(b.readFloatLE(pos),b.readFloatLE(pos+4),b.readFloatLE(pos+8)));}result.push(box);}}
 assert.equal(result.length,6);return result;})();
const edge=(a,b)=>{for(const key of ['root','feet']){if(key==='feet'){for(const k of ['l','r'])assert.deepEqual(a[key][k].at(-1).slice(1),b[key][k][0].slice(1));}else assert.deepEqual(a[key].at(-1).slice(1),b[key][0].slice(1));}};
if(visitor){
 for(let group of [1,5,9])for(let n=group;n<group+4;n++){
  const first=raw('E09.S03.P'+String(group).padStart(2,'0')).actors.adulta;
  const other=raw('E09.S03.P'+String(n).padStart(2,'0')).actors.adulta;
  assert.deepEqual(first.root,other.root);assert.deepEqual(first.feet,other.feet);
 }
} else for(let n=1;n<7;n++){const plan='P0'+n,x=raw('E09.S02D.'+plan).actors.asya,y=raw('E09.S02V.'+plan).actors.asya;assert.deepEqual(x,y);if(n%2)assert.deepEqual(x,raw('E09.S02D.P0'+(n+1)).actors.asya);}
const seq=visitor?['E09.S03.P01','E09.S03.P05','E09.S03.P09','E09.S04.P01']:['E09.S01.P03','E09.S01.P05','E09.S02D.P01','E09.S02D.P03','E09.S02D.P05','E09.S03.P01'];
for(let i=1;i<seq.length;i++)edge(raw(seq[i-1]).actors[who],raw(seq[i]).actors[who]);
if(visitor)for(let [prior,next] of [['E09.S02D.P05','E09.S03.P01'],['E09.S02V.P06','E09.S03.P04']])edge(raw(prior).actors.adulta,raw(next).actors.adulta);
const reports=[];for(const id of seq){const r=raw(id),c=readClip(r,curve),hits=[],limit=visitor?(id.includes('S04')?14.5:r.duration):(id.includes('S03')?2:r.duration);let poses=0,vertices=0,minGap=Infinity;dressVisible(a,r.actors[who].costume==='everyday'?'everyday':'elite');
 for(let i=0;i<=Math.ceil(limit*8);i++){const t=Math.min(i/8,limit),m=block(c,who,t,footing,still);
  perform(a,m,{speaker:null,mouth:0},t,t,'measured','base');a.group.updateMatrixWorld(true);a.mesh.updateMatrixWorld(true);poses++;let count=0;const bad=new Set();
  a.mesh.traverse(o=>{if(!o.isSkinnedMesh)return;for(let p=o;p;p=p.parent)if(!p.visible)return;o.skeleton.update();for(let k=0;k<o.geometry.attributes.position.count;k++){o.getVertexPosition(k,v);o.localToWorld(v);vertices++;
   if(v.x<2.8||v.x>4.35||v.z < -2.05||v.z > -.6||v.y>1.3) continue;
   for(const box of boxes){let dx=Math.max(box.min.x-v.x,0,v.x-box.max.x),dy=Math.max(box.min.y-v.y,0,v.y-box.max.y),dz=Math.max(box.min.z-v.z,0,v.z-box.max.z);let d=dx*dx+dy*dy+dz*dz;minGap=Math.min(minGap,d);if(d===0){count++;bad.add(o.name);}}}});
  if(count)hits.push({t,count,meshes:[...bad]});}
 reports.push({id,poses,vertices,minGapMm:+(1000*Math.sqrt(minGap)).toFixed(2),hitPoses:hits.length,example:hits[0]}); }
console.log(JSON.stringify(reports,null,2));if(reports.some(r=>r.hitPoses))process.exitCode=1;
