"""West-side conditional movement: one cohort, four mounts, same 90–135 s clock.
Outcomes stay independent of the east-side performer and the archive only refers
to the earned file. Never stage healthy, wounded and settled bodies as aliases.
"""
from pathlib import Path
from copy import deepcopy
import json,math,argparse
from e05_s04_transfer_open import ROOT,V,write,hands
from e04_reels import at
from e08_court_reels import spin
from e08_take_middle_wound import prefix,lin,rnd
CODE={'safe':'s','wound':'w','loss':'l'}
def smooth(raw,t0,keys):return prefix(raw,t0)+keys
def high(raw,t0,keys):return prefix(raw,t0,True)+keys
def wound(base):
 actors=deepcopy(base['actors']);a=actors['timur'];t0=99.45
 a['root']=smooth(a['root'],t0,[[100,-2.496,4.159,-227],[100.75,-2.48,4.199,-229],[101.8,-2.446,4.219,-235],
 [103.5,-2.436,4.213,-239],[107,-2.434,4.211,-246],[113,-2.428,4.215,-240],[119.3,-2.429,4.219,-236],[127,-2.433,4.216,-232],[135,-2.43,4.216,-229]])
 a['drop']=high(a['drop'],99.45,[[99.85,-.055],[100.34,-.16],[101.02,-.331],[101.91,-.44],[102.8,-.481],[104.2,-.455],[108.4,-.468],[113.4,-.449],[119.2,-.457],[126.8,-.443],[135,-.452]])
 a['elevation']=high(a['elevation'],99.45,[[135,0]])
 a['spine']=smooth(a['spine'],99.45,[[100.33,17,-4,4],[101.2,29,-6,9],[102.7,21,-4,8],[105.2,14,-3,3],[109.6,17,2,4],[115,13,1,3],[121.7,18,3,6],[129,15,-3,4],[135,13,-1,3]])
 a['neck']=smooth(a['neck'],99.45,[[100.2,19,-7,-3],[101.6,24,-14,2],[102.6,10,7,1],[105.4,2,13,2],[108.1,14,2,0],[113,-3,-9,1],[117.2,6,-3,0],[123.9,-4,11,-1],[131,8,2,2],[135,7,-4,1]])
 for side,rows in a['feet'].items():
  feet=prefix(rows,100.30,True);last=feet[-1][1:];a['feet'][side]=feet+[[100.85,last[0],last[1]-.015,.074],[135,last[0],last[1]-.015,.074]]
 # One palm guards the knee, other reaches toward the person offering support.
 for side in 'lr':
  old=a.get('hands',{}).get(side);original=deepcopy(old) if old else None;rows=[]
  for t in (90,95,98.5,99.45,100,100.45,101.2,102.2,103.6,105.8,109.7,114.3,119.9,126.2,131.8,135):
   x,y,yaw=at(a['root'],t);drop=lin(a['drop'],t)[0]
   if side=='r':
    x,y=spin(x,y,yaw,-.151,-.212);h=.98+drop;w=at([(90,0),(99.45,.16),(100.45,.62),(102,.98),(135,.91)],t)[0]
   else:
    x,y=spin(x,y,yaw,.153,-.267);h=1.01+drop+.08*math.sin(max(0,t-100)*.53);w=at([(90,0),(99.45,0),(101.3,.46),(103.6,.89),(108,.62),(115,.39),(135,.42)],t)[0]
   rows.append(rnd((t,x,y,h,w,(0. if side=='l' and t<=99.45 else .21+w*.37))))
  hands(a,side,rows)
  if original:
   h=a['hands'][side];h['keys']=prefix(original['keys'],99.45,True)+[q for q in h['keys'] if q[0]>99.45];h['grip']=prefix(original['grip'],99.45,True)+[q for q in h['grip'] if q[0]>99.45]
 # The nearby participant responds without teleporting or overwriting his earlier gesture.
 d=actors['denis'];d['neck']=smooth(d['neck'],99.6,[[100.9,12,-7,0],[102.6,23,-12,1],[104.5,18,-6,0],[108.1,10,6,-1],[112.7,3,10,0],[118,5,-3,1],[124,8,6,0],[131,5,0,1],[135,3,-2,0]])
 return actors,deepcopy(base['props'])
def camera(base,c,actors,ts):
 out=[]
 for row in base['camera']:
  t,x,y,z,tx,ty,tz,f=row
  if t<=99.45:out.append(row);continue
  if c=='M':
   # Stay attached to the injured wearer's jacket even late in the archival
   # extract. Other people cross a lowered camera, not an imaginary dolly.
   sx,sy,yaw=at(actors['timur']['root'],t);drop=lin(actors['timur']['drop'],t)[0]
   focus=[(99.45,-2.99,4.98,1.34),(100.7,-2.07,4.57,1.33),(102.8,-1.62,4.65,1.32),(106,-1.45,4.77,1.33),
    (110,-1.18,4.79,1.37),(114,-1.17,4.64,1.38),(118.5,-1.22,4.45,1.34),(122,-1.46,4.31,1.34),
    (126.8,-1.38,4.34,1.35),(130,-1.22,4.47,1.34),(135,-1.20,4.52,1.33)]
   xx,yy,zz=at(focus,t);angle=math.atan2(yy-sy,xx-sx)+at([(99.45,0),(101.45,0),(102.32,-.62),(105,-.62),(109,-.67),(114,-.40),(120,-.15),(135,-.12)],t)[0]
   w=at([(99.45,0),(100.8,.72),(101.95,1),(135,1)],t)[0]
   xx0,yy0=sx+.287*math.cos(angle),sy+.287*math.sin(angle)
   x+=(xx0-x)*w;y+=(yy0-y)*w;z+=(at([(99.45,1.552),(101.48,1.552),(102.3,1.451),(135,1.451)],t)[0]+drop-z)*w;tx+=(xx-tx)*w;ty+=(yy-ty)*w;tz+=(zz-tz)*w
  elif c=='K' or c=='R':
   # The own west observer reads the knee then the face; the far observer
   # receives a wider shift and can still see the queue move across the yard.
   if c=='K':
    w=at([(99.45,0),(100.85,.88),(102,1),(109,1),(113.4,.74),(118,.16),(122,0),(135,0)],t)[0]
   else:w=at([(99.45,0),(102,.16),(106,.76),(109,1),(113,.79),(117,.31),(122,0),(135,0)],t)[0]
   sx,sy,_=at(actors['timur']['root'],t);zz=1.50+lin(actors['timur']['drop'],t)[0]
   tx+=(sx-tx)*w;ty+=(sy-ty)*w;tz+=(zz-tz)*w
  out.append(rnd((t,x,y,z,tx,ty,tz,f)))
 return out
def produce(root=ROOT,activate=False,nstat='safe',tstat='wound'):
 root=Path(root);f=root/'art/catalog.json';cat=json.loads(f.read_text());rows=cat['shots'];key='N'+nstat+'_T'+tstat;basis='N'+nstat+'_Tsafe'
 def read(c,k):return json.loads((root/rows['E08.T01.'+c]['performances'][k]['clip']).read_text())
 assert tstat=='wound';aa,pp=wound(read('M',basis))
 for c in 'MKRV':
  b=read(c,basis);name=V+f'clips/e08_t01_{c.lower()}_3{CODE[nstat]}{CODE[tstat]}.json'
  write(root/name,{**b,'actors':aa,'props':pp,'camera':camera(b,c,aa,tstat)})
  if activate:rows['E08.T01.'+c]['performances'][key]={'clip':name}
 if activate:write(f,cat)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--nstat',choices=CODE,required=True);p.add_argument('--tstat',choices=['wound','loss'],required=True);p.add_argument('--activate',action='store_true');q=p.parse_args();produce(q.root,q.activate,q.nstat,q.tstat)
