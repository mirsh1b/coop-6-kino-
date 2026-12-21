"""Existing E06.S03 R2/R3 only: one 27s performance per consequence, two separate mounted lenses.
No new audio/decision/medical interaction or action by the lost character after confirmation.
The original helpers, parked wheelchair occupant, private prop sets and following common cut stay distinct.
"""
from pathlib import Path
from math import sin,cos,pi,hypot,radians,degrees
from tempfile import TemporaryDirectory
import json,struct,subprocess,os
from copy import deepcopy
from e02_street_reels import load,write,tr
from e04_balance import bake
from e04_reels import at
from e06_relief_square import ROOT,V
from e06_safe_shore import spin,route,packed,palm,freeze
from merge_unit import write as merge
D=27
TIMES=sorted({i/4 for i in range(109)}|{.6,1.3,1.9,2.4,2.8,3.55,4.2,4.6,5.3,6.2,7.4,8.2,9.3,10.6,11.3,12.6,14.4,15.2,16.3,17.4,18.3,19.5,20.7,21.5,22.3,23.1,24.3,25.4,26.4})
def shape_slice(base,dst):
 # Append three modest practicals to each pre-existing role's own binary; no other role's private diagrams.
 buf=Path(base).read_bytes();n=struct.unpack_from('<I',buf,12)[0];g=json.loads(buf[20:20+n]);b=bytearray(buf[28+n:]);del b[g['buffers'][0]['byteLength']:]
 nodes=g['scenes'][g.get('scene',0)]['nodes'];nodes[:]=[i for i in nodes if g['nodes'][i].get('name')!='relief_blue_kerchief']
 def acc(payload,comp,fmt,typ,w,vals):
  while len(b)%4:b.append(0)
  v=len(g['bufferViews']);g['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=len(payload),target=typ));b.extend(payload)
  out=dict(bufferView=v,componentType=comp,count=len(vals)//w,type=fmt)
  if fmt=='VEC3':out.update(min=[min(vals[i::3]) for i in range(3)],max=[max(vals[i::3]) for i in range(3)])
  g['accessors'].append(out);return len(g['accessors'])-1
 def create(name,parts):
  primitives=[]
  for rgb,verts,inds in parts:
   vs=[a for point in verts for a in point];p=acc(struct.pack('<%df'%len(vs),*vs),5126,'VEC3',34962,3,vs);idx=acc(struct.pack('<%dH'%len(inds),*inds),5123,'SCALAR',34963,1,inds)
   m=len(g['materials']);g['materials'].append(dict(name=name+'_weave_'+str(len(primitives)),doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=[*rgb,1],metallicFactor=.01,roughnessFactor=.93)))
   primitives.append(dict(attributes=dict(POSITION=p),indices=idx,material=m))
  mi=len(g['meshes']);g['meshes'].append(dict(name=name,primitives=primitives));nodes.append(len(g['nodes']));g['nodes'].append(dict(name=name,mesh=mi,extras={'stageGrantOnly':True}))
 N=29;outline=[(cos(2*pi*i/N)*(.053+.010*sin(i*1.1)),.0025,sin(2*pi*i/N)*(.032+.005*cos(i*.83)))for i in range(N)]
 indices=[k for i in range(N) for k in (0,1+i,1+(i+1)%N)]
 create('quiet_floor_mark',[([.123,.042,.034],[(0,.0027,0)]+outline,indices)])
 def strip(a0,a1,wid,r,phase=0):
  vs=[];ii=[];N=42
  for i in range(N+1):
   q=i/N;ang=a0+(a1-a0)*q
   for edge in (-1,1):
    rr=r+.0015*cos(4*ang);vs.append((rr*cos(ang),wid*edge+.0023*sin(ang*2+phase),(.84*r+.0017*cos(3*ang))*sin(ang)))
   if i<N:
    j=2*i;ii+= [j,j+2,j+1,j+1,j+2,j+3]
  return vs,ii
 create('quiet_cuff_mark',[([.139,.050,.041],*strip(-1.9,.45,.010,.051))])
 create('quiet_fabric_wrap',[([.63,.65,.60],*strip(-pi,pi,.032,.054)),([.50,.54,.49],*strip(-pi,pi,.0023,.055))])
 while len(b)%4:b.append(0)
 g['buffers'][0]['byteLength']=len(b);j=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode();j+=b' '*(-len(j)%4)
 dst.write_bytes(struct.pack('<III',0x46546c67,2,len(b)+len(j)+28)+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(b),0x004e4942)+b)
def alpha(table,t):return at(table,t)[0]
def visible(t):return [[0,0],[t-.03,0],[t,1],[D,1]]
def pathmake(who,rows,old,a):
 v=a[who];v['root']=route(old[who]['root'][-1][1:],rows);v.pop('feet',None);bake(v,D,{k:q[-1][1:] for k,q in old[who]['feet'].items()})
def build(root,prev,base,end,mode,seat):
 # Reuse the already performed background witnesses and positions at the real common cut,
 # not the good outcome's patient's gestures, cloth handover or lens choreography.
 x=deepcopy(base);a=x['actors'];p=x['props'];old=prev['actors'];loss=mode=='R3'
 del p['relief_blue_kerchief']
 for n in ('anton','asya','worker'):a[n]=freeze(old[n])
 for n in ('anton','asya','worker'):a[n].pop('hands',None)
 # One dolly, stationary at first. Its near wheel rolls slightly as the deck yields.
 # Staff later park it at its common, published position. The other wheelchair does NOT move.
 dx0,dy0=(.12,.16) if loss else (.08,.11)
 slide=[(0,0,0),(1.3,0,0),(2.4,dx0*.25,dy0*.25),(3.55,dx0,dy0),(4.2,dx0+.015,dy0+.013),(5.3,dx0,dy0),(11.3,dx0,dy0),(14.4,.19,.31),(17.4,.32,.49),(19.5,.355,.57),(D,.355,.57)]
 ang=[(0,0),(1.9,0),(2.8,4 if loss else 2),(3.55,15 if loss else 8),(4.2,13 if loss else 7),(5.3,12 if loss else 6),(12.6,12 if loss else 6),(18.3,0),(D,0)]
 for n in ('shelter_folded_platform','board_axle_f','board_axle_r','wash_mark','holder_pencil','relief_wet_sling'):
  orig=prev['props'][n].get('transform',[[0,0,0,0,0,0,0,1]])[-1];ps=[]
  for t in TIMES:
   dx,dy=at(slide,t);v=alpha(ang,t);rot=orig[4];zz=orig[3];yy=orig[2];roll=v
   if 'axle' in n:rot-=degrees(hypot(dx,dy)/.092);roll=0
   if n in ('wash_mark','holder_pencil'):zz-=.012*sin(radians(v));roll=0
   if n=='relief_wet_sling':zz-=.030*sin(radians(v));roll=0
   ps.append([t,orig[1]+dx,yy+dy,zz,rot+roll,*orig[5:7]])
  p[n].update(tr(*packed(ps)))
 # A helper beside the existing cart continues to hold its true handle while it settles;
 # track the handle with the deck, including the easing angle rather than dragging y/z separately.
 for r,side,sg in [('timur','l',-1),('porterb','r',1)]:
  hh=a[r]['hands'][side];orig=old[r].get('hands',{}).get(side);hh['keys']=[]
  for t in TIMES:
   dx,dy=at(slide,t);angle=radians(alpha(ang,t));cx=.44+dx;cy=4+dy
   yy=-.37*cos(angle)-.855*sin(angle);zz=-.37*sin(angle)+.855*cos(angle)
   target=[cx+.43*sg,cy+yy,zz];f=alpha([(0,0),(1.9,1),(D,1)],t)
   if orig:target=[v*(1-f)+h*f for v,h in zip(orig['keys'][-1][1:4],target)]
   weight=alpha([(0,orig['keys'][-1][4] if orig else 0),(1.9,1),(4.6,1),(6.2,0),(D,0)],t)
   hh['keys'].append([t,*target,weight])
 # The two original handlers lean into the lower edge instead of stretching through air.
 for r,dx,dz in [('timur',.050,-.080),('porterb',-.024,-.033)]:
  if not loss:dx*=.55;dz*=.65
  act=a[r];d0=deepcopy(act['drop']);r0=deepcopy(act['root'])
  tset=sorted(set([q[0] for q in r0+d0]+[1.9,2.4,2.8,3.55,4.6,6.2,7.4]))
  wrow=[(0,0),(1.3,0),(1.9,.45),(2.8,.82),(3.55,1),(4.6,1),(6.2,.3),(7.4,0),(D,0)]
  act['root']=packed([[t,at(r0,t)[0]+dx*alpha(wrow,t),*at(r0,t)[1:]]for t in tset]);act['drop']=packed([[t,alpha(d0,t)+dz*alpha(wrow,t)]for t in tset])
 # The injury stays beside the near edge; the other outcome turns away from the rolling deck.
 an=a['anton'];rootend=[.70,3.21,-175] if loss else [.83,3.41,-147]
 pathmake('anton',[(1.3,.72,3.26,-180),(2.4,.74,3.28,-176),(3.55,*rootend),(D,*rootend)],old,a)
 an['drop']=[[0,-.18],[1.3,-.18],[2.4,-.23],[3.55,-.33 if loss else -.39],[4.6,-.36 if loss else -.51],[9.3,-.36 if loss else -.52],[D,-.36 if loss else -.52]]
 an['spine']=[[0,21,-1,0],[1.9,19,3,3],[2.8,25,-5,-6],[3.55,33,-7,-13 if loss else -7],[5.3,30,-5,-9],[11.3,26,-2,-7],[16.3,24,-3,-5],[22.3,25,0,-6],[D,25,0,-6]]
 an['neck']=[[0,7,1,0],[1.9,4,-3,0],[2.8,4,22,6],[3.55,12,29,6],[6.2,14,24,1],[11.3,6,6,-5],[12.6,11,12,-2],[14.4,6,10,1],[18.3,4,8,-2],[22.3,8,7,-6],[D,8,7,-6]]
 if loss:
  an['tableau']=[[0,0,0],[1.9,0,0],[2.4,11,.05],[2.8,31,.13],[3.55,65,.32],[4.2,84,.50],[4.6,82,.487],[5.3,83,.488],[D,83,.488]]
  an['freezeAt']=22.3
 for s in ('l','r'):
  x0,y0,z0=old['anton']['feet'][s][-1][1:];an['feet'][s]=[[0,x0,y0,z0],[1.9,x0,y0,z0],[2.8,x0-.05,y0+.05,.106],[4.6,x0+(.12 if s=='l' else -.16)+(.10 if loss else 0),y0-(.22 if s=='l' else .34),(.074 if loss else .11)],[D,x0+(.12 if s=='l' else -.16)+(.10 if loss else 0),y0-(.22 if s=='l' else .34),(.074 if loss else .11)]]
  b=old['anton']['hands'][s]['keys'][-1][1:];palm(an,s,[[0,*b],[1.3,*b],[2.4,.85 if s=='r' else .47,3.58,.81,.76],[3.55,1.03 if s=='r' else .55,3.25,.71,.81],[5.3,.98 if s=='r' else .58,3.31,.71,1],[22.3,.95 if s=='r' else .59,3.34,.69,1],[D,.95 if s=='r' else .59,3.34,.69,1]])
 if loss:
  p0=an['hands']['r']['keys']
  for row in p0:
   if row[0]>=3.55:row[1]-=.23
  an['elbows']={'r':[[0,.96,3.06,1.08],[2.4,.95,3.08,.94],[3.55,.79,3.73,.79],[D,.76,3.68,.78]]}
 # The lower camera comes round the outside of its teammates; moving the camera alone
 # would leave the viewer's own chest and private tablet in front of the lens.
 vr=a['vera'];oldvr=deepcopy(vr);vlast=oldvr['root'][-1][1:]
 pathmake('vera',[(.7,2.55,4.39,-72),(2.4,2.80,4.36,-75),(4.6,2.96,4.21,-61),(8.2,3.00,4.02,-63),(14.4,2.92,4.04,-66),(19.5,2.84,4.04,-71),(22.3,2.74,4.00,-71),(24.3,2.60,3.45,-88),(26.4,*vlast),(D,*vlast)],old,a)
 for tag in ('shelter_tablet_v','shelter_tab_v'):
  if tag not in p:continue
  rows=[]
  for t in TIMES:
   b=at(oldvr['root'],t);v=at(vr['root'],t);cx,cy,h,rx,ry,rz,z=at(p[tag]['transform'],t);xx,yy=spin(v[0],v[1],v[2]-b[2],cx-b[0],cy-b[1]);rows.append([t,xx,yy,h,rx,ry,rz+v[2]-b[2]])
  p[tag].update(tr(*packed(rows)))
 for h in vr.get('hands',{}).values():
  for row in h['keys']:
   t,cx,cy=row[:3];b=at(oldvr['root'],t);v=at(vr['root'],t);row[1:3]=spin(v[0],v[1],v[2]-b[2],cx-b[0],cy-b[1])
 # Approach from different sides of the actual deck; the camera users are NOT the helpers.
 # A quiet reaction, no rescue-method depiction. The medic is established as 'worker' in P07.
 asx,asy,az=((1.70,3.68,-15) if loss else (1.40,3.39,-69))
 asfin=end['actors']['asya']['root'][0][1:]
 pathmake('asya',[(1.9,2.34,5.48,80),(3.55,2.11,4.93,24),(5.3,1.97,4.39,15),(7.4,asx,asy,az),(16.3,asx,asy,az),(20.7,asx,asy,az),(23.1,asx+.09,asy+.07,az+10),(25.4,asfin[0],asfin[1],asfin[2]),(D,*asfin)],old,a)
 a['asya']['drop']=[[0,0],[5.3,0],[7.4,-.37 if loss else -.22],[9.3,-.56 if loss else -.30],[19.5,-.56 if loss else -.30],[22.3,-.51 if loss else -.22],[25.4,0],[D,0]]
 a['asya']['neck']=[[0,7,0,0],[4.6,11,-7,0],[7.4,20,7,-4],[11.3,13,-8,2],[14.4,7,4,0],[18.3,16,-3,-3],[22.3,11,7,-3],[D,3,0,0]]
 a['asya']['spine']=[[0,3,0,0],[4.6,14,-2,1],[7.4,27,-3,-7],[11.3,24,-2,-3],[19.5,24,-2,-3],[22.3,18,-2,-1],[D,3,0,0]]
 wx,wy,wa=(2.24,3.26,105) if loss else (1.19,2.91,-170)
 pathmake('worker',[(2.4,3.47,5.17,-180),(4.6,3.00,4.69,-107),(7.4,2.79,3.92,-92),(9.3,2.25,3.03,-94),(11.3,wx,wy,wa),(20.7,wx,wy,wa),(22.3,wx+.07,wy-.04,wa-10),(24.3,2.75,3.71,148),(26.4,3.47,5.17,-180),(D,3.47,5.17,-180)],old,a)
 a['worker']['drop']=[[0,0],[9.3,0],[11.3,-.65 if loss else -.28],[20.7,-.65 if loss else -.28],[22.3,-.31],[24.3,0],[D,0]]
 a['worker']['spine']=[[0,3,0,0],[5.3,9,-3,1],[11.3,27,3,4],[19.5,21,0,-3],[21.5,23,1,-2],[23.1,11,4,1],[D,3,0,0]]
 a['worker']['neck']=[[0,6,-1,0],[7.4,10,6,2],[11.3,12,-11,-1],[16.3,7,-2,-2],[21.5,13,7,0],[22.3,18,4,1],[D,6,-1,0]]
 for s in ('l','r'):
  b=old['worker']['hands'][s]['keys'][-1][1:];palm(a['worker'],s,[[0,*b],[1.3,*b],[2.4,*b[:3],0],[D,*b[:3],0]])
 # Set the existing bundle down before the supporter frees both hands. The ink on each old lanyard stays role-local.
 prevb=prev['props']['wool_bundle_c']['transform'][-1][1:];p['wool_bundle_c']=tr([0,*prevb[:6]],[.6,*prevb[:6]],[1.9,prevb[0]+.03,prevb[1]+.13,.14,*prevb[3:6]],[D,prevb[0]+.03,prevb[1]+.13,.14,*prevb[3:6]])
 for s in ('l','r'):
  q=old['asya']['hands'][s]['keys'][-1][1:];vv=[[0,*q],[.6,*q],[1.9,q[0]+.03,q[1]+.13,.178,.8],[2.4,q[0]+.03,q[1]+.13,.178,0],[D,q[0],q[1],.9,0]];palm(a['asya'],s,vv)
 p['quiet_floor_mark']={**tr([0,1.07 if not loss else 1.63,3.44 if not loss else 3.03,.004,0,0,23]),'visible':visible(6.2)}
 p['quiet_cuff_mark']={'worn':{'actor':'asya' if loss else 'anton','bone':'lowerarm_r','offset':[0,.158,0]},'visible':visible(8.2 if loss else 5.3)}
 p['quiet_fabric_wrap']={'worn':{'actor':'anton','bone':'lowerarm_r','offset':[0,.156,0]},'visible':[[0,0],[D,0]] if loss else visible(18.3)}
 return x
def annotate(root,c,grant,seat,loss,incoming,following):
 # Mount the helper's palm and both sightlines to sampled positions of the *posed real rig*, not an estimated height.
 with TemporaryDirectory() as td:
  cp,gp=Path(td)/'clip.json',Path(td)/'grant.json';write(cp,c);write(gp,grant)
  out=subprocess.check_output(['node',str(root/'tools/art_units/e06_wait_pose.mjs'),str(root),str(cp),str(gp),'anton'],text=True,env={**os.environ,'M5_TIMES':','.join(map(str,TIMES))})
 poses=json.loads(out)['anton'];a,p=c['actors'],c['props']
 for role,side,key,gate in [('asya','r','shoulder_l' if loss else 'shoulder_r',[(0,0),(5.3,0),(7.4,.75),(8.2,1),(16.3,1),(18.3,0),(D,0)]),('worker','r','shoulder_l' if loss else 'palm_r',[(0,0),(9.3,0),(11.3,1),(18.3,1),(20.7,1),(22.3,0),(D,0)])]:
  act=a[role];b=act['hands'][side]['keys'];track=[]
  for t,po in zip(TIMES,poses):
   ox,oy,oz=po[key];off=(.012,.052,.025) if role=='asya' and loss else (.028,.012,.024) if role=='asya' else (.09,-.065,.016) if loss else (.012,-.018,.029)
   q=[ox+off[0],oy+off[1],oz+off[2]];w=alpha(gate,t)
   prev=at(b,t)
   if t<=2.4:q=prev[:3];w=prev[3]
   track.append([t,*q,w])
  palm(act,side,track,[[0,.20],[2.4,.05],[8.2,.15],[16.3,.26],[20.7,.12],[22.3,.02],[D,.04]])
 # Views grounded at their respective physiques; high sees a traceable wheel path, lower reads the people first.
 role='denis' if seat=='d' else 'vera';first=incoming['camera'][-1][1:];last=following['camera'][0][1:];camera=[]
 for t,po in zip(TIMES,poses):
  head=po['head'];should=po['shoulder_l'];r=po['palm_r'];wy=4.23+at([(0,0),(4.6,.15),(D,.57)],t)[0]
  ops=([(0,*first[3:]),(1.3,.75,3.51,1.04,30),(2.8,.74,wy-.44,.60,27),(4.6,*head,25),(8.2,*should,25),(11.3,*head,27),(15.2,*r,28),(18.3,*should,27),(21.5,*head,26),(24.3,1.69,3.61,.94,25),(D,*last[3:])] if seat=='d' else
       [(0,*first[3:]),(1.3,.92,3.63,.93,26),(2.8,*head,23),(4.6,*head,26),(8.2,*should,28),(11.3,*[(h+v)/2 for h,v in zip(head,r)],24),(15.2,*head,27),(18.3,*[(h+v)/2 for h,v in zip(head,r)],24),(21.5,*head,26),(24.3,1.83,3.62,.93,25),(D,*last[3:])])
  aim=at(ops,t);x,y,yaw=at(a[role]['root'],t);dist=max(.01,hypot(aim[0]-x,aim[1]-y));height=alpha([(0,first[2]),(2.8,1.57 if seat=='d' else 1.50),(8.2,1.58 if seat=='d' else 1.46),(22.3,1.58 if seat=='d' else 1.43),(D,last[2])],t)
  eye=[x+.34*(aim[0]-x)/dist,y+.34*(aim[1]-y)/dist,height+.006*sin(2*t)]
  weight=alpha([(0,0),(.6,1),(25.4,1),(D,0)],t);near=first[:3] if t<15 else last[:3];eye=[u*weight+v*(1-weight)for u,v in zip(eye,near)];camera.append([t,*eye,*aim])
 c['camera']=packed(camera);c['camera'][0]=[0,*first];c['camera'][-1]=[D,*last]
def generate(root=ROOT):
 root=Path(root);cat=load(root/'art/units/E06.json')['shots'];inc={}
 for i,seat in enumerate(('d','v')):
  before=cat['E06.S02.P'+('09','10')[i]];ordinary=cat['E06.S03.P0'+str(1+i)];after=cat['E06.S03.P0'+str(7+i)];src,base,end=[load(root/q['clip'])for q in (before,ordinary,after)]
  model=V+'e06_company_'+seat+'.glb';shape_slice(root/ordinary['dressing']['model'],root/model)
  for n,m in enumerate(('R2','R3')):
   ident=f'E06.S03.P{3+i+n*2:02}';cp=V+'clips/'+ident.replace('.','_').lower()+'_company.json';g={**before,'clip':cp,'dressing':{'model':model}}
   c=build(root,src,base,end,m,seat);annotate(root,c,g,seat,m=='R3',src,end);write(root/cp,c);inc[ident]=g
 merge(root,'E06',{'schema':1,'shots':inc},inc)
if __name__=='__main__':generate()
