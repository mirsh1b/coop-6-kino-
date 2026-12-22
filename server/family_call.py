"""Private selection of a family-call performance. A valid story answer is not permission
for any other family or another caller; existing save IDs and the public projection do not change.
"""
from .rules import ROLES,StoryError
KIN=('denis','vera','anton','nina','timur','asya')
IDS=tuple(f'E10.S04.P{n:02}'for n in range(1,7))
def witnessed(world):
 flags=world.get('flags',{});actors=world.get('actors',{});status=world.get('status',{});prior=world.get('visited',[])
 if 'E10.S04' in prior:prior=prior[:prior.index('E10.S04')]
 if 'E10.S03' not in prior:return None
 for r in ROLES:
  who=actors.get(r)
  if status.get(r)not in ('healthy','wounded','dead'):return None
  if status[r]=='dead':
   if who not in ('timur','asya','lida')or status.get(who)!='healthy':return None
  elif who!=r:return None
 if actors['denis']==actors['vera'] or all(status[r]=='dead' for r in ROLES):return None
 family=next((k for k in KIN if status.get(k)=='dead'),'home')
 if flags.get('family')!=family:return None
 pair={r:flags.get('E10.C03.'+r) for r in ROLES}
 if any(pair[r]not in tuple(r[0].upper()+str(i) for i in range(1,5))for r in ROLES):return None
 hist=world.get('history',{}).get('E10.C03')
 if hist is not None:
  if not isinstance(hist,dict) or hist.get('scene')!='E10.S03' or hist.get('answers')!=pair:return None
  if 'actors'in hist and hist['actors']!=actors:return None
 offers=[r for r in ROLES if pair[r][-1]in '12'];caller='staff'
 if len(offers)==1:caller=offers[0]
 elif len(offers)==2:
  caller='vera' if status['denis']=='dead' or (status['vera']!='dead' and flags.get('clearance')=='vera')else'denis'
 if flags.get('caller')!=caller:return None
 return family,caller,actors,status

def choose(base,shot,world):
 if shot not in IDS or base.get('familyCallCut')!='home_denis':raise StoryError('invalid family call cut')
 context=witnessed(world)
 if context is None:return None
 kin,caller,actors,status=context
 if kin=='home' and caller=='denis' and all(actors[r]==r and status[r]=='healthy'for r in ROLES):return base
 table=base.get('callTakes',{})
 if not isinstance(table,dict):raise StoryError('invalid family performance map')
 n=IDS.index(shot)+1
 if n in (3,4):wanted='family/'+kin
 elif caller=='staff':wanted='room/staff'
 else:
  who=actors[caller];place='remote'if status.get(who)=='wounded'else'field';wanted='room/'+place+'/'+caller+'/'+who
 row=table.get(wanted)
 if row is None:return None
 if not isinstance(row,dict)or not {'model','set','setup','cast','clip'}<=set(row) or set(row)-{'model','set','setup','cast','clip','dressing'}:raise StoryError('invalid family performance')
 if n in (3,4):
  if row['model']!=f'assets/visual/e10_family_{kin}.glb' or row['clip']!=f'assets/visual/clips/e10_family_{kin}_{n:02}.json' or row['cast']:raise StoryError('invalid family insert')
 else:
  tag=wanted.replace('/','_')
  view='denis' if n in (1,5) else 'vera'
  own_ward=wanted==f'room/remote/{view}/{view}'
  expected_model='assets/visual/e10_call_ward_outpost.glb' if own_ward else 'assets/visual/e10_competition_hall.glb'
  expected_dressing=None if own_ward else {'model':'assets/visual/e10_call_duty_neutral.glb'}
  if row['model']!=expected_model or row['clip']!=f'assets/visual/clips/e10_call_{tag}_{n:02}.json' or row.get('dressing')!=expected_dressing:raise StoryError('invalid duty performance')
 return row
