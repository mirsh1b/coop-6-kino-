import assert from 'node:assert/strict';
import {setup, world, palm, round} from './e05_transfer_metric_helpers.mjs';

// Each ticket is reloaded independently.  Test the dressed bones, not just the
// authored pole or its mathematical target. Straight wrist is zero degrees.
const specs=[
  ['vera','l',19,43, [12,12.25]],
  ['vera','l',16,72, [0,13.50,13.75,14]],
  ['archivist','r',17,39, [5.75,5.9,6.0]],
];
const summaries=[],endpoints={};let samples=0;
for(let n=1;n<=6;n++){
  const i=Math.floor((n-1)/2),[role,side,end,limit,witness]=specs[i];
  const h=await setup('E05.S04.P0'+n),actor=h.actors[role],b=actor.bones;
  const points=[...new Set([...Array.from({length:24*end+1},(_,x)=>x/24),...witness])];
  let max=0,card=0;const anchor={};
  for(const t of points){
    h.present(t);samples++;
    const p=(s)=>world(b[s+'_'+side]),sh=p('upperarm'),el=p('lowerarm'),hand=p('hand'),fingers=p('middle_01');
    const angle=hand.clone().sub(el).angleTo(fingers.clone().sub(hand))*180/Math.PI;
    assert.ok(angle<limit, `P0${n} ${role} ${side} @${t}: folded wrist ${angle}°`);
    max=Math.max(max,angle);if(witness.includes(t))anchor[t]=round(angle);
    // The operator does not let go of the card to improve the wrist angle.
    if(i===0&&t>=4)card=Math.max(card,palm(actor,side).distanceTo(h.pt('transfer_card_blank',-.072,.038,-.003)));
    // During the later free-hand turn the passing clerk's elbow must not fold
    // nearly back against its upper arm or rise beside the head.
    if(i===2&&t>=5.38&&t<=6.5){
      const bend=el.clone().sub(sh).angleTo(hand.clone().sub(el))*180/Math.PI;
      assert.ok(bend<142 && el.y<sh.y,`P0${n} clerk elbow @${t}: ${bend}°`);
    }
    if(t===0||t===end)endpoints[n+':'+t]=[sh,el,hand,palm(actor,side)];
  }
  assert.ok(card<.004,`P0${n} card contact drift ${card}m`);
  if(n%2===0)for(const t of [0,end])for(const [k,p] of endpoints[n+':'+t].entries())
    assert.ok(p.distanceTo(endpoints[(n-1)+':'+t][k])<1e-8,'views no longer share one performance');
  summaries.push({n,role,side,maxDegrees:round(max),cardMetres:round(card),witness:anchor});
}
// The incoming and outgoing cuts use their actual independent dressed clocks.
// Their breathing phases differ, but the arm must not return to its old flip.
for(const [a,b] of [[1,3],[2,4]])for(const [k,p] of endpoints[a+':19'].entries()){
  const distance=p.distanceTo(endpoints[b+':0'][k]);assert.ok(distance<.025,`P0${a}→P0${b} bone ${k} jump ${distance}m`);
}
console.log(JSON.stringify({samples,shots:summaries}));
