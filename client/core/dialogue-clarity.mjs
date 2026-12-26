// Two minimum-phase biquads, no look-ahead, compression, time stretching or added reverberation.
// A narrow low-mid cut reduces masking on small speakers; retain bass and sibilants.
// Radio is already band-limited at mastering, so use a gentler presence lift there.
export const DIALOGUE_EQ=Object.freeze({speech:[[340,.82,-1.7],[2350,.85,2.4]],radio:[[450,.85,-1.1],[2070,.88,1.55]]});
export function connectDialogueBus(context,gain,destination,bus){
  let tail=gain;
  if(DIALOGUE_EQ[bus]&&typeof context.createBiquadFilter==='function')for(const [hz,q,db] of DIALOGUE_EQ[bus]){
    const filter=context.createBiquadFilter();filter.type='peaking';filter.frequency.value=hz;filter.Q.value=q;filter.gain.value=db;
    tail.connect(filter);tail=filter;
  }
  tail.connect(destination);
}
// A scalar comes only with the permitted recording. Share fixed nodes for equal
// trims; bounded to 51 settings per bus, with no decoded PCM scans in the player.
export function dialogueInput(mixer,cue,bus){
  const send=mixer.sends[bus],db=cue?.dialogueTrimDb;
  if(!DIALOGUE_EQ[bus]||!Number.isFinite(db)||!db)return send;
  const tenths=Math.max(-25,Math.min(25,Math.round(db*10))),key=bus+':'+tenths;
  if(!tenths)return send;
  const trims=mixer.dialogueTrims??=new Map();
  if(!trims.has(key)){const node=mixer.context.createGain();node.gain.value=10**(tenths/200);node.connect(send);trims.set(key,node);}
  return trims.get(key);
}
