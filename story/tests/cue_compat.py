"""Independent conservative condition solver for audio QA; never loaded by game runtime."""
import collections,functools,itertools,json
def satisfiable(cs):
 dom=collections.defaultdict(list)
 def scan(c):
  if not c:return
  k,v=next(iter(c.items()))
  if k=='eq':
   if v[1] not in dom[v[0]]: dom[v[0]].append(v[1])
  elif k=='not':scan(v)
  else:
   for q in v:scan(q)
 for c in cs:scan(c)
 def ev(c,d):
  if not c:return True
  k,v=next(iter(c.items()))
  if k=='eq':return d.get(v[0])==v[1] and type(d.get(v[0])) is type(v[1])
  if k=='all':return all(ev(h,d) for h in v)
  if k=='any':return any(ev(h,d) for h in v)
  return not ev(v,d)
 keys=list(dom)
 for cc in itertools.product(*(dom[k]+['~unlisted~'] for k in keys)):
  d=dict(zip(keys,cc))
  if all(ev(c,d) for c in cs):return True
 return False
@functools.lru_cache(maxsize=4096)
def both(a,b):return satisfiable([json.loads(a),json.loads(b)])
def common(a,b):
 if a['visibility']!=b['visibility'] and 'both' not in (a['visibility'],b['visibility']):return False
 if a.get('ownerCharacter') and b.get('ownerCharacter') and a['ownerCharacter']!=b['ownerCharacter']:return False
 return both(json.dumps(a.get('when',{}),sort_keys=True),json.dumps(b.get('when',{}),sort_keys=True))
