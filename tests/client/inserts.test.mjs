import {test} from 'node:test';import assert from 'node:assert/strict';import {presentation} from '../../client/core/inserts.mjs';
test('only explicitly projected inert strings become a cinematic insert',()=>{assert.equal(presentation({frame:'phone'}),null);assert.equal(presentation({insert:{kind:'alternate-menu',lines:['a']}}),null);
 assert.deepEqual(presentation({id:'s',insert:{kind:'credits',title:'Результат смены',lines:['Текущая запись',null,{hidden:true},''],future:['другой исход']}}),{kind:'credits',title:'Результат смены',lines:['Текущая запись']});});
test('current credit page distinguishes personal, joint and total events and never prints another ledger',()=>{
 const s={self:{rescue:2,loss:1,lie:2},both:{rescue:1,loss:0,cover:3},total:{rescue:18,loss:9},afterTransferDecisions:6,afterTransfer:{breach:2},commendations:{humane:'both',command:'vera'},other:{unreleasedSecret:9}};
 const get=(page,stats=s,frame='credits')=>presentation({frame,insert:{kind:'credits',page,lines:[],statistics:stats,pseudonym:'Надёжный'}});
 const a=get('personal');assert.deepEqual(a.grid.rows[0],['Спасено людей','2','1']);assert.equal(a.grid.note,'Ваш позывной: Надёжный');assert.equal(a.grid.rows[4][1],'2');assert.ok(!JSON.stringify(a).includes('18'));
 assert.equal(get('team').grid.rows.length,2);assert.deepEqual(get('team').grid.rows[0],['Спасено людей','18','1']);assert.deepEqual(get('merit').grid.rows,[['Человечность','Оба напарника'],['Командование','Вера']]);
 assert.deepEqual(get('after').grid.rows,[['Принято решений','6'],['Нарушено приказов','2']]);assert.ok(!get('after',{afterTransferDecisions:0}).grid);assert.ok(!get('merit',s,'phone').grid);assert.ok(!get('unplayed').grid);assert.ok(!JSON.stringify(get('personal')).includes('unreleasedSecret'));
});

test('phone receives only four bounded lens-local coordinates; other views and malformed boxes have no permission',async()=>{
 const {safeZone}=await import('../../client/core/inserts.mjs');const z=[.04,.17,.22,.38];assert.deepEqual(safeZone(z),z);
 for(const s of [null,[],[0,.1,.2,9],[.9,.2,.3,.2],[0,0,.4,.4],['.04',.17,.2,.3],[0,.1,NaN,.2],[0,.1,.2,.3,1]])assert.equal(safeZone(s),null);
 assert.deepEqual(presentation({frame:'phone',insert:{kind:'phone',lines:[],safeZone:z}}).safeZone,z);
 assert.equal(presentation({frame:'credits',insert:{kind:'credits',lines:[],safeZone:z}}).safeZone,undefined);
});


test('hold may retain only the same witnessed, already authorized credit card',async()=>{
 const {retainCredit,Inserts}=await import('../../client/core/inserts.mjs');const shot={frame:'credits',insert:{kind:'credits'},atMs:14000,durationMs:7000},cursor={ms:16372,rev:63,scope:'this-role'};
 const check=(s,p,c,r=63,t='this-role')=>retainCredit(s,p,c,r,t);
 assert.equal(check(shot,shot,cursor),true);
 for(const row of [[{...shot},shot,cursor],[shot,shot,{...cursor,ms:13999}],[shot,shot,{...cursor,ms:21000}],[shot,shot,cursor,64],[shot,shot,cursor,63,'other-role'],[shot,shot,null],[{},null,cursor]])assert.equal(check(...row),false);
 const node={key:'prior',lastShot:shot,el:{hidden:false},clear(){this.key='';}};
 // A hold never constructs new content. The exact already-displayed DOM stays;
 // an advanced shot (even an equal-looking card) is cleared instead.
 Inserts.prototype.draw.call(node,shot,true,{cursor,rev:63,scope:'this-role'});assert.equal(node.key,'prior');
 Inserts.prototype.draw.call(node,{...shot},true,{cursor,rev:63,scope:'this-role'});assert.equal(node.key,'');
});

test('a real next-camera preflight removes only the preceding visible credit and never issues its successor',async()=>{
 const {Inserts}=await import('../../client/core/inserts.mjs');const A={frame:'credits'},B={frame:'credits'},pic={kind:'stage',seq:7};let clears=0;
 function fixture(shot=A){return Object.assign(Object.create(Inserts.prototype),{lastShot:shot,key:'already on screen',el:{hidden:false},clear(){clears++;this.key='';this.el.hidden=true;},draw(){throw Error('preflight must not expose a page');}});}
 for(const [sub,physical,shot]of [[null,{shot:B,seq:7},A],[pic,null,A],[pic,{shot:B,seq:8},A],[pic,{shot:A,seq:7},A],[pic,{shot:B,seq:7},{frame:'phone'}]]){let o=fixture(shot);o.onPaintedPreflight(sub,physical);assert.equal(clears,0);assert.equal(o.el.hidden,false);}
 let o=fixture();o.onPaintedPreflight(pic,{shot:B,seq:7});assert.equal(clears,1);assert.equal(o.el.hidden,true);assert.equal(o.key,'');
});

test('real Screen preflight with a fresh physical next shot removes the old plate before returning',async()=>{
 const {Screen}=await import('../../client/core/screen.mjs'),{Inserts}=await import('../../client/core/inserts.mjs');const doc=globalThis.document;globalThis.document={hidden:false};
 try{const A={frame:'credits'},B={frame:'credits'},oldAck=Object.freeze({rev:12,scope:'same-seat',ms:6819});let queued=null;const ins=Object.assign(Object.create(Inserts.prototype),{lastShot:A,key:'prior',el:{hidden:false},clear(){this.key='';this.el.hidden=true;},draw(){throw Error('no new page while awaiting playback');}});
 const pic={problem:null,pendingKey:'',presentation:{seq:4,kind:'stage'},draw(pos,opts){assert.equal(pos,7100);assert.equal(opts.playing,false);this.presentation={seq:5,kind:'stage',ms:7100,width:1280,height:720};this.lastSubmitted={seq:5,shot:B};}};const screen={s:{scene:{},phase:'playing',elapsedMs:7206,sceneTag:'same-seat',sceneRev:12},prepared:true,offline:false,preflight:null,eligibleZero:()=>false,catchUp:{active:true,position:()=>7100},picture:pic,inserts:ins,renderAck:oldAck,preflightMetrics:{draw(){}},queuePreflight(t){queued=t;}};
 Screen.prototype.drawPreflight.call(screen);assert.equal(ins.el.hidden,true);assert.equal(queued.seq,5);assert.equal(queued.afterBeat,false);assert.equal(screen.renderAck,oldAck);
 } finally {if(doc===undefined)delete globalThis.document;else globalThis.document=doc;}
});
