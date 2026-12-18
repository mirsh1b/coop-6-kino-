"""Reproducible blind audition reels; build-time only. Separate from all game assets."""
import argparse,csv,hashlib,json,re
from pathlib import Path
import numpy as np
from audio_master import RATE,ROOT,shape_speech,pack,write_json
from render_lines import Studio,parts_of
SAMPLES=(
 ('direct','Дв+ерь откр+ыта. |100| Пров+ерь надп+ись на стекл+е.'),
 ('comic','Всё по ф+орме. |380| Кр+оме с+амой ф+ормы.'),
 ('pressure','Подожд+ите! |120| Не уход+ите. |190| Я р+ядом.'))
def render(models,only):
    voices=json.loads((ROOT/'audio/voices.json').read_text())
    out=ROOT/'audio/casting'; takes=out/'takes';out.mkdir(parents=True,exist_ok=True)
    data=json.loads((out/'manifest.json').read_text()) if (out/'manifest.json').exists() else {}
    studio=Studio(models,2)
    for role,voice in sorted(voices.items(),key=lambda x:x[1]):
        if only and role not in only:continue
        fingerprint=hashlib.sha256(json.dumps([voice,SAMPLES,'audition1'],ensure_ascii=False).encode()).hexdigest()
        if data.get(role,{}).get('recipe')==fingerprint and (takes/data[role]['file']).is_file(): continue
        chunks=[];markers=[];at=0
        for style,line in SAMPLES:
            start=at
            for phrase,sil in parts_of(line):
                y=shape_speech(studio.speak(voice,phrase),'speech') if phrase else np.zeros(round(sil*RATE/1000))
                chunks.append(y);at+=len(y)
            markers.append({'take':style,'atMs':round(start*1000/RATE),'endMs':round(at*1000/RATE)})
            gap=np.zeros(round(.42*RATE));chunks.append(gap);at+=len(gap)
        d=pack(np.concatenate(chunks[:-1]),assets=takes,speech=True)
        data[role]={'file':Path(d['url']).name,'sha256':d['sha256'],'durationMs':d['durationMs'],'sections':markers,
                    'voiceId':voice,'recipe':fingerprint,'auditoryReview':'not_reviewed'}
        write_json(out/'manifest.json',data)
        print(role,voice,d['durationMs'],flush=True)
    print(f'{len(data)} fixed audition reels; listening review is independent of generation')
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--models',type=Path,required=True);a.add_argument('--only',nargs='*')
    args=a.parse_args();render(args.models,set(args.only or []))
