/* Optional local QA only. Sample the *promoted visible render receipt*, never
   server elapsed or a speculative target. No URLs, images, content or input. */
(() => {
 if(window!==top||!['localhost','127.0.0.1','[::1]'].includes(location.hostname))return;
 const limit=18000,period=50,rows=new Array(limit);let cursor=0,count=0,dropped=0;
 function sample(){
  const epoch=performance.timeOrigin+performance.now();
  try{
   const d=window.p52PollHealth?.().display,c=document.querySelector('#stage'),cover=document.querySelector('#hold'),badge=document.querySelector('#sync-pill');
   // A previous receipt is still on record under a full pause card or while
   // the document is hidden. It is not current visible WebGL evidence then.
   const visible=d&&!document.hidden&&c&&!c.hidden&&cover?.hidden&&Number(c.dataset.stageFrameCount)>0
      &&Number.isInteger(d.rev)&&Number.isFinite(d.ack)&&['playing','choice'].includes(d.phase);
   const state=!visible?0:d.recovery||d.stalled||d.offline||d.needsLoad||d.paused||badge&&!badge.hidden?2:d.phase==='choice'?3:1;
   const row=[Math.round(epoch),visible?d.rev:-1,visible?Math.round(d.ack):-1,state,visible&&Number(d.playingFrameAgeMs)>1000?1:0];
   rows[cursor]=row;cursor=(cursor+1)%limit;if(count===limit)dropped++;else count++;
  }finally{
   const t=performance.timeOrigin+performance.now();setTimeout(sample,Math.max(4,period-t%period));
  }
 }
 Object.defineProperty(globalThis,'__p52TakeFrameTrace',{value:()=>{
  const samples=[];for(let i=0;i<count;i++)samples.push(rows[(cursor-count+i+limit)%limit]);
  const overflow=dropped;count=0;dropped=0;return {samples,overflow};
 }});sample();
})();
