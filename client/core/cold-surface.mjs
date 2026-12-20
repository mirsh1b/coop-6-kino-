// Equality is local only: no URL, private payload or projection is exposed in
// diagnostics. Full responses recreate objects, so identity alone is insufficient.
const scopes=new WeakMap();
export function coldScope(s){
 const sc=s?.scene,me=s?.self;if(!sc||!Array.isArray(sc.shots)||!sc.shots.length||!s.sceneTag||!me?.role||!me?.character)return null;
 let contents=scopes.get(sc);if(!contents){contents=JSON.stringify(sc);scopes.set(sc,contents);}
 return JSON.stringify([s.sceneRev,s.sceneTag,me.role,me.character,contents]);
}
export function coldEntry(s){return !!(s?.phase==='loading'&&s.elapsedMs===0&&!s.self?.recovery);}
