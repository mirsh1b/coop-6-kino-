// Bounded diagnostics for QA. They contain no nicknames, dialogue, options,
// addresses, assets or plot data. A submitted render is not itself proof that
// the image or sound was artistically correct; reviewers still watch the cut.
const rounded=x=>Math.round(x*10)/10;
export function summarizeIntervals(values) {
 if(!values.length)return {n:0,fps:null,p95:null,max:null,over100:0};
 const a=[...values].sort((x,y)=>x-y),sum=a.reduce((s,n)=>s+n,0);
 return {n:a.length,fps:sum>0?rounded(1000*a.length/sum):null,
  p95:rounded(a[Math.max(0,Math.ceil(a.length*.95)-1)]),max:rounded(a.at(-1)),over100:a.filter(x=>x>=100).length};
}
export class RenderMeter {
 constructor(emit){this.emit=emit;this.last=null;this.start=null;this.window=[];this.meta=null;}
 reset(){this.last=null;this.start=null;this.window=[];this.meta=null;}
 frame(now,meta){
  if(!Number.isFinite(now))return;
  if(this.meta&&["rev","kind","width","height","backend"].some(k=>meta[k]!==this.meta[k]))this.close();
  if(this.last===null){this.last=this.start=now;this.meta={...meta};return;}
  if(now<=this.last)return;this.window.push(now-this.last);this.last=now;
  if(now-this.start>=2000||this.window.length>=300){this.publish();this.window=[];this.start=now;}
 }
 publish(){if(!this.window.length)return;this.emit({...this.meta,...summarizeIntervals(this.window),windowMs:rounded(this.last-this.start)});}
 close(){this.publish();this.reset();}
}
export function performanceSink(details){
 if(typeof performance!=='object'||!performance.mark)return;
 if(performance.getEntriesByName('p52:render-window').length>=300)performance.clearMarks('p52:render-window');
 performance.mark('p52:render-window',{detail:details});
}
