"""Private targeted early-game witnesses. These are inputs to reproducing shots, not accepted scenes.

The original 17 complete route recipes remain untouched. Each JSON here is an ordinary
choice map accepted by the route oracle/host probe, terminating its overrides at E05.
Replay/checkpoint near the chosen changed scene; eight additional 55-minute reviews
are not required by this tool. No synthetic role or save is authored.
"""
import json, random
from pathlib import Path
from route_oracle import World,SEATS,load,pairs,advance,visible
from make_routes import recipes
ROOT=Path(__file__).with_name('targeted')/'e05'
_STAGES='E01 E02 E03 E04 E05'.split()

def witness(m,sc,route=None,cover=None,seed=0):
 rng=random.Random(seed);route=route if route is not None else {}
 staged=set();spoken=set();w=World();sid=m['start'];h=[]
 while sid and sc[sid]['chapter'] in _STAGES:
  s=sc[sid];h.append(sid)
  for role in SEATS:
   staged.update((sid,role,p['id'],p.get('variant','')) for p in s.get('shots',[]) if visible(p,w,role))
   spoken.update((sid,role,q['lineId']) for q in s['cues'] if q.get('lineId') and visible(q,w,role))
  answers={}
  d=s.get('decision')
  if d:
   opts=pairs(d,w);k=d['key']
   if k in route:answers=route[k]
   elif k=='E05.C01' and cover:answers=dict(zip(SEATS,cover))
   elif cover:answers=opts[rng.randrange(len(opts))]
   else:answers=opts[0]
   assert answers in opts,(sid,k,answers)
  sid=advance(s,w,answers)
 assert sid=='E06.S01'
 return (staged,spoken),w.choices,h

def baseline(m,sc):
 st=set();vo=set();initial=set()
 for r in recipes().values():
  (a,b),chosen,_=witness(m,sc,r);st|=a;vo|=b;initial.add(tuple(chosen['E05.C01'][x] for x in SEATS))
 return st,vo,initial

def expand(count=48):
 m,sc=load();st,vo,seen=baseline(m,sc);baseline_counts=(len(st),len(vo))
 missing=[(f'D{d}',f'V{v}') for d in (1,2,3) for v in (1,2,3) if (f'D{d}',f'V{v}') not in seen]
 # Fixed candidates and order make results reproducible; this is bounded sampling, not
 # a claim of exhaustive coverage. Favor unseen physical setups, then distinct lines.
 bag={}
 for j,cover in enumerate(missing):
  bag[cover]=[witness(m,sc,cover=cover,seed=8000+j*101+i) for i in range(count)]
 out={}
 while bag:
  choice=None;score=(-1,-1)
  for cover,candidates in bag.items():
   for (pictures,lines),r,h in candidates:
    gain=(len(pictures-st),len(lines-vo))
    if gain>score:
     score=gain;choice=cover,pictures,lines,r
  cover,a,b,r=choice;del bag[cover];st|=a;vo|=b
  out['pair-'+''.join(x[1:] for x in cover)]=r
 return dict(sorted(out.items())),baseline_counts,(len(st),len(vo))

if __name__=='__main__':
 routes,prior,now=expand()
 ROOT.mkdir(parents=True,exist_ok=True)
 for name,r in routes.items():(ROOT/(name+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
 print('prior/with eight extra (shot-role tuples, local line appearances)',prior,now)
