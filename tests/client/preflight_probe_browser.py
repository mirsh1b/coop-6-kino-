"""Two real Chromium processes, actual server; synthetic 2D and audio only.
This verifies that the local preflight counters describe real inputs, NEVER
that release High rendering, speech or the Windows connection has passed.
"""
import os,time
from playwright.sync_api import sync_playwright
from player_browser import host
def run():
 with host(early_shared=True) as (origin,g),sync_playwright() as pw:
  browsers=[];pages=[]
  opts={'headless':True,'args':['--disable-dev-shm-usage','--disable-gpu']}
  if os.environ.get('P52_BROWSER'):opts['executable_path']=os.environ['P52_BROWSER']
  try:
   for i in range(2):
    b=pw.chromium.launch(**opts);browsers.append(b)
    c=b.new_context(viewport={'width':480,'height':270});p=c.new_page();p.goto(origin);p.locator('#nick').fill('Seat '+str(i));p.locator('.seat').nth(i).click();p.locator('#join').click();pages.append(p)
   for p in pages:p.locator('#choice-sheet').wait_for(state='visible',timeout=20000)
   def counters(p):return {k:v for k,v in p.evaluate('window.p52PollHealth().display').items() if k.startswith('pf')}
   sample=[counters(p) for p in pages];assert all(x['pfFirstCalls']==1 and x['pfFirstNew']==1 and x['pfAccepted']>=1 for x in sample),sample
   print('actual cold screens: two first submissions and two accepted presentation paths')
   # Entirely isolated synthetic site. No stop, restart, false ACK or hidden
   # clock change is inserted. Exercise the browser's real offline/online state.
   ctx=pages[1].context;ctx.set_offline(True)
   def wait_offline(value):
    until=time.monotonic()+14
    while time.monotonic()<until:
     if pages[1].evaluate('window.p52PollHealth().display.offline') is value:return
     pages[1].wait_for_timeout(120)
    raise AssertionError('native offline state did not change')
   wait_offline(True)
   assert counters(pages[1])['pfLostResets']>sample[1]['pfLostResets']
   ctx.set_offline(False);wait_offline(False)
   after=counters(pages[1]);assert after['pfLostResets']>=1 and after['pfFirstCalls']==1,after
   print('one offline reset; identical scene did not become a second first call')
  finally:
   for b in browsers:b.close()
if __name__=='__main__':run()
