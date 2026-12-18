// The host supplies only the chosen recording/report for this viewer. No route
// archive, alternate ending browser, quest replay, raw flags or HTML templates.
const kinds=new Set(['phone','archive','credits','hospital','handoff','briefing']);
export function presentation(shot){const item=shot?.insert;if(!item||!Array.isArray(item.lines)||!kinds.has(item.kind||shot.frame))return null;
 const kind=item.kind||shot.frame,title=typeof item.title==='string'?item.title:'';
 return {kind,title,lines:item.lines.filter(x=>typeof x==='string'&&x.trim()).slice(0,8)};
}
const badges={phone:'ГОРОДСКАЯ ЛЕНТА',archive:'АРХИВНАЯ ЗАПИСЬ',credits:'ЛИЧНОЕ ДЕЛО',hospital:'СЛУЖЕБНАЯ СВЯЗЬ',handoff:'ПЕРЕДАЧА КАНАЛА',briefing:'СЛУЖЕБНЫЙ МАТЕРИАЛ'};
export class Inserts{
 constructor(frame){this.el=document.createElement('aside');this.el.className='scene-insert';this.el.hidden=true;this.el.setAttribute('aria-label','Вставка в сцене');frame.insertBefore(this.el,frame.querySelector('.screen-tools'));this.key='';}
 clear(){this.key='';this.el.replaceChildren();this.el.hidden=true;}
 draw(shot,suppress){const item=shot&&!suppress?presentation(shot):null;if(!item){if(this.key)this.clear();return;}const key=JSON.stringify(item);if(this.key===key)return;this.key=key;this.el.replaceChildren();this.el.dataset.kind=item.kind;
  const badge=document.createElement('div');badge.className='insert-label';badge.textContent=badges[item.kind];this.el.append(badge);
  if(item.title){const h=document.createElement('strong');h.textContent=item.title;this.el.append(h);}
  for(const text of item.lines){const p=document.createElement('p');p.textContent=text;this.el.append(p);}this.el.hidden=false;
 }
}
