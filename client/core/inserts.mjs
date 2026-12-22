// The host supplies only the chosen recording/report for this viewer. No route
// archive, alternate ending browser, quest replay, raw flags or HTML templates.
const kinds=new Set(['phone','archive','credits','hospital','handoff','briefing']);
const facts=[['rescue','Спасено людей'],['loss','Потери'],['breach','Нарушено приказов'],['cover','Взаимные прикрытия'],['lie','Ложные показания']];
const afterFacts=[...facts,['humane','Человечность'],['command','Командование']];
const count=(obj,key)=>Number.isSafeInteger(obj?.[key])&&obj[key]>=0?String(obj[key]):'0';
const merits={none:'Нет отмеченных поступков',denis:'Денис',vera:'Вера',both:'Оба напарника'};
// One permitted editorial card at a time; no totals from differences and no
// list of unvisited routes. Attribution is the host's, not guessed on screen.
export function creditGrid(item){
 const d=item?.statistics;if(!d||typeof d!=='object')return null;
 switch(item.page){
 case 'personal':return {columns:['Показатель','Лично','Вместе'],rows:facts.map(([k,label])=>[label,count(d.self,k),count(d.both,k)]),note:typeof item.pseudonym==='string'&&item.pseudonym.trim()?'Ваш позывной: '+item.pseudonym:''};
 case 'team':return {columns:['Люди','За смену','Вместе'],rows:facts.slice(0,2).map(([k,label])=>[label,count(d.total,k),count(d.both,k)]),note:''};
 case 'merit':return {columns:['Отличие','За эту смену'],rows:[['Человечность',merits[d.commendations?.humane]||merits.none],['Командование',merits[d.commendations?.command]||merits.none]],note:''};
 case 'after':if(!(Number.isSafeInteger(d.afterTransferDecisions)&&d.afterTransferDecisions>0))return null;
 return {columns:['После передачи связи','Ваш вклад'],rows:[['Принято решений',String(d.afterTransferDecisions)],...afterFacts.filter(([k])=>Number.isSafeInteger(d.afterTransfer?.[k]) && d.afterTransfer[k]>0).map(([k,label])=>[label,count(d.afterTransfer,k)])],note:''};
 default:return null;}
}
// Normalized free space measured in this lens, not in an alternate seat.
export function safeZone(value){if(!Array.isArray(value)||value.length!==4||!value.every(Number.isFinite))return null;
 const [x,y,w,h]=value;return x>=0&&y>=.045&&w>=.13&&h>=.12&&x+w<=1.00001&&y+h<=.80?[x,y,w,h]:null;}
export function presentation(shot){const item=shot?.insert;if(!item||!Array.isArray(item.lines)||!kinds.has(item.kind||shot.frame))return null;
 const kind=item.kind||shot.frame,title=typeof item.title==='string'?item.title:'';
 const x={kind,title,lines:item.lines.filter(x=>typeof x==='string'&&x.trim()).slice(0,8)};
 if(kind==='phone'){const z=safeZone(item.safeZone);if(z)x.safeZone=z;}
 if(shot.frame==='credits'&&item.kind==='credits'){const grid=creditGrid(item);if(grid)x.grid=grid;}return x;
}
const badges={phone:'ГОРОДСКАЯ ЛЕНТА',archive:'АРХИВНАЯ ЗАПИСЬ',credits:'ЛИЧНОЕ ДЕЛО',hospital:'СЛУЖЕБНАЯ СВЯЗЬ',handoff:'ПЕРЕДАЧА КАНАЛА',briefing:'СЛУЖЕБНЫЙ МАТЕРИАЛ'};
// Keep only DOM text already displayed for this very shot. Reissued projections
// and scene changes call clear(); no new fields, grants, or table are evaluated
// during a hold, and a pending next card cannot be exposed early.
export function retainCredit(shot, prior, cursor, revision, scope){
 return !!(shot&&shot===prior&&shot.frame==='credits'&&shot.insert?.kind==='credits'&&cursor&&cursor.rev===revision&&cursor.scope===(scope||null)&&Number.isFinite(cursor.ms)&&cursor.ms>=shot.atMs&&cursor.ms<shot.atMs+shot.durationMs);
}
export class Inserts{
 constructor(frame){this.frame=frame;this.zone=null;this.el=document.createElement('aside');this.el.className='scene-insert';this.el.hidden=true;this.el.setAttribute('aria-label','Вставка в сцене');frame.insertBefore(this.el,frame.querySelector('.screen-tools'));this.key='';this.resize=typeof ResizeObserver==='function'?new ResizeObserver(()=>this.layout()):null;this.resize?.observe(frame);document.fonts?.ready?.then(()=>this.layout());}
 layout(){const f=this.frame,e=this.el;if(e.hidden||e.dataset.kind!=='phone'){delete f.dataset.insertLayout;return;}
  const z=this.zone;if(z){const [x,y,w,h]=z;e.style.setProperty('--card-x',x*100+'%');e.style.setProperty('--card-y',y*100+'%');e.style.setProperty('--card-w',w*100+'%');f.dataset.insertLayout='zone';
   // If the actual font/viewport makes this longer than the measured negative
   // space, never put text on a face: preserve the entire image in its own matte.
   if(e.offsetHeight>0&&e.offsetHeight<=f.clientHeight*h-1&&e.scrollWidth<=e.clientWidth+1)return;}
  f.dataset.insertLayout='rail';
 }
 clear(){this.lastShot=null;this.zone=null;delete this.frame.dataset.insertLayout;this.key='';this.el.replaceChildren();this.el.hidden=true;}
 // During reconnect, preflight can submit a different camera before the normal
 // tick reaches overlays. Do not leave an old private credit painted over that
 // different physical shot; preloading alone is not a switch. This path can
 // only remove an existing DOM plate; it must never expose the new page.
 onPaintedPreflight(presentation,physical){
  if(this.lastShot?.frame!=='credits'||!this.key||this.el.hidden||presentation?.kind!=='stage'||!physical?.shot||presentation.seq!==physical.seq)return;
  if(physical.shot!==this.lastShot)this.clear();
 }
 draw(shot,suppress,hold){if(suppress&&hold&&this.key&&!this.el.hidden&&retainCredit(shot,this.lastShot,hold.cursor,hold.rev,hold.scope))return;const item=shot&&!suppress?presentation(shot):null;if(!item){if(this.key)this.clear();return;}const key=JSON.stringify(item);this.lastShot=shot;if(this.key===key)return;this.key=key;this.el.replaceChildren();this.el.dataset.kind=item.kind;
  const badge=document.createElement('div');badge.className='insert-label';badge.textContent=badges[item.kind];this.el.append(badge);
  if(item.title){const h=document.createElement('strong');h.textContent=item.title;this.el.append(h);}
  for(const text of item.lines){const p=document.createElement('p');p.textContent=text;this.el.append(p);}
  if(item.grid){const {columns,rows,note}=item.grid;if(note){const p=document.createElement('p');p.className='credit-name';p.textContent=note;this.el.append(p);}
   const table=document.createElement('table');table.setAttribute('aria-label','Итоги вашей смены');const head=table.createTHead().insertRow();for(const t of columns){const h=document.createElement('th');h.scope='col';h.textContent=t;head.append(h);}
   const body=table.createTBody();for(const values of rows){const row=body.insertRow();for(const [i,t] of values.entries()){const cell=i===0?document.createElement('th'):document.createElement('td');if(!i)cell.scope='row';cell.textContent=t;row.append(cell);}}this.el.append(table);}this.el.hidden=false;this.zone=item.safeZone||null;this.layout();
 }
}
