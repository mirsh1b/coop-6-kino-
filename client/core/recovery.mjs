// A disconnected viewer may be behind a paused, authoritative world. Replay
// only the not-yet-presented interval at 1x; the other viewer remains still.
// This object never changes story state and never manufactures a presented ACK.
export class CatchUp {
  constructor(){this.clear();}
  clear(){this.rev=null;this.scope=null;this.lo=0;this.hi=0;this.base=0;this.at=0;this.moving=false;}
  get active(){return this.rev!==null;}
  position(now){return Math.min(this.hi,this.base+(this.moving?Math.max(0,now-this.at):0));}
  sync(recovery,rev,lastShown,now,scope=null){
    scope=scope??null;
    if(!recovery||recovery.sceneRev!==rev||!Number.isFinite(recovery.fromMs)||!Number.isFinite(recovery.toMs)||recovery.toMs<recovery.fromMs){this.clear();return false;}
    // A grant can be withdrawn and restored entirely between two expensive
    // compositor beats. Cancel at snapshot receipt, not at the next draw;
    // a later grant starts only at a real play(true) opportunity, at 1x.
    if(this.moving&&recovery.ready!==true)this.play(false,now);
    const lo=Math.max(0,recovery.fromMs),hi=Math.max(lo,recovery.toMs);
    // A restarted host may keep the same numeric revision and parked endpoint
    // but issue a different private projection. Only a cursor or receipt from
    // this exact grant can carry progress into it.
    const sameGrant=this.rev===rev&&this.scope===scope;
    if(!sameGrant||this.hi!==hi){const previous=sameGrant?this.position(now):lo;
      const witnessed=lastShown?.rev===rev&&(lastShown.scope??null)===scope&&Number.isFinite(lastShown.ms)?lastShown.ms:lo;
      this.rev=rev;this.scope=scope;this.lo=lo;this.hi=hi;this.base=Math.min(hi,Math.max(lo,previous,witnessed));this.at=now;this.moving=false;
    }return true;
  }
  // A real frame can be submitted before the hold response and witnessed on
  // its next compositor beat, after sync() took the old cursor. Do not draw
  // behind that now-proven frame. Never issue an ACK or skip the unseen suffix.
  witnessed(mark,scope,now){
    if(!this.active||this.scope!==(scope??null)||mark?.rev!==this.rev||(mark.scope??null)!==this.scope||!Number.isFinite(mark.ms))return;
    const floor=Math.min(this.hi,mark.ms);if(floor>this.position(now)){this.base=floor;this.at=now;}
  }
  play(allowed,now){if(!this.active)return 0;const pos=this.position(now);const run=!!allowed&&pos<this.hi;if(run!==this.moving){this.base=pos;this.at=now;this.moving=run;}return pos;}
}
