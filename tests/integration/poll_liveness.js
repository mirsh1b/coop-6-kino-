/* Native diagnostic only. Store no token, URL, reply, text or scene contents. */
(()=>{if(window!==top||!['127.0.0.1','localhost','[::1]'].includes(location.hostname))return;
 // The renderer already has optional CPU-side pose and submit telemetry. Enable
 // before it is constructed on this diagnostic page only. No WebGL settings,
 // render cadence, film clocks or frame receipts are touched.
 const stage=()=>{const el=document.querySelector('#stage');if(!el)return false;el.dataset.stageProfile='1';return true;};
 if(!stage()){const mount=new MutationObserver(()=>{if(stage())mount.disconnect();});mount.observe(document,{subtree:true,childList:true});}
 const lag=[],rs=[],obs=[],r={resourceCount:0,resourceWithAckCount:0,hiddenChanges:0,ignored:0};
 let prev=performance.now(),lastResponse=0;const pose=[],submit=[];let lastMark=-1;const push=(a,n)=>{a.push(Math.round(n));if(a.length>1600)a.shift();};
 setInterval(()=>{const t=performance.now();push(lag,Math.max(0,t-prev-400));prev=t;const d=document.querySelector('#stage')?.dataset,mark=Number(d?.stageFrameCount);if(Number.isFinite(mark)&&lastMark!==mark){lastMark=mark;const p=Number(d.stagePoseMaxMs),q=Number(d.stageSubmitMaxMs);if(Number.isFinite(p)&&Number.isFinite(q)){push(pose,p);push(submit,q);}}},400);
 addEventListener('visibilitychange',()=>r.hiddenChanges++);
 const meter=new PerformanceObserver(list=>{for(const e of list.getEntries()){try{
  const u=new URL(e.name);if(u.origin!==location.origin||u.pathname!=='/api/state')continue;
  r.resourceCount++;if(u.searchParams.has('rev')&&u.searchParams.has('playedMs'))r.resourceWithAckCount++;push(rs,e.duration);push(obs,performance.now()-e.responseEnd);lastResponse=e.responseEnd;
 }catch{r.ignored++;}}});meter.observe({entryTypes:['resource']});
 function stats(samples){const x=[...samples].sort((a,b)=>a-b);return x.length?{n:x.length,p50Ms:x[Math.floor((x.length-1)*.5)],p95Ms:x[Math.floor((x.length-1)*.95)],maxMs:x.at(-1)}:{n:0};}
 Object.defineProperty(globalThis,'__nativeLiveness',{value:()=>({...r,visibility:document.visibilityState,focus:document.hasFocus(),timerDelay:stats(lag),poseWindowMaxima:stats(pose),submitWindowMaxima:stats(submit),resourceDuration:stats(rs),resourceCallbackGap:stats(obs),sinceLastCompletedMs:lastResponse?Math.round(performance.now()-lastResponse):null})});
})();
