// The host supplies only the chosen recording/report for this viewer. No route
// archive, alternate ending browser, quest replay, raw flags or HTML templates.
const kinds=new Set(['phone','archive','credits','hospital','handoff','briefing']);
const facts=[['rescue','Спасено людей'],['loss','Потери'],['breach','Нарушено приказов'],['cover','Взаимные прикрытия'],['lie','Ложные показания']];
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
 return {columns:['После передачи связи','Ваш вклад'],rows:[['Принято решений',String(d.afterTransferDecisions)],...facts.filter(([k])=>Number(d.afterTransfer?.[k])>0).map(([k,label])=>[label,count(d.afterTransfer,k)])],note:''};
 default:return null;}
}
export function presentation(shot){const item=shot?.insert;if(!item||!Array.isArray(item.lines)||!kinds.has(item.kind||shot.frame))return null;
 const kind=item.kind||shot.frame,title=typeof item.title==='string'?item.title:'';
 const x={kind,title,lines:item.lines.filter(x=>typeof x==='string'&&x.trim()).slice(0,8)};
 if(shot.frame==='credits'&&item.kind==='credits'){const grid=creditGrid(item);if(grid)x.grid=grid;}return x;
}
const badges={phone:'ГОРОДСКАЯ ЛЕНТА',archive:'АРХИВНАЯ ЗАПИСЬ',credits:'ЛИЧНОЕ ДЕЛО',hospital:'СЛУЖЕБНАЯ СВЯЗЬ',handoff:'ПЕРЕДАЧА КАНАЛА',briefing:'СЛУЖЕБНЫЙ МАТЕРИАЛ'};
export class Inserts{
 constructor(frame){this.el=document.createElement('aside');this.el.className='scene-insert';this.el.hidden=true;this.el.setAttribute('aria-label','Вставка в сцене');frame.insertBefore(this.el,frame.querySelector('.screen-tools'));this.key='';}
 clear(){this.key='';this.el.replaceChildren();this.el.hidden=true;}
 draw(shot,suppress){const item=shot&&!suppress?presentation(shot):null;if(!item){if(this.key)this.clear();return;}const key=JSON.stringify(item);if(this.key===key)return;this.key=key;this.el.replaceChildren();this.el.dataset.kind=item.kind;
  const badge=document.createElement('div');badge.className='insert-label';badge.textContent=badges[item.kind];this.el.append(badge);
  if(item.title){const h=document.createElement('strong');h.textContent=item.title;this.el.append(h);}
  for(const text of item.lines){const p=document.createElement('p');p.textContent=text;this.el.append(p);}
  if(item.grid){const {columns,rows,note}=item.grid;if(note){const p=document.createElement('p');p.className='credit-name';p.textContent=note;this.el.append(p);}
   const table=document.createElement('table');table.setAttribute('aria-label','Итоги вашей смены');const head=table.createTHead().insertRow();for(const t of columns){const h=document.createElement('th');h.scope='col';h.textContent=t;head.append(h);}
   const body=table.createTBody();for(const values of rows){const row=body.insertRow();for(const [i,t] of values.entries()){const cell=i===0?document.createElement('th'):document.createElement('td');if(!i)cell.scope='row';cell.textContent=t;row.append(cell);}}this.el.append(table);}this.el.hidden=false;
 }
}
