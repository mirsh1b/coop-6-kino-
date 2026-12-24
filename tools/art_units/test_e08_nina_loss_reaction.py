"""Finite conditional visual proof; no full cinematic or audible certification."""
import hashlib, json, struct, unittest
from pathlib import Path
from e08_nina_loss_reaction import NAMES,CLIPS,KIT
from e04_reels import at
ROOT=Path(__file__).resolve().parents[2]
def j(f):return json.loads((ROOT/f).read_bytes())
def firstlast(x):
 if isinstance(x,dict):return {k:firstlast(v) for k,v in x.items()}
 if isinstance(x,list) and x and isinstance(x[0],list):return [x[0],x[-1]]
 return x
class LossReaction(unittest.TestCase):
 def test_new_nodes_only_for_the_existing_legal_middle_loss(self):
  raw=(ROOT/KIT).read_bytes();n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);nodes={n['name']:n for n in g['nodes']}
  self.assertEqual(len(NAMES),7)
  for n in NAMES:
   self.assertEqual(nodes[n]['extras'],{'stageGrantOnly':True})
   m=g['meshes'][nodes[n]['mesh']]['primitives'][0];self.assertEqual(g['materials'][m['material']]['alphaMode'],'BLEND')
  c=j('art/catalog.json')['shots'];victim=None
  for r in 'mkrv':
   row=c['E08.T01.'+r.upper()];loss=None
   for mode,p in row['performances'].items():
    raw=j(p['clip']);new=set(raw['props'])&set(NAMES)
    if mode=='Nloss_Tpre':
     self.assertEqual(new,set(NAMES));loss=raw
     for name in NAMES:
      tr=raw['props'][name]
      self.assertEqual(tr['visible'][0],[45,0]);self.assertEqual(tr['visible'][-1],[90,0])
      self.assertEqual(tr['visible'][-2][1],0);self.assertLess(tr['visible'][-2][0],56)
    else:self.assertFalse(new)
   self.assertIsNotNone(loss)
   self.assertEqual(loss['clock'],'take');self.assertEqual(loss['duration'],135)
   for mode in ('Nloss_Tsafe','Nloss_Twound','Nloss_Tloss'):
    after=j(row['performances'][mode]['clip'])
    for who in ('denis','vera','asya'):
     for track in ('root','neck','spine','drop','elevation'):
      self.assertEqual(loss['actors'][who][track][-1][1:],after['actors'][who][track][0][1:],(r,mode,who,track))
     for side in ('r','l'):
      self.assertEqual(loss['actors'][who]['feet'][side][-1][1:],after['actors'][who]['feet'][side][0][1:],(r,mode,who,side))
   if victim is None:victim=loss['actors']['nina']
   self.assertEqual(victim,loss['actors']['nina'])
 def test_ordinary_issue_and_cross_seat_denial_for_all_camera_owners(self):
  import sys
  sys.path.insert(0,str(ROOT))
  from tools.qa.checkpoint_preflight import _prefix
  from server.campaign import Campaign
  from server.media import MediaAccess
  campaign=Campaign.from_disk(ROOT);media=MediaAccess(ROOT/'assets')
  a=j('story/tests/routes/a.json');d=j('story/tests/routes/d.json')
  own={**d,'E08.C01':{'denis':'D2','vera':'V2'}}
  wound={**own,'E08.C02':{'denis':'D3','vera':'V1'}}
  for recipe,expected,cameras in [(d,'Nloss_Tpre','MR'),(own,'Nloss_Tpre','KV'),(a,'Nsafe_Tpre','MR'),(wound,'Nwound_Tpre','KV')]:
   world,*_=_prefix(campaign,recipe,'E08.S03',extended_cut=True)
   for i,(seat,other) in enumerate([('denis','vera'),('vera','denis')]):
    media.begin(seat,('E08.S03',expected,cameras,seat))
    rows=campaign.project('E08.S03',seat,world,{},lambda p:media.issue(seat,p),lambda p:media.cache_key(seat,p))
    shot=next(q for q in rows['shots'] if q.get('kind')=='stage')
    self.assertEqual(shot['id'],'E08.T01.'+cameras[i]);self.assertEqual(shot['variant'],expected)
    key=shot['visual']['clipUrl'].split('/')[-1];clip=media.resolve(seat,key)
    self.assertTrue(clip);self.assertIsNone(media.resolve(other,key))
    props=json.loads(clip.read_bytes())['props']
    self.assertEqual(set(props)&set(NAMES),set(NAMES) if expected=='Nloss_Tpre' else set())
    # Existing shared audible scene is still the ordinary 45-second part of
    # the original continuous take. Its visual addition requests no new sound.
    self.assertEqual(rows['durationMs'],45000)
 def test_cues_and_plot_are_preexisting(self):
  # Authored chapter bytes are unchanged by asset-only edit.
  self.assertEqual(hashlib.sha256((ROOT/'story/episodes/E08.json').read_bytes()).hexdigest(),STORY)
STORY='3daff0881a224474909e6e3a538b79661e9bf2a0880a0062f372adaf4a0e2516'
if __name__=='__main__':unittest.main()
