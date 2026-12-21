"""Authoring-only, deterministic non-destructive merges of independent staged units.
This does not change runtime authorization or enable media outside a private unit."""
import json,re
from pathlib import Path
KEY=re.compile(r'^(E[0-9]{2})\.S[0-9]{2}[A-Z]?\.P[0-9]{2}$')
HQ_KEY=re.compile(r'^(E07)\.S(?:02|04)\.P[0-9]{2}\.HQ$')
def check(unit,ep):
 if not isinstance(unit,dict) or set(unit)!={'schema','shots'} or type(unit['schema']) is not int or unit['schema']!=1 or not isinstance(unit['shots'],dict):raise ValueError('invalid chapter unit')
 for k,v in unit['shots'].items():
  m=KEY.fullmatch(k) or HQ_KEY.fullmatch(k)
  if not m or m[1]!=ep or not isinstance(v,dict) or not v:raise ValueError('invalid or cross-chapter staging key')
 return unit
def combine(base,patch,ep,signed,replace=False):
 a=check(base,ep);b=check(patch,ep)
 if set(b['shots'])!=set(signed):raise ValueError('unexpected authoring scope')
 conflict={k for k in b['shots'] if k in a['shots'] and a['shots'][k]!=b['shots'][k]}
 if conflict and not replace:raise ValueError('different assigned material already exists')
 return {'schema':1,'shots':{**a['shots'],**b['shots']}}
def write(root,episode,patch,signed,replace=False):
 if not re.fullmatch(r'E\d\d',episode):raise ValueError('invalid chapter')
 path=Path(root)/'art/units'/(episode+'.json');base=json.loads(path.read_bytes()) if path.is_file() else {'schema':1,'shots':{}}
 data=combine(base,patch,episode,signed,replace);path.parent.mkdir(exist_ok=True,parents=True);path.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n');return data
