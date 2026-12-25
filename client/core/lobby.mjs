import {setText,setHidden} from './dom-state.mjs';

export function invitationFor(ip,port){
 if(typeof ip!=='string'||!Number.isInteger(port)||port<1||port>65535)return '';
 const octets=ip.trim().split('.');if(octets.length!==4||octets.some(x=>!/^([0-9]|[1-9][0-9]{1,2})$/.test(x)||Number(x)>255))return '';
 const q=octets.map(Number);if(q[0]===0||q[0]===127||q[0]>=224)return '';
 return 'http://'+q.join('.')+':'+port+'/';
}
const labelOf={denis:'Денис Климов',vera:'Вера Зорина'};
const $=id=>document.getElementById(id);
export class Lobby {
 constructor({join,ready,leave}){
  this.self=null;this.links=[];this.busy=false;this.online=false;
  $('join-form').addEventListener('submit',async e=>{e.preventDefault();if(this.busy||!this.online)return;
   const form=new FormData(e.target);const nick=String(form.get('nick')||'').trim();const role=form.get('role');
   if(!nick){$('nick').setCustomValidity('Введите ник.');$('nick').reportValidity();return;}
   await this.whileBusy(()=>join(nick,role));});
  $('nick').addEventListener('input',()=>{ $('nick').setCustomValidity(''); });
  $('ready-toggle').addEventListener('click',()=>this.whileBusy(()=>ready(!this.self?.ready)));
  $('leave-seat').addEventListener('click',()=>this.whileBusy(leave));
  $('manual-ip').addEventListener('input',()=>this.syncLink());
  $('address').addEventListener('change',()=>this.syncLink());
  $('copy-link').addEventListener('click',async()=>{const value=$('invite-url').value;if(!value)return;let copied=false;
   try{if(navigator.clipboard?.writeText){await navigator.clipboard.writeText(value);copied=true;}}catch{}
   if(!copied){$('invite-url').focus();$('invite-url').select();try{copied=document.execCommand('copy');}catch{}}
   $('copy-link').textContent=copied?'Скопировано':'Выделено';setTimeout(()=>{$('copy-link').textContent='Копировать'},1800);
  });
 }
 async whileBusy(fn){
  if(this.busy)return;
  // Disabling a focused submit button blurs it. Restore the user's place only
  // if they're still in the lobby and haven't moved focus themselves.
  const source=document.activeElement,wasSeated=!!this.self;
  this.busy=true;this.error('');this.syncButtons();
  try{await fn();}catch(e){this.error(e?.message||'Не удалось выполнить действие.');if(e?.code==='connection')this.transportError=true;}
  finally{
   this.busy=false;this.syncButtons();
   if(!$('lobby').hidden&&document.activeElement===document.body&&source&&source!==document.body){
    const target=wasSeated!==!!this.self?$(this.self?'partner-wait':'nick'):source;
    if(target.isConnected&&!target.disabled&&!target.closest('[hidden]'))target.focus({preventScroll:true});
   }
  }
 }
 error(text){const node=$('lobby-error');this.transportError=!!text&&!this.online;setText(node,text);setHidden(node,!text);}
 status(online){this.online=online;if(online&&this.transportError)this.error('');
  const n=$('link-status');if(n.dataset.online!==String(online))n.dataset.online=String(online);setText(n.lastElementChild,online?'ХОСТ НА СВЯЗИ':'ПОИСК ХОСТА');this.syncButtons();}
 syncButtons(){const blocked=this.busy||!this.online;$('join').disabled=blocked||!!this.full;$('ready-toggle').disabled=blocked;$('leave-seat').disabled=blocked;}
 syncLink(){const a=$('address'),raw=$('manual-ip').value,manual=!!this.canInvite&&(!this.links.length||a.value==='manual');this.manual=manual;$('manual-link').hidden=!manual;const value=manual?invitationFor(raw,this.port):this.links[Number(a.value)]?.url||'';$('invite-url').value=value;$('copy-link').disabled=!value;const note=$('manual-ip-note');note.hidden=!(manual&&raw.trim()&&!value);note.textContent=note.hidden?'':'Нужен IPv4 удалённой сети без порта. Локальный 127.0.0.1 напарнику не подойдёт.';}
 public(s){
   const seats=Array.isArray(s.seats)?s.seats:[];for(const label of document.querySelectorAll('.seat')){
    const input=label.querySelector('input');const st=seats.find(x=>x.role===input.value),occupied=!!st?.occupied;
    if(occupied&&input.checked)input.checked=false;input.disabled=occupied;setText(label.querySelector('.seat-state'),occupied?'Занято':'Свободно');
   }
   this.full=seats.length>=2&&seats.every(s=>s.occupied);this.syncButtons();
   const free=[...document.querySelectorAll('.seat input:not(:disabled)')];if(free.length===1&&!free[0].checked)free[0].checked=true;
   // Availability is live state, not a sticky action error. A freed seat must
   // become actionable immediately without leaving an old 'room full' warning.
   const seatsNote=$('seats-note');
   setText(seatsNote,this.full?'Оба места заняты. Если это ваше место, откройте игру в прежнем браузере.':'');
   setHidden(seatsNote,!this.full);
   const links=(s.links||[]).filter(l=>{try{return ['http:','https:'].includes(new URL(l.url).protocol)}catch{return false}});
   this.canInvite=s.canInvite===true;this.port=s.port;const sig=JSON.stringify([links,this.canInvite,this.port]);if(sig!==this.linkSig){this.linkSig=sig;this.links=links;
    const a=$('address'), previous=$('invite-url').value;const manual=this.canInvite&&this.manual&&(a.value==='manual'||!!$('manual-ip').value.trim());a.replaceChildren();let selected=links.findIndex(l=>l.url===previous);
    if(selected<0)selected=links.findIndex(l=>l.preferred);if(selected<0)selected=0;
    links.forEach((l,i)=>{const o=new Option(l.label||`Адрес ${i+1}`,String(i),false,!manual&&i===selected);a.add(o);});if(this.canInvite&&links.length)a.add(new Option('Ввести IPv4 из Radmin VPN','manual',false,manual));$('known-links').hidden=!links.length;this.syncLink();$('invite').hidden=!links.length&&!this.canInvite;
   }
 }
 seat(state){
  const form=$('join-form'),waiting=$('waiting'),note=$('partner-wait');
  // Keep a keyboard user's place after their submit/leave hides the button.
  const fromForm=form.contains(document.activeElement),fromWaiting=waiting.contains(document.activeElement);
  this.self=state?.self||null;setHidden(form,!!this.self);setHidden(waiting,!this.self);
  if(!this.self){if(fromWaiting)$('nick').focus({preventScroll:true});return;}
  const w=this.self.ready,p=state.partner||{};
  setText($('my-seat'),`${this.self.nick} · ${labelOf[this.self.role]||'Ваше место'}`);
  let message;
  if(!w)message=p.ready&&p.online!==false?'Напарник готов. Нажмите «Готов», чтобы начать просмотр.':'Нажмите «Готов», чтобы включить звук и подтвердить место.';
  else if(p.nick&&p.online===false)message='Ждём возвращения напарника. Оставьте эту вкладку открытой.';
  else if(p.ready)message='Оба готовы. Подготавливаем первую сцену.';
  else if(p.nick)message='Вы готовы. Напарник в лобби: ждём его готовности.';
  else message='Вы готовы. Ждём подключения напарника.';
  setText(note,message);setText($('ready-toggle'),w?'Отменить готовность':'Готов');setHidden($('leave-seat'),!!w);
  if(fromForm)note.focus({preventScroll:true});
 }
}
