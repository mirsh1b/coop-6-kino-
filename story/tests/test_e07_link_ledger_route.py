"""Role grants on the ordinary path and the two lawful recording states.
Keep all right-of-access assertions separate from motion/audio acceptance."""
import json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from server.campaign import Campaign
from server.rules import initial_world
def reach(c,route):
 w=initial_world();sid=c.start;sel=json.loads((ROOT/'story/tests/routes'/f'{route}.json').read_text());time=0
 while sid!='E07.S03':
  w['visited'].append(sid);s=c.scenes[sid];d=s.get('decision');ans={};before=dict(w['actors'])
  if d:
   ans=sel[d['key']];first='vera'if d.get('order')=='veraFirst'else'denis'
   for role in ('denis','vera'):
    pending={first:ans[first]}if d.get('order','parallel')!='parallel' and role!=first else{}
    assert ans[role] in {v['id'] for v in c.options(sid,role,w,pending,lambda p:p)['options']}
  time+=s['durationMs'];next_=c.transition(sid,w,ans)
  if d:w['history'][d['key']]=dict(scene=sid,answers=ans,actors=before,next=next_,atMs=time)
  sid=next_
 return w
class Links(unittest.TestCase):
 def test_both_shared_middle_and_exit_grant_only_allowed_photo(self):
  c=Campaign.from_disk(ROOT);states=set()
  for f in (ROOT/'story/tests/routes').glob('*.json'):
   try:w=reach(c,f.stem)
   except KeyError:continue # auxiliary partial override, not a fully enumerated route
   for role,end,tgt in [('denis',5,'d'),('vera',6,'v')]:
    log=[]
    def grant(path): log.append(path);return path
    shots=c.project('E07.S03',role,w,{},grant)['shots'];mid=next(q for q in shots if q['id']==f'E07.S03.P{end:02}');late=next(q for q in shots if q['id']==f'E07.S03.P{end+2:02}')
    pic=mid['visual']['portraits'];self.assertEqual(len(pic),1);self.assertEqual(pic[0]['node'],'f7_doc_'+tgt);state=w['flags'].get('tape.full');states.add(state)
    name='full'if state else'part'
    wanted='e07_form_'+(name if role=='denis'else'receipt')+'.webp'
    self.assertTrue(pic[0]['photoUrl'].endswith('/'+wanted));self.assertEqual([x.rsplit('/',1)[-1] for x in log if 'e07_form_' in x],[wanted])
    self.assertEqual((mid['atMs'],mid['durationMs'],late['atMs'],late['durationMs']),(23000,16000,39000,14000));self.assertFalse(late['visual'].get('portraits'))
  self.assertEqual(states,{True,False})
if __name__=='__main__':unittest.main()
