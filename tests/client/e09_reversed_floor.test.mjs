import {test} from 'node:test';
import assert from 'node:assert/strict';
import {read,readClip,block,curve,footing,still} from './authoring/posed_court.mjs';
const catalog=JSON.parse(read('art/units/E09.json')).shots;
const open=(n)=>JSON.parse(read(catalog['E09.S04.P'+n].performances.IV.clip));
test('both retained workstations see one public walking position, no copied private working gesture',()=>{
 const outside=open('03'),inside=open('04'),a=readClip(outside,curve),b=readClip(inside,curve);
 let worst=0,separated=0;
 for(let i=0;i<=160;i++){
  const t=i/8,x=block(a,'vera',t,footing,still),y=block(b,'vera',t,footing,still);
  const gap=x.pos.distanceTo(y.pos);worst=Math.max(worst,gap);if(gap>.05)separated++;
 }
 assert.equal(separated,0,'different body on the two seats: '+separated+'/161 samples; max '+worst.toFixed(3)+'m');
 for(const k of ['root','drop','feet'])assert.deepEqual(outside.actors.vera[k],inside.actors.vera[k],k);
 // The private hand, recording and document are not granted to the outside.
 assert.notDeepEqual(outside.actors.vera.hands,inside.actors.vera.hands);
 for(const k of ['p09_inner_device','p09_inner_ack','p09_inside_book']){assert(!(k in outside.props));assert(k in inside.props);}
 for(const k of ['print_source_mount','p09_timestamp_card']){assert(k in outside.props);assert(!(k in inside.props));}
});
