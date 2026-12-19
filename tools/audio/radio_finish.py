"""An offline, PRIVATE per-transmission PTT finish. It changes no sample clocks or runtime clients.
It is never a separate common cue, never contains words and does not create a new character voice.
"""
from __future__ import annotations
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
from scipy.signal import butter,sosfilt
from audio_master import RATE,ROOT,decode,envelope,pack,rms,write_json
REV='ptt1'
def speech_mask(wav,begin,end):
    z=wav.copy();a=max(0,begin*RATE//1000);b=min(len(z),math.ceil(end*RATE/1000));z[:a]=0;z[b:]=0;return z

def align(wave,cue):
    hop=RATE//250;pad=np.pad(wave,(0,(-len(wave))%hop));energy=np.sqrt(np.mean(pad.reshape(-1,hop).astype(np.float64)**2,axis=1));cut=max(.0014,np.quantile(energy,.85)*.018);ids=np.flatnonzero(energy>=cut)
    if len(ids)<4:raise ValueError('no reliable voice boundaries')
    # Margin protects onset consonants/aspiration and the true ending, leaving the mastering shoulders for PTT.
    a=max(0,int(ids[0])*4-6);b=min(cue['durationMs'],(int(ids[-1])+1)*4+8)
    if cue.get('segments'):a=max(a,cue['segments'][0]['atMs']);b=min(b,cue['segments'][-1]['endMs'])
    if a<9 or cue['durationMs']-b<14:raise ValueError('PTT would overlap voice: use longer natural padding or a separately scheduled cue')
    return a,b

def render(raw,base_id,first,last):
    g=np.random.default_rng(int.from_bytes(hashlib.sha256((REV+':'+base_id).encode()).digest()[:8],'little'));n=len(raw);t=np.arange(n)/RATE
    noise=sosfilt(butter(3,[650,4200],fs=RATE,btype='bandpass',output='sos'),g.standard_normal(n));noise/=max(rms(noise),1e-10)
    # Slight squelch only in the existing shoulders; no branded chime or musical cue.
    pts=(min(31,first-5),min(54,round(n*1000/RATE)-last-7));a=max(0.,first/1000-.005-pts[0]/1000);b=(last+4)/1000
    def burst(at,ms,volume,bounce):
        u=(t-at)/(ms/1000);cut=(u>0)&(u<1);shape=np.zeros_like(t);x=u[cut];shape[cut]=(np.sin(np.pi*x)**1.4)*np.exp(-2.2*x)
        tone=np.sin(2*np.pi*(1220 if bounce else 980)*(t-at))*np.exp(-np.maximum(t-at,0)*175);return volume*shape*(.87*noise+.28*tone)
    on=burst(a,pts[0],.068,True);off=burst(b,pts[1],.052,False)
    edge=np.clip((t-(a+.001))/.025,0,1)*np.clip(((b+pts[1]/1000)-t)/.036,0,1)
    bed=noise*.00093*edge;return (raw+on+off+bed).astype(np.float32),pts

def go(root,prefix,only=None):
    dest=root/'audio/catalog.json';cat=json.loads(dest.read_text());done={};changed=[];stats=[]
    for key,c in sorted(cat.items(),key=lambda kv:(bool(kv[1].get('sameTakeAs')),kv[0])):
        if c.get('bus')!='radio' or not any(key.startswith(x) for x in prefix) or only and key not in only:continue
        if c.get('radioFinish',{}).get('rev')==REV:continue
        master=c.get('sameTakeAs') or key;other=done.get(master)
        if master!=key and other is None and cat.get(master,{}).get('radioFinish',{}).get('rev')==REV:other=cat[master]
        if master!=key and other is None:raise ValueError('finish the canonical performance first: '+master)
        if other:
            # Same canonical words, voice, bus and interpretation; retain the shared original performance.
            assert c['sha256']==other['radioFinish']['drySha256'] and all(c.get(f)==other.get(f) for f in ('speaker','voiceId','text','bus','durationMs'))
            q=dict(other);q['recipe']=c['recipe'];q['sameTakeAs']=master;cat[key]=q;changed.append(key);continue
        base=root/c['url'][1:];before=decode(base);start,end=align(before,c);wave,pts=render(before,master,start,end);d=pack(wave,assets=root/'assets/audio',speech=True);out=decode(root/d['url'][1:]);assert d['durationMs']==c['durationMs'] and len(out)==len(before)
        d['envelope']=envelope(speech_mask(out,start,end));segs=[dict(x) for x in c.get('segments',[dict(atMs=start,endMs=end,text=c['text'])])];segs[0]['atMs']=max(start,segs[0]['atMs']);segs[-1]['endMs']=min(end,segs[-1]['endMs']);assert all(s['atMs']<s['endMs'] for s in segs)
        q=dict(c,**d,segments=segs,speechStartMs=start,speechEndMs=end,radioFinish={'rev':REV,'drySha256':c['sha256'],'keyInMs':pts[0],'keyOutMs':pts[1]});cat[key]=q;done[master]=q;changed.append(key)
        active=(np.arange(len(out))*1000/RATE>=start)&(np.arange(len(out))*1000/RATE<end);corr=float(np.corrcoef(before[active][::3],out[active][::3])[0,1]);stats.append((key,corr));print(key,d['durationMs'],start,end,pts,round(corr,4),d['url'],flush=True)
    if changed:write_json(dest,cat)
    print(len(changed),'radio IDs changed; minimum active-speech correlation',round(min((c for _,c in stats),default=1.),5))
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--root',type=Path,default=ROOT);a.add_argument('--prefix',nargs='+',required=True);a.add_argument('--only',nargs='*');p=a.parse_args();go(p.root,p.prefix,set(p.only or []))
