"""Directed catches of free arms at measured path joins on the two existing
cameras. This is data-only blocking: do not touch the rig, spine, feet or
an existing working hand, even between two of its authored contacts.
"""
from pathlib import Path
from math import hypot, sin, tau
import json

# Times are actual root knots seen to cause a wrist reset in the production rig,
# not a per-frame noise filter. Length is in seconds either side of one knot;
# stagger recovery by performer so the crowd does not move in unison.
DIRECT={
 'ce02s01p01':(0,{'denis':[2,2.8,4.35],'portera':[6.4,8.6,10.1],'porterb':[7.5,10.85],'porterc':[8.8],'asya':[4.7,5.6,11.1]}),
 'ce02s01p03':(12,{'portera':[5.2],'porterb':[5.2,7.9,8.6],'portere':[5.2,12.6]}),
 'ce02s02p01':(0,{'denis':[4.5,8.4],'portera':[8.4],'porterc':[11],'portere':[11]}),
 'ce02s02p05':(35,{'timur':[6.6],'denis':[2.2,4.6,7.2,10.2],'vera':[6,10.6]}),
 # No upper-body override of riders using the bed rail across the relocation.
 'ce02s03p01':(0,{'denis':[7.7,12.3],'timur':[2.4,5.3,14],'porterb':[4.6,11.3],'portere':[5.3]}),
 'ce02s03p03':(19,{'asya':[5.4]}),
}
STYLE={'denis':(1.80,.185),'vera':(1.70,.172),'asya':(1.68,.145),'timur':(1.83,.21),
       'portera':(1.77,.185),'porterb':(1.75,.160),'porterc':(1.86,.205),'portere':(1.72,.175)}
def soft(x):
    x=max(0,min(1,x));return x*x*(3-2*x)
def stride(a,b,t):
    length=hypot(b[1]-a[1],b[2]-a[2])
    if length<=.025:return 0
    return sin(tau/.93*length*soft((t-a[0])/(b[0]-a[0])))
def directing(name,clip):
    stem=Path(name).stem;stem=stem[:-1]+str((int(stem[-1])-1)//2*2+1) if stem[-1:].isdigit() else stem
    if stem not in DIRECT:return
    offset,cast=DIRECT[stem]
    assert clip['baked'] and clip['clock']=='shot'
    for role,marks in cast.items():
        a=clip['actors'][role];rt=a['root'];ix={row[0]:i for i,row in enumerate(rt)}
        if not a.get('feet') or a.get('freezeAt') is not None or a.get('tableau'):raise ValueError('Not a measured walk '+role)
        h,span=STYLE[role];hands=a.setdefault('hands',{})
        for side in ['l','r']:
            s=1 if side=='l' else -1;ph=(1.2 if role=='denis'else 2.9 if role=='vera'else 4.7)+(side=='r')
            keys=[]
            for t in marks:
                if t not in ix:raise ValueError(f'Authored join moved: {stem} {role} {t}')
                i=ix[t];prev,cur,nxt=rt[i-1:i+2]
                r=min(span,.32*(cur[0]-prev[0]),.32*(nxt[0]-cur[0]))
                for j in range(13):
                    u=j/12;sec=t+r*(2*u-1);w=soft(u/.18)*soft((1-u)/.18)
                    lo,hi=stride(prev,cur,sec),stride(cur,nxt,sec)
                    g=lo+(hi-lo)*soft(u)
                    # Asya releases her empty left hand slightly lower here.
                    # At equal level the solved wrist still rolls abruptly on the lean.
                    settle=-.020*sin(tau*.5*u)**2 if stem=='ce02s03p03' and role=='asya' and side=='l' else 0
                    keys.append([round(x,6)for x in (sec,s*.232,-(.075+s*.095*g),h*.465+.009*sin((offset+sec)*.73+ph)+settle,w)])
            tr={'space':'local','keys':[[0,*keys[0][1:4],0],*keys,[clip['duration'],*keys[-1][1:4],0]]}
            old=hands.get(side)
            # If it is not precisely our prior delivery, it is not ours. Never
            # replace an artist's existing local/world/zero-weight finger score.
            if old is not None:continue
            if len(keys)>190 or any(v[0]>=w[0] for v,w in zip(keys,keys[1:])):raise ValueError('overlap or too many keys')
            for p in clip.get('props',{}).values():
                bindings=[p['held']]if 'held' in p else p.get('holdChain',[])
                if any(b['actor']==role and b['hand']==side for b in bindings) or p.get('worn',{}).get('actor')==role:
                    raise ValueError('Do not overwrite a hand needed by attached scenery.')
            hands[side]=tr

if __name__=='__main__':
    import sys
    root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[2]
    for base in DIRECT:
        for i in [int(base[-1]),int(base[-1])+1]:
            p=root/f'assets/visual/clips/{base[:-1]}{i}.json';row=json.loads(p.read_bytes());directing(p.name,row)
            p.write_text(json.dumps(row,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n')
