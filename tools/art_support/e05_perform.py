"""Private, measured E05 performance in Blender XYZ metres; not rendered acceptance.
A single physical score becomes two separately cropped camera tickets. Neither raw
stage, off-camera private actors, nor another person's dialogue or card is projected.
Run: python tools/art_support/e05_perform.py --chapters 6 [7 ...] --write
"""
from bisect import bisect_right
from copy import deepcopy
from pathlib import Path
import math,json,sys,argparse
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/art_units'))
from e04_balance import bake,simplify
D,V,L,Z,M='denis','vera','hall_lev','hall_zoya','hall_miron'
MODELS={D:1,V:2,L:21,Z:22,M:23}
SET='assets/visual/e05_reading.glb'
SPLITS=(0.,12.,24.,38.,60.)
ANCH=json.loads((ROOT/'art/support/e05_reading.json').read_text())
PIV={k:tuple(v) for k,v in ANCH['pivots'].items()}
BASE_NODES=frozenset(PIV)
DETAIL_PATH=ROOT/'art/support/e05_detail.json'
DETAIL=json.loads(DETAIL_PATH.read_text()) if DETAIL_PATH.is_file() else {'pivots':{},'asset':None}
EXTRA={k:tuple(v) for k,v in DETAIL['pivots'].items()}
if BASE_NODES&EXTRA.keys():raise ValueError('colliding set/dressing node')
PIV.update(EXTRA)
R10_PATH=ROOT/'art/support/e05_receipts.json'
R10=json.loads(R10_PATH.read_text()) if R10_PATH.is_file() else {'pivots':{},'asset':None}
EXTRA10={k:tuple(v) for k,v in R10['pivots'].items() if k not in EXTRA}
if BASE_NODES&EXTRA10.keys() or (R10['pivots'] and not all(tuple(R10['pivots'].get(k,[]))==v for k,v in EXTRA.items())):raise ValueError('incompatible physical receipt layer')
PIV.update(EXTRA10)
def add_receipts(p):
    for k in EXTRA10:p[k]={'transform':[[0,0,0,0,0,0,0,1.]]}
    for k in ('new_mark_m','mark_lev'):hidden(p,k,0,True)
def add_detail(p):
    for k in EXTRA:p[k]={'transform':[[0,0,0,0,0,0,0,1.]]}
    for k in ('empty_packet','mark_z'):hidden(p,k,0,True)

HE={D:1.80,V:1.70,L:1.76,Z:1.62,M:1.85}
BOX=('return_box','box_lid','box_insert','blue_thread','thimble')
COAT=('wool_coat','coat_pocket_l','coat_pocket_r')
def rnd(n):return round(n,5)
def lookup(keys,t,angular=False):
    if t<=keys[0][0]:return keys[0][1:]
    if t>=keys[-1][0]:return keys[-1][1:]
    j=bisect_right([k[0] for k in keys],t);a,b=keys[j-1:j+1];v=(t-a[0])/(b[0]-a[0]);f=v*v*(3-2*v)
    result=[x+(y-x)*f for x,y in zip(a[1:],b[1:])]
    if angular:result[2]=a[3]+((b[3]-a[3]+540)%360-180)*f
    return result
def put(keys,t,*v):
    if not all(math.isfinite(a) for a in (t,*v)):raise ValueError((t,v))
    keys[:]=[k for k in keys if k[0]!=t]+[[t,*v]];keys.sort(key=lambda k:k[0])
def clipnode(node,start,end,name=''):
    if isinstance(node,dict):return {k:clipnode(v,start,end,k) for k,v in node.items()}
    if not isinstance(node,list) or not node:return node
    if isinstance(node[0],dict):return [clipnode(r,start,end) for r in node]
    if not isinstance(node[0],list):return node
    times={start,end,*[k[0] for k in node if start<k[0]<end]}
    for a,b in zip(node,node[1:]):
        if a[1:]==b[1:]:continue
        lo,hi=max(a[0],start),min(b[0],end)
        if hi>lo and (a[0]<start or b[0]>end): # preserve eased trajectory where clipped by an edit
            count=math.ceil((hi-lo)/.45);times.update(lo+(hi-lo)*i/count for i in range(1,count))
    return [[rnd(t-start),*[rnd(x) for x in lookup(node,t,name=='root')]] for t in sorted(times)]
def face_to(x,y,tx,ty):return rnd(math.degrees(math.atan2(tx-x,-(ty-y))))
def base_props():
    return {k:{'transform':[[0,0,0,0,0,0,0,1.]]} for k in ANCH['pivots']}
def moved(st,k,t,x,y,z,rx=0,ry=0,rz=0):
    a=PIV[k];put(st[k]['transform'],t,x-a[0],y-a[1],z-a[2],rx,ry,rz,1)
def relative(st,k,t,x=0,y=0,z=0,rx=0,ry=0,rz=0):
    put(st[k]['transform'],t,x,y,z,rx,ry,rz,1)
def shifts(st,keys,seq):
    for k in keys:
        for t,x,y,z in seq:relative(st,k,t,x,y,z)
def hidden(st,k,t,on):
    put(st[k].setdefault('visible',[]),t,int(not on))
def location(st,k,t):
    return tuple(x+y for x,y in zip(PIV[k],lookup(st[k]['transform'],t)[:3]))
def prop_path(st,k,*seq):
    for p in seq:moved(st,k,*p)
def root(a,r,*seq):
    for p in seq:
        v=(p[0],p[1],p[2],face_to(p[1],p[2],p[3],p[4])) if len(p)==5 else p;put(a[r]['root'],*v)
def turn(a,r,t,tx,ty):
    x,y,_=lookup(a[r]['root'],t,True);root(a,r,(t,x,y,tx,ty))
def look(a,r,*seq):
    for p in seq:put(a[r].setdefault('neck',[]),*p)
def lean(a,r,*seq):
    for p in seq:put(a[r].setdefault('spine',[]),*p)
def drop(a,r,*seq):
    for p in seq:put(a[r].setdefault('drop',[]),*p)
def stand(marks):
    return {r:{'root':[[0,*v]],'spine':[[0,2,0,0]],'neck':[[0,2,0,0]]} for r,v in marks.items()}
def hand(a,r,s,*seq):
    h=a[r].setdefault('hands',{}).setdefault(s,{'space':'world','pad':'palm','keys':[],'grip':[]})
    for t,x,y,z,alpha,grip in seq:
        put(h['keys'],t,x,y,z,alpha);put(h['grip'],t,grip)
def hold(st,k,r,s,weights,offset=None):
    item={'actor':r,'hand':s,'socket':'palm','weight':weights}
    if offset:item['offset']=offset
    st[k].setdefault('holdChain',[]).append(item)
def fixed(st,k,t):return (t,*PIV[k])
def inherit(earlier):
    """Continue actual last roots, active hand attachment and props. No hard cut teleports."""
    a0,p0,_,_=earlier();a={};p={}
    for role,actor in a0.items():
        dest={}
        for k in ('root','neck','spine','drop','elevation'):
            if k in actor:dest[k]=[[0,*lookup(actor[k],60,k=='root')]]
        for k,h in actor.get('hands',{}).items():
            val=lookup(h['keys'],60);gr=lookup(h['grip'],60)
            dest.setdefault('hands',{})[k]={'space':h['space'],'pad':h.get('pad','palm'),'keys':[[0,*val]],'grip':[[0,*gr]]}
            if val[-1]>.5:
                # The last cut has landed. Unless later respecified, withdraw a released hand naturally.
                dest['hands'][k]['keys'].append([.8,*val[:3],0])
                dest['hands'][k]['grip'].append([.8,.12])
        if actor.get('feet'):
            dest['_previousFeet']={k:tuple(lookup(track,60)) for k,track in actor['feet'].items()}
        a[role]=dest
    for name,obj in p0.items():
        q={}
        for k in ('transform','visible'):
            if k in obj:q[k]=[[0,*lookup(obj[k],60)]]
        for h in obj.get('holdChain',[]):
            v=lookup(h['weight'],60)[0]
            if v>.001:q.setdefault('holdChain',[]).append({**h,'weight':[[0,v]]})
        p[name]=q
    return a,p
def seated_feet(a,r,t0,t1,release=60):
    # Anchor heels in front of the occupied seat for the seated pose, at metric floor height.
    actor=a[r];feet=bake(actor,60,actor.pop('_previousFeet',None))
    vel=.27;marks={}
    for side,sg,delay in [('l',1,0),('r',-1,.17)]:
        track=feet[side];start=lookup(track,t0+delay);rt=lookup(actor['root'],t1,True);theta=math.radians(rt[2])
        end=(rt[0]+sg*.155*math.cos(theta)+vel*math.sin(theta),rt[1]+sg*.155*math.sin(theta)-vel*math.cos(theta),.075)
        here=[x for x in track if x[0]<t0+delay]
        here.extend([[t0+delay,*start],[(t0+t1)/2+delay,(start[0]+end[0])*.5,(start[1]+end[1])*.5,.123],[t1+delay,*end]])
        if release<59:
            goal=lookup(track,min(60,release+.7));here.extend([[release,*end],[release+.65,*goal]])
            here.extend(x for x in track if x[0]>release+.65)
        else:here.append([60,*end])
        actor['feet'][side]=here
def finish(a):
    for ac in a.values():bake(ac,60,ac.pop('_previousFeet',None))
def cameras(x):return [[float(t),*map(float,xyz),*map(float,target),lens] for t,xyz,target,lens in x]
# Offset the seven obstructed working-side dollies. The aim, lens, timing,
# piece of evidence, actors and per-role prop filters stay exactly authored.
# A small amount of the original eye drift remains; the camera no longer
# follows the character's back straight into the table close-up.
READING_AISLES = {
    (6, 5): ((-1.7, 0.0, 0.7), (-1.12, -1.3345, 0.1818)),
    (7, 5): ((-1.32, 0.281, 0.7), (-1.0696, -1.0152, 0.2748)),
    (7, 6): ((1.699, 1.234, 0.7), (0.9544, -1.351, 0.3084)),
    (8, 6): ((0.649, -0.721, 0.98), (0.88, -0.9655, 0.1825)),
    (9, 6): ((0.949, 0.202, 0.7), (0.3769, -0.4325, 0.36)),
    (10, 5): ((-1.35, 0.0, 0.7), (-1.3194, -1.516, 0.7429)),
    (10, 6): ((1.32, 0.281, 0.7), (0.9535, -1.1478, 0.4178)),

}
def clearer_aisle(ch,n,track):
    config=READING_AISLES.get((ch,n))
    if config is None:return track
    side,old=config
    for key in track:
        for i in range(3):
            aim=key[i+4]
            key[i+1]=round(aim+side[i]+.22*(key[i+1]-aim-old[i]),6)
    return track

def make_reels(ch,a,p,cams,private=None):
    private=private or {};finish(a);out={};rows={}
    for i,beats in enumerate(zip(SPLITS,SPLITS[1:])):
        start,end=beats
        for seatnum,r in enumerate((D,V)):
            n=1+i*2+seatnum;sid=f'E05.S{ch:02}.P{n:02}'
            allow,prop_allow=private.get(n,(tuple(a),tuple(p)))
            aa={k:v for k,v in a.items() if k in allow}
            pp=deepcopy(p)
            for k,v in pp.items():
                if k not in prop_allow:
                    # Clear nonparticipating default objects physically: no transfer key or foreign grip leaks.
                    pp[k]={'visible':[[0,0]]}
                elif 'holdChain' in v:
                    v['holdChain']=[h for h in v['holdChain'] if h['actor'] in aa]
                    if not v['holdChain']:del v['holdChain']
            clip={'version':1,'clock':'shot','duration':end-start,'camera':clearer_aisle(ch,n,cameras(cams[n])),'actors':clipnode(aa,start,end),'props':clipnode(pp,start,end)}
            for actor in clip['actors'].values():
                for foot,keys in actor.get('feet',{}).items():
                    if len(keys)>192:
                        # Preserve bounded world-space foot placement; the schema's cap is fixed.
                        reduced=simplify(keys,.0075)
                        if len(reduced)>192:raise ValueError('divide the shot or reduce travel; do not lower accuracy')
                        actor['feet'][foot]=reduced
            fp=f'assets/visual/clips/e05_h{ch:02}_{n:02}.json'
            cast=[{'role':k,'model':f'assets/visual/actor{MODELS[k]:02}.glb'} for k in aa]
            rows[sid]={'set':'reading_hall','setup':'measured','model':SET,'cast':cast,'clip':fp}
            if set(pp)&EXTRA10.keys():rows[sid]['dressing']={'model':R10['asset']}
            elif set(pp)&EXTRA.keys():rows[sid]['dressing']={'model':DETAIL['asset']}
            out[fp]=clip
    return rows,out
def write(rows,clips,root=ROOT):
    target=root/'art/units/E05.json';target.parent.mkdir(parents=True,exist_ok=True)
    unit=json.loads(target.read_text()) if target.exists() else {'schema':1,'shots':{}}
    if unit.get('schema')!=1:raise ValueError('unknown existing E05 unit format')
    for r in rows.values():
        for p in [r['model'],*[q['model'] for q in r['cast']],*([r['dressing']['model']] if 'dressing' in r else [])]:
            if not (root/p).is_file():raise ValueError('cannot stage a missing full asset '+p)
    for k,v in clips.items():
        dest=root/k;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(v,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')
    unit['shots'].update(rows);unit['shots']=dict(sorted(unit['shots'].items()))
    target.write_text(json.dumps(unit,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
def produce(chapter):
    if chapter==6:from e05_s06 import score
    elif chapter==7:from e05_s07 import score
    elif chapter==8:from e05_s08 import score
    elif chapter==9:from e05_s09 import score
    elif chapter==10:from e05_s10 import score
    else:raise ValueError(chapter)
    rows,clips=make_reels(chapter,*score())
    if chapter==6:
        from e05_s06 import finish_box_pickup
        finish_box_pickup(clips)
    return rows,clips
if __name__=='__main__':
    args=argparse.ArgumentParser();args.add_argument('--chapters',nargs='+',type=int,required=True);args.add_argument('--write',action='store_true');q=args.parse_args()
    for ch in q.chapters:
        rows,clips=produce(ch)
        if q.write:write(rows,clips)
        print(f'E05.S{ch:02}: {len(rows)} independently scoped measured clips')
