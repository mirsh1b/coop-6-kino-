from pathlib import Path
import numpy as np
from scipy.signal import correlate
import sys,json,hashlib,subprocess,tempfile
import argparse
pa=argparse.ArgumentParser(description='Measure the recorded native audio graph at a known host recovery ceiling; no inferred artistic acceptance.')
for k in ('capture','baseline','out'):pa.add_argument('--'+k,type=Path,required=True)
args=pa.parse_args();q=args.capture.resolve();repo=args.baseline.resolve();sys.path.insert(0,str(Path(__file__).resolve().parent));from compare_capture import pcm_file,feat,git,SR
sha=json.loads((q/'baseline'/'denis'/'meta.json').read_text())['build'];cat=json.loads(git(repo,sha,'audio/catalog.json'));line=cat['E02.L008'];src=git(repo,sha,line['url'].lstrip('/'));assert hashlib.sha256(src).hexdigest()==line['sha256']
def fhash(p):return hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
def rms_db(z):return round(float(20*np.log10(max(1.e-9,np.sqrt(np.mean(z**2))))),2)
def align(x,y,lo,hi):
 if hi<=lo or len(y)<2:return (None,0)
 k=len(y);yy=y-y.mean();seg=x[lo:hi+k];energy=np.r_[0,np.cumsum(seg.astype(float)**2)];v=correlate(seg,yy,mode='valid')/(np.linalg.norm(yy)*np.sqrt(np.maximum(energy[k:]-energy[:-k],1.e-10))+.00001);i=v.argmax()
 return int(lo+i),round(float(v[i]),4)
def energetic(x,lo,hi,k=round(.32*SR)):
 return max(range(lo,hi-k,round(.01*SR)),key=lambda t:float(np.mean(x[t:t+k]**2)))
with tempfile.TemporaryDirectory() as td:
 tmp=Path(td)/'source.ogg';tmp.write_bytes(src);ref=feat(pcm_file(tmp,SR,False))
report={'schema':1,'kind':'native_two_audio_graph_recovery_horizon_AB','baselineSourceBuild':sha,'samePublishedAudioSHA256':line['sha256'],'sourceCue':'E02.L008','ordinaryAudioImportsIdenticalAtPatchBase':True,'scope':'2 independent local Chromium 151 processes per A/B arm, production native role checkpoint and role-granted original file. Same real game mixer, speaker, buses, media cookies and output path; no microphone, tones, synthetic speech or WebGL. Controlled lower-layer playback timing; this is NOT an entire gameplay screening with render/network.','recoveryRangeMs':[1334,2718],'nextGrantedRangeMs':[2718,3518],'noFurtherFilmMixerTickForMs':4950,'results':{},'humanListening':False,'gameplayAccepted':False}
sourceStart=1134;lower=round((sourceStart+100)*SR/1000);upper=round((sourceStart+1000)*SR/1000);anchor=energetic(ref,lower,upper);secAnchor=energetic(ref,round(2580*SR/1000),round(3210*SR/1000));k=round(.32*SR)
for mode in ('baseline','corrected'):
 info={}
 for seat in ('denis','vera'):
  f=q/mode/seat;m=json.loads((f/'meta.json').read_text());p=f/'game-mix.webm';mix=pcm_file(p,SR,True);x=feat(mix);opens=[];scores=[]
  for sm in range(1170,1820,100):
   l=round(sm*SR/1000);loc,sc=align(x,ref[l:l+k],0,round(3.0*SR))
   if sc>=.90:opens.append(loc-l+round(sourceStart*SR/1000));scores.append(sc)
  assert len(opens)>=3 and max(opens)-min(opens)<.012*SR,(mode,seat,opens)
  c=round(float(np.median(scores)),4)
  start=round(float(np.median(opens)));edge=start+round(1.384*SR);after=x[edge+round(.30*SR):edge+round(2.6*SR)]
  nominal=start+round((m['second']['wall']-m['first']['wall'])*SR/1000);at,cc=align(x,ref[secAnchor:secAnchor+k],nominal-round(.4*SR),nominal+round(.95*SR))
  inf={'fileSha256':fhash(p),'realMediaRecorderChunks':m['audio']['chunkCount'],'lostChunks':m['audio']['lost'],'nativeGraphCount':m['audio']['graphCount'],'medianOpeningOriginalCorrelation':c,'independentOpeningHits':len(opens),'silenceAfterAuthorizedEndDbFS_300to2600ms':rms_db(after),'rememberedSourceMsWhenReopening':round(m['second']['rememberedMs'],3),'sourceOffsetAllowedAtReopenMs':2518,'laterAuthorizedSuffixCorrelationNearActualReopen':cc,'laterAnchorAtCaptureMs':round(at/SR*1000)}
  if mode=='baseline':assert inf['silenceAfterAuthorizedEndDbFS_300to2600ms']>-45 and m['second']['rememberedMs']>4000 and cc<.70,(mode,seat,inf)
  else:assert inf['silenceAfterAuthorizedEndDbFS_300to2600ms']<-70 and abs(m['second']['rememberedMs']-2518)<.01 and cc>.94,(mode,seat,inf)
  info[seat]=inf
 report['results'][mode]=info
print(json.dumps(report,indent=2));args.out.write_text(json.dumps(report,indent=2)+'\n')
