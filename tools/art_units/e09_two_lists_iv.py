"""E09.S03: two existing civic posts when Vera takes the inner conversation.
Both actors stay themselves (incl. face/voice/uniform); only blocking, cameras and
the host's role-scoped document mount trade stations. Positions must join the
preceding reversed take. There is no additional choice, line, or fight.
"""
import json, math
from pathlib import Path
from copy import deepcopy
from e04_reels import at
from merge_unit import write as merge
ROOT=Path(__file__).resolve().parents[2]
CUTS=((2,3,0),(1,4,0),(6,7,18),(5,8,18),(10,11,38),(9,12,38))
def read(p):return json.loads(p.read_bytes())
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')
def make(root=ROOT):
 root=Path(root); art=read(root/'art/units/E09.json')['shots']; rows={}
 for old,new,offset in CUTS:
  row=deepcopy(art[f'E09.S03.P{old:02}']); clip=read(root/row['clip']); actors=clip['actors']
  actors['denis'],actors['vera']=actors['vera'],actors['denis']
  # The receiving player looks at the other civilian at the first natural
  # breath (radio begins at 0.3s); the listener comes back to the paper.
  # This is acting, not a renaming of a source take. Use absolute scene times
  # and zero endpoint offsets so that the cast and camera never jump at a cut.
  for role,orient in (('denis',-1),('vera',1)):
   base=actors[role]['neck'];dur=clip['duration']
   points={t for t,*k in base}|{t-offset for t in (0,1.15,3.8,5.25,8.35,12.4,15.25,19.65,22.2,25.6,32.4,35.8,39.6,43.0,46.6,50) if offset<=t<=offset+dur}
   out=[]
   for t in sorted(points):
    k=at(base,t);g=t+offset
    pulse=lambda center,half: .5*(1+math.cos(math.pi*(g-center)/half)) if abs(g-center)<half else 0
    k[0]+=(-2.2 if role=='denis' else 3.2)*pulse(2.4,1.8)+2*pulse(10.3,3.2)-3.4*pulse(42.8,3)
    k[1]+=orient*(4.8*pulse(8.7,3.5)-3.4*pulse(21.3,2.7)+3.6*pulse(34.1,3.1))
    out.append([t,*[round(x,6) for x in k]])
   actors[role]['neck']=out
  # Keep the camera close to the distinct D/V eyeline without translating the
  # scenery or its props. Return to the unmodified next-cut lens.
  for k in clip['camera']:
   f=math.sin(math.pi*k[0]/clip['duration'])**2
   k[3]=round(k[3]+(.018 if new%2 else -.014)*f,6)
   k[4]=round(k[4]+(.012 if new%2 else -.009)*f,6)
  if new%2:
   # On this post the report is read in place. It cannot float into an absent
   # optional helper's hand. Keep the two physical stacks under the sheet:
   # lower backing is 0.018 m under pivot; the highest sheet is at 0.9668 m.
   document=clip['props']['p09_outside_sheet']
   table=[4.65,-.335,.9848,0,0,-1,1]
   document['transform']=[[0,*table],[clip['duration'],*table]]
   actors['asya'].get('hands',{}).pop('r',None)
   for cam in clip['camera']:
    t=cam[0];g=t+offset
    # The two extra crew are an ally-only grant. Never stare at absent people
    # during the radio line: look across the work to a guaranteed adult,
    # visible in both the ally and non-ally history.
    if 0<g<6.45:
     blend=min(1.,g/1.2,(6.45-g)/.5)
     for j,a in enumerate((table[0],table[1],table[2]+.006),4):cam[j]=round(cam[j]+(a-cam[j])*blend,6)
    if 10.35<g<26.2:
     fade=min(1.,(g-10.35)/.8,(26.2-g)/.8);ax,ay,_=at(actors['adulta']['root'],t)
     for j,a in enumerate((ax,ay,1.42),4):cam[j]=round(cam[j]+(a-cam[j])*fade,6)
   # The outside operator can speak remotely if restricted to headquarters.
   # The person already stationed at the desk physically handles the card.
   # Never leave a moving page unsupported when the outside body is absent.
   actors['denis'].get('hands',{}).pop('r',None)
   card=clip['props']['p09_timestamp_card'];x,y=4.60,-.48
   zpath=[(0,.970),(39,.970),(41.5,1.18),(43.2,1.205),(46.5,1.205),(48.6,.970),(50,.970)]
   times=sorted({q[0] for q in card['transform']}|{t-offset for t,z in zpath if offset<=t<=offset+clip['duration']})
   k=[];hands=[];grips=[]
   for t in times:
    g=t+offset;z=at(zpath,g)[0];e=at([(0,0),(39.0,0),(41.5,1),(46.5,1),(49,0),(50,0)],g)[0]
    k.append([t,x,y,z,-9*e,0,0,1]);hands.append([t,x-.072,y-.035,z-.009,e]);grips.append([t,.35*e])
   card['transform']=k
   actors['archivist'].setdefault('hands',{})['l']={'space':'world','pad':'palm_locked','keys':hands,'grip':grips}
   for ca in clip['camera']:
    g=ca[0]+offset
    if 39.5<g<47.3:
     f=min(1.,(g-39.5)/1.7,(47.3-g)/1.0);pos=[x,y,at(zpath,g)[0]]
     for j,a in enumerate(pos,4):ca[j]=round(ca[j]+(a-ca[j])*f,6)
  for actor in row['cast']:
   if actor['role']=='denis':actor['when']={'eq':['state.denis','healthy']}
  if row.get('portraits'):
   assert new%2==1 and all(v['visibility']=='vera' for v in row['portraits'])
   for p in row['portraits']:p['visibility']='denis'
  fp=f'assets/visual/clips/e09_relay_iv_{new:02}.json';write(root/fp,clip)
  row.update(clip=fp,variantOnly=True,performances={'IV':{}})
  rows[f'E09.S03.P{new:02}']=row
 merge(root,'E09',{'schema':1,'shots':rows},rows,replace=True)
if __name__=='__main__':make()
