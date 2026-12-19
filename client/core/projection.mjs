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
  if(displayed&&displayed.rev===previous?.sceneRev){p.set('rev',displayed.rev);p.set('playedMs',displayed.ms);p.set('recover','1');}
  if(!forceFull&&previous?.scene&&typeof previous.sceneTag==='string'&&previous.sceneTag)p.set('seen',previous.sceneTag);
 }p.set('relay','1');return p.toString();
}
