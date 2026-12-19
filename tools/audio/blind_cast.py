"""Offline ABX listening exercise for the game's own synthetic casting reels. No mic or external service.
Do not ship the audition lab. An actual listener, not this script, makes the selections.
"""
from __future__ import annotations
import argparse,functools,hashlib,http.server,json,os,random,shutil
from pathlib import Path
from audio_master import ROOT

HTML='''<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Патруль 52 · слепая проба</title><style>body{background:#12171c;color:#e4e6e9;font:18px system-ui;max-width:740px;margin:9vh auto;padding:24px}button{font:inherit;margin:5px;padding:12px 19px;border-radius:6px;border:1px solid #8da1aa;background:#20313b;color:white}button:disabled{opacity:.42}h1{font-size:26px}label{display:block;color:#a8c1ce}#key{font-size:13px}</style><main><h1>Слепая проба голосов</h1><p>Прослушайте A, B и X до конца. Фраза X другая. Решите, голос X принадлежит A или B. Имена, тембровые подсказки и правильные ответы не отображаются. Громкость выставьте перед первым ответом.</p><label id="pos"></label><section id="audio"><button id="a">1 · A</button><button id="b">2 · B</button><button id="x">3 · X</button></section><p id="status" aria-live="polite"></p><section><button id="ga" disabled>X = A</button><button id="gb" disabled>X = B</button></section><p id="key">Клавиши 1 / 2 / 3: прослушивание. A / B: выбор. Обязательно воспринимаемый звук; измерения не считаются ответом.</p><button id="save" hidden>Сохранить ответы</button></main><script>
'use strict';const bundle=__BUNDLE__,rows=__ROWS__;const $=i=>document.getElementById(i);const key='p52.abx.'+bundle;let answers=[];try{const x=JSON.parse(localStorage.getItem(key)||'[]');if(Array.isArray(x)&&x.every((v,n)=>n<rows.length&&v.id===rows[n].id&&['a','b'].includes(v.choice)))answers=x;}catch{}let index=answers.length,heard=new Set(),ctx,source,generation=0;const buffers=new Map();
function remember(){try{localStorage.setItem(key,JSON.stringify(answers));}catch{}}function stop(){generation++;if(source){source.onended=null;try{source.stop();}catch{}source.disconnect();source=null;}}function draw(){const finished=index>=rows.length;$('pos').textContent=finished?'Все пробы пройдены.':'Проба '+(index+1)+' из '+rows.length;$('audio').hidden=finished;for(const c of ['ga','gb'])$(c).disabled=finished||heard.size<3;$('save').hidden=!finished;if(finished)$('status').textContent='Ответы не оценивались на этой странице. Сохраните файл для отдельного сравнения.';}
async function play(which){if(index>=rows.length)return;stop();const gen=generation;try{ctx||=new AudioContext();await ctx.resume();const t=rows[index][which];let buf=buffers.get(t.url);if(!buf){const res=await fetch(t.url,{cache:'no-store'});if(!res.ok)throw Error('Файл недоступен');buf=await ctx.decodeAudioData(await res.arrayBuffer());buffers.set(t.url,buf);}if(gen!==generation)return;const s=ctx.createBufferSource();s.buffer=buf;s.connect(ctx.destination);source=s;$('status').textContent='Звучит '+which.toUpperCase()+'.';s.onended=()=>{if(gen!==generation)return;heard.add(which);s.disconnect();source=null;$('status').textContent='Прослушано: '+[...heard].map(x=>x.toUpperCase()).join(', ')+'.';draw();};s.start(0,t.start/1000,(t.end-t.start)/1000);}catch(e){if(gen===generation)$('status').textContent='Не удалось воспроизвести: '+e.message;}}
function vote(c){if(index>=rows.length||heard.size<3)return;stop();answers.push({id:rows[index].id,choice:c});remember();index++;heard=new Set();buffers.clear();$('status').textContent='';draw();}for(const c of ['a','b','x'])$(c).onclick=()=>play(c);$('ga').onclick=()=>vote('a');$('gb').onclick=()=>vote('b');addEventListener('keydown',e=>{if(e.repeat)return;const k=e.key.toLowerCase();if(['1','2','3'].includes(k))play(['a','b','x'][+k-1]);if(['a','b'].includes(k))vote(k);});$('save').onclick=()=>{const blob=new Blob([JSON.stringify({bundle,answers},null,2)],{type:'application/json'});const url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download='p52-answers-'+bundle+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),2000);};draw();</script>'''

def prepare(root,dest,seed,dist=None):
    root=root.resolve();dest=dest.resolve();project=ROOT.resolve()
    if dest.exists() or dest==project or dest.is_relative_to(project):raise ValueError('use a NEW private folder outside the game repository')
    d=root/'audio';vmap=json.loads((d/'voices.json').read_text());m=json.loads((d/'casting/manifest.json').read_text());assert set(vmap)==set(m) and len(m)>=2 and len(set(vmap.values()))==len(vmap)
    near={}
    if dist:
        qa=json.loads(dist.read_text());assert qa['actors']==len(m) and qa['heldOutTakes']==3*len(m)
        near={(v['role'],v['take']):v['nearestOther'] for v in qa['observations']}
    rng=random.Random(seed) if seed is not None else random.SystemRandom();keys=sorted(m);rounds=[(k,i) for i in range(3) for k in keys];rng.shuffle(rounds);pub=dest/'public';(pub/'sounds').mkdir(parents=True);names=[];actors={};specs=[];ans=[]
    for key,v in m.items():
        assert vmap[key]==v['voiceId'] and [s['take'] for s in v['sections']]==['direct','comic','pressure'];f=d/'casting/takes'/v['file'];assert hashlib.sha256(f.read_bytes()).hexdigest()==v['sha256'];actors[key]=f
    def token():return f'{rng.getrandbits(72):018x}'
    def clip(k,style):
        # Distinct blind aliases prevent a listener from seeing that the X URL equals A or B.
        t=token()+'.ogg';assert t not in names;names.append(t);dest=pub/'sounds'/t
        try:os.link(actors[k],dest)
        except OSError:shutil.copyfile(actors[k],dest)
        s=m[k]['sections'][style];return dict(url='sounds/'+t,start=s['atMs'],end=s['endMs'])
    bundle=token()
    for key,style in rounds:
        rival=near.get((key,m[key]['sections'][style]['take'])) or rng.choice([k for k in keys if k!=key]);assert rival!=key and rival in keys
        refstyle=(style+rng.choice((1,2)))%3;pair=[key,rival];rng.shuffle(pair);i=token();specs.append(dict(id=i,a=clip(pair[0],refstyle),b=clip(pair[1],refstyle),x=clip(key,style)));ans.append(dict(id=i,answer='ab'[pair.index(key)],target=key,other=rival,take=m[key]['sections'][style]['take']))
    (pub/'index.html').write_text(HTML.replace('__BUNDLE__',json.dumps(bundle)).replace('__ROWS__',json.dumps(specs,separators=(',',':'))),encoding='utf8');(dest/'private-key.json').write_text(json.dumps({'bundle':bundle,'trials':ans},indent=2)+'\n');return len(specs)
def score(dest,path):
    key=json.loads((dest/'private-key.json').read_text());response=json.loads(path.read_text());truth=key['trials'];answers=response['answers'];assert key['bundle']==response.get('bundle') and len(answers)==len(truth),'this bundle needs every actual answer';miss=[]
    for expected,record in zip(truth,answers):
        assert expected['id']==record['id'] and record['choice'] in ('a','b'),'missing or reordered trial'
        if record['choice']!=expected['answer']:miss.append((expected['target'],expected['other'],expected['take']))
    return {'correct':len(truth)-len(miss),'of':len(truth),'reviewPairs':miss,'doesNotApproveScenePlayback':True}
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('action',choices=['prepare','serve','score']);a.add_argument('--root',type=Path,default=ROOT);a.add_argument('--bundle',type=Path,required=True);a.add_argument('--seed',type=int);a.add_argument('--nearest',type=Path);a.add_argument('--answers',type=Path);args=a.parse_args()
    if args.action=='prepare':print('Private ABX trials prepared:',prepare(args.root,args.bundle,args.seed,args.nearest))
    if args.action=='score':print(json.dumps(score(args.bundle,args.answers),ensure_ascii=False))
    if args.action=='serve':
        h=functools.partial(http.server.SimpleHTTPRequestHandler,directory=args.bundle/'public');server=http.server.ThreadingHTTPServer(('127.0.0.1',0),h);print(f'QA only: http://127.0.0.1:{server.server_port}/',flush=True);server.serve_forever()
