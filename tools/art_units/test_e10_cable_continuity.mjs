// Prove E10 branch-cut continuity on the real dressed GLB and prop evaluator.
// No framebuffer or listening. Optional prior assets directory enables exact A/B.
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
const root=path.resolve(process.argv[2]||'.'), baseline=process.argv[3]||null;
const source=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8')
  .replace("j('art/units/E05.json').shots[sid]",'sid');
const {setup,readClip,curve,applyProps,T,B}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
const art=JSON.parse(fs.readFileSync(path.join(root,'art/units/E10.json'))).shots;
const rows=Object.entries(art).filter(([id])=>/^E10\.S04\.P\d+$/.test(id))
  .flatMap(([id,rec])=>Object.entries(rec.callTakes||{}).map(([k,r])=>[id,k,r]))
  .filter(([id,k,r])=>r.clip.includes('e10_call_room_')&&(r.clip.includes('_denis_')||r.clip.includes('e10_call_room_staff_')));
const results=[];let changes=0, angleMarks=0, oldVisibleBreaks=0, newOnMarks=0, frames=0,worstOld=0,worstChanged=0;
for(const [id,key,row] of rows){
  const h=await setup(row), tSpan=h.raw.duration;
  const old=baseline?JSON.parse(fs.readFileSync(path.join(baseline,path.basename(row.clip)))):null;
  const oldc=old?readClip(old,curve):null;
  const norm=old?structuredClone(h.raw):null;
  const wraps=[];
  for(let n=0;n<16;n++){
    const name='call_cable_'+n, tr=h.raw.props[name]?.transform;
    if(!tr)continue;
    for(let i=1;i<tr.length;i++)assert.ok(Math.abs(tr[i][6]-tr[i-1][6])<=180, `excessive yaw between ${id} ${key} ${name} frames`);
    if(old){
      const o=old.props[name].transform;
      assert.equal(o.length,tr.length);
      for(let i=0;i<tr.length;i++){
        const turn=(tr[i][6]-o[i][6])/360;
        assert.ok(Math.abs(turn-Math.round(turn))<1e-8,'same keyed physical cylinder orientation');
        norm.props[name].transform[i][6]=o[i][6];
        if(Math.round(turn))changes++;
        if(i&&Math.abs(o[i][6]-o[i-1][6])>180)wraps.push([n,o[i-1][0],o[i][0]]);
      }
    }
  }
  if(!h.raw.props.call_cable_0)continue;
  if(norm)assert.deepEqual(norm,old,'only full revolutions in cable yaw representation may change');
  const gaps=(n)=>{
    const a=h.obj('call_cable_'+n),b=h.obj('call_cable_'+(n+1));
    if(!a.visible||!b.visible)return null;
    return h.pt(a.name,0,0,1).distanceTo(h.pt(b.name));
  };
  let before=0,after=0,visible=0;
  if(old){
    for(const [n,at,end] of wraps){
      angleMarks++;
      if(n===15)continue;
      for(let i=0;i<=12;i++){
        const t=at+(end-at)*i/12;
        applyProps(h.ctx,oldc,t,T,B);h.scene.updateMatrixWorld(true);
        const a=gaps(n);if(a===null)continue;visible++;
        applyProps(h.ctx,h.c,t,T,B);h.scene.updateMatrixWorld(true);
        const b=gaps(n);assert.notEqual(b,null);
        assert.ok(b<.012, `visible repaired seam ${id} ${key} ${n} ${t}: ${b}`);
        if(a>.012)oldVisibleBreaks++;
        if(b>.012)newOnMarks++;
        before=Math.max(before,a);after=Math.max(after,b);
      }
    }
    worstOld=Math.max(worstOld,before);worstChanged=Math.max(worstChanged,after);
  }else{
    for(let i=0;i<=Math.ceil(24*tSpan);i++){
      const t=Math.min(tSpan,i/24);
      applyProps(h.ctx,h.c,t,T,B);h.scene.updateMatrixWorld(true);
      for(let n=0;n<15;n++){
        const g=gaps(n);if(g===null)continue;
        visible++;after=Math.max(after,g);
        assert.ok(g<.016,`visible cord seam too wide ${id} ${key} ${n} ${t}: ${g}`);
      }
    }
  }
  if(visible){frames+=visible;results.push({id,key,before,after,visible});}
}
assert.ok(results.length>0&&frames>0);
if(baseline)assert.ok(changes>0&&oldVisibleBreaks>0&&!newOnMarks);
console.log(JSON.stringify({takes:results.length,angleMarks,changes,oldVisibleBreaks,newOnMarks,frames,worstOld,worstChanged,results}));
