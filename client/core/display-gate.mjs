// A local freeze is not proof that the host actually observed the hold. A
// concurrent release, stale response or lost packet must lead to another
// idempotent request; it must never leave the viewer frozen forever.
export function demandDrift(clock,state){return !!(clock?.stalled&&state?.phase==='playing'&&!state.paused&&!state.self?.recovery);}
// Confirm an already submitted frame on its next compositor beat if the real
// image remained visible; an arriving transient badge does not erase it. Do
// not manufacture a terminal timestamp from the host or from a skipped draw.
export function promotePresentation(pending,rev,{hidden=false,covered=false,needsLoad=false,offline=false}={}){
 return pending?.rev===rev&&!hidden&&!covered&&!needsLoad&&!offline?pending:null;
}

// Matching the current scoped receipt only permits retaining the previous pose.
// The caller still checks exact shot, sample, expression, surface and context.
// An opening/preflight witness may retain a paused picture, but it is not the
// in-play receipt owed by a recovering seat. Submit its actual target until the
// ordinary next visible compositor beat creates a real, scoped receipt.
export function mayRetainPose(confirmed,first,rev,scope,time,recovering=false){
 const matches=a=>a?.rev===rev&&(a.scope||null)===(scope||null)&&a.ms===Math.round(time);
 return Number.isFinite(time)&&(matches(confirmed)||!recovering&&matches(first));
}
