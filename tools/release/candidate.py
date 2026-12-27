"""Build an internal Windows QA candidate from exactly one local Git commit.
No upload, no publishing, and intentionally no final-release switch.
"""
from __future__ import annotations
import argparse, hashlib, io, json, os, re, subprocess, sys, tempfile, urllib.request, zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
from tools.release.install_layout import GAME_FILES, NOTICES, game_layout
EPOCH = (2026,1,1,0,0,0)

def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)

def include(p):
    q = PurePosixPath(p)
    if p.startswith('assets/visual/lod/') or q.is_absolute() or '..' in q.parts or any(t.lower() in {'tests','test','fixtures','captures','qa','debug','__pycache__'} for t in q.parts):
        return False
    return (p in {'START.bat','LAUNCH.bat'} or (p.startswith('launcher/') and q.suffix.lower() in {'.py','.html'})
            or (p.startswith('server/') and q.suffix=='.py')
            or (p.startswith('client/') and q.suffix.lower() in {'.html','.css','.mjs','.js','.svg','.webp','.woff2','.txt'})
            or (p.startswith('assets/visual/') and q.suffix.lower() in {'.mjs','.glb','.webp','.ktx2','.png','.jpg','.mp4','.webm','.txt','.bin'})
            or re.fullmatch(r'assets/visual/clips/[A-Za-z0-9._-]+\.json',p) is not None
            or (p.startswith('assets/audio/') and q.suffix.lower() in {'.ogg','.wav','.mp3','.opus'})
            or p in {'audio/catalog.json','audio/foley.json','art/catalog.json','story/campaign.json','story/cast.json','story/ranks.json'}
            or re.fullmatch(r'(?:story/episodes|art/units)/E\d{2}\.json',p) is not None)

def soundtrack_members(catalogs):
    """Only final catalog entries, never a draft, audition or retired mix."""
    acc={}
    for catalog in catalogs:
        for record in catalog.values():
            path=record.get('url','').lstrip('/')
            if not re.fullmatch(r'assets/audio/[0-9a-f]{16,64}\.(?:ogg|opus|wav|mp3)',path):
                raise ValueError('invalid packaged audio path')
            digest=record.get('sha256','')
            if not re.fullmatch('[a-f0-9]{64}',digest) or path in acc and acc[path]!=digest:
                raise ValueError('invalid packaged audio digest')
            acc[path]=digest
    return acc

def high_metadata(path,data):
    """Strip unshipped low-model grants from Art and per-shot descriptors only.
    Server code still validates ordinary role-specific access to the full models.
    Reuses original bytes when nothing changes; never edits source assets.
    """
    art=path=='art/catalog.json' or re.fullmatch(r'art/units/E\d{2}\.json',path)
    episode=re.fullmatch(r'story/episodes/E\d{2}\.json',path)
    if not art and not episode:return data
    obj=json.loads(data);changed=False
    def clean(node):
        nonlocal changed
        if isinstance(node,dict):
            for k in ('lite','liteUrl','liteKey'):
                if k in node:del node[k];changed=True
            for k in ('model','modelUrl'):
                if isinstance(node.get(k),str) and node[k].lstrip('/').startswith('assets/visual/lod/'):
                    raise ValueError('full model may not resolve to a low model in the High package')
            for v in node.values():clean(v)
        elif isinstance(node,list):
            for v in node:clean(v)
    if art:clean(obj.get('shots',{}))
    else:
        for scene in obj.get('scenes',{}).values():
            for shot in scene.get('shots',[]):
                if 'visual' in shot:clean(shot['visual'])
    return (json.dumps(obj,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n').encode('utf-8') if changed else data

def published_visual_media(art,episodes):
    """Only final productions referenced by the host reach the portable copy.
    In particular an artist's source JPG, rejected still, or face turntable must
    not leak just because it temporarily exists beneath the visual directory.
    """
    refs=set();portraits=set()
    def add(path,portrait=False):
        if not isinstance(path,str) or not path:return
        p=path.lstrip('/')
        if not re.fullmatch(r'assets/visual/(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_.-]+',p) or '..' in PurePosixPath(p).parts:
            raise ValueError('unexpected visual asset reference')
        if portrait:
            if not re.fullmatch(r'assets/visual/portraits/[A-Za-z0-9_-]+\.webp',p):raise ValueError('guest artwork must be a fixed local WebP')
            portraits.add(p)
        refs.add(p)
    def visual(v, shot_id=None):
        if not isinstance(v,dict):return
        for key in ('model','modelUrl','lite','clip','card'):
            if v.get(key):add(v[key])
        if 'callTakes' in v:
            if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
            from tools.release.family_media import call_media
            for path in call_media(shot_id,v):add(path)
        if v.get('stationaryPlatform') is True:
            # The normal catalogue deliberately keeps these three role-scoped
            # alternatives implicit. Collect the very same fixed paths as the
            # host, without broadening the authorised shot IDs or static lane.
            if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
            from server.e06_shoreline import shoreline_cut
            stationary=shoreline_cut(v,shot_id,{'flags':{'brace.checked':False}})
            if stationary is not v:
                add(stationary['clip'])
                add(stationary['dressing']['model'])
        if shot_id in ('E08.S06.P07','E08.S06.P08'):
            from server.e08_wrap_exit import wrap_exit
            for patient in ('denis','vera'):
                alt=wrap_exit(v,shot_id,{'flags':{'med.late':patient}})
                if alt is not v:
                    add(alt['clip']);add(alt['dressing']['model'])
        if 'dressing' in v:
            d=v['dressing']
            if (not (v.get('model') or v.get('modelUrl')) or not isinstance(d,dict) or set(d)!={'model'}
                    or not isinstance(d['model'],str) or not re.fullmatch(r'/?assets/visual/[A-Za-z0-9_-]{1,96}\.glb',d['model'])):
                raise ValueError('invalid packaged dressing model')
            add(d['model'])
        if 'insideVeraCut' in v:
            # Runtime and package use the same local-only two-asset contract.
            # candidate.py may be called directly from outside its checkout.
            if str(ROOT) not in sys.path:
                sys.path.insert(0,str(ROOT))
            from server.inside_post import paths as print_paths
            alternate_clip, alternate_dress = print_paths(shot_id,v['insideVeraCut'])
            add(alternate_clip);add(alternate_dress)
        for field,prefix in [('lossLampReturn','e09_return_lamp'),('woundLampReturn','e09_return_wound_lamp')]:
            if field not in v:continue
            if not isinstance(shot_id,str) or not re.fullmatch(r'E09\.S06\.P0[1-6]',shot_id) or v[field]!={k:f'assets/visual/clips/{prefix}_{shot_id[-2:]}_{k[0]}.json' for k in ('denis','vera')}:
                raise ValueError('invalid lamp continuity cut')
            for p in v[field].values():add(p)
        if 'remoteDeskPartner' in v:
            if not isinstance(shot_id,str) or not re.fullmatch(r'E07\.S04\.P0[1-8]',shot_id) or v['remoteDeskPartner'] != f'assets/visual/clips/e07_receipt_solo{shot_id[-2:]}.json':
                raise ValueError('invalid packaged remote desk cut')
            add(v['remoteDeskPartner'])
        if 'archiveToneCuts' in v:
            # Masks are applied by the host; all three real alternate takes
            # must ship, but arbitrary hidden paths are never collected.
            table=v['archiveToneCuts']
            if shot_id not in ('E05.S02.P21','E05.S02.P22') or not isinstance(table,dict) or set(table)!={'clean','improv','suspect'}:
                raise ValueError('invalid packaged archive desk table')
            for tone,cut in table.items():
                expected_clip=f'assets/visual/clips/e05_ledger_end_{tone}_{shot_id[-2:]}.json'
                expected_dress=f'assets/visual/e05_ledger_end_{tone}.glb'
                if cut!={'clip':expected_clip,'dressing':{'model':expected_dress}}:
                    raise ValueError('invalid packaged archive desk cut')
                add(expected_clip);add(expected_dress)
        for a in v.get('cast',[]):visual(a)
        for row in v.get('portraits',[]):add(row.get('photo'),True)
        for o in v.get('performances',{}).values():
            if o.get('clip'):add(o['clip'])
            for row in o.get('portraits',[]):add(row.get('photo'),True)
    for sid,v in art.get('shots',{}).items():visual(v,sid)
    for ep in episodes:
        for scene in ep.get('scenes',{}).values():
            for shot in scene.get('shots',[]):
                if shot.get('url'):add(shot['url'])
                visual(shot.get('visual'),shot.get('id'))
    return refs,portraits

def assert_still_webp(data):
    # A looping WebP is not a static original guest portrait. Reject annotations,
    # embedded source-camera metadata and malformed or ambiguous image streams.
    if len(data)<20 or data[:4]!=b'RIFF' or data[8:12]!=b'WEBP' or int.from_bytes(data[4:8],'little')+8!=len(data):
        raise ValueError('invalid fixed WebP container')
    i=12;images=0
    while i<len(data):
        if i+8>len(data):raise ValueError('invalid fixed WebP chunk')
        tag=data[i:i+4];size=int.from_bytes(data[i+4:i+8],'little');end=i+8+size
        if end>len(data) or tag in (b'ANIM',b'ANMF',b'EXIF',b'XMP '):raise ValueError('animated, annotated or truncated guest still')
        if tag==b'VP8X' and (size<10 or data[i+8]&2):raise ValueError('animated guest still')
        if tag in (b'VP8 ',b'VP8L'):
            if not size:raise ValueError('empty guest still')
            images+=1
        i=end+(size&1)
    if i!=len(data) or images!=1:raise ValueError('guest still must contain just one image')

def runtime(spec, cache):
    name=spec['url'].rsplit('/',1)[1]; location=cache/name
    if not location.exists():
        cache.mkdir(parents=True,exist_ok=True)
        req=urllib.request.Request(spec['url'],headers={'User-Agent':'Patrol52-reproducible-build/1'})
        with urllib.request.urlopen(req,timeout=60) as response:
            data=response.read(32*1024*1024+1)
        if len(data)>32*1024*1024 or hashlib.sha256(data).hexdigest()!=spec['sha256']:
            raise ValueError('bad runtime download')
        with tempfile.NamedTemporaryFile(dir=cache,delete=False) as f:f.write(data);tmp=f.name
        os.replace(tmp,location)
    data=location.read_bytes()
    if hashlib.sha256(data).hexdigest()!=spec['sha256']:raise ValueError('wrong cached runtime hash')
    return data

def payload(rev):
    # No mutable working-tree inputs, including the pinned runtime specification.
    commit=git('rev-parse','--verify',rev+'^{commit}').decode().strip()
    if not re.fullmatch('[a-f0-9]{40,64}',commit):raise ValueError('invalid revision')
    read=lambda p:high_metadata(p,git('show',commit+':'+p))
    listed=git('ls-tree','-rz','--full-tree',commit).split(b'\0')
    files=[]
    for row in filter(None,listed):
        prefix,n=row.split(b'\t',1);p=n.decode()
        if include(p):
            if prefix.split()[0] not in {b'100644',b'100755'}:raise ValueError('nonregular package member '+p)
            files.append(p)
    if not GAME_FILES <= set(files):raise ValueError('missing mandatory game file or catalog')
    game_layout(set(files),json.loads(read('story/campaign.json')))
    catalogs=[json.loads(read(p)) for p in ('audio/catalog.json','audio/foley.json') if p in files]
    soundtrack=soundtrack_members(catalogs)
    if not set(soundtrack)<=set(files):raise ValueError('missing referenced sound asset')
    files=[f for f in files if not f.startswith('assets/audio/') or f in soundtrack]
    art=json.loads(read('art/catalog.json')) if 'art/catalog.json' in files else {'shots':{}}
    for path in sorted(f for f in files if re.fullmatch(r'art/units/E\d{2}\.json',f)):
        group=json.loads(read(path));unit=PurePosixPath(path).stem
        if group.get('schema')!=1 or not isinstance(group.get('shots'),dict):raise ValueError('bad private art unit')
        if any(not key.startswith(unit+'.') or key in art['shots'] for key in group['shots']):raise ValueError('conflicting private art unit')
        art['shots'].update(group['shots'])
    visual,portraits=published_visual_media(art,[json.loads(read(f)) for f in files if re.fullmatch(r'story/episodes/E\d{2}\.json',f)])
    if not visual<=set(files):raise ValueError('missing current catalog visual')
    files=[f for f in files if not f.startswith('assets/visual/') or f in visual or PurePosixPath(f).suffix=='.mjs' or f=='assets/visual/vendor/three.LICENSE.txt']
    for source in (*NOTICES, 'tools/release/launch-ru.txt', 'tools/release/windows-runtime.json'):
        if not git('ls-tree','--name-only',commit,'--',source).strip():
            raise ValueError('missing packaging input: '+source)
    return commit,files,soundtrack,portraits

def pack(rev,out,cache):
    commit,files,soundtrack,portraits=payload(rev)
    read=lambda p:high_metadata(p,git('show',commit+':'+p))
    spec=json.loads(read('tools/release/windows-runtime.json'))
    dependency=runtime(spec,cache)
    if out.name.casefold()=='patrol52.zip':raise ValueError('reserved final-release name; acceptance required')
    out.parent.mkdir(parents=True,exist_ok=True)
    records={}; names=set()
    with tempfile.NamedTemporaryFile(dir=out.parent,delete=False) as f:tmp=Path(f.name)
    try:
        with zipfile.ZipFile(tmp,'w') as archive:
            def add(name,data):
                if name in names or PurePosixPath(name).is_absolute() or '..' in PurePosixPath(name).parts or '\\' in name:raise ValueError('unsafe package member '+name)
                names.add(name)
                zi=zipfile.ZipInfo('Patrol52/'+name,EPOCH);zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=0o100644<<16
                archive.writestr(zi,data);records[name]=hashlib.sha256(data).hexdigest()
            for p in sorted(files):
                data=read(p)
                if p in soundtrack and hashlib.sha256(data).hexdigest()!=soundtrack[p]:raise ValueError('sound asset contents do not match catalog')
                if p in portraits:assert_still_webp(data)
                add(p,data)
            add('КАК_ЗАПУСТИТЬ.txt',read('tools/release/launch-ru.txt'))
            for source,dest in NOTICES.items():add(dest,read(source))
            with zipfile.ZipFile(io.BytesIO(dependency)) as z:
                if not {'python.exe',spec['library'],'LICENSE.txt',spec['path_file']}<=set(z.namelist()):raise ValueError('incomplete runtime')
                for m in sorted(z.namelist()):
                    if '/' in m or '\\' in m or m in {'.','..'}:raise ValueError('unexpected runtime path')
                    d=z.read(m)
                    if m==spec['path_file']:d=(spec['library']+'\r\n.\r\n..\r\n').encode()
                    add('runtime/'+m,d)
            add('build.json',json.dumps({'build':commit,'kind':'internal-candidate','files':records},sort_keys=True,ensure_ascii=False,separators=(',',':')).encode())
        with zipfile.ZipFile(tmp) as z:
            broken=z.testzip()
            if broken:raise ValueError('broken member '+broken)
        os.replace(tmp,out)
        return commit,len(records),hashlib.sha256(out.read_bytes()).hexdigest()
    finally:tmp.unlink(missing_ok=True)

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--revision',default='HEAD');a.add_argument('--output',type=Path,default=ROOT/'build'/'Patrol52-candidate.zip');a.add_argument('--cache',type=Path,default=ROOT/'.cache');a.add_argument('--check-layout',action='store_true',help='check referenced package members at a commit; no runtime download, ZIP or release approval');p=a.parse_args()
    if p.check_layout:
        commit,files,sounds,portraits=payload(p.revision)
        print(f'{commit}: {len(files)} selected game files, {len(sounds)} sounds, {len(portraits)} portrait assets. Layout only; no ZIP created.')
    else:print('commit, files, archive-sha256:',*pack(p.revision,p.output,p.cache))
