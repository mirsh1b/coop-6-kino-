"""E08: mount the old number plate on a real cheek return of its west entry.
An immobile architectural plaque is not a handheld book. The original metal face
and letter marks remain unchanged; the short masonry return connects to its jamb.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import struct,json,math
from e03_court_model import Model,align,js
from e07_key_return import combine_static
NODE='take_west_plaque_cheek';DELTA=(0.,0.,0.)
FRONT=5.253;X=-2.622;BACK=5.641
def craft():
 m=Model();m.mat('plaque_fired_brick','858475',.92,0);m.mat('plaque_cheek_mortar','6a6b60',.94,0);m.mat('plaque_cheek_cap','aaa492',.84,.01);m.mat('plaque_cheek_iron','656b63',.70,.22)
 B=lambda mat,p,d:m.box(NODE,mat,p,d)
 T=lambda mat,a,b,r,n=7:m.tube(NODE,mat,a,b,r,n)
 w=.366;bottom=.085;top=1.495
 B('plaque_cheek_mortar',(X,(FRONT+BACK)/2,(top+bottom)/2),(w-.012,BACK-FRONT-.011,top-bottom))
 # One worn brick-and-render side wall grows out of the doorway reveal. The
 # right part overlaps the existing original trim at x=-2.39,y=5.575.
 for j in range(13):
  z=bottom+j*.107+.052
  cuts=[-w/2,-.01,w/2] if j%2==0 else [-w/2,-.10,.110,w/2]
  for a,b in zip(cuts,cuts[1:]):
   B('plaque_fired_brick',(X+(a+b)/2,FRONT+.014,z),(b-a-.007,.028,.099))
  for sg in (-1,1):
   yy=(FRONT+BACK)/2;B('plaque_fired_brick',(X+sg*(w/2-.0035),yy,z),(.009,BACK-FRONT-.008,.100))
 B('plaque_fired_brick',(-2.486,5.608,1.236),(.275,.094,.405))
 B('plaque_cheek_cap',(X,(FRONT+BACK)/2,1.497),(w+.031,BACK-FRONT+.039,.062))
 B('plaque_cheek_mortar',(X,(FRONT+BACK)/2,.094),(w+.018,BACK-FRONT+.024,.106))
 # The original face is y=5.1935 before translation; its existing back
 # plate ends at 5.249. Each steel spacer/anchor bridges the real rear gap.
 for x in (X-.095,X+.095):
  for z in (1.322-.051,1.322+.050):
   T('plaque_cheek_iron',(x,5.245,z),(x,5.269,z),.010)
 return m

def fit(source,target):
 with TemporaryDirectory(prefix='p52-e08-plaque-') as name:
  f=Path(name)/'part.glb';craft().emit(f);combine_static(f,Path(source))
  raw=f.read_bytes();s=int.from_bytes(raw[12:16],'little');g=json.loads(raw[20:20+s]);tail=raw[20+s:]
  assert sum(n['name']==NODE for n in g['nodes'])==1
  sign=next(n for n in g['nodes'] if n['name']=='take_old_sign');assert 'translation' not in sign
  # Original position and original letter stay byte-for-byte unchanged.
  j=align(js(g),b' ');Path(target).write_bytes(struct.pack('<III',0x46546c67,2,20+len(j)+len(tail))+struct.pack('<II',len(j),0x4e4f534a)+j+tail)
if __name__=='__main__':
 import sys
 fit(*sys.argv[1:3])
