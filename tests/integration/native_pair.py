"""Two separate browsers, ordinary visible controls and two genuine host replicas.
No interception, response-body listeners, film speedup, injected receipts or image capture.
An explicitly separate flat-render extraction is a diagnostic control, not a scene pass.
"""
from __future__ import annotations
import argparse,asyncio,json,sys,time
from pathlib import Path
from urllib.parse import urlsplit
from playwright.async_api import async_playwright
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from server.tests.native_saved_state import pair_result
from native_liveness import sanitized_poll_health
SEATS=('denis','vera')
OUTCOMES=('E01.S02A','E01.S02B','E01.S02C','E01.S02D')

def local_origin(url):
 u=urlsplit(url)
 if u.scheme!='http' or u.hostname not in ('127.0.0.1','localhost','::1') or u.path not in ('','/') or u.query or u.fragment or u.username or u.password:raise ValueError('only a clean local test origin')
 return url.rstrip('/')

def proof(raw):
 if not isinstance(raw,dict):return {'sampled':False}
 d=raw.get('engine') if isinstance(raw.get('engine'),dict) else {}
 backend=d.get('stageBackend');quality=d.get('stageQuality');draws=str(d.get('stageFrameCount',''))
 return {'sampled':True,'backend':backend if backend in ('hardware','software','qa-flat') else None,'quality':quality if quality in ('high','compat','qa-fixture') else None,'draws':int(draws) if draws.isascii() and draws.isdigit() and len(draws)<12 else None,'local':sanitized_poll_health(raw.get('health'))}

def accepted_mode(s,mode):
 if not (s.get('draws') or 0)>0:return False
 return ((s.get('quality')=='high' and s.get('backend') in ('hardware','software')) if mode=='high' else (mode=='flat' and s.get('quality')=='qa-fixture' and s.get('backend')=='qa-flat'))

async def test(a):
 origin=local_origin(a.origin);output=Path(a.output);output.parent.mkdir(parents=True,exist_ok=True)
 if output.exists():raise ValueError('fresh output required')
 report={'schema':1,'build':a.build,'mode':a.mode,'viewport':[a.width,a.height],'controls':'visible DOM only','browserProcesses':0,'profileVerified':False,'bothChoicePanels':False,'normalSpeed':True,'artisticApproval':False,'physicalRadmin':False,'errors':0,'check':'init','passed':False};pages=[];browsers=[];start=time.monotonic()
 def error(_):report['errors']+=1
 async def sample(p):
  try:return proof(await asyncio.wait_for(p.evaluate("() => {const e=document.querySelector('#stage')?.dataset||{};return {engine:{stageBackend:e.stageBackend,stageQuality:e.stageQuality,stageFrameCount:e.stageFrameCount},health:window.p52PollHealth?.()};}"),5))
  except Exception:return {'sampled':False}
 async def snapshot(key):report[key]=dict(zip(SEATS,await asyncio.gather(*(sample(p) for p in pages))))
 try:
  async with async_playwright() as pw:
   try:
    report['check']='open'
    for seat in SEATS:
     b=await pw.chromium.launch(executable_path=a.browser,headless=True,args=['--disable-dev-shm-usage','--enable-unsafe-swiftshader','--disable-backgrounding-occluded-windows','--disable-renderer-backgrounding']);browsers.append(b);report['browserProcesses']+=1
     c=await b.new_context(viewport={'width':a.width,'height':a.height},device_scale_factor=1,locale='ru-RU');p=await c.new_page();pages.append(p);p.on('pageerror',error);p.set_default_timeout(12000)
     await p.goto(origin,wait_until='domcontentloaded');await p.locator('#link-status[data-online=true]').wait_for()
     # Older candidates offered a switch: exercise the visible UI. Never set storage behind its back.
     quality=p.locator('#quality-lobby');opt=quality.locator('option[value="high"]')
     if await opt.count() and await quality.is_enabled():
      if not await quality.is_visible():
       details=p.locator('details.graphics-detail summary')
       if await details.count() and await details.is_visible():await details.click()
      if await quality.is_visible():await quality.select_option('high')
     await p.locator('#nick').fill('QA '+seat);await p.locator('label.seat').filter(has=p.locator('input[value="'+seat+'"]')).click();await p.locator('#join').click()
    report['check']='pair_draw';await asyncio.gather(*(p.wait_for_function("() => Number(document.querySelector('#stage')?.dataset.stageFrameCount)>0 && window.p52PollHealth?.().display?.phase==='playing'",polling=400,timeout=a.timeout*1000) for p in pages))
    await snapshot('firstDraw');report['profileVerified']=all(accepted_mode(s,a.mode) for s in report['firstDraw'].values())
    if not report['profileVerified']:raise ValueError('render mismatch')
    start_rev=[s['local']['display'].get('rev') for s in report['firstDraw'].values()]
    if None in start_rev or start_rev[0]!=start_rev[1]:raise ValueError('initial revision mismatch')
    report['check']='ballots';await asyncio.gather(*(p.locator('#choice-sheet').wait_for(state='visible',timeout=a.timeout*1000) for p in pages));report['bothChoicePanels']=True;await snapshot('choiceDraw');report['hostBeforeVotes']=pair_result(a.save_dir)
    report['check']='votes'
    for i,p in enumerate(pages):
     await p.locator('#answers button').nth(a.index).click();await p.locator('#confirm').click()
     if i==0:await p.locator('#choice-wait').wait_for(state='visible',timeout=15000)
    report['check']='next_draw';await asyncio.gather(*(p.wait_for_function("rev => {const d=window.p52PollHealth?.().display;return d && d.phase==='playing' && d.rev>rev && Number(d.ack)>0 && !document.querySelector('#stage').hidden;}",arg=start_rev[0],polling=400,timeout=a.timeout*1000) for p in pages));await snapshot('nextDraw')
    report['check']='saved_outcome';saved=pair_result(a.save_dir)
    if saved.get('validCopies')==2 and not saved.get('sameSnapshot'):
     await asyncio.sleep(.2);saved=pair_result(a.save_dir)
    report['hostAfterVotes']=saved;cases={s.get('outcomeCode') for s in saved['snapshots']}
    if saved['validCopies']!=2 or not saved['sameSnapshot'] or len(cases)!=1 or not cases.issubset(OUTCOMES):raise ValueError('no matching saved outcome')
    if report['errors']:raise ValueError('browser runtime error')
    report.update(check='passed',passed=True,outcomeCode=next(iter(cases)))
   finally:
    await snapshot('lastView');report['hostFinal']=pair_result(a.save_dir)
    for b in browsers:
     try:await asyncio.wait_for(b.close(),8)
     except Exception:pass
 except Exception as e:report['failureKind']=type(e).__name__
 finally:
  report['seconds']=round(time.monotonic()-start,2);output.write_text(json.dumps(report,indent=2),encoding='utf-8')
 return report

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--origin',required=True);p.add_argument('--browser',required=True);p.add_argument('--build',required=True);p.add_argument('--mode',choices=('flat','high'),required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--save-dir',type=Path,required=True);p.add_argument('--index',type=int,choices=(0,1),default=0);p.add_argument('--width',type=int,default=800);p.add_argument('--height',type=int,default=450);p.add_argument('--timeout',type=int,default=135);a=p.parse_args();r=asyncio.run(test(a));print(json.dumps({k:r.get(k) for k in ('mode','check','passed','profileVerified','bothChoicePanels','errors','seconds')}));sys.exit(0 if r['passed'] else 1)
