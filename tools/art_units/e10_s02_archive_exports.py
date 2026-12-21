"""Register a real branch on the same diegetic monitor only after both source atlases exist.
This never substitutes an icon, a private card, or a cell still for the other public source.
"""
from pathlib import Path
from hashlib import sha256
from copy import deepcopy
from PIL import Image,ImageStat
from e10_competition_hall import V,ROOT,tools
from e10_s02_cell_monitor import niche
from e09_print_set import painted,face
from e02_street_reels import load
from merge_unit import write as merge
OFF={'lens':9,'correction':11}
def check(path):
 with Image.open(path)as im:
  if im.format!='WEBP' or im.size!=(3200,2160):raise ValueError('expected 10 by 12 high source frames')
  rgb=im.convert('RGB');frames=[];dynamic=[];prior=None
  for n in range(120):
   x,y=n%10*320,n//10*180;tile=rgb.crop((x,y,x+320,y+180));raw=tile.tobytes();frames.append(sha256(raw).digest())
   if prior is not None:dynamic.append(sum(abs(a-b)for a,b in zip(prior,tile.resize((20,12)).tobytes())))
   prior=tile.resize((20,12)).tobytes()
  if len(set(frames))<110 or sum(d>90 for d in dynamic)<45:raise ValueError('not enough distinct imagery or motion')
  return len(set(frames)),sum(d>90 for d in dynamic),sha256(path.read_bytes()).hexdigest()
def create(root=ROOT,tag=None,activate=False):
 if tag not in OFF:raise ValueError('unsupported archival source')
 root=Path(root);src=load(root/'art/units/E10.json')['shots'];g={};hashes=[]
 # The shared physical niche is public equipment, not another outcome's recording.
 # Give additional sources a neutral projection bracket and an operator's desk label;
 # it carries no historical branch name or decision, even if a stale save blanks the screen.
 dr=V+'e10_archive_projection_niche.glb';w=niche(tools());n='archive_source_panel'
 w.box(n,'iron',(1.33,6.448,1.228),(.697,.085,.144));w.box(n,'brass',(1.33,6.395,1.228),(.663,.015,.122));painted(w,'projection_register',[('ПРОЕКЦИОННАЯ',30),('РЕГИСТРАТОР',25)],('b6b19a','384947'),(390,99));face(w,n,'projection_register',1.33,6.385,1.228,.64,.102)
 for x in (1.045,1.615):w.box(n,'zinc',(x,6.377,1.228),(.010,.006,.010))
 w.emit(root/dr)
 for off,seat in enumerate(('denis','vera')):
  sid=f'E10.S02.P{OFF[tag]+off:02}';base=deepcopy(src[f'E10.S02.P{7+off:02}']);photo=V+f'portraits/e10_{tag}_{seat[0]}.webp';result=check(root/photo);hashes.append(result[-1]);base['portraits'][0]['photo']=photo;base['dressing']={'model':dr};assert base['portraits'][0]['visibility']==seat;g[sid]=base;print(tag,seat,*result)
 if hashes[0]==hashes[1]:raise ValueError('both views cannot be the same source')
 if activate:merge(root,'E10',{'schema':1,'shots':g},g)
 return g
if __name__=='__main__':
 import argparse
 arg=argparse.ArgumentParser();arg.add_argument('tag',choices=OFF);arg.add_argument('--root',type=Path,default=ROOT);arg.add_argument('--activate',action='store_true');q=arg.parse_args();create(q.root,q.tag,q.activate)
