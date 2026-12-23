// Render-path optics and mechanical feed tests; does not award artistic A/V acceptance.
// npm is not required: node --test tools/art_units/test_e10_return_workshop.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
const root=path.resolve(process.argv[2]||'.');
const src=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8')
 .replace("j('art/units/E05.json').shots[sid]","j('art/catalog.json').shots[sid]")
 .replace("?'everyday':'trainee'","?'everyday':'elite'").replace("t,t,'measured','base'","t,t,row.setup,'MB'");
const {T,setup}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
const hitVisible=h=>{for(let a=h.object;a;a=a.parent)if(!a.visible)return false;const m=Array.isArray(h.object.material)?h.object.material[h.face.materialIndex]:h.object.material;return !(m.transparent&&m.opacity<.65);};
test('real glazing opening: legal lens sees different physical depths and the old opaque door survives around it',async()=>{
 const h=await setup('E10.PR.MB');h.present(5);const door=h.obj('door'),bay=h.obj('return_dispatch_recess'),wood=door.children.find(o=>o.material?.name==='veneer'),glass=door.children.find(o=>o.material?.name==='return_clear_borrowed_light'),ray=new T.Raycaster();
 assert(wood&&glass);const nearest=(x,y)=>{const p=door.localToWorld(new T.Vector3(x,y,.035)),uv=p.project(h.cam);
  ray.setFromCamera(uv,h.cam);return ray.intersectObjects([h.sc,...Object.values(h.actors).map(a=>a.group)],true).find(hitVisible);};
 let inBay=0,ledge=0,seen=new Set(),depth=[];for(let i=0;i<19;i++)for(let j=0;j<15;j++){
  const hit=nearest(-.966+.712*i/18,1.27+.559*j/14);assert(hit,'view out of the world');
  for(let n=hit.object;n;n=n.parent)if(n===bay){inBay++;seen.add(hit.object.material.name);depth.push(-hit.point.z-3.67);break;}
  if(hit.object===wood)ledge++;
 }
 const metrics={rays:285,inBay,woodHitsInside:ledge,materials:seen.size,near:+Math.min(...depth).toFixed(3),far:+Math.max(...depth).toFixed(3)};
 console.log('glass to actual service surfaces',metrics);assert(inBay>=50);assert.equal(ledge,0);assert(seen.size>=3);assert(metrics.far-metrics.near>.30);
 for(const [x,y]of [[-.612,1.10],[-.60,1.97],[-1.077,1.53],[-.131,1.53]])assert.equal(nearest(x,y)?.object,wood,'original frame removed');
});
test('drive follows each authorised sheet feed, remains still at pause/lift, and repeats after a seek',async()=>{
 const rows=JSON.parse(fs.readFileSync(path.join(root,'art/catalog.json'))).shots,byClip=new Map();
 for(const [id,v]of Object.entries(rows))if(id.startsWith('E10.PR.'))byClip.set(v.clip,id);
 assert.equal(byClip.size,9);let checks=0,maximumClearanceMm=0;
 for(const id of byClip.values()){
  const h=await setup(id),o=h.obj('return_feeder_surface'),g=h.obj('sheet'),leaf=g.children[0];
  leaf.geometry.computeBoundingBox();const {min,max}=leaf.geometry.boundingBox;
  let previous=-Infinity,angle=0;for(let i=0;i<=40;i++){const t=i*4.35/40;h.present(t);
   assert(o.rotation.x>=previous-1e-5,'drive reversed '+id);previous=o.rotation.x;angle=previous;
   for(const u of [-.077,.077]){const p=new T.Vector3(u*.999999,.012,0);
    // Material at the top tangent, not a local marker that rotates with the hub.
    p.applyMatrix4(o.parent.matrixWorld);p.add(h.obj('return_feeder_surface').getWorldPosition(new T.Vector3()).sub(o.parent.getWorldPosition(new T.Vector3())));
    g.worldToLocal(p);assert(p.x>=min.x-.0001&&p.x<=max.x+.0001&&p.z>=min.z-.0001&&p.z<=max.z+.0001,'collar outside the actual sheet '+id+' '+t);
    maximumClearanceMm=Math.max(maximumClearanceMm,Math.abs((p.y-min.y)*1000));checks++;
   }}
  assert(Math.abs(angle*.012-.134)<.001);h.present(17);assert(Math.abs(o.rotation.x-angle)<1e-8);
  h.present(2);const early=o.rotation.x;h.present(11);h.present(2);assert.equal(o.rotation.x,early);h.present(0);assert(Math.abs(o.rotation.x)<1e-9);
 }
 console.log('nine outcome motion tracks', {checks,maxTangentErrorMm:maximumClearanceMm.toFixed(5)});assert(maximumClearanceMm<.20);
});
test('a sheet actually emerges from the new casting instead of disappearing behind it',async()=>{
 const h=await setup('E10.PR.MB'),sheet=h.obj('sheet'),ink=h.obj('final_form_ink'),leaf=sheet.children[0];
 leaf.geometry.computeBoundingBox();const {min,max}=leaf.geometry.boundingBox;
 const screens=[];h.sc.traverse(o=>{if(!o.isMesh)return;for(let p=o;p;p=p.parent)if(!p.visible||p===sheet||p===ink)return;screens.push(o);});
 const ray=new T.Raycaster(),p=new T.Vector3(),v=new T.Vector3(),visible=[];
 for(const t of [.30,2,4.35,8,13]){
  h.present(t);let n=0;for(let ix=0;ix<11;ix++)for(let iz=0;iz<9;iz++){
   p.set(min.x+(max.x-min.x)*(ix+.25)/10.5,max.y+.0005,min.z+(max.z-min.z)*(iz+.25)/8.5);
   sheet.localToWorld(p);v.copy(p).sub(h.cam.position);ray.set(h.cam.position,v.clone().normalize());ray.far=v.length()-.001;
   if(!ray.intersectObjects(screens,false).find(hitVisible))n++;
  }visible.push(n);
 }
 console.log('visible surface samples through the casing, of 99:',visible);
 // The near strip is intentionally inside the mouth at start. The remainder
 // must be readable at the repeated 40mm lens before the actors lift it.
 assert(visible[0]>=70&&visible[0]<96);
 assert(visible[1]>visible[0]&&visible[2]>visible[1]&&visible[2]>=87);
 assert(visible[3]>=94&&visible[4]===99);
});
