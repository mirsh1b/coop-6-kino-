import test from 'node:test';
import assert from 'node:assert/strict';
import {archiveSurface,atlasFrame} from '../../assets/visual/portrait_atlas.mjs';
const a={cols:10,rows:12,frames:120,fps:12};
test('physical screen samples the exact role texture tile on 12-fps play/hold/seek/end',()=>{
 const cropped=[];const fake={fillRect(){},drawImage(_,x,y,w,h){cropped.push({x,y,w,h});}};
 globalThis.document={createElement(){return {getContext(){return fake;}};}};
 const img={width:3200,height:2160};const screen=archiveSurface(img,a);
 assert.deepEqual(cropped.at(-1),{x:0,y:0,w:320,h:180});
 assert.equal(screen.refresh(30),false);
 assert.equal(screen.refresh(1000),true);
 assert.deepEqual(cropped.at(-1),{x:640,y:180,w:320,h:180});
 assert.equal(screen.refresh(1000),false);
 assert.equal(screen.refresh(9999),true);
 assert.deepEqual(cropped.at(-1),{x:2880,y:1980,w:320,h:180});
 assert.equal(screen.refresh(10000),false);
 assert.equal(screen.refresh(-10),true);
 assert.deepEqual(cropped.at(-1),{x:0,y:0,w:320,h:180});
});
test('atlas is neither advanced during a wait nor indexed outside its validated shape',()=>{
 assert.equal(atlasFrame(a,833.3333333333),10);
 assert.equal(atlasFrame(a,1499),17);
 assert.equal(atlasFrame(a,1500),18);
 assert.throws(()=>atlasFrame({...a,fps:30},100));
 assert.throws(()=>archiveSurface({width:256,height:256},a));
});
