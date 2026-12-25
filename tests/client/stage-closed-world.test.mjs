import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';

// Run the actual Stage loading/close pipeline, with fake GL allocation hooks
// and explicitly deferred GLTF decodes. No network, renderer, or real browser.
const raw=new URL('../../assets/visual/',import.meta.url), data=s=>'data:text/javascript;base64,'+Buffer.from(s).toString('base64');
const moduleKey='__p52StageClosedWorldFixture',clip={version:1,clock:'shot',baked:true,duration:1,
 camera:[[0,0,1,1,0,0,1,40],[1,0,1,1,0,0,1,40]],actors:{},props:{}};
const defer=()=>{let resolve;const promise=new Promise(r=>{resolve=r;});return {promise,resolve};};
const tick=()=>new Promise(r=>setImmediate(r));
function hooks(){
 const g=new Map(),event=[];let serial=0;
 function fixtureCanvas(){return {getContext:()=>({createRadialGradient:()=>({addColorStop(){}}),fillRect(){}})};}
 class Canvas{dataset={};width=960;height=540;clientWidth=960;clientHeight=540;}
 class Renderer {
  constructor(){this.id=++serial;this.shadowMap={};event.push(['create',this.id]);}
  getContext(){return {getExtension:()=>null,isContextLost:()=>false,drawingBufferWidth:960,drawingBufferHeight:540};}
  compile(){event.push(['compile',this.id]);}
  dispose(){event.push(['dispose',this.id]);}
 }
 class Loader{async parseAsync(marker){const b=g.get(marker);assert.ok(b);event.push(['decode',marker]);return b.promise;}}
 const scope={Canvas,Renderer,Loader,document:{createElement:fixtureCanvas},location:{href:'http://127.0.0.1:5349/',origin:'http://127.0.0.1:5349'},events:event,decodes:g,
  env:r=>{event.push(['probe',r.id]);return {texture:null,dispose(){event.push(['disposeProbe',r.id]);}};},
  fetch:async u=>{const p=new URL(u).pathname;assert.ok(g.has(p)||p==='/clip');return {ok:true,arrayBuffer:async()=>p,json:async()=>clip};}};
 return scope;
}
async function boot(h,t){
 // Test file owns this explicit stub, no process-specific global browser session.
 const saved=new Map();
 for(const [key,value] of Object.entries({HTMLCanvasElement:h.Canvas,document:h.document,location:h.location,fetch:h.fetch,[moduleKey]:h})){
  saved.set(key,Object.getOwnPropertyDescriptor(globalThis,key));Object.defineProperty(globalThis,key,{value,writable:true,configurable:true});
 }
 t.after(()=>{for(const [key,prior] of saved)if(prior)Object.defineProperty(globalThis,key,prior);else delete globalThis[key];});
 const vendor=data(`export * from '${new URL('vendor/three.mjs',raw).href}';export const WebGLRenderer=globalThis.${moduleKey}.Renderer; // ${t.name}
`);
 const gltf=data(`export const GLTFLoader=globalThis.${moduleKey}.Loader; // ${t.name}
`);
 const look=data(`export * from '${new URL('look.mjs',raw).href}';export const lightProbe=globalThis.${moduleKey}.env; // ${t.name}
`);
 const replacements={'vendor/three.mjs':vendor,'vendor/gltf.mjs':gltf,'look.mjs':look};
 const src=readFileSync(process.env.P52_TEST_STAGE_FILE||new URL('stage.mjs',raw),'utf8')
   .replace(/(['"])\.\/([^'"]+)\1/g,(all,quote,p)=>quote+(replacements[p]||new URL(p,raw).href)+quote);
 return import(data(src+'\n// stage closed-world test '+t.name));
}
const d=name=>({modelUrl:'/mesh/'+name,modelKey:'cache-'+name,set:'courtyard',setup:'measured',cast:[],clipUrl:'/clip'});

test('closed Stage never allocates a world after its original deferred GLTF finishes',async t=>{
 const h=hooks(),{createStage}=await boot(h,t);const T=await import(new URL('vendor/three.mjs',raw).href);
 const old=defer(),fresh=defer();h.decodes.set('/mesh/old',old);h.decodes.set('/mesh/fresh',fresh);
 const first=await createStage(new h.Canvas());const cold=first.preload(d('old'));
 cold.catch(()=>{});await tick();assert.deepEqual(h.events,[['create',1],['decode','/mesh/old']]);
 first.dispose();
 const newStage=await createStage(new h.Canvas());const warm=newStage.preload(d('fresh'));
 await tick();fresh.resolve({scene:new T.Group()});await warm;
 await newStage.prepare(d('fresh'));
 assert.deepEqual(h.events,[['create',1],['decode','/mesh/old'],['dispose',1],['create',2],['decode','/mesh/fresh'],['probe',2],['compile',2]]);
 old.resolve({scene:new T.Group()});const closure=await cold.then(()=>null,e=>e);
 assert.deepEqual(h.events.filter(x=>x[1]===1&&['probe','compile'].includes(x[0])),[], 'disposed Stage allocated a light probe or shader');
 assert.match(closure?.message||'',/Постановка закрыта/);
 assert.equal(h.events.filter(x=>x[0]==='compile').length,1);
 newStage.dispose();await tick();assert.ok(h.events.some(x=>x[0]==='disposeProbe'&&x[1]===2));
});

test('retirement frees an uploaded world immediately and disposes a later decoded model exactly once',async t=>{
 const h=hooks(),{createStage}=await boot(h,t),T=await import(new URL('vendor/three.mjs',raw).href);
 function mesh(label){const g=new T.Group(),geo=new T.BoxGeometry(),mat=new T.MeshStandardMaterial();
  geo.addEventListener('dispose',()=>h.events.push(['geometry',label]));mat.addEventListener('dispose',()=>h.events.push(['material',label]));
  g.add(new T.Mesh(geo,mat));return g;}
 const ready=defer(),late=defer();h.decodes.set('/mesh/ready',ready);h.decodes.set('/mesh/late',late);
 const stage=await createStage(new h.Canvas()),a=stage.prepare(d('ready'));await tick();ready.resolve({scene:mesh('ready')});await a;
 const blocked=stage.preload(d('late'));blocked.catch(()=>{});await tick();stage.dispose();stage.dispose();
 const at=(name,id)=>h.events.findIndex(e=>e[0]===name&&e[1]===id);
 assert.ok(at('geometry','ready')>=0&&at('geometry','ready')<at('dispose',1));assert.ok(at('disposeProbe',1)<at('dispose',1));
 assert.equal(at('geometry','late'),-1);late.resolve({scene:mesh('late')});await assert.rejects(blocked,/Постановка закрыта/);
 for(const type of ['geometry','material'])for(const label of ['ready','late'])
  assert.equal(h.events.filter(e=>e[0]===type&&e[1]===label).length,1);
 assert.equal(h.events.filter(e=>e[0]==='compile').length,1);assert.equal(h.events.filter(e=>e[0]==='dispose').length,1);
});

test('a portrait load failure is evicted: Retry uses the same authorised URL without rebuilding the world',async t=>{
 const h=hooks(),{createStage}=await boot(h,t),T=await import(new URL('vendor/three.mjs',raw).href);
 const images=[],requested=[],saved=Object.getOwnPropertyDescriptor(globalThis,'Image'),delegate=globalThis.fetch;
 t.mock.method(globalThis,'fetch',async (u,opts)=>{if(new URL(u).pathname!=='/card')return delegate(u,opts);requested.push(u);return new Response(new Blob(['test pose'],{type:'image/webp'}));});
 globalThis.Image=class {set src(url){images.push(url);queueMicrotask(()=>images.length===1?this.onerror():this.onload());}};
 t.after(()=>{if(saved)Object.defineProperty(globalThis,'Image',saved);else delete globalThis.Image;});
 const model=defer();model.resolve({scene:new T.Group()});h.decodes.set('/mesh/retry',model);
 const stage=await createStage(new h.Canvas()),ticket={...d('retry'),cardUrl:'/card'};
 await assert.rejects(stage.preload(ticket),/изображение/);await stage.preload(ticket);await stage.prepare(ticket);
 assert.deepEqual(requested,['http://127.0.0.1:5349/card','http://127.0.0.1:5349/card']);assert.equal(images.length,2);
 assert.equal(h.events.filter(x=>x[0]==='compile').length,1);stage.dispose();
});
