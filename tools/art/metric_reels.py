"""Offline director's metric-to-GLB bridge.
Sources are individual, authored actor/prop trajectories and calibrated, authored lenses.
This compiler does not create story or invent movement for absent people.
"""
import json,math,struct,argparse,collections
from pathlib import Path
from e02_free_arm_settles import directing as direct_free_arms
from reel_helpers import ROOT,CAT,DIR,MODELS,save
def armconst(n):return {'denis':1.80,'vera':1.70,'adulta':1.69,'adultb':1.58,'portera':1.77,'porterb':1.75,'porterc':1.86,'porterd':1.65,'portere':1.72,'timur':1.83,'asya':1.68}.get(n,1.74)
def fold(a):return (a+180)%360-180
def qv(v,places=4):return [round(float(x),places) for x in v]
def delta(a,b):return math.hypot(a[0]-b[0],a[1]-b[1])
def at(keys,t,heading=False,eased=True):
 if t<=keys[0][0]:return keys[0][1:]
 if t>=keys[-1][0]:return keys[-1][1:]
 for a,b in zip(keys,keys[1:]):
  if a[0]<=t<=b[0]:
   f=(t-a[0])/(b[0]-a[0]);f=f*f*(3-2*f) if eased else f
   d=[y-x for x,y in zip(a[1:],b[1:])]
   if heading:d[-1]=fold(d[-1])
   return [x+f*y for x,y in zip(a[1:],d)]
def simplify(keys,eps):
 # Linear, max-error simplification preserving every held plateau and contact.
 if len(keys)<3:return keys
 selected={0,len(keys)-1};todo=[(0,len(keys)-1)];n=len(keys[0])-1
 while todo:
  ia,ib=todo.pop();a,b=keys[ia],keys[ib];peak=0;idx=None
  for i in range(ia+1,ib):
   q=keys[i];r=(q[0]-a[0])/(b[0]-a[0]);err=max(abs(q[j]-a[j]-(b[j]-a[j])*r) for j in range(1,n+1))
   if err>peak:idx=i;peak=err
  if peak>eps:selected.add(idx);todo.extend([(ia,idx),(idx,ib)])
 return [keys[i] for i in sorted(selected)]
def pivots(name):
 data=(ROOT/'assets/visual'/(name+'.glb')).read_bytes();j=json.loads(data[20:20+struct.unpack_from('<I',data,12)[0]]);p={}
 for o in j['nodes']:
  a=o.get('translation',[0,0,0]);p[o['name']]=[a[0],-a[2],a[1]]
 return p
def footfloor(x,y,role,scene,root=None):
 # Only actual accessible surfaces. Truck bed is not a floating floor through walls.
 if scene.startswith('E02'):
  if scene in ('E02.S01','E02.S02') and x>=1.43 and x<=3.88 and 1.34<=y<=2.76 and role in ('porterc','portera','porterb','porterd','portere'):return .728
  if y>=3.51 and y<5.96:
   if x<-.55:return .43
   if x>.55:return .10
  if -2.72<=x<=-.99 and 1.57<=y<3.51:
   if y>=3.21:return .43
   return .443 if y>=2.67 else .299 if y>=2.12 else .155
  if 1.19<x<2.22 and 3.09<=y<3.51:return .10
 return 0.
def footplates(root,t0,t1,who,scene):
 # Plant one foot at a time. Swing length follows travelled distance, not time.
 # The next support is evaluated against the particular step or loading deck.
 grid=list(range(t0,t1,90))+[t1];c=[at(root,t,True) for t in grid];steps=[];station=c[0];seed=(sum(map(ord,who))%3)*.008
 def wanted(p,side):
  ang=math.radians(p[2]);hh=(.120+seed)*(1 if side=='l' else -1)
  x=p[0]+math.cos(ang)*hh;y=p[1]+math.sin(ang)*hh;return [x,y,footfloor(x,y,who,scene)+.075]
 side='r' if sum(map(ord,who))%2 else 'l';prev=0;turn=0;pdist=0
 for i in range(1,len(c)):
  pdist+=delta(c[i-1],c[i]);turn+=abs(fold(c[i][2]-c[i-1][2]))
  if (pdist>=.265+seed or turn>=31 or i==len(c)-1 and (pdist>.08 or turn>15)) and i-prev>=2:
   future=min(len(c)-1,i+min(3,i-prev));dur=min(390,grid[i]-grid[prev]);steps.append((side,grid[i]-dur,grid[i],wanted(c[future],side)));side='l' if side=='r' else 'r';prev=i;turn=pdist=0
 out={}
 for sd in ('l','r'):
  rows=[];cur=wanted(c[0],sd);rows.append([t0,*cur]);last=t0
  for wh,b,e,target in steps:
   if wh!=sd:continue
   b=max(last,b)
   if b>last:rows.append([b,*cur])
   if e<=b:continue
   rise=.026+.070*min(1,delta(target,cur)/.42)
   for f in (.22,.48,.76,1):
    m=f*f*(3-2*f);v=[v+(w-v)*m for v,w in zip(cur,target)];v[2]+=rise*math.sin(math.pi*f)
    rows.append([round(b+(e-b)*f),*v])
   last=e;cur=target
  if last<t1:rows.append([t1,*cur])
  out[sd]=simplify(rows,.002)
 return out
def localtrack(keys,t0,t1,heading=False):
 nodes=[t0]+[k[0] for k in keys if t0<k[0]<t1]+[t1];return [qv([(t-t0)/1000,*at(keys,t,heading)]) for t in nodes]
def cutlinear(keys,t0,t1):
 nodes=[t0]+[k[0] for k in keys if t0<k[0]<t1]+[t1];return [qv([(t-t0)/1000,*at(keys,t,False,False)]) for t in nodes]
def lenses(ep):
 b={};vari={};folder=ROOT/'tests/client/authoring'
 for p in (sorted(folder.glob(ep.lower()+'_s*_cameras.json'))):
  b.update(json.loads(p.read_text())['tracks'])
 opt=folder/(ep.lower()+'_operative_camera_variants.json')
 if opt.exists():vari=json.loads(opt.read_text())['tracks']
 return lambda shot,variant:vari.get(shot,{}).get(variant,b.get(shot))
def compile(ep,model,logical):
 jsonfile=ROOT/'story/production'/('blocking-'+ep+'.json');ds=json.loads(jsonfile.read_text());tracks=ds['tracks'];loc=pivots(model);camera=lenses(ep);cat=json.loads(CAT.read_text());produced=[];iterState={};feetcache={};globalRoots={}
 # Residents and porters remain in the physical yard when their next edit has
 # no newly authored gesture. Only the continuous, non-branching opening uses
 # this rule; later injury/reassignment must come from the current host state.
 last={}
 for sh in tracks:
  if ep!='E02' or sh['scene'] not in ('E02.S01','E02.S02') or sh.get('variant'):continue
  t0,t1=sh['spanMs']
  for r,key in last.get(sh['scene'],{}).items():
   if r not in sh['actors']:sh['actors'][r]=[[t0,*key[1:]],[t1,*key[1:]]]
  last[sh['scene']]={r:keys[-1] for r,keys in sh['actors'].items()}
 # Join per-scene root rails so a planted shoe remains fixed across optical cuts.
 for sh in tracks:
  sid=sh['scene']
  for r,ks in sh['actors'].items():globalRoots.setdefault((sid,r.lower()),{}).update({z[0]:[z[0],z[1],z[2],fold(180-z[3])] for z in ks})
 for (sid,r),table in globalRoots.items():
  rr=sorted(table.values());feetcache[sid,r]=footplates(rr,rr[0][0],rr[-1][0],r,sid)
 for sh in tracks:
  t0,t1=sh['spanMs'];slen=(t1-t0)/1000;sid=sh['scene'];var=sh.get('variant') or '';actors={};props={};bl={}
  for r,ks in sh['actors'].items():
   id=r.lower();rr=[[k[0],k[1],k[2],fold(180-k[3])] for k in ks];root=localtrack(rr,t0,t1,True);fs=feetcache[sid,id];actors[id]={'root':root,'feet':{sd:cutlinear(v,t0,t1) for sd,v in fs.items()}}
   g=[];he=[];hands=[h for h in sh['hands'] if h['actor']==r];height=armconst(id)
   for stamp in list(range(t0,t1,240))+[t1]:
    x,y,hd=at(rr,stamp,True);lev=footfloor(x,y,id,sid);g.append([stamp,lev]);low=0;warm=0
    for h in hands:
     if 'propLocalM' not in h or h['prop'] not in sh['objects']:continue
     strength=max(0,min(1,(stamp-h['fromMs']+420)/420,(h['toMs']+420-stamp)/420))
     if not strength:continue
     lift=at(sh['objects'][h['prop']]['keys'],stamp)[2]+h['propLocalM'][2]-lev
     low=max(low,min(.61,max(0,height*.78-lift-.48))*strength);warm=max(warm,strength)
    he.append([stamp,-low]); 
   actors[id]['elevation']=cutlinear(simplify(g,.013),t0,t1);actors[id]['drop']=cutlinear(simplify(he,.012),t0,t1)
   actors[id]['neck']=[[k[0],round(3+min(22,-k[1]*38),2),0,0] for k in actors[id]['drop']]
   actors[id]['spine']=[[k[0],round(min(28,-k[1]*34),2),0,0] for k in actors[id]['drop']]
  for pname,ob in sh['objects'].items():
   name=pname.lower();assert name in loc,(sid,name);pv=loc[name]
   props[name]={'transform':[[round((t-t0)/1000,4),*qv([x-pv[0],y-pv[1],z-pv[2]]),0,0,round(deg,4),1] for t,x,y,z,deg in ob['keys']]}
  # Compute real handles by transforming their local coordinates at every prop
  # knot and through long turns; both seats use the exact same contact rail.
  for (r,side),seq in __import__('itertools').groupby(sorted(sh['hands'],key=lambda h:(h['actor'],h['hand'],h['fromMs'])),key=lambda h:(h['actor'],h['hand'])):
   entries=list(seq);who=r.lower();rows=[];gg=[];last=None
   for h in entries:
    path=sh['objects'][h['prop']]['keys'];f,end=h['fromMs'],h['toMs'];off=h['propLocalM']
    prem=max(t0,f-300);post=min(t1,end+320)
    if last is not None:prem=max(last,prem)
    ts=sorted(set([prem,f,end,post]+[q[0] for q in path if prem<q[0]<post]+list(range(f,end,175))))
    for tt in ts:
     if rows and tt<rows[-1][0]:continue
     x,y,z,deg=at(path,tt);th=math.radians(deg);xx=x+off[0]*math.cos(th)-off[1]*math.sin(th);yy=y+off[0]*math.sin(th)+off[1]*math.cos(th);zz=z+off[2];w=max(0,min(1,(tt-prem)/max(1,f-prem),(post-tt)/max(1,post-end)))
     if tt==f or tt==end:w=1
     if rows and rows[-1][0]==tt:rows.pop();gg.pop()
     rows.append([tt,xx,yy,zz,w]);gg.append([tt,w*(.69 if h['prop'].lower()!='ribbon' else .48)])
    last=post
   if not rows:continue
   if rows[0][0]>t0:rows.insert(0,[t0,*rows[0][1:4],0]);gg.insert(0,[t0,0])
   if rows[-1][0]<t1:rows.append([t1,*rows[-1][1:4],0]);gg.append([t1,0])
   hand={'space':'world','pad':'palm','keys':cutlinear(simplify(rows,.004),t0,t1),'grip':cutlinear(simplify(gg,.015),t0,t1)}
   actors[who].setdefault('hands',{})[side.lower()]=hand
  for shot in sh['shots']:
   lens=camera(shot,var);assert lens and lens.get('camera'),(shot,var,'lens');name='c'+shot.replace('.','').replace('E','e').replace('S','s').replace('P','p')+(var.lower() if var else '')+'.json'
   clip={'version':1,'baked':True,'clock':'shot','duration':slen,'camera':lens['camera'],'actors':actors,'props':props}
   direct_free_arms(name,clip);p=DIR/name;p.write_text(json.dumps(clip,separators=(',',':'),allow_nan=False)+'\n');fp='assets/visual/clips/'+name
   cast=[dict(role=r,model='assets/visual/'+MODELS[r]+'.glb',lite='assets/visual/lod/'+MODELS[r]+'.glb') for r in actors];entry=dict(set=logical,setup='measured',model='assets/visual/'+model+'.glb',lite='assets/visual/lod/'+model+'.glb',cast=cast)
   if var:
    record=cat['shots'].setdefault(shot,{**entry,'variantOnly':True,'performances':{}});record.setdefault('performances',{})[var]={'clip':fp}
   else:cat['shots'][shot]={**entry,'clip':fp}
   produced.append(shot)
 save(cat);print(ep,len(produced),'permitted shot scores;',sum(len(t['hands']) for t in tracks),'named contacts; all objects exist in glTF.')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('episode');p.add_argument('set');p.add_argument('--logical',default='courtyard');a=p.parse_args();compile(a.episode,a.set,a.logical)
