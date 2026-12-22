"""Carry the real exterior worker and portable lamp across the loss/return edit.
The medical/observer performances, both existing lenses and original audio are retained.
The authored path lands at the original 10s mark before the existing replacement shot."""
import json,math,sys
from pathlib import Path
from copy import deepcopy
from e04_balance import bake
from e04_reels import at
ROOT=Path(__file__).resolve().parents[2]
READ=lambda p:json.loads(p.read_bytes())
def put(p,val):p.write_text(json.dumps(val,ensure_ascii=False,separators=(',',':'))+'\n')
def line(t,*v):return [round(float(t),6),*[round(float(x),6) for x in v]]
def end(q):return q[-1][1:]
def start(q):return q[0][1:]
def mix(a,b,h):return [x+(y-x)*h for x,y in zip(a,b)]
def splice(prev,act,who):
    src=deepcopy(act);dock=(3.72,-.78,1.086);old=prev['actors'][who]
    finish=end(src['root']);p=end(old['root'])
    path=[line(0,*p),line(.42,*p),line(1.43,3.24,-1.14,-32),line(2.61,3.41,-.98,-48),line(3.43,3.49,-.865,-56),line(4.53,3.49,-.865,-55)]
    if who=='denis':path += [line(5.5,3.28,-1.08,-98),line(6.6,2.95,-1.36,-107),line(8.42,2.12,-1.44,-98)]
    else:path += [line(5.55,3.51,-.47,-76),line(6.85,3.48,.06,-94),line(8.4,3.08,.32,108)]
    src['root']=path+[line(9.75,*finish),line(10,*finish)]
    for k in ['neck','spine','drop','elevation']:
        if k not in old:continue
        if k not in src:
            neutral=[0]*len(end(old[k]));src[k]=[line(0,*neutral),line(2,*neutral),line(10,*neutral)]
        src[k]=[line(0,*end(old[k])),line(.42,*end(old[k])),*[[t,*v] for t,*v in src[k] if t>.42]]
    feet=src.pop('feet');bake(src,10,{s:end(q) for s,q in old['feet'].items()})
    for side,tab in src['feet'].items():
        # One last settling step finishes on the exact next film mark, not a reset.
        last=end(feet[side]);t0=9.18 if side=='r' else 9.56;t1=t0+.36
        at0=at(tab,t0);delta=math.dist(at0,last);hold=delta<.002
        src['feet'][side]=[q for q in tab if q[0]<t0]+[line(t0,*at0),line((t0+t1)/2,*[(x+y)/2+(min(.043,delta*.42) if j==2 and not hold else 0)for j,(x,y) in enumerate(zip(at0,last))]),line(t1,*last),line(10,*last)]
        src['feet'][side][0]=line(0,*end(old['feet'][side]))
    ref=prev['props']['p09_exit_lamp']['transform'][-1][1:];dest=[*dock,0,0,0,1]
    trans=[line(0,*ref),line(.42,*ref),line(1.43,3.365,-1.254,1.162,5,0,153,1),line(2.61,3.56,-1.030,1.190,3,0,116,1),line(3.35,3.683,-.841,1.181,1,0,36,1),line(3.96,3.718,-.784,1.108,0,0,4,1),line(4.28,*dest),line(10,*dest)]
    hands=src.setdefault('hands',{});L=deepcopy(old['hands']['l']);L['space']='world';L['pad']='palm_locked';keys=[];grips=[]
    for i in range(81):
        t=i/8;x,y,z,rx,ry,rz,k=at(trans,t);w=at([[0,1],[4.28,1],[4.70,.85],[5.3,0],[10,0]],t)[0]
        if t<(.01 if ref[3]<0 else .425):
            want=end(old['hands']['l']['keys'])[:3]
        else:
            # Measured 105 mm hanger socket; pivot in metres, Blender XYZ to production YZX.
            xr,yr,zr=map(math.radians,(rx,ry,rz));dy=.002*math.cos(xr)-.105*math.sin(xr);dz=.002*math.sin(xr)+.105*math.cos(xr)
            off=(-dy*math.sin(zr),dy*math.cos(zr),dz);target=[x+off[0],y+off[1],z+off[2]];p=at([[0,0],[.35,1]] if ref[3]<0 else [[.42,0],[.94,1]],t)[0]
            # Starting contact is the exact previous rig, not a snapped mathematical centre.
            first=[x,y+.002,z+.105];want=mix(first,target,p)
        keys.append(line(t,*want,w));grips.append(line(t,at([[0,end(old['hands']['l']['grip'])[0]],[3.96,.55],[4.28,.52],[5.3,.12],[10,.12]],t)[0]))
    L['keys']=keys;L['grip']=grips;hands['l']=L
    return src,trans
def build(root=ROOT,nums=(5,6),outcome="loss"):
    root=Path(root);cat=root/'art/units/E09.json';book=READ(cat);shots=book['shots']
    for n in nums:
        row=shots[f'E09.S06.P{n:02}'];prev=shots[f"E09.S05.P{(7 if outcome=='wound' else 5)+(n+1)%2:02}"];cuts={}
        for inside in ['denis','vera']:
            who='denis' if inside=='vera' else 'vera';base=READ(root/row['clip']);old=READ(root/(prev['insideVeraCut']['clip'] if inside=='vera' else prev['clip']))
            actor,tr=splice(old,base['actors'][who],who)
            tail=READ(root/shots[f'E09.S06.P{(19 if outcome=="wound" else (7 if inside=="denis" else 13))+(n+1)%2:02}']['clip'])['actors'][who]
            for k in ('neck','spine','drop'):
                if k in actor:
                    settled=start(tail[k]) if k in tail else [0]*len(end(actor[k]))
                    actor[k]=[row for row in actor[k] if row[0]<10]+[line(10,*settled)]
            base['actors'][who]=actor;base['props']['p09_exit_lamp']['transform']=tr
            # The absent predecessor is not part of this roll or either role's material.
            base['actors'].pop(inside,None)
            prefix='e09_return_wound_lamp' if outcome=='wound' else 'e09_return_lamp';name=f'assets/visual/clips/{prefix}_{n:02}_{inside[0]}.json';put(root/name,base);cuts[inside]=name
        row['woundLampReturn' if outcome=='wound' else 'lossLampReturn']=cuts
    put(cat,book)
if __name__=='__main__':build(nums=tuple(int(a)for a in sys.argv[1:] if a!='--wound') or (5,6),outcome='wound' if '--wound'in sys.argv else 'loss')
