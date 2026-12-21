"""Audit every declared voice ID against source data and fully decoded audio.

Read-only, offline. Requires Python, NumPy and libsndfile with Opus support
(or ffmpeg as a fallback). Does not infer perceptual or two-client acceptance.
"""
import argparse, csv, ctypes as C, ctypes.util, hashlib, json, os, re, shutil, subprocess
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
ID=re.compile(r'E[0-9]{2}\.L[0-9]{3}')
URL=re.compile(r'/assets/audio/[a-f0-9]{16}\.ogg')
def checked(ok,detail):
 if not ok: raise ValueError(detail)
def refs(value):
 if isinstance(value,dict):
  for v in value.values():yield from refs(v)
 elif isinstance(value,list):
  for v in value:yield from refs(v)
 elif isinstance(value,str) and ID.fullmatch(value):yield value
class Info(C.Structure):
 _fields_=[('frames',C.c_int64),('rate',C.c_int),('channels',C.c_int),('format',C.c_int),('sections',C.c_int),('seekable',C.c_int)]
def decoder():
 name=ctypes.util.find_library('sndfile')
 if name:
  s=C.CDLL(name);s.sf_open.argtypes=(C.c_char_p,C.c_int,C.POINTER(Info));s.sf_open.restype=C.c_void_p
  s.sf_readf_float.argtypes=(C.c_void_p,C.POINTER(C.c_float),C.c_int64);s.sf_readf_float.restype=C.c_int64
  s.sf_close.argtypes=(C.c_void_p,)
  def decode(path):
   info=Info();f=s.sf_open(os.fsencode(path),16,C.byref(info));checked(f,'decoder rejected file')
   try:
    checked(info.rate>0 and 0<info.channels<=8 and 0<info.frames<=info.rate*180,'invalid speech length/format')
    data=(C.c_float*(info.frames*info.channels))()
    n=s.sf_readf_float(f,data,info.frames);checked(n==info.frames,'partial decode')
    return np.ctypeslib.as_array(data),n*1000/info.rate
   finally:s.sf_close(f)
  return decode,'libsndfile'
 exe=shutil.which('ffmpeg')
 checked(exe,'install libsndfile with Opus support or ffmpeg')
 def decode(path):
  raw=subprocess.check_output([exe,'-nostdin','-v','error','-i',str(path),'-map','0:a:0','-ac','1','-ar','48000','-f','f32le','-'])
  a=np.frombuffer(raw,'<f4');return a,len(a)*1000/48000
 return decode,'ffmpeg'
def audit(root):
 src={};get=lambda p: json.loads(src[p])
 def add(p):src[p]=(root/p).read_bytes()
 for p in ['audio/catalog.json','audio/voices.json','audio/casting/manifest.json','story/campaign.json']:add(p)
 episodes=['story/'+p for p in get('story/campaign.json')['episodes']]
 for p in episodes:add(p)
 sheets=sorted(p.relative_to(root).as_posix() for p in (root/'story/production').glob('lines-*.tsv'))
 sheet={}
 for p in sheets:
  add(p)
  for row in csv.DictReader(src[p].decode('utf8').splitlines(),delimiter='\t'):
   k=row['id'];checked(k not in sheet,'duplicate line in production sheets: '+k);sheet[k]=row
 c=get('audio/catalog.json');voices=get('audio/voices.json');casting=get('audio/casting/manifest.json')
 declared=set(i for p in episodes for i in refs(get(p)))
 checked(set(c)==set(sheet)==declared,'chapter, production and catalog ID sets differ')
 speakers={v['speaker'] for v in c.values()}
 checked(speakers==set(voices)==set(casting) and len(voices)==len(set(voices.values())),'missing or reused voice assignment')
 for speaker,row in casting.items():checked(row['voiceId']==voices[speaker], 'casting assignment differs')
 unique={}
 for key,row in sorted(c.items()):
  checked(all(row[k]==sheet[key][k]for k in ('text','speaker','bus')),'subtitle, speaker or channel mismatch: '+key)
  checked(row['text'].strip() and row['voiceId']==voices[row['speaker']],'empty text or wrong performer: '+key)
  u=row['url'];checked(URL.fullmatch(u) and u.split('/')[-1]==row['sha256'][:16]+'.ogg','invalid file address: '+key)
  if u in unique:checked(all(unique[u][k]==row[k]for k in ('text','speaker','voiceId','bus','sha256','durationMs','segments')),'non-identical reads share an asset')
  unique[u]=row
 decode,impl=decoder()
 def inspect(item):
  u,row=item;p=root/u[1:];checked(p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'],'missing or changed speech asset: '+u)
  y,ms=decode(p);checked(y.size>0 and np.isfinite(y).all() and abs(ms-row['durationMs'])<=1.1,'duration or PCM mismatch: '+u)
  rms=float(np.sqrt(np.mean(np.square(y,dtype=np.float64))));checked(rms>.0005,'silent speech asset: '+u)
  return rms
 with ThreadPoolExecutor(max_workers=2) as ex:levels=list(ex.map(inspect,sorted(unique.items())))
 sha=hashlib.sha256()
 for p,body in sorted(src.items()):sha.update(p.encode()+b'\0'+hashlib.sha256(body).digest())
 status=Counter(v['auditoryReview']for v in casting.values())
 return dict(schema=1,scope='All authored line IDs in chapter data and production sheets, including optional and archive variants. File coverage, not runtime reachability or perceptual validation.',
  sourceDataSHA256=sha.hexdigest(),chapters=len(episodes),productionSheets=len(sheets),lineIds=len(declared),uniqueSpeechOggDecoded=len(levels),
  reusedIds=len(c)-len(levels),definedPerformers=len(voices),uniqueAssignedVoices=len(set(voices.values())),hashTextSpeakerChannelMismatchCount=0,
  decodeFailureCount=0,silentFileCount=0,allDurationsWithinMs=1.1,minimumFileRms=round(min(levels),6),decoder=impl,
  castingPerceptualStatus=dict(sorted(status.items())),artisticListeningPerformedByAudit=False,twoClientVisualOrAudioAcceptance=False)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--output',type=Path)
 opts=p.parse_args();result=audit(opts.root.resolve());value=json.dumps(result,ensure_ascii=False,indent=2)+'\n'
 if opts.output:opts.output.write_text(value,encoding='utf-8')
 print(value,end='')
