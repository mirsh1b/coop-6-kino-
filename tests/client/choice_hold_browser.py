"""Real host and two Chromium processes, actual buttons and actual offline peer.
The structural fixture uses generated test media, not cinematic/Windows QA."""
import os,time
from playwright.sync_api import sync_playwright
from player_browser import host
def wait(check,ms=18000):
 end=time.monotonic()+ms/1000
 while time.monotonic()<end:
  if check():return
  time.sleep(.10)
 raise AssertionError('state not reached by ordinary clients')
def run():
 with host() as (origin,game),sync_playwright() as pw:
  browsers=[];pages=[];votes=[];errors=[]
  opt={'headless':True,'args':['--disable-dev-shm-usage','--disable-gpu']}
  if os.environ.get('P52_BROWSER'):opt['executable_path']=os.environ['P52_BROWSER']
  try:
   for i in range(2):
    b=pw.chromium.launch(**opt);browsers.append(b);p=b.new_page(viewport={'width':480,'height':270});pages.append(p)
    def observed(r,seat=i):
     if r.url.endswith('/api/action') and r.method=='POST' and r.post_data_json.get('type')=='choice':votes.append(seat)
    p.on('request',observed);p.on('pageerror',lambda e:errors.append(str(e)));p.goto(origin);p.locator('#nick').fill('Seat '+str(i));p.locator('.seat').nth(i).click();p.locator('#join').click()
   p,q=pages
   for x in pages:x.locator('#choice-sheet').wait_for(state='visible',timeout=20000)
   p.evaluate('window.seenFirstButton=document.querySelector("#answers button")')
   q.context.set_offline(True)
   p.locator('#choice-sheet[data-transport-hold]').wait_for(state='visible',timeout=16000)
   wait(lambda:q.evaluate('window.p52PollHealth().display.offline'))
   assert q.locator('#choice-sheet').is_hidden()
   # Previously, after 4.5s a full-screen overlay covered a supposedly
   # interactive ballot. A prolonged loss must leave only nonblocking notices.
   p.wait_for_timeout(5000)
   assert p.locator('#sync-pill[data-reason=link]').is_visible()
   assert q.locator('#sync-pill[data-reason=offline]').is_visible()
   assert p.locator('#hold').is_hidden() and q.locator('#hold').is_hidden()
   assert p.locator('#answers button').nth(1).evaluate(
    'b=>{const r=b.getBoundingClientRect();return b===document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)}')
   assert p.evaluate('window.seenFirstButton===document.querySelector("#answers button")')
   p.locator('#answers button').nth(1).click();assert p.locator('#confirm').is_disabled() and not votes and not game.s['answers']
   assert p.locator('#answers button').nth(1).get_attribute('aria-pressed')=='true'
   q.context.set_offline(False)
   for x in pages:x.locator('#choice-sheet:not([data-transport-hold])').wait_for(state='visible',timeout=20000)
   wait(lambda:p.locator('#confirm').is_enabled())
   assert not votes and not game.s['answers'] and p.evaluate('window.seenFirstButton===document.querySelector("#answers button")')
   # Both real mouse presses and both real confirmations after recovery. No force,
   # Javascript click, endpoint writes or debt carried into the next permission.
   p.locator('#answers button').nth(1).click();p.locator('#confirm').click();p.locator('#choice-wait').wait_for(state='visible',timeout=8000)
   q.locator('#answers button').first.click();q.locator('#confirm').click()
   for x in pages:x.locator('#hold-title:text("Конец сеанса")').wait_for(state='visible',timeout=10000)
   assert votes==[0,1] and len(game.s['world']['history'])==1 and not errors,(votes,errors)
   print('PASS: identical native controls through peer hold, zero submissions while paused and none upon resume; two actual post-resume votes, one outcome')
  finally:
   for b in browsers:b.close()
if __name__=='__main__':run()
