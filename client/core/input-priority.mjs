// Scheduling only for a fully witnessed, already frozen software-rendered
// decision. No clock changes, synthetic frames, inputs, ACKs or auto-submission.
export class ChoiceInputPriority{
 constructor(){this.clear();}
 clear(){this.beatAt=null;this.slowUntil=0;this.quietUntil=0;}
 beat(t){if(this.beatAt!==null&&t-this.beatAt>180){
   this.slowUntil=t+3000;this.quietUntil=Math.max(this.quietUntil,t+360);
  }this.beatAt=t;}
 submitted(begin,end){if(end-begin>120)this.slowUntil=end+3000;
  if(end<this.slowUntil)this.quietUntil=Math.max(this.quietUntil,end+360);}
 gesture(t){if(t<this.slowUntil)this.quietUntil=Math.max(this.quietUntil,t+900);}
 defer(t){return t<this.slowUntil&&t<this.quietUntil;}
}
