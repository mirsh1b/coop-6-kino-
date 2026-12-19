"""Independent local-Russian-ASR check for missing/wrong words; does not grade acting or replace listening."""
from __future__ import annotations
import argparse,difflib,hashlib,json,re,subprocess
from pathlib import Path
import numpy as np
from audio_master import ROOT

SMALL=('ноль один два три четыре пять шесть семь восемь девять десять одиннадцать двенадцать тринадцать четырнадцать пятнадцать шестнадцать семнадцать восемнадцать девятнадцать').split()
TENS=('', '', 'двадцать','тридцать','сорок','пятьдесят','шестьдесят','семьдесят','восемьдесят','девяносто')
HUND=('', 'сто','двести','триста','четыреста','пятьсот','шестьсот','семьсот','восемьсот','девятьсот')
def count_ru(n):
    if n<20:return [SMALL[n]]
    if n<100:return [TENS[n//10]]+(count_ru(n%10) if n%10 else [])
    if n<1000:return [HUND[n//100]]+(count_ru(n%100) if n%100 else [])
    return [str(n)]
def clean(text):
    raw=re.findall(r'[а-яa-z]+|[0-9]+',text.lower().replace('ё','е'))
    return [n for w in raw for n in (count_ru(int(w)) if w.isdigit() else [w])]
def edit(ref,hyp):
    if ''.join(ref)==''.join(hyp):return 0  # Orthographic word boundaries are not audible.
    row=list(range(len(hyp)+1))
    for i,w in enumerate(ref,1):
        x=[i]
        for k,v in enumerate(hyp,1):x.append(min(x[-1]+1,row[k]+1,row[k-1]+(w!=v)))
        row=x
    return row[-1]
def decode16(path):return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-ac','1','-ar','16000','-f','f32le','-']),'<f4')
def run(modeldir,root,ids,out,threads,mode='speech',force=False):
    from faster_whisper import WhisperModel
    model=WhisperModel(str(modeldir.resolve()),device='cpu',compute_type='int8',cpu_threads=threads,num_workers=1,local_files_only=True)
    if mode=='casting':
        from auditions import SAMPLES
        cat=json.loads((root/'audio/casting/manifest.json').read_text());text=' '.join(s for _,s in SAMPLES);refs={a:re.sub(r'\|\d+\|',' ',s).replace('+','') for a,s in SAMPLES}
    else:cat=json.loads((root/'audio/catalog.json').read_text())
    prior=json.loads(out.read_text()) if out.exists() else {};out.parent.mkdir(parents=True,exist_ok=True)
    if not ids:ids=['']
    # Re-score cached transcriptions with current normalization without synthesizing or decoding again.
    for v in prior.values():
        w=clean(v['expected']);d=edit(w,clean(v['observed']));v['referenceWords']=len(w);v['wholeEdits']=d
        for part in v['sections']:part['edits']=edit(clean(part['expected']),clean(part['observed']))
        v['unresolvedWordEdits']=min(d,sum(k['edits'] for k in v['sections'])) if v['sections'] else d;v['requiresReview']=bool(v['unresolvedWordEdits'])
    checked=0
    def asr(wav):
        segments,_=model.transcribe(wav,language='ru',task='transcribe',beam_size=3,vad_filter=False,without_timestamps=True,condition_on_previous_text=False,temperature=0)
        return ' '.join(s.text.strip() for s in segments)
    for i,c in sorted(cat.items()):
        if not any(i.startswith(k) for k in ids):continue
        file=root/'audio/casting/takes'/c['file'] if mode=='casting' else root/c['url'][1:];sha=hashlib.sha256(file.read_bytes()).hexdigest()
        if not force and i in prior and prior[i]['sha256']==sha:continue
        y=decode16(file);ref=c['text'] if mode=='speech' else ' '.join(refs[s['take']] for s in c['sections']);hyp=asr(y);w=clean(ref);h=clean(hyp);d=edit(w,h);parts=[]
        if d and (mode=='casting' or c.get('segments')):
            # Split the ACTUAL decoded waveform at authored pauses; do not prime the ASR with the target text.
            for s in (c['sections'] if mode=='casting' else c['segments']):
                x=y[round(s['atMs']*16):round(s['endMs']*16)];a=refs[s['take']] if mode=='casting' else s['text'];b=asr(x)
                parts.append({'expected':a,'observed':b,'edits':edit(clean(a),clean(b)),'atMs':s['atMs'],'endMs':s['endMs']})
        issues=min(d,sum(s['edits'] for s in parts)) if parts else d
        prior[i]=dict(sha256=sha,expected=ref,observed=hyp,referenceWords=len(w),wholeEdits=d,unresolvedWordEdits=issues,sections=parts,requiresReview=bool(issues),level='offline_asr_not_perceptual')
        # Private, incremental report survives an interrupted long scan; never put the transcript into player-facing QA.
        tmp=out.with_suffix('.partial');tmp.write_text(json.dumps(prior,ensure_ascii=False,indent=2)+'\n');tmp.replace(out);checked+=1
        print(i,'different words:',issues,'/',len(w),flush=True)
    if prior:
        tmp=out.with_suffix('.partial');tmp.write_text(json.dumps(prior,ensure_ascii=False,indent=2)+'\n');tmp.replace(out)
    print(f'{checked} processed; word errors can represent ASR errors, not automatically game defects.')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--root',type=Path,default=ROOT);a.add_argument('--model',type=Path,required=True);a.add_argument('--out',type=Path,required=True);a.add_argument('--threads',type=int,default=2);a.add_argument('--mode',choices=('speech','casting'),default='speech');a.add_argument('--prefix',nargs='*');a.add_argument('--force',action='store_true');p=a.parse_args();run(p.model,p.root,p.prefix,p.out,p.threads,p.mode,p.force)
