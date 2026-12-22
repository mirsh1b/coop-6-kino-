"""Existing E02.S05 R2 0–19s. This is the held branch, not R1 with copied film:
municipal bus goes first, rear cabin stays shut, and the original note and
marker return to the same lawful tray marks as the published common cut."""
from copy import deepcopy
from e02_door_support import support as door_support
from e02_return import ROOT,V,MODELS,r1,pose,mounted,tr,blend,at,load,write,tail,alltimes,contact,floor
from merge_unit import write as merge
D=19
def create(root=ROOT):
 patch={'schema':1,'shots':{}};cams=load(root/'tests/client/authoring/e02_s05_cameras.json')['tracks']
 for i,seat,base_actors,base_props in r1(root):
  source=load(root/(V+f'clips/ce02s04rp0{i}.json'));next_clip=load(root/(V+f'clips/e02_carbon_p0{4+i}.json'))
  a=deepcopy(base_actors);p=deepcopy(base_props);d=a['denis'];vsource=source['actors']['vera'];vn=next_clip['actors']['vera']
  stand=[q for q in d['root'][1:] if q[0]<4]+[(4.0,.38,-.16,62),(4.86,.34,.06,110),(6.1,.30,.23,119),(8,.27,.25,124),(10.4,.20,.28,125),(12.51,.01,.57,-38),(14.6,-.18,.97,-66),(15.65,-.50,1.16,-74),(16.4,-.92,1.31,-80),(18,-1.53,1.19,-72),(19,*next_clip['actors']['denis']['root'][0][1:])]
  d2=pose(source,'denis',stand,d['neck'][1:],d['spine'][1:],d.get('drop'),19);d2['hands']=d['hands'];d=a['denis']=d2
  # Actual motion from the retained-application entrance. No access to the
  # sponsored permission route or the closed rear cabin.
  path=[(.75,.74,-.242,-52),(2.0,.62,-.51,-48),(3.25,.56,-.56,-24),(4.8,.59,-.60,-27),(6.7,.60,-.60,-36),(8.2,.65,-.42,-27),(9.7,.85,-.26,-34),(11.4,.95,-.14,-52),(13.1,.81,.07,-69),(14.55,.14,.395,-87),(15.52,-.76,.618,-108),(16.05,-1.126,.598,-107),(17.8,-1.142,.593,-104),(18.72,-.99,.817,-113)]
  path=path+[(19,*vn['root'][0][1:])]
  v=a['vera']=pose(source,'vera',path,[(1.3,10,-8,0),(3.7,4,10,1),(6.7,6,6,0),(8.2,12,-2,0),(11.4,6,12,0),(14.1,10,3,-1),(17.22,18,4,0),(19,*vn['neck'][0][1:])],[(2.3,4,0,1),(4.8,8,2,0),(8.04,9,0,0),(10.9,6,-1,0),(15.90,15,1,0),(17.6,14,1,0),(19,*vn['spine'][0][1:])],[(0,-.07),(3,-.13),(6.8,-.10),(8,-.12),(11.2,0),(15.58,-.06),(16.13,-.159),(17.60,-.122),(18.4,-.092),(19,*vn.get('drop',[[0,0]])[0][1:])],19)
  for n in ('denis','vera'):
   for h,f in a[n]['feet'].items():
    a[n]['feet'][h][-1]=[19,*next_clip['actors'][n]['feet'][h][0][1:]]
    a[n]['feet'][h][0]=[0,*source['actors'][n]['feet'][h][-1][1:]]
  for n in ('lida','asya','gleb','timur','porterb','portere','portera','porterc','porterd','worker'):
   for h,f in a[n]['feet'].items():f[0]=[0,*source['actors'][n]['feet'][h][-1][1:]]
  front=[(0,55),(2.0,55),(4.8,50),(5.5,43),(6.35,28),(7.15,10.5),(7.82,.4),(8,0),(19,0)]
  p['decision_leftdoor']=tr(*[(t,0,0,0,0,0,z)for t,z in front])
  p['s05_rear_left']=p['s05_rear_right']=tr((0,0,0,0),(19,0,0,0))
  old_bus=tail(source['props']['street_bus'],'transform')[:6]
  p['street_bus']=tr(*[(t,old_bus[0]+x,*old_bus[1:])for t,x in [(0,0),(1.2,.42),(2.55,1.9),(4.1,4.0),(6,7.1),(8.9,13.2),(12,20),(19,31)]])
  # Same hard tray as P05/P06. The shared board lives on it throughout this
  # outcome; a hand-in-car board animation would cut through the closed rear door.
  board=next_clip['props']['s05_fieldboard']['transform'][0][1:7];marker=next_clip['props']['s05_marker']['transform'][0][1:7]
  last=next_clip['props']['room_docket']['transform'][0][1:7]
  p['s05_fieldboard']=tr((0,*board),(19,*board));p['s05_sleeve']=tr((0,*next_clip['props']['s05_sleeve']['transform'][0][1:7]),(19,*next_clip['props']['s05_sleeve']['transform'][0][1:7]))
  initial=tail(source['props']['room_docket'],'transform')[:6]
  paper=[(0,*initial),(.65,.39,-.32,1.248,54,0,-34),(2.4,.425,-.405,1.200,44,0,-32),(4.8,.390,-.361,1.192,41,0,-15),(6.7,.372,-.375,1.208,45,0,-23),(8.2,.425,-.19,1.195,42,0,-27),(10.2,.668,-.085,1.189,41,0,-42),(13.1,.494,.240,1.16,42,0,-54),(14.60,-.085,.459,1.137,33,0,-66),(15.52,-.63,.515,1.119,28,0,-71),(16.38,-.935,.55,1.115,25,0,-76),(17.4,-1.05,.631,1.048,19,0,-89),(18.3,-1.31,.662,.985,4,0,-94),(18.6,*last),(19,*last)]
  pen=[(0,*marker),(15.92,*marker),(16.35,-1.305,.487,1.039,22,0,-86),(16.85,-1.187,.621,1.112,35,0,-99),(17.12,-1.171,.618,1.102,31,0,-99),(17.62,-1.306,.456,1.019,10,0,-94),(17.88,*marker),(19,*marker)]
  p['room_docket']=tr(*paper);p['s05_marker']=tr(*pen)
  if seat=='denis':p['decision_drops']=tr(*paper)
  # Maintain the physical crease from the actual previous record. Preserve
  # both contacts while folding only on the already-existing surface and let go.
  for side in ['r','l']:
   h=d['hands'][side];h['keys']=[q for q in h['keys'] if q[0]<4.06]+[[4.06,*h['keys'][0][1:4],0],[18.65,*next_clip['actors']['denis']['hands'][side]['keys'][0][1:4],0],[19,*next_clip['actors']['denis']['hands'][side]['keys'][0][1:]]]
   h['grip']=[q for q in h['grip'] if q[0]<4.06]+[[4.06,0],[19,next_clip['actors']['denis']['hands'][side]['grip'][0][1]]]
   h['keys'][0]=[0,*source['actors']['denis']['hands'][side]['keys'][-1][1:]]
  vr=[];vl=[]
  for t in alltimes(19,paper,pen,front):
   if t<=14.4:
    gt=mounted(at(paper,t),(-.081,-.041,-.002));w=blend([(0,1),(11,1),(14.4,0)],t)
   else:
    gt=mounted(at(pen,t),(0,0,0));w=blend([(14.4,0),(15.87,.55),(15.92,1),(17.89,1),(18.19,0),(19,0)],t)
   vr.append((t,*gt,w))
   g=mounted(at(paper,t),(.077,-.064,-.004))
   if t<=8.25:
    from e02_return import turn
    z=blend(front,t);u,vv=turn(-.012,.797,z);gt=(-.075+vv,-1.045-u,.902);q=blend([(0,.995),(7.85,.995),(8.25,0)],t)
   else:gt=g;q=blend([(8.25,0),(9.4,.8),(11.5,1),(18.46,1),(19,0)],t)
   vl.append((t,*gt,q))
  for side,tb in [('r',vr),('l',vl)]:
   tb[0]=(0,*vsource['hands'][side]['keys'][-1][1:]);tb[-1]=(19,*vn['hands'][side]['keys'][0][1:])
   contact(a['vera'],side,tb,[(q[0],q[-1]*.45)for q in tb]);a['vera']['hands'][side]['pad']='palm_locked'
  door_support(a['vera'],False)
  # Retain exact first props for each role; carry forward no foreign phone/screen.
  for key in ('sq_display','sq_pen','sq_wipe','sq_arrow','phone','sq_phone_d','sq_phone_v','decision_watch','decision_tick'):
   if key not in source['props']:p.pop(key,None)
  k=f'E02.S05.P0{i+2}';fp=V+f'clips/ce02s05p0{i+2}.json';patch['shots'][k]={'set':'courtyard','setup':'measured','model':V+'set06.glb','dressing':{'model':V+'e02_s05_yard_'+seat[0]+'.glb'},'cast':[{'role':q,'model':V+MODELS[q]+'.glb'} for q in a],'variantOnly':True,'performances':{'R2':{'clip':fp}}}
  lens=cams[k]['camera']
  if i==1:lens=[[0,*source['camera'][-1][1:]],[.7,-.26,-1.25,1.52,.012,-.51,1.28,37],[2.5,-.31,-1.12,1.54,.145,-.426,1.205,40],[3.3,-.24,-1.04,1.53,.184,-.394,1.15,38],[5.50,-.49,-.41,1.59,.32,.50,1.28,31],[8.65,-.10,.74,1.60,1.22,2.18,1.22,31],[11.52,.88,2.26,1.67,1.54,3.575,1.25,32],[14.5,2.5,4.6,1.65,2.63,4.59,1.20,39],[17.4,2.86,5.03,1.58,2.65,4.59,1.20,43],[19,2.9,5.07,1.57,2.65,4.59,1.20,45]]
  write(root/fp,dict(version=1,baked=True,clock='shot',duration=19,camera=lens,actors=a,props=p))
 merge(root,'E02',patch,patch['shots'])
if __name__=='__main__':create()
