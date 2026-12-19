"""Private, optional native runner instrumentation: independent static HEAD vs.
browser resource/callback progress. Never sends a game state poll, action, cookie
or a display receipt. All identifiers and data are stripped of network addresses.
"""
from http.client import HTTPConnection
from threading import Event,Thread
from time import monotonic,time
from urllib.parse import urlparse
import statistics
def stats(v):
 s=sorted(v)
 if not s:return {'n':0}
 return {'n':len(s),'p50Ms':round(statistics.median(s),2),'p95Ms':round(s[round(.95*(len(s)-1))],2),'maxMs':round(max(s),2)}
class HostHeartbeat:
 def __init__(self,url,interval=2):
  u=urlparse(url)
  if u.scheme!='http' or u.hostname not in ('127.0.0.1','localhost','::1') or u.username or u.password or u.query or u.fragment or u.path not in ('','/'):raise ValueError('only a clean local QA endpoint')
  self.addr=(u.hostname,u.port or 80);self.interval=interval;self.stop=Event();self.rtts=[];self.wakes=[];self.failed=0;self.stats=[];self.t=None
 def __enter__(self):
  self.t=Thread(target=self.loop,daemon=True);self.t.start();return self
 def __exit__(self,*args):self.stop.set();self.t.join(4)
 def loop(self):
  next_at=monotonic();http=None
  try:
   while not self.stop.is_set():
    self.stop.wait(max(0,next_at-monotonic()))
    if self.stop.is_set():break
    now=monotonic();self.wakes.append(max(0,(now-next_at)*1000));next_at=now+self.interval
    try:
     if http is None:http=HTTPConnection(*self.addr,timeout=2.2)
     http.request('HEAD','/icon.svg',headers={'Accept':'image/svg+xml'});res=http.getresponse();res.read()
     if res.status!=200:raise OSError()
     self.rtts.append((monotonic()-now)*1000)
    except OSError:
     self.failed+=1
     if http:http.close()
     http=None
  finally:
   if http:http.close()
 def result(self):return {'requestType':'unauthenticated static HEAD','responses':stats(self.rtts),'observerWakeDelay':stats(self.wakes),'failed':self.failed}
class ResponseLag:
 def __init__(self):self.body=[];self.delivery=[];self.outliers=0
 def observe(self,server,callback,complete):
  if not all(type(v) in (float,int) for v in (server,callback,complete)):return
  # The host runs on the same VM; reject a clearly noncomparable wall clock.
  delta=callback-server;rd=complete-callback
  if delta < -1000 or delta>300000 or rd<0:self.outliers+=1;return
  self.delivery.append(delta);self.body.append(rd)
 def result(self):return {'callbackMinusHostStamp':stats(self.delivery),'bodyReadAfterCallback':stats(self.body),'clockOutliers':self.outliers}
