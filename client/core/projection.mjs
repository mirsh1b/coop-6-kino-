// A scene projection is private to this in-memory seat and host process.
// A changed ticket, character, revision or session requires the complete object.
export function expandProjection(s,previous){
 if(!s?.sceneUnchanged)return s;
 if(s.scene!==null||typeof s.sceneTag!=='string'||!s.sceneTag||
  !previous?.scene||previous.sceneTag!==s.sceneTag||previous.sceneRev!==s.sceneRev||
  previous.self?.role!==s.self?.role||previous.self?.character!==s.self?.character)return null;
 return {...s,scene:previous.scene}; // self, peer, relay, decisions and pauses are always fresh
}
export function pollQuery({fresh,forceFull,previous,displayed}){
 const p=new URLSearchParams();
 if(fresh)p.set('fresh','1');else{
  const plan=previous?.startPlan;
  if(!forceFull&&previous?.phase==='loading'&&plan?.stage==='go'&&!previous.self?.needsLoad&&typeof plan.id==='string')p.set('waitGo',plan.id);
  if(displayed&&displayed.rev===previous?.sceneRev&&(!previous.sceneTag||displayed.scope===previous.sceneTag)){p.set('rev',displayed.rev);p.set('playedMs',displayed.ms);p.set('recover','1');if(displayed.scope)p.set('ackTag',displayed.scope);}
  if(!forceFull&&previous?.scene&&typeof previous.sceneTag==='string'&&previous.sceneTag)p.set('seen',previous.sceneTag);
 }p.set('relay','1');return p.toString();
}
// A restored host can reuse a numeric scene revision but never an old grant.
// A freshly authorized projection must rebuild outfits, cast and private audio;
// the shared geometry cache is not permission to display the former viewer.
export function replacedGrant(old,s){if(!old?.scene||!s?.scene)return false;
 return s.sceneRev===old.sceneRev&&((s.sceneTag&&old.sceneTag&&s.sceneTag!==old.sceneTag)||old.self?.role!==s.self?.role||old.self?.character!==s.self?.character||s.scene.id!==old.scene.id);}
