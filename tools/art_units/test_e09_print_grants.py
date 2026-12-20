"""Short native role-grant smoke for civilian printworks openings, not a screening."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from server.campaign import Campaign
from server.rules import initial_world
from server.media import MediaAccess

def main(root=ROOT):
 c=Campaign.from_disk(Path(root));m=MediaAccess(Path(root)/'assets');checks=0
 for state in ('healthy','wounded','dead'):
  world=initial_world();world['status']['timur']=state
  for role,other,suffix in [('denis','vera','P01'),('vera','denis','P02')]:
   m.begin(role,('E09',role,state));v=c.project('E09.S01',role,world,{},lambda p:m.issue(role,p),lambda p:m.cache_key(role,p));ss=[x for x in v['shots'] if x['atMs']==0];assert len(ss)==1 and ss[0]['id'].endswith(suffix) and ss[0]['durationMs']==10000
   shot=ss[0]['visual'];assert shot['set']=='print_canopy' and {a['role']:a['uniformTier'] for a in shot['cast'] if a['role'] in ['denis','vera']}=={'denis':'elite','vera':'elite'}
   for url,name in [(shot['modelUrl'],'e09_printworks.glb'),(shot['dressing']['modelUrl'],f'e09_print_{role}.glb'),(shot['clipUrl'],f'e09_print_{role}_01.json')]:
    own=m.resolve(role,url.rsplit('/',1)[1]);assert own and Path(own).name==name and Path(own).stat().st_size>100;assert m.resolve(other,url.rsplit('/',1)[1]) is None
   checks+=1
 print(str(checks)+' actual current role projections; each role alone receives its own physical clue, lens and authorized rank')
if __name__=='__main__':main()
