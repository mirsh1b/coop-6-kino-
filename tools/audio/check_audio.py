"""Decode the real Ogg files. Build-time QA; this is NOT a listening or staging pass."""
from __future__ import annotations
import argparse,csv,hashlib,json,re,subprocess
from pathlib import Path
import numpy as np
from scipy.signal import resample_poly
from audio_master import ROOT,RATE,decode,envelope,rms

def maximum_peak(file):
    p=subprocess.run(['ffmpeg','-v','error','-i',str(file),'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True,check=True)
    x=np.frombuffer(p.stdout,'<f4');x4=resample_poly(x,4,1);return float(np.max(np.abs(x4)))
def load(p):return json.loads(p.read_text(encoding='utf8'))
def mode_name(mode):return 'direct comic pressure'.split() if mode=='casting' else []
def run(root,mode,limit=None,complete=False):
    base=root/'audio';where={'speech':base/'catalog.json','fx':base/'foley.json','casting':base/'casting/manifest.json'}[mode]
    catalog=load(where);voices=load(base/'voices.json');fail=[];soft=[];assigned={};digest_seen={};total=0;duration=0;size=0;worst=(0,'');missing=[]
    def no(ok,id,msg):
        if not ok:fail.append([id,msg])
    no(len(set(voices.values()))==len(voices),'-','repeated voice across roles')
    for key,c in catalog.items():
        if limit and not any(key.startswith(k) for k in limit):continue
        total+=1
        if mode=='casting':
            no(key in voices and c['voiceId']==voices.get(key),key,'wrong role voice');file=base/'casting/takes'/c['file'];name=c['file']
            no([b['take'] for b in c['sections']]==mode_name(mode),key,'not three distinct audition sections')
            no(c['auditoryReview'] in ('not_reviewed','reviewed'),key,'invalid approval marker')
        else:
            name=c['url'].removeprefix('/assets/audio/');file=root/'assets/audio'/name
            no(c['url']=='/assets/audio/'+name,key,'bad asset URL')
        no(re.fullmatch(r'[0-9a-f]{16}\.ogg',name) is not None,key,'invalid content address');no(file.is_file(),key,'missing file')
        if not file.is_file():continue
        blob=file.read_bytes();sha=hashlib.sha256(blob).hexdigest();no(sha==c['sha256'] and name==sha[:16]+'.ogg',key,'digest differs')
        if c.get('sameTakeAs'):
            partner=catalog.get(c['sameTakeAs'],{});no(c['sameTakeAs']!=key and all(c.get(f)==partner.get(f) for f in ('sha256','voiceId','speaker','text','bus','segments','durationMs')),key,'shared take is not identical to its canonical reading')
        elif sha in digest_seen and mode!='fx' and not catalog[digest_seen[sha]].get('sameTakeAs'):soft.append([key,'byte-identical to '+digest_seen[sha]])
        digest_seen[sha]=key;size+=len(blob)
        try:y=decode(file);p=maximum_peak(file)
        except Exception as e:fail.append([key,'cannot decode: '+str(e)[:160]]);continue
        n=len(y);duration+=round(n/24);no(np.isfinite(y).all() and n>0,key,'invalid samples');no(abs(n/24-c['durationMs'])<=1.1,key,'duration does not match the sample clock');no(rms(y)>.0005,key,'effectively silent')
        if p>worst[0]:worst=(p,key)
        no(p<.999,key,f'4x peak {p:.4f} exceeds 0 dBFS guard')
        if .97<=p<.999:soft.append([key,f'near headroom {p:.4f}'])
        if mode=='speech':
            no(c.get('voiceId')==voices.get(c.get('speaker')),key,'role or performer mismatch');no(c.get('bus') in ('speech','radio'),key,'invalid dialogue bus');no(bool(c.get('text','').strip()),key,'empty subtitle')
            v=y
            if c.get('radioFinish'):
                from radio_finish import speech_mask
                a,b=c['speechStartMs'],c['speechEndMs'];no(c['bus']=='radio' and 0<=a<b<=c['durationMs'],key,'invalid radio voice support');v=speech_mask(y,a,b)
                no(bool(c.get('segments')) and c['segments'][0]['atMs']>=a and c['segments'][-1]['endMs']<=b,key,'PTT leaked into subtitles');no(c['radioFinish']['keyInMs']<=a and c['radioFinish']['keyOutMs']<=c['durationMs']-b,key,'PTT overlaps actual speech')
            no(c.get('envelopeHz')==25 and c.get('envelope')==envelope(v),key,'invalid mouth envelope');no(rms(y[:120])<.009 and rms(y[-240:])<.009,key,'phrase tail or attack interrupted')
            sections=c.get('segments',[]);no(not sections or ' '.join(s['text'] for s in sections)==' '.join(c['text'].split()),key,'segmented subtitle differs from screenplay')
        elif mode=='casting':
            sections=c['sections'];no(len(sections)==3,key,'incomplete audition')
        else:sections=[];no(c.get('bus') in ('ambience','music','effects','radio'),key,'invalid effect bus')
        last=0
        for s in sections:
            a,b=s['atMs'],s['endMs'];no(last<=a<b<=c['durationMs']+1,key,'invalid segment time');last=b
            no(rms(y[max(0,a*24):min(n,b*24)])>.015,key,'silent section')
    if mode=='speech':
        for path in sorted((root/'story/production').glob('lines-*.tsv')):
            for row in csv.DictReader(path.open(encoding='utf8'),delimiter='\t'):
                k=row['id']
                if limit and not any(k.startswith(x) for x in limit):continue
                if k not in catalog:missing.append(k);continue
                c=catalog[k];no(c['text']==row['text'] and c['speaker']==row['speaker'] and c['bus']==row['bus'],k,'audio subtitle/actor/bus differs from script')
    if mode=='casting':missing=sorted(set(voices)-set(catalog)) if not limit else []
    if complete and missing:fail.append(['-','missing '+str(len(missing))+' declared assets'])
    return dict(mode=mode,assets=total,sampleMs=duration,bytes=size,maxTruePeak=round(worst[0],5),peakId=worst[1],fail=fail,warnings=soft,missing=missing,earReviewed=False)
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--root',type=Path,default=ROOT);a.add_argument('--mode',choices=('speech','casting','fx'),required=True);a.add_argument('--prefix',nargs='*');a.add_argument('--complete',action='store_true');a.add_argument('--json',type=Path);args=a.parse_args();d=run(args.root,args.mode,args.prefix,args.complete)
    if args.json:args.json.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
    print(f"{d['mode']}: {d['assets']} assets, {d['sampleMs']} ms, {d['bytes']} bytes; true peak {d['maxTruePeak']} ({d['peakId']}); {len(d['fail'])} failures, {len(d['warnings'])} warnings, {len(d['missing'])} unrendered. Not an ear review.");[print(*x) for x in d['fail']];raise SystemExit(bool(d['fail']))
