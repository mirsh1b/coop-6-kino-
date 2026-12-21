"""The two extra archive shots must have exactly the same host scope as the genuine first one.
Exercise the projector directly before and after the additional shipped media are registered.
"""
import json,unittest
from pathlib import Path
from server.campaign import Campaign
from server.rules import initial_world,StoryError
ROOT=Path(__file__).resolve().parents[2]
class Scope(unittest.TestCase):
 def test_role_source_and_saved_history(self):
  c=Campaign.from_disk(ROOT)
  for i,tag in enumerate(('cell','lens','correction')):
   for off,seat in enumerate(('denis','vera')):
    sid=f'E10.S02.P{7+i*2+off:02}';d=f'D{i+1}';a={'cols':10,'rows':12,'fps':12,'frames':120}
    art={'visibility':seat,'node':'contest_screen','photo':f'assets/visual/portraits/e10_{tag}_{seat[0]}.webp','atlas':a}
    w=initial_world();w['visited']=['E01.S03','E01.S04','E10.S02'];w['flags'].update({'zolo.clip':tag,'E01.C02.denis':d})
    def screen(w,q=art,shot=sid):return c._portraits({'portraits':[q]},seat,w,{},lambda p:p,None,'E10.S02',shot)
    self.assertEqual(len(screen(w)),1);w['history']['E01.C02']={'scene':'E01.S03','answers':{'denis':d,'vera':'V2'}};self.assertEqual(screen(w),screen(json.loads(json.dumps(w))))
    for key,val in [('scene','E09.S03'),('answers',{'denis':'D0'}),('answers',{})]:
     alt=json.loads(json.dumps(w));alt['history']['E01.C02'][key]=val;self.assertFalse(screen(alt))
    for visited in ([],['E10.S02','E01.S04']):self.assertFalse(screen({**w,'visited':visited}))
    for k,val in [('E01.C02.denis',None),('zolo.clip','unrelated')]:self.assertFalse(screen({**w,'flags':{**w['flags'],k:val}}))
    for changed in [{**art,'photo':art['photo'].replace(seat[0]+'.webp',('v'if seat=='denis'else'd')+'.webp')},{**art,'atlas':{**a,'frames':118}},{**art,'node':'other_screen'}]:
     with self.assertRaises(StoryError):screen(w,changed)
    with self.assertRaises(StoryError):screen(w,shot='E10.S02.P14')
if __name__=='__main__':unittest.main()
