"""Independent, non-graphical oracle for authored paths. Not a substitute for replay/QA.
Domain only: two permanent seats, changing characters, short declarative rules and time in ms.
"""
import copy
import itertools
import json
from pathlib import Path
from dataclasses import dataclass,field
SEATS=('denis','vera')
ABSENT=object()
BASE=Path(__file__).resolve().parents[1]
@dataclass
class World:
    flag:dict=field(default_factory=dict)
    actor:dict=field(default_factory=lambda:{x:x for x in SEATS})
    status:dict=field(default_factory=dict)
    events:dict=field(default_factory=dict)
    answer:dict=field(default_factory=dict)
    choices:dict=field(default_factory=dict)
    def val(self,path):
        group,name=path.split('.',1)
        if group=='state':return self.status.get(name,'healthy')
        return {'flag':self.flag,'actor':self.actor,'answer':self.answer}[group].get(name,ABSENT)
    def test(self,cond):
        if not cond:return True
        assert len(cond)==1,cond
        op,args=next(iter(cond.items()))
        if op=='eq':
            result=self.val(args[0]);return type(result) is type(args[1]) and result==args[1]
        if op=='not':return not self.test(args)
        if op=='all':return all(self.test(c) for c in args)
        if op=='any':return any(self.test(c) for c in args)
        raise ValueError(f'Unsupported condition: {op}')
    def apply(self,e):
        self.flag.update(e.get('set',{}))
        for event in e.get('events',[]):
            old=self.events.setdefault(event['id'],event)
            if old!=event:raise ValueError(('event conflicts with existing id',event['id']))
        for who,to in e.get('status',{}).items():
            if self.status.get(who)=='dead' and to!='dead':raise ValueError(('resurrection',who))
            self.status[who]=to
        for seat,to in e.get('assign',{}).items():
            if to=='available':
                taken={v for k,v in self.actor.items() if k!=seat}
                to=next(c for c in ('timur','asya','lida') if c not in taken and self.status.get(c,'healthy')=='healthy')
            if self.status.get(to)=='dead':raise ValueError(('dead assignment',to))
            self.actor[seat]=to
def load(root=BASE):
    m=json.loads((root/'campaign.json').read_text(encoding='utf8')); scenes={}
    for file in m['episodes']:
        x=json.loads((root/file).read_text(encoding='utf8'))['scenes']
        if scenes.keys() & x.keys():raise ValueError('duplicate scene IDs')
        scenes.update(x)
    return m,scenes
def visible(item,w,seat):
    return item.get('visibility','both') in ('both',seat) and w.test(item.get('when',{})) and (not item.get('ownerCharacter') or item['ownerCharacter']==w.actor[seat])
def options(dec,w,seat):return [o for o in dec[seat]['options'] if w.test(o.get('when',{}))]
def pairs(dec,w):
    first='vera' if dec.get('order')=='veraFirst' else 'denis'
    second=SEATS[0] if first==SEATS[1] else SEATS[1]
    result=[]
    saved=w.answer
    try:
        w.answer={}
        for f in options(dec,w,first):
            w.answer=({first:f['id']} if dec.get('order') in ('veraFirst','denisFirst') else {})
            for s in options(dec,w,second):
                result.append({first:f['id'],second:s['id']})
            w.answer={}
    finally:w.answer=saved
    return result
def advance(scene,w,answers):
    w.answer=answers
    if (d:=scene.get('decision')) is not None:
        w.choices[d['key']]=dict(answers)
    for r in scene.get('rules',[]):
        if w.test(r['when']):w.apply(r['effects'])
    for o in scene.get('outcomes',[]):
        if w.test(o['when']):
            w.apply(o['effects']);w.answer={};return o['next']
    if scene.get('outcomes'):raise ValueError(('uncovered branch',scene['id'],answers))
    w.answer={};return None
def play(route=None,start=None,world=None,root=BASE,snapshot=None):
    """Route is {choice_key:{seat:option_id}}. Unspecified seats choose first legal option."""
    m,scenes=load(root); sid=start or m['start'];w=world if world is not None else World(flag={'edition.standard50':True});hist=[];seen=set()
    while sid is not None:
        if sid in seen:raise ValueError(('cycle in single walk',sid))
        seen.add(sid);s=scenes[sid]
        if snapshot:snapshot(s,w)
        hist.append(sid);selection={}
        if (d:=s.get('decision')) is not None:
            selection=(route or {}).get(d['key'],{});acceptable=[p for p in pairs(d,w) if all(p.get(k)==v for k,v in selection.items())]
            if not acceptable:raise ValueError(('unavailable',sid,d['key'],selection))
            selection=acceptable[0]
        sid=advance(s,w,selection)
    return w,hist
def active_timeline(scene,world,seat):
    clips=sorted((sh['atMs'],sh['atMs']+sh['durationMs'],sh['id']) for sh in scene['shots'] if visible(sh,world,seat) and not sh.get('alternate'))
    cursor=0
    for a,z,ident in clips:
        if a!=cursor or z<=a:raise ValueError(('gap or overlap',scene['id'],seat,cursor,a,z,ident))
        cursor=z
    if cursor!=scene['durationMs']:raise ValueError(('end mismatch',scene['id'],seat,cursor,scene['durationMs']))
    return clips
def audio_overlap(scene,w,seat,catalog):
    end=0;bad=[];unmeasured=set()
    for c in sorted(scene['cues'],key=lambda x:x['atMs']):
        if 'lineId' not in c or not visible(c,w,seat):continue
        row=catalog.get(c['lineId'])
        if not row:
            unmeasured.add(c['lineId']);continue
        t=c['atMs']; z=t+row['durationMs']
        if t<end:bad.append((c['lineId'],'overlap',end-t))
        if z>scene['durationMs']:bad.append((c['lineId'],'truncated',z-scene['durationMs']))
        end=max(end,z)
    return bad,unmeasured
def ranges_ms(ranges):
    ranges=sorted(ranges);total=0;end=0
    for a,z in ranges:
        if z<a or a<0:raise ValueError(ranges)
        total+=max(0,z-max(a,end));end=max(z,end)
    return total
