// A scene projection is private to this in-memory seat and host process.
// A changed ticket, character, revision or session requires the complete object.
export function expandProjection(s,previous){
 if(!s?.sceneUnchanged)return s;
 if(s.scene!==null||typeof s.sceneTag!=='string'||!s.sceneTag||
  !previous?.scene||previous.sceneTag!==s.sceneTag||previous.sceneRev!==s.sceneRev||
  previous.self?.role!==s.self?.role||previous.self?.character!==s.self?.character)return null;
 return {...s,scene:previous.scene}; // self, peer, relay, decisions and pauses are always fresh
}
// Keep a single request in flight. Send frame receipts promptly at cuts,
// but avoid fast polling during a manual pause or a disconnected session.
export function pollDelay(s,offline=false){
 if(!s||s.phase==='lobby')return 530;
 if(offline||s.phase==='finished'||s.pauseReasons?.some(x=>['manual','background','connection'].includes(x)))return 270;
 if(s.startPlan||s.phase==='loading'&&!s.self?.needsLoad)return 20;
 if(s.phase==='loading'||s.paused)return 55;
 if(s.phase==='playing'&&s.scene.durationMs-s.elapsedMs<=500)return 20;
 return 160;
}
export function pollQuery({fresh,forceFull,previous,displayed}){
 const p=new URLSearchParams();
 if(fresh)p.set('fresh','1');else{
  if(displayed&&displayed.rev===previous?.sceneRev&&(!previous.sceneTag||displayed.scope===previous.sceneTag)){p.set('rev',displayed.rev);p.set('playedMs',displayed.ms);p.set('recover','1');if(displayed.scope)p.set('ackTag',displayed.scope);}
  if(!forceFull&&previous?.scene&&typeof previous.sceneTag==='string'&&previous.sceneTag)p.set('seen',previous.sceneTag);
 }p.set('relay','1');return p.toString();
}
// A restored host can reuse a numeric scene revision but never an old grant.
// A freshly authorized projection must rebuild outfits, cast and private audio;
// the shared geometry cache is not permission to display the former viewer.
export function replacedGrant(old,s){if(!old?.scene||!s?.scene)return false;
 return s.sceneRev===old.sceneRev&&((s.sceneTag&&old.sceneTag&&s.sceneTag!==old.sceneTag)||old.self?.role!==s.self?.role||old.self?.character!==s.self?.character||s.scene.id!==old.scene.id);}

// Only enqueue work from this seat's current projection. Keep the earliest
// unfinished deadline visible even if a later request completes out of order.
export class SceneBuffer {
 constructor(signal){this.signal=signal;this.pending=new Set();}
 async load(items,read){
  const sorted=[...items].sort((a,b)=>a.at-b.at);
  const early=sorted.filter(x=>x.at<=5000),late=sorted.filter(x=>x.at>5000);
  for(const item of late)this.pending.add({...item,read});
  await this.pool(early.map(item=>({...item,read})),3);
 }
 async pool(items,width){
  const queue=items.values();
  const worker=async()=>{
   for(const job of queue){
    if(this.signal.aborted||this.failed)return;
    try{await job.read(job.value);this.pending.delete(job);}
    catch(error){this.failed=true;throw error;}
   }
  };
  await Promise.all(Array.from({length:Math.min(width,items.length)},worker));
 }
 run(){return this.pool([...this.pending].sort((a,b)=>a.at-b.at),2);}
 low(ms){
  for(const job of this.pending)if(job.at<=ms+2500)return true;
  return false;
 }
}
