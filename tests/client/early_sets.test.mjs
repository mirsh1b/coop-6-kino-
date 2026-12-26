import test from 'node:test';
import assert from 'node:assert/strict';
import * as T from '../../assets/visual/vendor/three.mjs';
import {attachStationCopyAnnex,releaseStationCopyAnnex} from '../../assets/visual/station_copy_annex.mjs';
import {instanceE02PublicFacade} from '../../assets/visual/e02_public_facade.mjs';

const marker=(root,name)=>{const o=new T.Group();o.name=name;root.add(o);return o;};

test('opening office has depth without closing-shift facts or another lamp pass',()=>{
 const set=new T.Group(),extra=new T.Group();marker(set,'sheet');
 assert.equal(attachStationCopyAnnex(set,extra),false);
 marker(extra,'p52_room_shell_staff_wall');
 assert.equal(attachStationCopyAnnex(set,extra),true);
 assert.equal(attachStationCopyAnnex(set,extra),false);
 const annex=set.getObjectByName('patrol52_station_copy_annex');
 const stamp=set.getObjectByName('set_archive_stamp_grip');
 assert.ok(annex&&stamp);assert.equal(set.getObjectByName('return_workshop_detail'),undefined);
 assert.ok(stamp.position.y>.85&&stamp.position.y<1);
 let batches=0,triangles=0,lights=0;
 annex.traverse(o=>{lights+=o.isLight?1:0;if(o.isMesh){batches++;triangles+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3*(o.count||1);}});
 assert.equal(lights,0);assert.ok(batches<=22,`draw groups: ${batches}`);
 assert.ok(triangles<4000,`triangles: ${triangles}`);
 let disposed=false;stamp.geometry.addEventListener('dispose',()=>{disposed=true;});
 releaseStationCopyAnnex(set);assert.ok(disposed);
});

function yard(){
 const root=new T.Group(),extra=new T.Group(),geometry=new T.BoxGeometry(42,.32,41);
 const material=new T.MeshStandardMaterial({roughness:.26});material.name='wet';
 const road=new T.Mesh(geometry,material);road.name='set_wet';root.add(road);
 marker(root,'leftentry');marker(root,'rightentry');return {root,extra,geometry,material,road};
}

test('damp tyre arcs use one static packed field; cover is fixed to the later shot mark',()=>{
 let last;
 // Public establishment and the two *separate* close-ups get identical pavement.
 for(const field of ['city_far_pavement','e02_private_elapsed','e02_private_clock']){
  const {root,extra,geometry,material,road}=yard();marker(extra,field);
  assert.equal(instanceE02PublicFacade(root,extra),true);
  assert.equal(instanceE02PublicFacade(root,extra),false);
  assert.notEqual(road.material,material);assert.notEqual(road.geometry,geometry);
  assert.equal(geometry.getAttribute('uv1'),undefined);assert.equal(material.roughnessMap,null);
  assert.deepEqual(road.geometry.attributes.position.array,geometry.attributes.position.array);
  const texture=road.material.roughnessMap;assert.equal(texture,road.material.aoMap);
  const {data,width,height}=texture.image;assert.equal(texture.channel,1);
  assert.equal(width,192);assert.equal(width,height);
  const green=(x,y)=>data[(Math.floor((y+8)*height/16)*width+Math.floor((x+8)*width/16))*4+1];
  assert.ok(green(-1.6,-1.1)<green(-1.6,-2.8)-20,'wet depression distinct from adjacent asphalt');
  if(last)assert.deepEqual(data,last);last=data;
  const cap=root.getObjectByName('set_arrival_iron');cap.geometry.computeBoundingBox();
  const b=cap.geometry.boundingBox;
  assert.ok(b.max.y<.005&&b.min.y>=-.01);
  assert.ok(Math.abs((b.min.x+b.max.x)/2+.70)<1e-5&&Math.abs((b.min.z+b.max.z)/2-1.33)<1e-5);
  assert.ok(cap.geometry.attributes.position.count/3<=500);
  // Every triangle remains inside a single SOLID wall span, even across a
  // bond course end. No membrane closes off either of the original doors.
  const ranges=[[-4.90,-2.52],[-1.355,1.195],[2.42,4.90]];
  const masonry=root.getObjectByName('set_arrival_masonry'),pts=masonry.geometry.attributes.position;
  for(let i=0;i<pts.count;i+=3){
   const xs=[pts.getX(i),pts.getX(i+1),pts.getX(i+2)];
   assert.ok(ranges.some(([lo,hi])=>Math.min(...xs)>lo&&Math.max(...xs)<hi));
  }
  const pipe=root.getObjectByName('set_arrival_downpipe').geometry.attributes.position;
  assert.ok((pts.count+pipe.count)/3<2400);

 }
});

test('unrelated yards and the later dressed street retain their own materials',()=>{
 const {root,extra,material,road}=yard();
 assert.equal(instanceE02PublicFacade(root,extra),false);
 marker(extra,'city_far_pavement');marker(root,'city_apron_wearing_course');
 assert.equal(instanceE02PublicFacade(root,extra),false);
 assert.equal(root.getObjectByName('set_arrival_iron'),undefined);assert.equal(road.material,material);
});
