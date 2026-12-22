import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {validateStageTicket} from '../../assets/visual/stage.mjs';
import {readClip} from '../../assets/visual/motion.mjs';

const root=new URL('../../',import.meta.url),visual=new URL('assets/visual/',root);
const script=fs.readFileSync(new URL('stage.mjs',visual),'utf8').replace(/(['"])\.\//g,'$1'+visual.href)
 +'\nexport {paperAndProps};';
const {paperAndProps}=await import('data:text/javascript;base64,'+Buffer.from(script).toString('base64'));

test('actual HH production tickets load via the unchanged object-only gate, and never create a second sheet',()=>{
 const rows=JSON.parse(execFileSync(process.env.PYTHON||'python3',['-B','-c',`
import json
from pathlib import Path
from tools.qa.checkpoint_preflight import _prefix
from server.campaign import Campaign
root=Path('.')
c=Campaign.from_disk(root)
base=json.loads((root/'tools/qa/scene_recipes/r7prhh.json').read_bytes())
pair=lambda d,v:{'denis':d,'vera':v}
final={'A':(('D2','V1'),('D2','V1')),'B':(('D1','V1'),('D2','V2')),
       'C':(('D1','V1'),('D1','V1')),'D':(('D1','V1'),('D1','V3'))}
proof=[]
for e,(record,vote) in final.items():
 route={**base,'E10.C02':pair(*record),'E10.C04':pair(*vote)}
 for old in (False,True):
  w,_,elapsed=_prefix(c,route,'E10.S07',extended_cut=old)
  assert elapsed==(2652000 if old else 2352000)
  for role in ('denis','vera'):
   o=c.project('E10.S07',role,w,{},lambda p:p)
   shot,=o['shots']
   assert shot['id']=='E10.PR.HH'+e and shot['durationMs']==20000
   proof.append(dict(o=shot['visual'],role=role))
  assert c.transition('E10.S07',w,{})=='E10.S08'
print(json.dumps(proof))
`],{cwd:fileURLToPath(root),encoding:'utf8'}));
 assert.equal(rows.length,16);
 for(const {o:d,role} of rows){
  assert.equal(d.role,role);assert.equal(d.setup,'measured');assert.deepEqual(d.cast,[]);
  assert.doesNotThrow(()=>validateStageTicket(d));
  assert.throws(()=>validateStageTicket({...d,setup:'return-printer'}),/геометрия/);
  assert.throws(()=>validateStageTicket({...d,clipUrl:''}),/геометрия/);
  assert.throws(()=>validateStageTicket({...d,modelUrl:''}),/геометрия/);
  const clip=readClip(JSON.parse(fs.readFileSync(new URL(d.clipUrl,root))),()=>null);
  assert.equal(clip.duration,20);assert.equal(clip.actors.size,0);assert.ok(clip.props.has('sheet'));
  const world={n:{},paper:{visible:true}};
  for(const t of [0,.32,7.8,19.9]){paperAndProps(world,d,t,t);assert.equal(world.paper.visible,false);}
 }
 // The original procedural behavior remains unchanged for OTHER measured office shots.
 const outside={...rows[0].o,shotId:'E01.S01.P01'};
 const fake={n:{},paper:{visible:false,position:{copy(){}},quaternion:{copy(){}}}};
 paperAndProps(fake,outside,8,8);
 assert.equal(fake.paper.visible,true);
});
