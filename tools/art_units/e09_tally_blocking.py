"""Restage one bystander across the bindery tally stand without moving the fixed
desk, the municipal ledger, either camera, or the actor who is speaking.
Incoming written contact and outgoing handoff marks are retained. The change
is restricted to matched physical neighbours of E09.S02, never choice logic.
"""
from pathlib import Path
import json
from e04_balance import bake
from e03_court_model import ROOT
def write(p,x):
 p.write_text(json.dumps(x,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n',encoding='utf-8')
def merge_start(new,original,t):
 if t<=2.4: return list(new)
 if t>=4.5: return list(original)
 u=(t-2.4)/2.1;u=u*u*(3-2*u)
 return [round(x+(y-x)*u,5) for x,y in zip(new,original)]
def value(track,t):
 if t<=track[0][0]:return track[0][1:]
 for a,b in zip(track,track[1:]):
  if t<=b[0]:
   u=(t-a[0])/(b[0]-a[0]);u=u*u*(3-2*u)
   return [x+(y-x)*u for x,y in zip(a[1:],b[1:])]
 return track[-1][1:]
def run(root):
 entries=json.loads((root/'art/units/E09.json').read_text())['shots'];prev={}
 # Start as before, turn and lean towards the ledger from the outside edge.
 # Then wait while the other adult clears the narrow, eastern end of the desk.
 # Carry every planted foot into the next shot, including the private variants.
 order=['S01.P03','S01.P05','S02D.P01','S02D.P03','S02D.P05']
 coords=[
 [(0,3.90,1.81,-123),(2.4,3.80,1.83,-110),(4.3,3.53,1.67,-143),(8.45,3.53,1.67,-143),(9.05,3.54,1.74,-139),(9.8,3.52,1.82,-106),(11,3.46,1.80,-79)],
 [(0,3.46,1.80,-79),(10,3.46,1.80,-79)],
 [(0,3.46,1.80,-79),(2.7,3.48,1.80,-45),(4.2,3.53,1.82,18),(6.1,3.66,1.83,75),(7.7,3.87,1.83,83),(9.6,4.11,1.70,65),(11.3,4.20,1.48,26),(12.8,4.20,1.16,4),(14.2,4.24,1.06,-19),(15,4.25,1.02,-21)],
 [(0,4.25,1.02,-21),(2.8,4.29,1.01,-27),(6,4.27,1.04,-43),(10,4.23,1.02,-19),(13,4.24,1.05,15),(17,4.27,1.06,41)],
 [(0,4.27,1.06,41),(3,4.29,1.04,53),(10,4.27,1.07,42),(15,4.22,1.02,43)]]
 for sid,track in zip(order,coords):
  src=root/entries['E09.'+sid]['clip'];d=json.loads(src.read_bytes());a=d['actors']['asya'];initial=prev or {k:v[0][1:] for k,v in a['feet'].items()};a.pop('feet',None);a['root']=[list(v) for v in track];bake(a,d['duration'],initial);prev={k:v[-1][1:] for k,v in a['feet'].items()}
  ids=[sid,sid[:-1]+str(int(sid[-1])+1)]
  if sid.startswith('S02D'):ids += [x.replace('S02D','S02V') for x in ids]
  for id in ids:
   p=root/entries['E09.'+id]['clip'];c=json.loads(p.read_bytes());c['actors']['asya'].update(root=a['root'],feet=a['feet'])
   if sid=='S01.P03':
    # Lift the working hand outside the near edge, cross ABOVE the board,
    # touch the existing book, lift again and retract before lowering.
    c['actors']['asya']['hands']['r']['keys']=[[0,3.61,1.65,1.10,0],[1.2,3.64,1.66,1.24,.72],[2.25,3.60,1.59,1.30,1],[3.1,3.57,1.48,1.29,1],[3.78,3.55,1.38,1.219,1],[4.4,3.522,1.294,1.151,1],[6.9,3.515,1.295,1.150,1],[8.45,3.515,1.299,1.152,1],[8.88,3.535,1.35,1.252,1],[9.33,3.57,1.53,1.28,1],[9.82,3.60,1.66,1.25,.9],[10.4,3.60,1.73,1.13,.50],[11,3.59,1.74,1.10,0]]
   write(p,c)
 # The existing next-scene choreography has a different purpose and its own
 # world marks. Rejoin it before 4.5s, maintaining its exact last foot plants.
 for n in (1,2,3,4):
  p=root/entries[f'E09.S03.P{n:02}']['clip'];c=json.loads(p.read_bytes());a=c['actors']['asya'];old=a.pop('feet');a['root'][0]=[0,*coords[-1][-1][1:]]
  for key in a['root'][1:]:
   if key[0]<=.30:key[1:]=list(coords[-1][-1][1:])
  bake(a,c['duration'],prev)
  for side,track in a['feet'].items():
   delta=[x-y for x,y in zip(value(old[side],4.5),value(track,4.5))]
   times=sorted({0.0,2.4,4.5,*[v[0] for v in track if v[0]<4.5],*[v[0] for v in old[side] if v[0]>4.5]})
   a['feet'][side]=[[t,*(value(old[side],t) if t>=4.5 else merge_start(value(track,t),[x+y for x,y in zip(value(track,t),delta)],t))] for t in times]
  write(p,c)
if __name__=='__main__':run(ROOT)
