"""Offline playback-only trims and evidence for the shipped speech/radio takes.
No waveform is written. Source files, segment clocks and performances stay intact.
Run from anywhere with --write to refresh the catalog and aggregate QA report.
"""
import argparse,json,math,subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from scipy.signal import butter,sosfilt,lfilter,resample_poly
from all_branch_speech import ROOT,decoder

def peaking(x,rate,hz,q,db):
    a=10**(db/40); w=2*np.pi*hz/rate; alpha=np.sin(w)/(2*q); c=-2*np.cos(w)
    return lfilter([1+alpha*a,c,1-alpha*a],[1+alpha/a,c,1-alpha/a],x)
def active(x,n):
    frames=x[:len(x)//n*n].reshape(-1,n);return np.mean(frames**2,axis=1)
def db(x):return 10*np.log10(max(1.e-12,x))
def go(write=False):
    catalog=ROOT/'audio/catalog.json';rows=json.loads(catalog.read_text());decode,_=decoder()
    eq=json.loads(subprocess.check_output(['node','--input-type=module','-e',"import {DIALOGUE_EQ} from './client/core/dialogue-clarity.mjs';console.log(JSON.stringify(DIALOGUE_EQ))"],cwd=ROOT))
    def analyze(item):
        url,row=item;bus=row['bus']; x,ms=decode(ROOT/url.lstrip('/'));rate=round(len(x)*1000/ms);n=round(rate*.040);y=x
        for f,q,g in eq[bus]:y=peaking(y,rate,f,q,g)
        # Same frames before/after, no quiet pauses/tails in the leveling statistic.
        e=active(x,n);mask=e>e.max()*.008; strength=lambda z:db(np.mean(active(z,n)[mask])); before=strength(x);post=strength(y)
        peak=lambda z:20*np.log10(max(1e-8,np.max(np.abs(resample_poly(z,2,1)))))
        # Leave expressive differences and cap both positive trim and reconstructed peak.
        p=peak(y);goal=-19.2
        trim=round(float(np.clip((goal-post)*.78,-2.5,2.5)),1)
        trim=max(-2.5,min(trim,math.floor((-0.55-p)*10)/10))
        band=butter(2,[1500,3800],btype='bandpass',fs=rate,output='sos')
        return url,(bus,trim,before,post+trim,strength(sosfilt(band,y))-post-strength(sosfilt(band,x))+before,peak(x),p+trim)
    by_url={r['url']:r for r in rows.values()};
    with ThreadPoolExecutor(4) as pool:stats=dict(pool.map(analyze,by_url.items()))
    evidence={"method":f"{len(stats)} unique supplied takes; active 40 ms frames above -21 dB relative to max frame power, before/after on the same frames. Presence is 1.5–3.8 kHz energy relative to total; peaks interpolated at 2x. No listening score inferred.","buses":{}}
    for bus in eq:
        arr=np.array([v[1:] for v in stats.values() if v[0]==bus]); t,b,a,p,old,peak=arr.T;volume=1 if bus=='speech' else .92
        span=lambda z:round(float(np.percentile(z,90)-np.percentile(z,10)),2)
        evidence['buses'][bus]={'takes':len(arr),'levelSpreadP90P10BeforeDb':span(b),'levelSpreadP90P10AfterDb':span(a),'medianRelativePresenceImprovementDb':round(float(np.median(p)),2),'trimDbRange':[round(float(t.min()),1),round(float(t.max()),1)],'maxSoloOutputPeakBeforeDb':round(float(max(old)+20*np.log10(volume)-2),2),'maxSoloOutputPeakAfterDb':round(float(max(peak)+20*np.log10(volume)-2),2)}
    if write:
        for r in rows.values():r['dialogueTrimDb']=float(stats[r['url']][1])
        catalog.write_text(json.dumps(rows,ensure_ascii=False,indent=2,sort_keys=True)+'\n');(ROOT/'qa/DIALOGUE_CLARITY.json').write_text(json.dumps(evidence,indent=2)+'\n')
    print(json.dumps(evidence,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--write',action='store_true');go(p.parse_args().write)
