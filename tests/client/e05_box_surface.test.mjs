import {test} from 'node:test';
import assert from 'node:assert/strict';
import * as T from '../../assets/visual/vendor/three.mjs';
import {configureReadingBox,localMaps} from '../../assets/visual/reading_box_surface.mjs';
function world(m,leaf){
 const scene=new T.Scene(),scenery=new T.Group();scene.add(scenery);
 const box=new T.Mesh(new T.BoxGeometry(.61,.35,.41),m);box.name='return_box';scenery.add(box);
 const lid=new T.Mesh(new T.BoxGeometry(.62,.02,.42),m);lid.name='box_lid';scenery.add(lid);
 const exterior=new T.Mesh(new T.BoxGeometry(1,1,1),[leaf,m]);exterior.name='outside_depth';scenery.add(exterior);
 const stock=[new T.MeshStandardMaterial({name:'claret'}),new T.MeshStandardMaterial({name:'pages'})],books=new T.Mesh(new T.BoxGeometry(1,1,1),stock);books.name='books';scenery.add(books);
 return {scene,scenery,box,lid,exterior,books,stock};
}
test('Both allowed lenses clone only their own two paper surfaces and distant leaf material; cache, previous scene, subsequent scene and concurrent seat retain their own objects',()=>{
 const paper=new T.MeshStandardMaterial({name:'kraft'}),leaf=new T.MeshStandardMaterial({name:'leaf'}),a=world(paper,leaf),b=world(paper,leaf),other=world(paper,leaf);
 let allocations=0,disposed=0;function maps(){allocations++;const m=localMaps();for(const t of Object.values(m))t.addEventListener('dispose',()=>disposed++);return m;}
 configureReadingBox(a,'E05.S05.P01',maps);assert.equal(allocations,0);assert.equal(a.box.material,paper);
 configureReadingBox(a,'E05.S06.P01',maps);configureReadingBox(b,'E05.S06.P02',maps);
 assert.equal(allocations,2);assert.equal(a.scene.children.length,2);
 for(const w of [a,b]){assert.notEqual(w.box.material,paper);assert.notEqual(w.lid.material,paper);assert.notEqual(w.exterior.material[0],leaf);assert.equal(w.exterior.material[1],paper);assert.notEqual(w.books.material[0],w.stock[0]);assert.notEqual(w.books.material[1],w.stock[1]);}
 const m=a.box.material;configureReadingBox(a,'E05.S06.P01',maps);assert.equal(a.box.material,m);assert.equal(allocations,2);
 assert.notEqual(a.box.material,b.box.material);assert.equal(other.box.material,paper);assert.equal(leaf.map,null);assert.equal(paper.map,null);
 const lod=new T.LOD();lod.addLevel(other.box,12);assert.equal(lod.levels[0].object.material,paper);
 configureReadingBox(a,'E05.S06.P03',maps);assert.equal(disposed,2);assert.equal(a.box.material,paper);assert.equal(a.scene.children.length,1);assert.notEqual(b.box.material,paper);
 configureReadingBox(b,'E05.S07.P01',maps);assert.equal(disposed,4);assert.equal(b.box.material,paper);assert.equal(b.exterior.material[0],leaf);assert.equal(a.books.material,a.stock);assert.equal(b.books.material,b.stock);
});
test('Original tile is deterministic, has nonuniform pulp and perforations only in foliage, not a transparent box',()=>{
 const a=localMaps(),b=localMaps();assert.deepEqual(a.paper.image.data,b.paper.image.data);assert.deepEqual(a.foliage.image.data,b.foliage.image.data);
 let lo=255,hi=0,clear=0;for(let i=0;i<a.paper.image.data.length;i+=4){const v=a.paper.image.data[i];lo=Math.min(lo,v);hi=Math.max(hi,v);assert.equal(a.paper.image.data[i+3],255);if(a.foliage.image.data[i+3]===0)clear++;}
 assert.ok(hi-lo>45);assert.ok(clear>5000&&clear<35000);for(const t of Object.values(a))t.dispose();for(const t of Object.values(b))t.dispose();
});
