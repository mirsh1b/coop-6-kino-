"""Generate scene-specific outcome staging; never change the first shift or story data.

The repeated lens and room are intentional. The two viewers see one shared
physical leaf. Only the resolved print and actually present performers load.
"""
from pathlib import Path
import json
from math import cos, sin, pi
from e02_street_reels import MODELS, hand, tr, write
from e04_balance import bake
from e04_reels import at
from e06_relief_walk import bounded_linear
from e10_printer_return import ROOT, V, PAPER, LOCK, TIMES, P, actors, h, layer, pose, register, spot
from e10_printer_tray import ROOM, shape, tray

LIP = (-1.566, .687, .925)


def cuff(w):
    # The left office chair remains empty. A dry folded sleeve straddles the crest of its back.
    node='return_dry_sleeve'
    w.mat('sleeve_wool','4c5450',.95)
    w.mat('sleeve_inner','363c39',.99)
    w.mat('sleeve_thread','787a68',.96)
    pairs=[
        (-1.39,1.63,.823,.087),(-1.39,1.664,.897,.107),
        (-1.365,1.701,.936,.111),(-1.350,1.738,.926,.110),
        (-1.338,1.765,.871,.103),(-1.33,1.779,.824,.083)]
    def edge(p,sign,dz=0):
        x,y,z,d=p
        return (x+sign*d,y,z+dz)
    for i,(a,b) in enumerate(zip(pairs,pairs[1:])):
        w.quad(node,'sleeve_wool',edge(a,-1),edge(a,1),edge(b,1),edge(b,-1))
        w.quad(node,'sleeve_inner',edge(a,-1,-.013),edge(b,-1,-.013),edge(b,1,-.013),edge(a,1,-.013))
        for sign in (-1,1):
            w.quad(node,'sleeve_inner',edge(a,sign),edge(b,sign),edge(b,sign,-.013),edge(a,sign,-.013))
            w.tube(node,'sleeve_thread',edge(a,sign*.91,.001),edge(b,sign*.91,.001),.0014,6)
    for x in (-1.356,-1.318):
        w.tube(node,'sleeve_inner',(x,1.773,.849),(x,1.774,.854),.006,9)


def mug(w):
    # Glazed enamel cup with an actual hollow rim and handle (local coords).
    node='return_blue_cup'
    w.mat('blue_enamel','295b83',.36,.15)
    w.mat('cup_rim','ccd4cf',.36,.28)
    w.mat('cup_inner','97b1bc',.51,.1)
    w.tube(node,'blue_enamel',(0,0,.006),(0,0,.011),.033,24)
    w.tube(node,'cup_inner',(0,0,.012),(0,0,.014),.030,24)
    for i in range(24):
        a,b=i*pi/12,(i+1)*pi/12
        def p(r,z,t):return (r*cos(t),r*sin(t),z)
        w.quad(node,'blue_enamel',p(.033,.008,a),p(.033,.008,b),p(.039,.086,b),p(.039,.086,a))
        w.quad(node,'cup_inner',p(.034,.083,a),p(.034,.083,b),p(.031,.012,b),p(.031,.012,a))
        w.quad(node,'cup_rim',p(.034,.083,a),p(.039,.086,a),p(.039,.086,b),p(.034,.083,b))
    def loop(i):
        t=-pi/2+i*pi/12
        return (.035+.033*cos(t),0,.049+.025*sin(t))
    for i in range(12):
        w.tube(node,'blue_enamel',loop(i),loop(i+1),.006,8)


def cup_at(t):
    x,y,z=(-1.70,.691,.888);ax,ay,az=(-1.562,.686,.803)
    travel=h(t,1.9,5.25)
    return (x+(ax-x)*travel,y+(ay-y)*travel,z+(az-z)*travel+.059*sin(pi*travel))


def leaf_props(leaf_pose=pose):
    sheet=[];ink=[]
    for t in TIMES:
        x,y,z,tilt=leaf_pose(t)
        sheet.append([t,x-P[0],y-P[1],z-P[2],tilt,0,0])
        ink.append([t,x,y,z,tilt,0,0])
    return {'sheet':{**tr(*sheet),'visible':[[0,1],[20,1]]},'final_form_ink':tr(*ink)}


def stage_loss(kind):
    cast=actors();props=leaf_props()
    if kind=='D':
        vera=cast['vera']
        # The surviving partner releases the actual printer lip before any movement;
        # start from her own side, not from the missing partner's chair.
        vera['root']=[[0,-1.17,.88,-70],[.8,-1.155,.91,-68],[2.2,-1.121,.944,-67],[4.35,-1.105,.978,-69],*vera['root'][3:]]
        vera['spine'][:2]=[[0,26,2,0],[.4,22,2,0]]
        vera['drop'][:2]=[[0,-.15],[.4,-.14]]
        keys=[]
        for t in TIMES:
            approach=h(t,.28,5.9);target=spot(t,-.101,-.116,.0045)
            position=[a+(b-a)*approach for a,b in zip(LIP,target)]
            keep=at([[0,1],[.12,1],[.27,0],[4.5,0],[6.15,.22],[7.2,.72],[7.68,1],[20,1]],t)[0]
            keys.append([t,*position,keep])
        hand(vera,'r',keys,[[0,.20],[.27,.0],[4.5,.0],[7.68,.25],[20,.25]])
        vera['hands']['r']['pad']='palm_locked'
        bake(vera,20)
        vera['feet']={k:bounded_linear(v)for k,v in vera['feet'].items()}
        del cast['denis']
    elif kind=='V':
        # The surviving partner lays the blue enamel cup down with the spare hand;
        # the hand already assigned to the sheet keeps the original unbroken grip.
        denis=cast['denis']
        denis['drop']=[[t,v-.071*h(t,3.8,5.25)*(1-h(t,5.35,6.6))]for t,v in denis['drop']]+[[5.25,-.219],[5.60,-.207]]
        denis['drop'].sort()
        held=[]
        for t in TIMES:
            x,y,z=cup_at(t);weight=at([[0,1],[5.25,1],[5.63,0],[20,0]],t)[0]
            held.append([t,x+.063,y,z+.049,weight])
        hand(cast['denis'],'r',held,[[0,.58],[5.25,.58],[5.63,.09],[20,.05]])
        cast['denis']['hands']['r']['pad']='palm_locked'
        props['return_blue_cup']=tr(*[[t,*cup_at(t)] for t in TIMES])
        del cast['vera']
    else:
        raise ValueError('not a solo print')
    return cast,props


def create_loss(root=ROOT):
    root=Path(root);shape(root);rows={}
    for kind,scenery in [('D',cuff),('V',mug)]:
        cast,props=stage_loss(kind)
        clip=V+f'clips/e10_final_printer_{kind.lower()}.json'
        write(root/clip,dict(version=1,clock='shot',baked=True,duration=20,camera=[[0,*LOCK],[20,*LOCK]],actors=cast,props=props))
        for e in PAPER:
            w=layer(e);tray(w);scenery(w);mod=V+f'e10_return_printer_{kind.lower()}{e.lower()}.glb';w.emit(root/mod)
            rows['E10.PR.'+kind+e]=dict(set='office',setup='return-printer',model=ROOM,
                cast=[dict(role=r,model=V+MODELS[r]+'.glb') for r in cast],dressing={'model':mod},clip=clip)
    register(root,rows)

def create_mutual(root=ROOT):
    # Explicit migration of our four existing M rows. Unrelated or independently
    # changed rows are not rewritten.
    root=Path(root);shape(root)
    path=root/'art/catalog.json';book=json.loads(path.read_bytes())
    for e in PAPER:
        key='E10.PR.M'+e;r=book['shots'][key]
        mod=V+'e10_return_printer_ink'+('' if e=='A' else '_'+e.lower())+'.glb'
        if r['model'] not in (V+'set01.glb',ROOM) or r['dressing']!={'model':mod} or r['clip']!=V+'clips/e10_final_printer_ma.json':
            raise ValueError('conflicting mutual print '+key)
        w=layer(e);tray(w);w.emit(root/mod);r['model']=ROOM
    path.write_text(json.dumps(book,ensure_ascii=False,separators=(',',':'))+'\n')


if __name__=='__main__':
    import sys
    if '--mutual' in sys.argv:create_mutual()
    else:create_loss()
