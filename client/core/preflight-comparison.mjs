// QA-only observation. This code cannot submit, reuse, acknowledge or reveal a frame.
// A restored cursor isn't proof someone saw the current physical surface.
const names=['pfProbeChecks','pfProbeSameSurface','pfProbeNearMs','pfProbeExactMs','pfProbeConfirmed'];
export class PreflightComparison {
 constructor(){this.count=Object.fromEntries(names.map(k=>[k,0]));this.samples=new WeakMap();}
 queued(receipt,shown,last){if(receipt&&last&&shown?.kind==='stage'&&shown.seq===last.seq)this.samples.set(receipt,last);}
 check(p,pos,s,receipt,visible){
  if(!Number.isFinite(pos)||pos<=0||!s?.sceneTag||!visible)return;
  const n=this.count,inc=k=>n[k]=Math.min(1e7,n[k]+1);inc('pfProbeChecks');
  const a=p.lastSubmitted,c=p.canvas;if(!a||p.problem||p.pendingKey||p.current!==a.shot||p.pick(pos)!==a.shot||a.shot?.kind!=='stage'||a.speaker!==null||a.mouth!==0||!c||c.hidden||c.isConnected===false||a.w!==(c.clientWidth||c.width)||a.h!==(c.clientHeight||c.height)||a.bw!==c.width||a.bh!==c.height||a.dpr!==(globalThis.devicePixelRatio||1)||!p.stage?.canRetainFrame?.())return;
  inc('pfProbeSameSurface');if(Math.abs(a.time-pos)<=1)inc('pfProbeNearMs');if(a.time!==pos)return;inc('pfProbeExactMs');
  if(receipt?.rev===s.sceneRev&&receipt.scope===s.sceneTag&&receipt.ms===Math.round(pos)&&this.samples.get(receipt)===a)inc('pfProbeConfirmed');
 }
 snapshot(){return {...this.count};}
}
