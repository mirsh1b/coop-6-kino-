"""One real action during the continuous E08 take: the right hand rests at the
side and opens slightly; the left index briefly indicates the fixed doorway
number. Contact keys come from the posed distal skin, not from wrist distance.
Shared across all four cameras and all lawful middle variants; camera/content unchanged.
"""
from pathlib import Path
import json,re
BASE=Path(__file__).resolve().parents[2]
TUNE=Path(__file__).with_name('e08_plaque_contact.json')
def fit(root=BASE):
 root=Path(root);tune=json.loads(TUNE.read_bytes()) if TUNE.is_file() else {}
 for f in (root/'assets/visual/clips').glob('e08_t01_*_*.json'):
  part=f.stem.split('_')[-1]
  if not re.fullmatch('1|2[wl]?',part):continue
  d=json.loads(f.read_bytes());a=d['actors']['timur'];r=a['hands']['r'];keys=r['keys'];g=r['grip']
  # Approach and departure respect original 45/90s seam weights. In the
  # problematic early close-up there is no phone: do not use a handset grip.
  if part=='1':
   for k in keys:
    if k[0]==45:k[3:5]=[1.235,.55]
   for k in g:
    if k[0]==45:k[1]=0.
  else:
   weights={45:.55,50:.46,55:.44,61:.37,69:.32,75:.24,81:.45}
   heights={45:1.235,50:1.262,55:1.247,61:1.181}
   for k in keys:
    if k[0] in weights:k[4]=weights[k[0]]
    if k[0] in heights:k[3]=heights[k[0]]
   for k in g:
    if k[0]<65:k[1]=0.
    elif k[0] in (69,75,81):k[1]={69:.025,75:.035,81:.11}[k[0]]
   r['digitPose']={'joints':{'index_01':[-7,0,1.3],'index_02':[-6,0,0],'middle_01':[-4,0,0],'middle_02':[-3,0,0],'ring_01':[-3,0,-1],'pinky_01':[1,1,-1.7],'thumb_01':[-4,0,2]},'weight':[[45,0],[46.0,.75],[48.3,1],[58.5,1],[63,.72],[69,.62],[79,.3],[90,0]]}
   # The two arms have different jobs; keep the reaching wrist in front of the
   # brickwork. Leaving weight zero before/after gives back its original hand.
   L={'space':'world','pad':'palm_locked','keys':[[45,-3.04,5.31,.87,0],[46.2,-2.985,5.25,.968,.22],[47.4,-2.841,5.203,1.150,.62],[48.9,-2.813,5.139,1.251,.89],[50,-2.676,5.262,1.328,1],[51,-2.674,5.264,1.332,1],[52,-2.671,5.26,1.336,1],[53,-2.674,5.257,1.332,1],[54.1,-2.679,5.251,1.324,1],[55.2,-2.874,5.095,1.236,.84],[56.9,-3.015,5.135,1.091,.52],[58.8,-3.010,5.295,.941,.16],[60.1,-3.021,5.328,.88,0],[90,-3.,5.,.85,0]],'grip':[[45,0],[90,0]],'digitPose':{'joints':{'index_01':[-11,0,1],'index_02':[-11,0,0],'middle_01':[11,0,-1],'middle_02':[14,0,0],'ring_01':[15,0,-1],'ring_02':[17,0,0],'pinky_01':[17,0,-2],'pinky_02':[18,0,0],'thumb_01':[-5,0,3]},'weight':[[45,0],[47.5,.4],[49.6,1],[54.1,1],[56.1,.59],[59.6,0],[90,0]]}}
   if tune.get('contact'):
    L['keys']=[k for k in L['keys'] if not 50<=k[0]<=54.1]+tune['contact'];L['keys'].sort(key=lambda k:k[0])
   if tune.get('elbows'):a.setdefault('elbows',{})['l']=tune['elbows']
   a['hands']['l']=L
   # Pole is placed to the outside of the left ribs, never over the sign.
   # Outside the reach no measured pole is used: retain the default shoulder
   # roll by omitting the optional elbow track entirely.
  f.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')
if __name__=='__main__':
 import sys
 fit(Path(sys.argv[1]) if len(sys.argv)>1 else BASE)
