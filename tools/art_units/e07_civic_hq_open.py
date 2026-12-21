"""E07.S02 first 17 seconds, prior consent respected, two actual substitute bodycams.
A wounded lead never reappears in another uniform. The nearby worker or the
driver performs the action; no unseen hand lifts a seal from the desk.
"""
from pathlib import Path
from copy import deepcopy
import sys
from e02_street_reels import ROOT,load,write
from e07_civic_observer import bodylens
from e07_civic_take import curve
from merge_unit import write as merge
V='assets/visual/'
def gazes(r,mode,a):
 # Origins are taken from the real moving subordinates' spines and are not
 # moved to the absent player's place. Follow visible physical items or faces.
 car=a['props']['civic_wagon']['transform'];player=a['actors'];D=17
 def carpoint(t,x,y,z):p=curve(car,t);return [p[0]+x,p[1]+y,z]
 def face(t,p):q=curve(player[p]['root'],t);return [q[0],q[1],1.46 if p=='lida' else 1.49]
 mark=[[0,0],[1.84,0],[4.12,0],[6.36,0],[8.49,0],[10.61,0],[12.72,0],[14.68,0],[17,0]]
 if r=='timur' and mode=='R1':plans=[('car',[.30,1.10,1.09],25),('car',[.10,1.23,1.15],27),('person','lida',29),('person','lida',34),('person','lida',33),('car',[-.27,.52,1.28],32),('car',[-.27,.52,1.28],28),('room',[0,4.76,1.30],25),('room',[1.88,3.56,1.16],25)]
 elif r=='asya' and mode=='R1':plans=[('car',[.58,.85,1.03],26),('car',[.58,.85,1.03],28),('person','timur',28),('person','timur',31),('car',[.86,-.11,1.09],30),('car',[.86,-.11,1.09],31),('person','timur',29),('room',[.20,4.75,1.20],27),('room',[.32,3.78,1.12],25)]
 elif r=='timur':plans=[('car',[.47,.67,1.23],26),('car',[.58,.68,1.15],30),('car',[.65,.71,1.21],32),('car',[.64,.72,1.23],32),('car',[.65,.67,1.24],32),('person','asya',28),('car',[.27,1.24,1.18],28),('room',[.18,4.48,1.24],25),('room',[1.88,3.56,1.16],25)]
 else:plans=[('car',[.63,-1.37,1.02],26),('car',[.89,-1.40,1.01],28),('car',[.94,-1.59,.98],33),('car',[.945,-1.62,.955],36),('car',[.945,-1.62,.955],38),('car',[.945,-1.62,.955],34),('person','timur',27),('room',[.29,4.67,1.19],26),('room',[.32,3.78,1.12],25)]
 out=[]
 for (t,_),(kind,val,mm) in zip(mark,plans):
  q=carpoint(t,*val) if kind=='car' else face(t,val) if kind=='person' else val
  out.append([t,*q,mm])
 return out
def create(root=ROOT,source=None):
 root=Path(root);src=Path(source or root);book=load(src/'art/units/E07.json')['shots'];rows={}
 for n in range(1,5):
  key=f'E07.S02.P{n:02}';before=book[key];a=load(src/before['clip']);remote='denis' if n%2 else 'vera';r='timur' if n%2 else 'asya';mode='R1' if n<=2 else 'R2'
  a['actors'].pop(remote)
  # In the original positive option a seal is lifted by the field Denis.
  # He is remote on this cut. Keep it on its original mark; Lida's separate
  # note and the existing legal vote remain intact.
  if n==1:
   rows0=a['props']['civic_wet_seal']['transform'];a['props']['civic_wet_seal']['transform']=[[0,*rows0[0][1:]],[17,*rows0[0][1:]]]
  a['camera']=bodylens(r,a['actors'][r],gazes(r,mode,a));path=V+f'clips/e07_civic_hq{n:02}.json'
  write(root/path,a);item=deepcopy(before);item['clip']=path;item['cast']=[c for c in item['cast'] if c['role']!=remote];rows[key+'.HQ']=item
 merge(root,'E07',{'schema':1,'shots':rows},rows)
if __name__=='__main__':create(*sys.argv[1:])
