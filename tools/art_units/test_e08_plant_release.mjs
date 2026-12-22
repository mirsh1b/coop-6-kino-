import {opposingPadGap} from './e08_paper_pads.mjs';
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {armPair} from './rig_pose_metrics.mjs';
// Authored near-neighbor handover. Use actual project GLBs and existing pose
// evaluator, no browser/film acceptance. Optional second path: prior cut CLIPs.
const root=path.resolve(process.argv[2]||'.'), before=process.argv[3]||null;
const s=fs.readFileSync(path.join(root,'tools/art_units/e05_transfer_metric_helpers.mjs'),'utf8').replace("j('art/units/E05.json').shots[sid]",'sid');
const H=await import('data:text/javascript;base64,'+Buffer.from(s).toString('base64'));
const catalog=JSON.parse(fs.readFileSync(path.join(root,'art/catalog.json'))).shots;
const stats=[];
for(const [mode,branch] of [['Nsafe_Tpre','safe'],['Nwound_Tpre','wound'],['Nloss_Tpre','loss']]){
  for(const cam of 'MRKV'){
    const id='E08.T01.'+cam, u=catalog[id], cfg={...u,...u.performances[mode]}, h=await H.setup(cfg);
    const old=before?await H.setup({...cfg,clip:path.relative(root,path.join(before,path.basename(cfg.clip)))}):null;
    const modified={asya:['l'],...(branch==='safe'?{nina:['l','r']}:branch==='wound'?{nina:['l']}:{})};
    if(old){
      const norm=structuredClone(h.raw);
      for(const [role,sides] of Object.entries(modified))for(const side of sides){
        const src=old.raw.actors[role].hands[side];
        if(!src)delete norm.actors[role].hands[side];else norm.actors[role].hands[side]=src;
      }
      assert.deepEqual(norm,old.raw,'only the listed arm tracks may change');
      for(const [role,sides] of Object.entries(modified))for(const side of sides){
        const a=h.raw.actors[role].hands[side],b=old.raw.actors[role].hands[side];
        if(!b){assert.equal(a.keys[0].at(-1),0);assert.equal(a.keys.at(-1).at(-1),0);continue;}
        const tEnd=branch==='wound'?58.6:60.85;
        for(const k of ['keys','grip'])assert.deepEqual(a[k].filter(r=>r[0]<57.6||r[0]>tEnd),b[k].filter(r=>r[0]<57.6||r[0]>tEnd));
      }
    }
    const marks=branch==='safe'?[['nina','l',58.2],['nina','r',58.2],['asya','l',60.0]]:
      branch==='wound'?[['nina','l',58.2],['asya','l',60.0]]:[['asya','l',60.0]];
    function read(ctx,role,side,t){
      ctx.present(t);
      const rc=ctx.actors[role],x=armPair(rc)[side==='l'?'left':'right'];
      const q=rc.bones['hand_'+side].getWorldQuaternion(new H.T.Quaternion());
      return {x,q};
    }
    let frames=0,worstGrip=0,exactContact=0;
    for(const [role,side,t0] of marks){
      let last=null,lold=null,maximum=0,oldMax=0,rotation=0,oldRotation=0,exact=0,oldExact=0,min=180;
      for(let i=-18;i<=18;i++){
        const t=t0+i/60, f=read(h,role,side,t),b=old?read(old,role,side,t):null;frames++;
        if(last){
          const j=f.x.wrist.distanceTo(last.x.wrist), o= f.q.angleTo(last.q)*180/Math.PI;
          maximum=Math.max(maximum,j);rotation=Math.max(rotation,o);
          if(i===0)exact=j;
        }
        if(lold&&b){
          const j=b.x.wrist.distanceTo(lold.x.wrist);
          oldMax=Math.max(oldMax,j);oldRotation=Math.max(oldRotation,b.q.angleTo(lold.q)*180/Math.PI);
          if(i===0)oldExact=j;
        }
        assert.ok(f.x.wristFlex<68);min=Math.min(min,f.x.elbowOpen);last=f;lold=b;
      }
      assert.ok(maximum<.035&&rotation<7.5&&min>=70,JSON.stringify({id,branch,role,side,maximum,rotation,min}));
      assert.ok(exact<.019,JSON.stringify({id,branch,role,side,exact,oldExact}));
      if(old)assert.ok(oldExact>.038&&exact<oldExact*.35,JSON.stringify({id,branch,role,side,exact,oldExact}));
      stats.push({id,branch,role,side,maximum,oldMax,rotation,oldRotation,exact,oldExact,min,frames});
    }
    if(branch!=='loss')for(let i=0;i<31;i++){
      const t=56.62+i*.03125;
      h.present(t);
      const p=h.pt('night_nina_page',.061,-.028,-.004);
      const edge=h.c.props.get('night_nina_page')?.courtEdge;
      worstGrip=Math.max(worstGrip,edge?opposingPadGap(h,'adultb',H):H.palm(h.actors.adultb,'r').distanceTo(p));
      if(old && t<57.599){
        old.present(t);
        const a=H.palm(h.actors.nina,'l'), b=H.palm(old.actors.nina,'l');
        if(edge)assert.ok(opposingPadGap(h,'nina',H)<.003,'new opposed pads');else exactContact=Math.max(exactContact,a.distanceTo(b));
      }
    }
    assert.ok(worstGrip<.014&&exactContact<1e-10,JSON.stringify({id,branch,worstGrip,exactContact}));
  }
}
console.log(JSON.stringify(stats));
