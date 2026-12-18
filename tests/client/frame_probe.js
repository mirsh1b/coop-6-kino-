/* Inject only in a QA-owned browser on a loopback test host. Not shipped.
   Captures just the actual scene canvas immediately after an application render,
   before the browser discards a non-preserved WebGL framebuffer. The returned
   image omits DOM subtitles/controls; it is NOT full viewport or motion QA. */
(()=>{
 if(!['127.0.0.1','localhost','[::1]'].includes(location.hostname))return;
 let job=null,draws=0;
 function wrap(proto,key){if(!proto?.[key])return;const fn=proto[key];proto[key]=function(...args){const result=fn.apply(this,args);if(job&&this.canvas===job.canvas)draws++;return result;};}
 for(const c of [window.WebGLRenderingContext,window.WebGL2RenderingContext])if(c){for(const k of ['clear','drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced'])wrap(c.prototype,k);}
 const nativeRAF=window.requestAnimationFrame.bind(window);
 window.requestAnimationFrame=function(cb){return nativeRAF(t=>{const before=draws;let output;try{output=cb(t);}finally{
  if(job&&draws!==before&&job.canvas.isConnected&&!job.canvas.hidden&&document.visibilityState==='visible'){
   const j=job;job=null;clearTimeout(j.timer);try{const data=j.canvas.toDataURL('image/jpeg',.80);
    j.resolve({jpeg:data.split(',')[1],width:j.canvas.width,height:j.canvas.height,timeOrigin:performance.timeOrigin,frameMs:t});
   }catch(e){j.reject(e);}}
 }return output;});};
 Object.defineProperty(window,'__p52SampleCurrentCanvas',{configurable:true,value:(limit=7000)=>new Promise((resolve,reject)=>{
   const canvas=document.getElementById('stage');if(!canvas||job||!document.title.startsWith('Патруль 52')){reject(Error('No available game canvas'));return;}
   const j={canvas,resolve,reject};job=j;j.timer=setTimeout(()=>{if(job===j)job=null;reject(Error('No visible rendered frame before the deadline'));},Math.max(100,Math.min(30000,limit)));
 })});
})();
