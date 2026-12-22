// A short HTTP polling delay at an accepted recovery release is not heard
// dialogue. Retain the smallest necessary piece of local film time, but only
// inside one already issued word and after the role witnessed the exact hold.
export function spokenResume(old,s,mark,mixer,target){
 if(!Number.isFinite(target)||!old?.paused||old.phase!=='playing'||!old.pauseReasons?.includes('recovery')||
    old.pauseReasons.some(r=>r!=='recovery'&&r!=='drift')||old.self?.needsLoad||old.self?.recovery&&old.self.recovery.ready!==true||
    s?.phase!=='playing'||s.paused||s.self?.needsLoad||s.self?.recovery||s.startPlan||!old.sceneTag||
    old.sceneRev!==s.sceneRev||old.sceneTag!==s.sceneTag||old.scene?.id!==s.scene?.id||
    !['denis','vera'].includes(s.self?.role)||typeof s.self?.character!=='string'||old.self?.role!==s.self?.role||old.self?.character!==s.self?.character||
    mark?.rev!==s.sceneRev||mark.scope!==s.sceneTag||mark.ms!==old.elapsedMs||
    !mixer?.ready||mixer.key!==`${s.sceneRev}:${s.sceneTag}`||!Number.isFinite(s.scene?.durationMs))return null;
 const edge=old.elapsedMs;if(!Array.isArray(s.scene.shots)||!s.scene.shots.length||!Number.isFinite(edge)||target<=edge||target-edge>300)return null;
 const clips=mixer.cues.filter(c=>c.lineId&&(c.bus==='radio'||c.bus==='speech')&&c.atMs<=target&&target<c.atMs+c.durationMs);
 if(clips.length!==1)return null;const c=clips[0],file=mixer.cache.get(c.url)?.buffer;if(!file||!Number.isFinite(file.duration))return null;
 const key=`${c.id}@${c.atMs}`,floor=(mixer.heard.get(key)||0)*1000,prior=Math.max(0,edge-c.atMs);
 // For an in-flight voice only a real local source floor is evidence. For an
 // upcoming voice the retained host hold must precede its start exactly.
 if(prior>0&&(floor<=0||Math.abs(prior-floor)>24)||prior===0&&floor!==0)return null;
 if(mixer.nodes?.get(key)?.source)return null;
 const keep=Math.max(edge,c.atMs+floor),full=Math.min(c.durationMs,file.duration*1000-Math.max(0,c.sampleOffsetMs||0));
 if(!Number.isFinite(keep)||keep>=target||keep>=c.atMs+full)return null;
 // Reserve maximum ordinary clock catch-up and a frame around the whole
 // remaining original 1x voice. Never push it into another finite cue/edit.
 const end=target+(c.atMs+full-keep)*1.07+17;
 const current=s.scene.shots.filter(sh=>sh.atMs<=keep&&keep<sh.atMs+sh.durationMs);if(!current.length)return null;
 const shotEnd=Math.min(s.scene.durationMs,...current.map(sh=>sh.atMs+sh.durationMs),...s.scene.shots.filter(sh=>sh.atMs>keep).map(sh=>sh.atMs));
 if(end>shotEnd||mixer.cues.some(x=>x!==c&&!(x.loop&&x.bus==='ambience')&&x.atMs<end&&x.atMs+x.durationMs>keep))return null;
 return keep;
}
