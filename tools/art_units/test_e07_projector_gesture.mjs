/** A full opening and its outgoing body/hand match in both real perspectives.
 * Uses shipped skin and IK, not a surrogate animation or an artistic sign-off. */
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.'),j=p=>JSON.parse(fs.readFileSync(path.join(root,p))),src=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("j('art/units/E05.json').shots[sid]",'sid'),H=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64')),T=H.T;
const cfg=j('art/units/E07.json').shots,keys=['P30','P31','P32','P33','P15','P16'];let count=0,minHead=9,maxBeam=0,highest=-9,seam=0;const endpoints={};
for(const key of keys){
 const self=cfg['E07.S01.'+key],h=await H.setup({...self,cast:self.cast.filter(x=>x.role==='timur')}),a=h.actors.timur,first=Number(key.slice(1))>=30;
 for(let f=0;f<=Math.round((first?1.4:2.0)*80);f++){
  const t=f/80;h.present(t);const world=k=>H.world(a.bones[k]),head=world('head'),neck=world('neck_01');head.addScaledVector(head.clone().sub(neck).normalize(),.064);
  const el=world('lowerarm_r'),hand=world('hand_r'),palm=H.palm(a,'r'),pt=new T.Line3(el,hand).closestPointToPoint(head,true,new T.Vector3());
  minHead=Math.min(minHead,pt.distanceTo(head));const p=H.bl(palm);if(first){
   const u=(p[1]+1.482)/5.539,w=1.72*u+.045*(1-u),z=2.61-.64*u,hi=1.03*u+.035*(1-u);assert(u>0&&u<1);
   const area=(p[0]/w)**2+((p[2]-z)/hi)**2;maxBeam=Math.max(maxBeam,area);highest=Math.max(highest,p[2]);
   if(f===112)endpoints[key]=[world('upperarm_r'),el,hand,palm];
  }else if(!f){assert(endpoints.P30);[world('upperarm_r'),el,hand,palm].forEach((v,n)=>{seam=Math.max(seam,v.distanceTo(endpoints.P30[n]));});}
  count++;
 }
}
// Breathing phase resets on a fresh clip. It may change a few millimetres,
// never the sides of the head or the intended destination of the hand.
console.log(JSON.stringify({physicalSamples:count,minForearmAxisToFaceCentreM:+minHead.toFixed(5),maxNormalisedBeamRadiusSquared:+maxBeam.toFixed(5),peakPalmHeightM:highest,maxJoinShiftM:+seam.toFixed(5)},null,1));
assert(minHead>.16);assert(maxBeam<1&&highest>1.64);assert(seam<.017);
