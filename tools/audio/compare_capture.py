"""Correlate the REAL two-client game mixes against opaque published cue assets from their exact Git build.
Read-only on the capture and repository. Results quantify decoded signals, not perceived quality or lip sync.
"""
from __future__ import annotations
import argparse,hashlib,json,re,subprocess,tempfile
from pathlib import Path
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve,find_peaks,resample_poly
from scipy.fft import rfft,irfft,next_fast_len
from audio_master import ROOT
SR=8000; FOOT=.32;MIN_SCORE=.56

def run(cmd,input=None):return subprocess.check_output(cmd,input=input)
def pcm_file(path,sr,align):
    filt=f'aresample={sr}:async=1:first_pts=0' if align else f'aresample={sr}'
    return np.frombuffer(run(['ffmpeg','-v','error','-i',str(path),'-vn','-sn','-dn','-ac','1','-af',filt,'-f','f32le','-']),'<f4')
def feat(y):return sosfilt(butter(3,[180,3300],fs=SR,output='sos',btype='bandpass'),y).astype(np.float32)
def git(root,ref,path):return run(['git','-C',str(root),'show',ref+':'+path]);
class Mix:
    def __init__(self,y,window):
        self.y=feat(y);self.n=len(y);self.l=window;self.k=next_fast_len(self.n+self.l-1);self.Y=rfft(self.y,self.k)
        z=np.r_[0,np.cumsum(self.y.astype(np.float64)**2)];self.den=np.sqrt(np.maximum(z[window:]-z[:-window],1e-8));
    def match(self,part):
        part=part-part.mean();energy=float(np.linalg.norm(part));
        if energy<.08:return []
        corr=irfft(self.Y*rfft(part[::-1],self.k),self.k)[self.l-1:self.n]/(self.den*energy+.0001)
        best=int(np.argmax(corr));peaks=find_peaks(corr,height=max(MIN_SCORE,float(corr[best])*.81),distance=int(.12*SR))[0]
        if best not in peaks and corr[best]>=MIN_SCORE:peaks=np.r_[best,peaks]
        peaks=sorted(peaks,key=lambda a:float(corr[a]),reverse=True)[:6]
        return [(int(i),round(float(corr[i]),4)) for i in peaks] or [(best,round(float(corr[best]),4))]
def anchors(y):
    q=feat(y);L=round(FOOT*SR);energy=np.r_[0,np.cumsum(q.astype(np.float64)**2)];count=0
    for a in range(0,len(q)-L+1,round(.48*SR)):
        starts=np.arange(a,min(len(q)-L,a+round(.21*SR))+1,round(.018*SR));es=energy[starts+L]-energy[starts];b=int(starts[es.argmax()]);
        if es.max()/L>.00009:count+=1;yield b,q[b:b+L]
    if not count and len(q)>=L:
        a=(len(q)-L)//2;yield a,q[a:a+L]
def capture_origin(folder, partial_build=None):
    """Normal reports must have their own manifest. Partial evidence needs a full external Git pin."""
    manifest=folder/'technical.json'
    if partial_build is not None and not re.fullmatch(r'[0-9a-f]{40}',partial_build):
        raise ValueError('partial analysis needs the complete witnessed Git revision')
    if not manifest.is_file():
        if not partial_build: raise ValueError('missing final capture manifest')
        return {},partial_build,False
    info=json.loads(manifest.read_text())
    rev=info.get('build') or info.get('revision')
    if not isinstance(rev,str) or not re.fullmatch(r'[0-9a-fA-F]{7,40}',rev):
        raise ValueError('invalid revision in capture manifest')
    if partial_build and not partial_build.startswith(rev.lower()):
        raise ValueError('partial revision disagrees with capture manifest')
    return info,partial_build or rev,True

def capture_bounds(events,allow_partial):
    starts=[v['t0EpochMs'] for v in events if v['kind']=='start']
    stops=[v['observedEpochMs'] for v in events if v['kind']=='stop']
    if len(starts)!=1 or len(stops)>1 or (not stops and not allow_partial):
        raise ValueError('incomplete or ambiguous recorder clocks')
    if stops and stops[0]<starts[0]: raise ValueError('stop predates start')
    return starts[0],stops[0] if stops else None

def analyze(args):
    folder=args.capture.resolve();partial_build=getattr(args,'partial_build',None)
    info,build,has_manifest=capture_origin(folder,partial_build)
    cat=json.loads(git(args.repo,build,'audio/catalog.json'))
    if any(p.startswith('FX.') for p in args.prefix):
        cat.update(json.loads(git(args.repo,build,'audio/foley.json')))
    keys=[i for i in cat if any(i.startswith(k) for k in args.prefix)];assert keys
    sources={};results={};L=round(FOOT*SR)
    with tempfile.TemporaryDirectory() as t:
        for k in keys:
            c=cat[k];raw=git(args.repo,build,c['url'].lstrip('/'));assert hashlib.sha256(raw).hexdigest()==c['sha256'];f=Path(t)/(k+'.ogg');f.write_bytes(raw);sources[k]=list(anchors(pcm_file(f,SR,False)))
        for seat in ('denis','vera'):
            p=folder/seat/'game-mix.webm'
            with p.open('rb') as src: input_sha=hashlib.file_digest(src,'sha256').hexdigest()
            events=[json.loads(line) for line in (p.parent/'audio-clock.jsonl').read_text().splitlines()]
            start,stop=capture_bounds(events,bool(partial_build))
            x=pcm_file(p,SR,True);mix=Mix(x,L)
            # Do NOT use -ac 1 to measure headroom: FFmpeg's stereo-to-mono matrix
            # amplifies coherent content by sqrt(2). Measure each actual L/R sample stream.
            raw=run(['ffmpeg','-v','error','-i',str(p),'-c:a','pcm_f32le','-ar','48000','-f','f32le','-']);pcm=np.frombuffer(raw,'<f4').reshape(-1,2)
            # Overlap chunk boundaries, so resampler edge padding cannot invent peaks.
            tps=[0.,0.];block=480000
            for i in range(0,len(pcm),block):
                start48=max(0,i-1024);end48=min(len(pcm),i+block+1024);z=resample_poly(pcm[start48:end48],4,1,axis=0)[(i-start48)*4:min(len(pcm)-start48,i+block-start48)*4];pk=np.max(np.abs(z),axis=0);tps=[max(tps[j],float(pk[j])) for j in (0,1)]
            pts=json.loads(run(['ffprobe','-v','error','-select_streams','a:0','-show_packets','-show_entries','packet=pts_time,duration_time','-of','json',str(p)]))['packets'];times=[float(h['pts_time']) for h in pts];durations=[float(h.get('duration_time',0.02)) for h in pts];gaps=[round((times[i+1]-times[i]-durations[i])*1000,1) for i in range(len(pts)-1)];
            lines={}
            for k,secs in sources.items():
                rows=[];offsets=[];best=0
                for b,part in secs:
                    hits=mix.match(part);best=max(best,max((h[1] for h in hits),default=0));strong=[{'inFileMs':round(i/SR*1000),'corr':s} for i,s in hits if s>=MIN_SCORE]
                    if strong:offsets.append(int(strong[0]['inFileMs']-round(b/SR*1000)))
                    rows.append({'sourceMs':round(b/SR*1000),'matches':strong})
                qualified=[];rep=[]
                for ai,a in enumerate(rows):
                    aa=[z for z in a['matches'] if z['corr']>=.80];
                    for bb in aa:
                        for b2 in rows[ai+1:]:
                            delta=b2['sourceMs']-a['sourceMs']
                            if delta>1250:break
                            for hit in b2['matches']:
                                if hit['corr']>=.80 and abs((hit['inFileMs']-bb['inFileMs'])-delta)<=55:
                                    qualified.append(bb['inFileMs']-a['sourceMs'])
                    if len(aa)>=2:rep.append({'sourceMs':a['sourceMs'],'inFileMs':sorted(z['inFileMs'] for z in aa)})
                lines[k]={'confirmedBySequence':bool(qualified),'firstStableOffsetMs':min(qualified) if qualified else None,'duplicateWindowCandidates':rep,'strongAnchors':len(offsets),'availableAnchors':len(rows),'maxCorr':round(float(best),4),'firstSourceMs':next((r['sourceMs'] for r in rows if r['matches']),None),'lastSourceMs':next((r['sourceMs']+round(FOOT*1000) for r in reversed(rows) if r['matches']),None),'inferredOffsetMs':round(float(np.median(offsets))) if offsets else None,'offsetSpanMs':max(offsets)-min(offsets) if offsets else None,'anchors':rows}
            with p.open('rb') as src:
                if hashlib.file_digest(src,'sha256').hexdigest()!=input_sha:
                    raise ValueError('recorder data changed during analysis; rerun after it has stopped')
            results[seat]=dict(sha256=input_sha,startEpochMs=start,endEpochMs=stop,wallSpanMs=round(stop-start) if stop is not None else None,rawDecodedMs=round(len(pcm)/48),clockDecodedMs=round(len(x)/8),largestPacketGapMs=max(gaps) if gaps else 0,gapsOver50ms=sum(v>50 for v in gaps),maxTruePeakPerChannel=[round(v,5) for v in tps],samplesAboveFullScalePerChannel=[int(v) for v in np.sum(np.abs(pcm)>1,axis=0)],lines=lines)
    return dict(build=build,revisionSource='manifest' if has_manifest else 'external_pin',
                captureHasFinalManifest=has_manifest,recordersHaveStopMarkers=all(s['endEpochMs'] is not None for s in results.values()),
                partialEvidence=not has_manifest or any(s['endEpochMs'] is None for s in results.values()),actualTwoMixes=len(results)==2,seatIsolationReported=info.get('twoIndependentSeats'),perSeatCaptureReported=sorted((info.get('audioCapture') or info.get('capturedAudio') or {}).keys())==['denis','vera'],sampleRate=SR,threshold=MIN_SCORE,anchorMs=round(FOOT*1000),caution='Signal evidence only. Distinguish recorder pauses/clock stalls from game playback and from human-perceived delay.',seats=results)
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('capture',type=Path);a.add_argument('--repo',type=Path,default=ROOT);a.add_argument('--partial-build',help='Explicit full revision for one interrupted recording. Never implies scene acceptance.');a.add_argument('--prefix',nargs='+',required=True);a.add_argument('--out',type=Path,required=True);args=a.parse_args();d=analyze(args);args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(d,indent=2)+'\n');
    for k,s in d['seats'].items():
        print(k,{a:b for a,b in s.items() if a!='lines'})
        for id,h in s['lines'].items():print(id,('confirmed sequence' if h['confirmedBySequence'] else 'not sequence-confirmed'),str(h['strongAnchors'])+'/'+str(h['availableAnchors']),'max',h['maxCorr'],'first stable source t0',h['firstStableOffsetMs'],'ms; isolated hits alone are not proof')
