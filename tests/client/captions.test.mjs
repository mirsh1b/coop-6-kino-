import {test} from 'node:test';import assert from 'node:assert/strict';import {captionPages,captionPage} from '../../client/core/captions.mjs';
test('all words survive in order; one speaker prefix shares the first of two lines',()=>{const text='В длинном радиосообщении каждое важное слово должно остаться на экране, даже при двух строках.';const p=captionPages(text,'Диспетчер:',35);assert.ok(p.length>1);assert.equal(p.map(x=>x.text.replaceAll('\n',' ')).join(' '),text);for(const {text:x} of p){const lines=x.split('\n');assert.ok(lines.length<=2);assert.ok(lines[0].length+12<=35);assert.ok((lines[1]||'').length<=35);}assert.equal(captionPage(p,1),p.at(-1).text);});
test('narrow split stays finite and does not lose a long identifier',()=>{const src='Длинноенеразрывноесловобезпробелов'.repeat(4);const p=captionPages(src,'А:',16);assert.equal(p.map(x=>x.text.replaceAll('\n','')).join(''),src);assert.deepEqual(captionPages('','',30),[]);});

test('reread at a manual pause keeps the last heard relay, not the underlying frozen film line',async()=>{
 const {Captions}=await import('../../client/core/captions.mjs');
 // Test the production state updates even when the user turned visible captions off.
 const cc=Object.assign(Object.create(Captions.prototype),{el:{hidden:true},enabled:false});
 const film={id:'film',atMs:100,bus:'speech',durationMs:500,text:'Фраза из фильма.'};
 const relay={id:'choice.relay',atMs:0,bus:'radio',durationMs:500,text:'Ответ по рации.'};
 cc.show([film],300);cc.show([relay],200);assert.equal(cc.last,relay);
 // The stopped film clock is still presented behind the choice.
 cc.show([film],600,{suppress:true});assert.equal(cc.last,relay);
 // A paused or still-loading new relay is not yet a line to reread.
 cc.show([{...relay,text:'Не воспроизведено.'}],200,{suppress:true});assert.equal(cc.last,relay);
 cc.show([film],300);assert.equal(cc.last,film);
});

test('archive flag identifies a recording in the actual subtitle prefix and manual reread',async()=>{
 const {Captions}=await import('../../client/core/captions.mjs');
 const {Screen}=await import('../../client/core/screen.mjs');
 const prevDoc=globalThis.document,prevStyle=globalThis.getComputedStyle,els=new Map();
 const get=id=>{if(!els.has(id))els.set(id,{});return els.get(id);};
 try{
  globalThis.document={getElementById:get};globalThis.getComputedStyle=()=>({fontStyle:'normal',fontWeight:'400',fontSize:'16px',fontFamily:'sans-serif'});
  const cc=Object.assign(Object.create(Captions.prototype),{el:{parentElement:{dataset:{},clientWidth:800}},measure:{measureText:s=>({width:s.length*8})},cache:new Map(),who:{},body:{},enabled:true});
  const screen=Object.assign(Object.create(Screen.prototype),{captions:cc});
  for(const [archive,prefix] of [[true,'Архив · Голос А'],[false,'Голос А']]){
   const line={id:'r',speakerLabel:'Голос А',text:'Проверка.',atMs:0,durationMs:1000,archive};
   cc.show([line],125);assert.equal(cc.who.textContent,prefix+': ');assert.equal(cc.body.textContent,line.text);
   screen.overlay('manual','Пауза');assert.equal(get('last-line').textContent,prefix+': '+line.text);
  }
 }finally{if(prevDoc===undefined)delete globalThis.document;else globalThis.document=prevDoc;if(prevStyle===undefined)delete globalThis.getComputedStyle;else globalThis.getComputedStyle=prevStyle;}
});
