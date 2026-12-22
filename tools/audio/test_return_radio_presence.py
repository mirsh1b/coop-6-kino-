"""Measure the exact published Ogg, dry fidelity and ordinary two-seat cue projection."""
from pathlib import Path
import hashlib,json,re,subprocess,sys
import numpy as np
from scipy.signal import butter,sosfiltfilt,correlate
from return_radio_presence import ROOT,SOURCE,RATE,decode
sys.path[:0]=[str(ROOT),str(ROOT/'tools/qa')]
from checkpoint_preflight import prepare
from server.main import COOKIE,LANServer
from http.client import HTTPConnection
from threading import Thread
def lufs(f):
 text=subprocess.run(['ffmpeg','-hide_banner','-i',str(f),'-af','ebur128=peak=true','-f','null','-'],capture_output=True,check=True).stderr.decode().split('Summary:')[-1]
 return float(re.search(r'I:\s+(-?[\d.]+)',text)[1])
def check(root=ROOT):
 cat=json.loads((root/'audio/catalog.json').read_bytes());ans={}
 for k,(sha,*_) in SOURCE.items():
  c=cat[k];old=root/'assets/audio'/(sha[:16]+'.ogg');new=root/c['url'].lstrip('/')
  assert hashlib.sha256(old.read_bytes()).hexdigest()==sha and hashlib.sha256(new.read_bytes()).hexdigest()==c['sha256'] and c['presencePass']['originalSha256']==sha
  x,y=decode(old),decode(new);assert len(x)==len(y);N=RATE//40;one=lambda y:np.sqrt(np.mean(y[:len(y)//N*N].reshape(-1,N)**2,axis=1));xv,yv=one(x),one(y);sv=20*np.log10(xv+1e-8);active=(sv>=-36)&(sv<=-24);gain=float(np.median(20*np.log10((yv[active]+1e-6)/(xv[active]+1e-6))))
  delta=[];corr=[]
  for t in range(int(.15*RATE),len(x)-RATE//3,RATE//5):
   M=RATE//4;pad=90;dry=x[t:t+M];seg=y[t-pad:t+M+pad]
   if np.sqrt(np.mean(dry**2))<.015:continue
   v=correlate(seg,dry,mode='valid',method='fft');ix=np.argmax(v);delta.append(abs(ix-pad));b=seg[ix:ix+M];corr.append(float(np.dot(b,dry)/(np.linalg.norm(b)*np.linalg.norm(dry))))
  quiet=float(np.quantile(corr,.05));assert .5<gain<3.6 and max(delta)<=4 and quiet>.965
  a,b=lufs(old),lufs(new);assert -22<b<-17.4 and b>a
  ans[k]={'oldLUFS':a,'newLUFS':b,'quietSpeechMedianGainDb':round(gain,3),'measuredWindowCount':len(delta),'peakLocalLagSamples24k':int(max(delta)),'correlationP05':round(quiet,5),'drySamples':len(x),'newSamples':len(y),'durationMs':c['durationMs']}
 for ext in (False,True):
  with prepare(root,'E09.S06','d',extended_cut=ext) as ready, LANServer(('127.0.0.1',0),root,ready.game) as host:
   runner=Thread(target=host.serve_forever,args=(.01,),daemon=True);runner.start()
   try:
    for seat in ('denis','vera'):
     def get(url):
      h=HTTPConnection('127.0.0.1',host.server_address[1],timeout=5);h.request('GET',url,headers={'Cookie':f'{COOKIE}={ready.credential_for(seat)}'});res=h.getresponse();data=res.read();h.close();assert res.status==200;return data
     dto=json.loads(get('/api/state?fresh=1'));seen=set()
     for cue in dto['scene']['cues']:
      key=cue.get('lineId')
      if key not in SOURCE:continue
      c=cat[key];assert hashlib.sha256(get(cue['url'])).hexdigest()==c['sha256'];assert cue['speaker']==c['speaker'] and cue['durationMs']==c['durationMs'] and cue['segments']==c['segments'];seen.add(key)
     assert seen==set(SOURCE),(seat,ext,seen)
   finally:host.shutdown();runner.join()
 return {'perLine':ans,'bothSeatsBothEditionsFetched':True,'artisticHearing':False}
if __name__=='__main__':print(json.dumps(check(),indent=2))
