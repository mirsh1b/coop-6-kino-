"""Generate reviewable, local accent cue sheets. Never downloads/goes online.
The Russian dictionary stays outside the repo. Hand edits may be made to generated TSV.
Disambiguation overrides apply before the reference dictionary. Unknowns demand review.
"""
from pathlib import Path
import argparse,csv,gzip,hashlib,json,re
VOWELS=set('аеёиоуыэюя');WORD=re.compile(r'(?:\+?[а-яёА-ЯЁ]\u0301?)+')
NAMES={'велозвонок':'велозвон+ок','лиды':'л+иды','лиде':'л+иде','климов':'кл+имов','климова':'кл+имова','зорина':'з+орина','папич':'п+апич','папича':'п+апича','лида':'л+ида',
       'приму':'прим+у','после':'п+осле','пойму':'пойм+у','видеометки':'видеом+етки','горина':'г+орина','руднев':'р+уднев','тимур':'тим+ур','асю':'+асю','ася':'+ася','асе':'+асе'}
MANUAL={
('E01.L020','замка'):'замк+а',('E01.L033','про'):'про',('E01.L017','седьмого'):'седьм+ого',
('E02.L012','строго'):'стр+ого',('E02.L023','просите'):'прос+ите',
}
def load_forms(path,names):
    wanted={x.encode() for x in names};found={}
    with gzip.open(path,'rb') as f:
        for line in f:
            s=line.lstrip()
            if not s.startswith(b'"'):continue
            k,sep,v=s.partition(b'":')
            if k[1:] in wanted:
                key=k[1:].decode();val=json.loads(v.strip().rstrip(b','))
                if isinstance(val,str):found[key]=val
    return found
def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--dict',required=True,type=Path);a.add_argument('sheet',type=Path)
    a.add_argument('--out',required=True,type=Path);p=a.parse_args()
    with p.sheet.open(encoding='utf8',newline='') as f:rows=list(csv.DictReader(f,delimiter='\t'))
    words={w.lower() for row in rows for w in WORD.findall(row.get('spoken') or row['text'])};forms=load_forms(p.dict,words)
    unknown=set()
    with p.out.open('w',encoding='utf8',newline='') as f:
        out=csv.writer(f,delimiter='\t',lineterminator='\n');out.writerow(['id','spoken','sourceSHA256'])
        for row in rows:
            text=row.get('spoken') or row['text'];key=row['id']
            def mod(m):
                w=m.group(0)
                # Preserve author stress on this word, not by skipping all other words of the line.
                if '+' in w or '\u0301' in w:
                    return re.sub(r'([аеёиоуыэюяАЕЁИОУЫЭЮЯ])\u0301',r'+\1',w)
                low=w.lower()
                if sum(c in VOWELS for c in low)<2:return w
                if (key,low) in MANUAL:d=MANUAL[key,low]
                elif low in NAMES:d=NAMES[low]
                elif 'ё' in low:d=low.replace('ё','+ё',1)
                elif low in forms:d=forms[low]
                else:unknown.add(low);return w
                if w.isupper():return d.upper()
                if w[0].isupper():return re.sub(r'[а-яё]',lambda m:m.group(0).upper(),d,count=1)
                return d
            text=WORD.sub(mod,text)
            # Punctuation is part of the reading; a separate room-sized silence is added just once.
            # Do not cut through quotations ending in internal punctuation.
            text=re.sub(r'([.!?…][»”]?)\s+(?=[А-ЯЁ+«])',r'\1 |140| ',text)
            text=re.sub(r'(?<![А-Яа-яЁё+])Б(?![А-Яа-яЁё+])','бэ',text)
            out.writerow([key,text,hashlib.sha256(row['text'].encode()).hexdigest()])
    print(f'{len(rows)} entries, {len(forms)} dictionary words; {len(unknown)} multi-vowel OOV:',','.join(sorted(unknown)))
if __name__=='__main__':main()
