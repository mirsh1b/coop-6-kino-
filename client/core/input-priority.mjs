// Scheduling only for a fully witnessed, already frozen software-rendered
// decision. No clock changes, synthetic frames, inputs, ACKs or auto-submission.
// A server-open ballot already passed the two-seat terminal window. This only
// permits a bounded scheduling pause on the local, fully drawn final pose;
// it does not round the original local witness or issue one for the host.
export function witnessedDecisionTail(ack,rev,scope,durationMs){
 return !!scope&&ack?.scope===scope&&ack.rev===rev&&Number.isInteger(durationMs)&&durationMs>0&&Number.isInteger(ack.ms)&&ack.ms>=Math.max(0,durationMs-50)&&ack.ms<=durationMs;
}
export class ChoiceInputPriority{
 constructor(){this.clear();}
 clear(){this.beatAt=null;this.paintedAt=null;this.slowUntil=0;this.quietUntil=0;}
 beat(t){if(this.beatAt!==null&&t-this.beatAt>180){
   this.slowUntil=t+3000;this.quietUntil=Math.max(this.quietUntil,t+360);
  }this.beatAt=t;}
 submitted(begin,end){this.paintedAt=end;if(end-begin>120)this.slowUntil=end+3000;
  if(end<this.slowUntil)this.quietUntil=Math.max(this.quietUntil,end+360);}
 gesture(t){if(t<this.slowUntil)this.quietUntil=Math.max(this.quietUntil,t+900);}
 // Several slow beats (or pointer events) must not extend the same pause
 // forever. A due idle is a real new draw, never a new story-time receipt.
 defer(t){return t<this.slowUntil&&t<this.quietUntil&&(this.paintedAt===null||t-this.paintedAt<1000);}
}
