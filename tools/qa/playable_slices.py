"""Finite two-seat, deliberately sampled High QA. This is not a continuous showing.
Each scene is entered using an authored legal history and shipping role cookies;
multiple timed in-page submissions use the shipping Picture and Mixer and each role's grants.
No credentials, game text or ticket URLs enter the ledger. Pictures stay external.
"""
from __future__ import annotations
import argparse, base64, hashlib, io, json, os, re, subprocess, sys, threading, time
from pathlib import Path
from statistics import mean
from PIL import Image,ImageChops,ImageStat
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE));ROOT=HERE.parents[1];sys.path.insert(0,str(ROOT))
from checkpoint_preflight import Campaign,prepare,PreflightError
from server.main import LANServer,COOKIE

def scene_candidates(root):
    c=Campaign.from_disk(root);groups={}
    for sid in sorted(c.scenes):
        m=re.fullmatch(r'(E\d{2}\.S\d{2})[A-Z]*',sid)
        if m and c.chapter_number(sid): groups.setdefault(m[1],[]).append(sid)
    return groups

def choose_legal(root,options,forced):
    recipes=['a','b','c','d']
    if forced:options=[forced['node']];recipes=[forced.get('recipe','a')]
    for recipe in recipes:
        for sid in options:
            obj=prepare(root,sid,recipe,extended_cut=True)
            try:return obj,obj.__enter__(),sid,recipe
            except PreflightError:continue
    raise RuntimeError('No legal checkpoint in selected recipes')

SCRIPT="""async ({role,absolute,part,positions})=>{
 const res=await fetch('/api/state?fresh=1');if(!res.ok)throw Error('state');
 const s=await res.json();if(s.self.role!==role||!s.scene)throw Error('wrong role/scene');
 const {Picture}=await import('/core/picture.mjs'),{SceneMixer}=await import('/core/mixer.mjs');
 const canvas=document.querySelector('canvas'),pic=new Picture({canvas,still:document.createElement('img'),film:document.createElement('video')});
 const mix=new SceneMixer(),total=s.scene.durationMs,cues=s.scene.cues||[],ctl=new AbortController();
 try{
  await mix.unlock();
  if(cues.some(c=>c.missingAudio||((c.lineId||c.fxId||c.text)&&(!c.url||!(c.durationMs>0)))))throw Error('missing projected cue');
  await Promise.all([pic.prepare(s.scene,s.self,ctl.signal),mix.prepare(s.sceneRev+':'+(s.sceneTag||role),cues,ctl.signal,{take:s.scene.take,owner:role})]);
  const ts=positions||(absolute==null?[Math.floor(total*.075),Math.floor(total*part),Math.min(total-2,Math.floor(total*part)+600),Math.floor(total*.90)]:[absolute,Math.min(total-2,absolute+600)]);
  const pictures=[],shots=[];
  for(const time of ts){
   const shot=pic.pick(time);if(!shot)throw Error('uncovered shot');await pic.activate(shot);
   const displayed=pic.draw(time,{playing:true,forceFinalFrame:true});
   if(pic.problem||!pic.presentation||displayed!==shot)throw Error('no product picture submission');
   if(shot.kind==='stage')pictures.push(canvas.toDataURL('image/png').split(',')[1]);
   else if(['image','still','portrait'].includes(shot.kind)){
    const el=pic.media.get(new URL(shot.url,location.href).href),proof=document.createElement('canvas');
    proof.width=canvas.width;proof.height=canvas.height;proof.getContext('2d').drawImage(el,0,0,proof.width,proof.height);pictures.push(proof.toDataURL('image/png').split(',')[1]);
   }else throw Error('unsupported capture surface '+shot.kind);
   shots.push({id:shot.id,kind:shot.kind,atMs:shot.atMs,durationMs:shot.durationMs,presentedMs:pic.presentation.ms});
  }
  const cue=cues.find(c=>c.lineId&&c.durationMs>=450)||cues.find(c=>c.url);
  const audio={authorizedCueCount:cues.filter(c=>c.url).length,decoded:mix.cache.size+(mix.longBed.buffer?1:0),probeType:cue?.bus||null};
  if(cue){
   const an=mix.context.createAnalyser();an.fftSize=2048;mix.master.connect(an);
   const file=mix.cache.get(new URL(cue.url,location.href).href);let probe=Math.min(cue.durationMs*.45,580);
   if(file){const base=cue.sampleOffsetMs||0;let best=-1;
    for(let i=0;i<Math.min(cue.durationMs-90,1600);i+=32){const a=file.bins[Math.floor((base+i)/file.stepMs)]||0;if(a>best){best=a;probe=i;}}}
   const at=cue.atMs+probe;mix.update(at,true);const buf=new Float32Array(an.fftSize);let peak=0,rms=0;
   for(let i=0;i<16;i++){await new Promise(r=>setTimeout(r,25));an.getFloatTimeDomainData(buf);let sum=0;for(const x of buf){peak=Math.max(peak,Math.abs(x));sum+=x*x;}rms=Math.max(rms,Math.sqrt(sum/buf.length));}
   audio.peak=+peak.toFixed(5);audio.maxRms=+rms.toFixed(5);audio.probeTimeMs=at;audio.nonSilent=peak>.00015;mix.master.disconnect(an);
  }else{audio.intentionalNoCues=true;audio.nonSilent=null}
  return {pictures,scene:s.scene.id,shots,sceneTimesMs:ts,durationMs:total,quality:canvas.dataset.stageQuality,backend:canvas.dataset.stageBackend,buffer:canvas.dataset.stageBuffer,audio};
 }finally{mix.stop();if(mix.context&&mix.context.state!=='closed')await mix.context.close();pic.reset()}
}"""
def stats(a):
    s=a.convert('RGB').resize((160,90))
    p=s.crop((24,13,136,77))
    return {'centralStd':round(mean(ImageStat.Stat(p).stddev),2),'colorsSmall':len(s.getcolors(15000) or []),'luminanceMean':round(ImageStat.Stat(s.convert('L')).mean[0],2)}
def paired(browser,root,build,gid,opts,out,forced,width,height,part):
    before=time.monotonic();cm,ready,sid,recipe=choose_legal(root,opts,forced)
    r={'canonical':gid,'node':sid,'recipe':recipe,'edition':'extended','build':build,'mode':'Real retail Picture.prepare/activate/draw with actual role, history/take clocks; render samples plus actual master-bus meter, not ordinary film or perceptual hearing','seats':{}}
    try:
        with LANServer(('127.0.0.1',0),root,ready.game) as server:
            wt=threading.Thread(target=server.serve_forever,args=(.05,),daemon=True);wt.start()
            origin='http://127.0.0.1:'+str(server.server_port)
            try:
                for role in ['denis','vera']:
                    ctx=browser.new_context(viewport={'width':width,'height':height})
                    role_result={'errors':[]}
                    try:
                        ctx.add_cookies([dict(name=COOKIE,value=ready.credential_for(role),url=origin,httpOnly=True,sameSite='Strict')])
                        page=ctx.new_page();page.set_default_timeout(30000)
                        page.on('pageerror',lambda err:role_result['errors'].append(type(err).__name__))
                        page.route('**/scoped-qa-canvas',lambda route:route.fulfill(content_type='text/html',body=f'<canvas width="{width}" height="{height}" style="width:{width}px;height:{height}px"></canvas>'))
                        page.goto(origin+'/scoped-qa-canvas')
                        info=page.evaluate(SCRIPT,{'role':role,'part':part,'absolute':(forced or {}).get('timeMs'), 'positions':(forced or {}).get('positions')})
                        pics=info.pop('pictures'); role_result.update(info); role_result['images']=[]
                        images=[]
                        for j,b in enumerate(pics):
                            raw=base64.b64decode(b,validate=True);im=Image.open(io.BytesIO(raw)).convert('RGB');images.append(im)
                            if im.size!=(width,height):raise RuntimeError('wrong High buffer')
                            sample=stats(im);sample['sha256']=hashlib.sha256(raw).hexdigest();sample['file']=f'{gid}-{role}-{j}.png'
                            (out/sample['file']).write_bytes(raw);role_result['images'].append(sample)
                        diff=ImageChops.difference(images[0],images[-1]);role_result['differenceMeanRGB']=round(mean(ImageStat.Stat(diff).mean),3)
                        role_result['nativePass']=info['quality']=='high' and info['scene']==sid and info['audio'].get('nonSilent') is not False and all(q['centralStd']>=3 and q['colorsSmall']>=20 for q in role_result['images']) and not role_result['errors']
                    except Exception as e:
                        role_result['errors'].append(type(e).__name__+': '+re.sub(r'(https?://[^\s]+|/[a-f0-9]{16,})','[redacted]',str(e)).splitlines()[0][:130]);role_result['nativePass']=False
                    finally:ctx.close()
                    r['seats'][role]=role_result
            finally:server.shutdown();wt.join(2)
    finally:cm.__exit__(None,None,None)
    r['bothSampled']=all(r['seats'].get(s,{}).get('nativePass',False) for s in ('denis','vera'));r['wallSeconds']=round(time.monotonic()-before,3)
    return r
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--out',type=Path,required=True);p.add_argument('--browser',type=Path,required=True);p.add_argument('--scenes',default='');p.add_argument('--overrides',type=Path);p.add_argument('--width',type=int,default=800);p.add_argument('--height',type=int,default=450);p.add_argument('--phase',type=float,default=.48);p.add_argument('--resume',action='store_true');args=p.parse_args()
    root=args.root.resolve();out=args.out.resolve()
    if out==root or root in out.parents:raise SystemExit('Keep images and raw QA outside the game repository')
    out.mkdir(parents=True,exist_ok=True);groups=scene_candidates(root);wanted=set(args.scenes.split(',')) if args.scenes else set(groups)
    if not wanted<=groups.keys():raise SystemExit('unknown scene')
    overrides=json.loads(args.overrides.read_text()) if args.overrides else {}
    build=subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip()
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=str(args.browser.resolve()),args=['--disable-dev-shm-usage','--autoplay-policy=no-user-gesture-required'])
        try:
            for gid,opts in groups.items():
                dest=out/(gid+'.json')
                if gid not in wanted:continue
                if args.resume and dest.is_file() and json.loads(dest.read_text()).get('build')==build:continue
                try:r=paired(browser,root,build,gid,opts,out,overrides.get(gid),args.width,args.height,args.phase)
                except Exception as e:r={'canonical':gid,'build':build,'bothSampled':False,'error':type(e).__name__}
                tmp=dest.with_suffix('.tmp');tmp.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');os.replace(tmp,dest)
                print(gid,r.get('node','-'),r.get('bothSampled',False),r.get('wallSeconds'),flush=True)
        finally:browser.close()
if __name__=='__main__':main()
