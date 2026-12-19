"""Render only changed, explicitly scripted dialogue. No runtime synthesis fallback."""
from __future__ import annotations
import argparse,csv,hashlib,json,math,os,re,sys
from pathlib import Path
import numpy as np
from scipy.signal import resample_poly
from audio_master import RATE,ROOT,shape_speech,pack,write_json
CIS_SHA='ba41b18f6a707ad93605a162998865e7c087153d2e010a26dd02229dab0e672a'
RENDERER='p52-voice-1'
def table(path):
    with open(path,encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f,delimiter='\t'))
def sha_file(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def letters(text):
    return ''.join(re.findall('[а-яёa-z0-9]+',text.lower().replace('ё','е')))

class Studio:
    def __init__(self,assets,threads):
        self.dir=assets; self.threads=threads; self.engines={};self.other=None;self.words=set()
    def speak(self,voice,text):
        group,name=voice.split(':',1)
        if group not in self.engines and group=='cis':
            import torch
            p=self.dir/'v5_cis_base.pt'
            if sha_file(p)!=CIS_SHA: raise ValueError('wrong CIS Base weights; refusing to load package')
            torch.set_num_threads(self.threads)
            self.engines['cis']=torch.package.PackageImporter(str(p)).load_pickle('tts_models','model')
        if group=='cis':
            return self.engines[group].apply_tts(text=text,speaker=name,sample_rate=RATE).detach().cpu().numpy()
        if self.other is None:
            from studio_more import Other
            self.other=Other(self.dir,self.threads);self.other.words=self.words
        return self.other.speak(group,name,text)
def read_inputs(paths,overrides,voices,allowed=None):
    rows={}
    for path in paths:
        for row in table(path):
            k=row['id']; voice=voices.get(row['speaker'])
            if allowed and k not in allowed: continue
            if k in rows: raise ValueError('duplicate line id '+k)
            if not voice: raise ValueError('uncast role '+row['speaker'])
            if row['bus'] not in ('radio','speech'): raise ValueError('unexpected dialogue bus '+k)
            text=row['text'].strip(); item=overrides.get(k,{})
            spoken=item.get('spoken') or row.get('spoken') or text
            source_hash=item.get('sourceSHA256')
            if source_hash and source_hash!=hashlib.sha256(text.encode()).hexdigest():raise ValueError('stale acting sheet '+k)
            if not text or not spoken: raise ValueError('empty text '+k)
            if k in overrides and not source_hash and not row.get('spoken') and letters(re.sub(r'\|\d+\|',' ',spoken))!=letters(text):
                raise ValueError('pronunciation override no longer matches script '+k)
            rows[k]=(row,spoken,voice)
    return rows
def parts_of(source):
    parts=[s.strip() for s in re.split(r'(\|\d{1,4}\|)',source) if s.strip()]
    return [(None,int(p[1:-1])) if re.fullmatch(r'\|\d{1,4}\|',p) else (p,None) for p in parts]
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('sheets',nargs='+',type=Path)
    p.add_argument('--models',type=Path,required=True,help='private model folder, never distributed')
    p.add_argument('--threads',type=int,default=2);p.add_argument('--only',nargs='+');a=p.parse_args()
    base=ROOT/'audio'; target=base/'catalog.json'; original=json.loads(target.read_text()) if target.exists() else {}
    out=dict(original); voices=json.loads((base/'voices.json').read_text())
    if len(set(voices.values()))!=len(voices): raise ValueError('two characters share a speaker')
    overrides={}
    for sheet in sorted(base.glob('pronunciation*.tsv')):
        for r in table(sheet):
            if r['id'] in overrides: raise ValueError('duplicate acting override '+r['id'])
            overrides[r['id']]=r
    performances={}
    for sheet in sorted(base.glob('performance_*.json')):
        for k,d in json.loads(sheet.read_text()).items():
            if k in performances:raise ValueError('duplicate acting direction '+k)
            from performance import validate
            validate(d);performances[k]=d
    rows=read_inputs(a.sheets,overrides,voices,set(a.only or [])); studio=Studio(a.models,a.threads)
    studio.words=set(re.findall(r'[а-яё]+',' '.join(x[1] for x in rows.values()).lower()))
    changed=0
    for k,(row,spoken,voice) in rows.items():
        direction=performances.get(k,{})
        recipe=[RENDERER,k,row['speaker'],row['bus'],row['text'],spoken,voice]
        if direction:recipe+=['performance1',direction]
        fp=hashlib.sha256(json.dumps(recipe,
                                      ensure_ascii=False).encode()).hexdigest()
        prev=out.get(k,{})
        if prev.get('recipe')==fp and (ROOT/prev['url'][1:]).is_file() and sha_file(ROOT/prev['url'][1:])==prev['sha256']:
            continue
        chunks=[]; bounds=[];pos=0
        for txt,pause in parts_of(spoken):
            if pause is not None:
                if pause>1500: raise ValueError('dramatic pause too long for a word cue '+k)
                y=np.zeros(round(pause*RATE/1000),dtype=np.float32)
            else:
                idx=len(bounds);beat=direction.get('beats',{}).get(str(idx),{})
                if beat.get('holdMs'):
                    hold=np.zeros(round(beat['holdMs']*RATE/1000));chunks.append(hold);pos+=len(hold)
                if beat.get('inhaleMs'):
                    from performance import inhale
                    breath=inhale(k,idx,beat['inhaleMs'],row['bus']);chunks.append(breath);pos+=len(breath)
                y=shape_speech(studio.speak(voice,txt),row['bus'])*float(10**(beat.get('gainDb',0)/20))
                bounds.append({'atMs':round(1000*pos/RATE),'endMs':round(1000*(pos+len(y))/RATE),
                               'text':txt.replace('+','')})
            chunks.append(y);pos+=len(y)
        if any(int(b)>=len(bounds) for b in direction.get('beats',{})):raise ValueError('acting beat does not exist in spoken text '+k)
        y=np.concatenate(chunks); data=pack(y,speech=True)
        if not bounds or data['durationMs']<170: raise ValueError('invalid speech '+k)
        if len(bounds)>1:
            # Give the UI the exact original wording/case/quotes, never synthesis-only spellings.
            tokens=re.findall(r'\S+',row['text']);offset=0
            pieces=[]
            for b in bounds:
                count=len(re.findall(r'\S+',b['text']))
                pieces.append(dict(b,text=' '.join(tokens[offset:offset+count])));offset+=count
            if offset==len(tokens) and all(t['text'] for t in pieces): data['segments']=pieces
        out[k]=dict(data,recipe=fp,speaker=row['speaker'],voiceId=voice,bus=row['bus'],text=row['text'])
        print(k,row['speaker'],data['durationMs'],data['url'],flush=True);changed+=1
    if changed:write_json(target,out)
    print(f'{changed} rendered, {len(rows)-changed} reused, {len(out)} catalog entries')
if __name__=='__main__':main()
