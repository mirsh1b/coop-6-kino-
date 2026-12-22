import {speechWindow,spokenAt} from './speech-window.mjs';
// Split at words, using the actual browser font. Each page contains at most two
// lines, including its speaker prefix. No dropped text or length-based trimming.
export function captionPages(text, prefix, width, measure=s=>[...s].length) {
 const words=String(text||'').trim().split(/\s+/u).filter(Boolean); if(!words.length)return [];
 const max=Math.max(16,width), prefixWidth=Math.min(max*.7,measure(prefix+'  ')); const pages=[];let i=0;
 while(i<words.length){const lines=[];
  for(let row=0; row<2&&i<words.length;row++){
   const room=Math.max(12,max-(row===0?prefixWidth:0)); let line='';
   while(i<words.length){let word=words[i]; const next=line?line+' '+word:word;if(line&&measure(next)>room)break;
    if(!line&&measure(word)>room){const chars=[...word];let n=1;while(n<chars.length&&measure(chars.slice(0,n+1).join(''))<=room)n++;
      line=chars.slice(0,n).join('');if(n<chars.length)words[i]=chars.slice(n).join('');else i++;break;
    }
    line=next;i++;
   }
   lines.push(line);
  }
  const value=lines.join('\n'),weight=Math.max(1,value.replace(/\s/g,'').length)+( /[.!?…]$/u.test(value)?3:0); pages.push({text:value,weight});
 }
 return pages;
}
export function captionPage(pages,ratio){if(!pages.length)return '';let remain=Math.max(0,Math.min(.999999,ratio))*pages.reduce((s,p)=>s+p.weight,0);for(const p of pages){remain-=p.weight;if(remain<0)return p.text;}return pages.at(-1).text;}
// Keep archived speech identifiable even in a live reaction shot or a pause card.
export function captionSpeaker(cue,fallback='Голос'){const label=cue.speakerLabel||fallback;return cue.archive===true?(label?'Архив · '+label:'Архив'):label;}
export class Captions{
 constructor(el, speaker, text){this.el=el;this.who=speaker;this.body=text;this.measure=document.createElement('canvas').getContext('2d');this.cache=new Map();this.enabled=true;this.last=null;this.lastDisplay='';}
 clear(){this.el.hidden=true;this.lastDisplay='';this.cache.clear();this.last=null;this.who.textContent='';this.body.textContent='';}
 show(cues,time,{suppress=false}={}){
  // A held film (or a loading relay) is not speaking. Keep its clock from
  // replacing the last actually played private line used by the pause card.
  const {last,active:cue}=spokenAt(cues,time);if(last&&!suppress)this.last=last;
  if(!this.enabled||suppress||!cue){this.el.hidden=true;this.lastDisplay='';return;}
  const offset=time-cue.atMs, segments=Array.isArray(cue.segments)?cue.segments:[];
  const segment=segments.find(v=>typeof v.text==='string'&&v.atMs<=offset&&offset<v.endMs);
  if(segments.length&&!segment){this.el.hidden=true;this.lastDisplay='';return;}
  const w=speechWindow(cue),line=segment?.text||cue.text,from=Math.max(w.start,segment?.atMs??0),to=Math.min(w.end,segment?.endMs??cue.durationMs);
  const prefix=captionSpeaker(cue)+':';const frame=this.el.parentElement;const width=Math.floor((frame.dataset.insertLayout==='rail'?(frame.querySelector('.picture')?.clientWidth||frame.clientWidth):frame.clientWidth)*.78)-24;
  const stamp=JSON.stringify([cue.id,cue.atMs,from,width,prefix]);let pages=this.cache.get(stamp);
  if(!pages){const cs=getComputedStyle(this.el);this.measure.font=`${cs.fontStyle} ${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;pages=captionPages(line,prefix,width,w=>this.measure.measureText(w).width);this.cache.set(stamp,pages);}
  const str=captionPage(pages,(offset-from)/Math.max(1,to-from)),display=prefix+' '+str;
  if(display!==this.lastDisplay){this.who.textContent=prefix+' ';this.body.textContent=str;this.lastDisplay=display;}
  this.el.hidden=false;
 }
}
