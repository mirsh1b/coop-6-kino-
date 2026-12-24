"""Finite QA for the standalone optional film, after the companion patches land.

It checks the actual commit-selected Windows package payload and reads the
same static resources over the real local host.  No archive, runtime download,
or change to campaign state; no artistic or audible claim.
"""
from pathlib import Path, PurePosixPath
from html.parser import HTMLParser
from http.client import HTTPConnection
from urllib.parse import urljoin, urlsplit
import argparse, json, re, sys, threading
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from tools.release.candidate import payload,include,git
from server.main import LANServer, CLIENT_SUFFIXES
SINCE='5cb38eb5bd946269fab52aabcfa6c9377c5549a9'
CODE={'.html','.css','.mjs','.js','.svg'}
# Static optional content must never introduce an audio recording or
# manipulate the two-player state.  The shared public Three vendor is allowed.
AUDIO_CALL=re.compile(r'\b(?:new\s+(?:Audio|AudioContext|webkitAudioContext)|speechSynthesis\s*\.|\.\s*(?:playSound|playAudio)\s*\()|<(?:audio|source)\b|\.(?:ogg|opus|wav|mp3|m4a)(?:["\'?#]|$)',re.I)
STATE_CALL=re.compile(r'\b(?:fetch|WebSocket|EventSource|XMLHttpRequest|sendBeacon)\s*\(|/api/(?:action|join|state)|\blocalStorage\s*\.(?:setItem|removeItem|clear)\s*\(',re.I)
IMPORT=re.compile(r"(?:\bfrom\s*|\bimport\s*(?:\(\s*)?)['\x22]([^'\x22]+)['\x22]")
class Links(HTMLParser):
 def __init__(self):super().__init__();self.files=[]
 def handle_starttag(self,tag,attrs):
  if tag in {'script','img','link'}:
   attr='href' if tag=='link' else 'src'
   val=dict(attrs).get(attr)
   if val:self.files.append(val)
def insist(ok,why):
 if not ok:raise ValueError(why)
def check():
 commit,files,soundtrack,_=payload('HEAD');files=set(files)
 changed=git('diff','--name-only',SINCE,commit,'--','audio','assets/audio','story','art/catalog.json').decode().splitlines()
 insist(not changed,'the independent bonus must not change campaign, private art or the existing sound inventory: '+str(changed))
 base='client/bonus/'
 members=sorted(p for p in files if p.startswith(base))
 actual=sorted(str(p.relative_to(ROOT)).replace('\\','/') for p in (ROOT/base).rglob('*') if p.is_file())
 insist(base+'index.html' in members,'missing optional bonus entry in exact package')
 insist(actual==members,'unpackaged or untracked bonus files: '+str(sorted(set(actual)^set(members))))
 for f in members:
  insist(PurePosixPath(f).suffix.lower() in CLIENT_SUFFIXES,'member not served by host: '+f)
 for path in ('client/bonus/qa/internal.mjs','client/bonus/debug/scratch.js','client/bonus/raw-recording.ogg','client/bonus/private.json','client/bonus/../server/main.py'):
  insist(not include(path),'bonus must not widen the runtime allowlist: '+path)
 refs=set()
 for f in members:
  path=ROOT/f;suffix=path.suffix.lower()
  if suffix not in CODE:continue
  content=path.read_text(encoding='utf-8')
  insist(not AUDIO_CALL.search(content),'optional film is explicitly silent: '+f)
  insist(not STATE_CALL.search(content),'optional film must not use a game-state or network API: '+f)
  discover=[]
  if suffix=='.html':
   h=Links();h.feed(content);discover=h.files
  elif suffix in {'.mjs','.js'}:discover=IMPORT.findall(content)
  for raw in discover:
   if raw.startswith('#') or raw.startswith('data:'):continue
   insist(not raw.startswith('//') and not urlsplit(raw).scheme,'remote resource: '+f)
   # Relative ES modules and HTML both resolve from /bonus/.  No query
   # or fragment may turn a resource into an alternate private grant.
   absolute=urljoin('/'+f[len('client/'):],raw);p=urlsplit(absolute)
   insist(not p.query and not p.fragment,'unexpected cache scope: '+raw)
   if p.path.startswith('/assets/visual/vendor/'):target=p.path[1:]
   else:target='client'+p.path
   insist(target in files,'static dependency omitted from released package: '+target)
   refs.add((p.path,target))
 # No game instance is passed: accidental access to any campaign API
 # would fail instead of mutating the real user's in-progress game.
 replies=[]
 with LANServer(('127.0.0.1',0),ROOT,None) as server:
  task=threading.Thread(target=server.serve_forever,args=(.01,),daemon=True);task.start()
  def get(url):
   with_http=HTTPConnection('127.0.0.1',server.server_port,timeout=5)
   try:
    with_http.request('GET',url);res=with_http.getresponse()
    return res.status,res.getheader('Location'),res.getheader('Content-Type'),res.read()
   finally:with_http.close()
  try:
   status,loc,_,_=get('/bonus');insist(status==308 and loc=='/bonus/','missing canonical route redirect')
   status,_,typ,b=get('/bonus/');insist(status==200 and typ.startswith('text/html'),'missing optional canonical page')
   insist(b==(ROOT/base/'index.html').read_bytes(),'canonical page mismatch')
   for f in sorted(set((f[len('client'):],f) for f in members)|refs):
    url,target=f;status,_,typ,body=get(url)
    insist(status==200 and bool(typ),'bonus dependency not served: '+url)
    insist(body==(ROOT/target).read_bytes(),'HTTP bytes differ from package source: '+target)
    replies.append({'url':url,'path':target,'bytes':len(body),'status':status})
   for url in ('/bonus/qa/internal.mjs','/bonus/%2e%2e/server/main.py','/audio/catalog.json','/assets/audio/936e21608aab3b04.ogg'):
    insist(get(url)[0] in (403,404),'private material became public: '+url)
  finally:server.shutdown();task.join(2)
 return {'commit':commit,'runtimeMembers':members,'http':replies,'canonicalRedirect':308,
         'audioFilesAdded':0,'existingAudioAndCampaignDiff':changed,'silentByDesign':True,'stateApiCallsDetectedInBonusSource':0,'packageCueEntries':len(soundtrack),
         'scope':'exact committed install payload and public HTTP resources; not artistic review'}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--json',type=Path);o=p.parse_args()
 result=check();s=json.dumps(result,ensure_ascii=False,indent=2)
 if o.json:o.json.write_text(s+'\n')
 print(s)
