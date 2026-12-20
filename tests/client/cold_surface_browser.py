"""Actual two browser processes / native offline/rejoin / fixture with one slow prepare.
No action is fabricated; votes or timestamps are not written through the API. This
isolated fixture uses real 2D pixels and a tone, not retail graphics or Windows."""
import os,time
from playwright.sync_api import sync_playwright
import player_browser as fixture
def until(p,fn,ms=18000):
 end=time.monotonic()+ms/1000
 while time.monotonic()<end:
  if fn():return
  p.wait_for_timeout(80)
 raise AssertionError('condition missing before native cold-start timeout')
def run():
 slow=fixture.STAGE.replace('preload:async()=>{}',"canRetainFrame:()=>canvas.isConnected&&!canvas.hidden,preload:async d=>{if(d.role==='vera')await new Promise(r=>setTimeout(r,10500));}")
 old=fixture.STAGE;fixture.STAGE=slow
 try:
  with fixture.host(early_shared=True) as (origin,g),sync_playwright() as pw:
   opts={'headless':True,'args':['--disable-dev-shm-usage','--disable-gpu']};browsers=[];pages=[];loads=[0,0];errors=[]
   if os.environ.get('P52_BROWSER'):opts['executable_path']=os.environ['P52_BROWSER']
   try:
    for i in range(2):
     b=pw.chromium.launch(**opts);browsers.append(b);p=b.new_page(viewport={'width':480,'height':270});pages.append(p)
     def req(r,i=i):
      d=r.post_data_json if r.method=='POST' and r.url.endswith('/api/action') else None
      if d and d.get('type')=='loaded' and d.get('startReady'):loads[i]+=1
     p.on('request',req);p.on('pageerror',lambda e:errors.append(str(e)));p.goto(origin);p.locator('#nick').fill('Seat '+str(i));p.locator('.seat').nth(i).click();p.locator('#join').click()
    p,q=pages
    health=lambda:p.evaluate('window.p52PollHealth().display')
    until(p,lambda:health().get('pfAccepted',0)>0 and loads[0]>0);before=health();assert before['phase']=='loading'
    c=p.context;c.set_offline(True)
    until(p,lambda:health()['offline']);p.wait_for_timeout(3100)
    off=health();assert off['pfRetainedAccepted']==0 and off['pfLostHadZero']>=1 and loads[0]==1
    c.set_offline(False);until(p,lambda:health()['pfRetainedAccepted']>=1 and loads[0]>=2)
    restored=health()
    for x in pages:x.locator('#choice-sheet').wait_for(state='visible',timeout=30000)
    assert restored['pfRepeatNew']==before['pfRepeatNew'] and loads[0]==2 and not errors,(before,restored,loads,errors)
    print('PASS native cold-disconnect: original/reconnect startReady metrics',loads,'actual GPU/test-stage duplicate preflights',restored['pfRepeatNew']-before['pfRepeatNew'],'new compositor checks',restored['pfRetainedAccepted'],'two real clients reached decision')
   finally:
    for b in browsers:b.close()
 finally:fixture.STAGE=old
if __name__=='__main__':run()
