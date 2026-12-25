"""One failed ordinary fetch vs a true seat expiry. Real host/Chromium paths,
synthetic stage: no route, cinematography, Windows or network certification."""
import os,time
from urllib.parse import urlparse,parse_qs
from playwright.sync_api import sync_playwright
from player_browser import host

def run(pw, prolonged=False):
 with host() as (url,game):
  opts={'headless':True,'args':['--disable-dev-shm-usage']}
  if os.getenv('P52_BROWSER'):opts['executable_path']=os.environ['P52_BROWSER']
  browsers=[pw.chromium.launch(**opts) for _ in range(2)];pages=[];contexts=[];queries=[];errors=[];t0=None;fail=False
  try:
   for i,b in enumerate(browsers):
    c=b.new_context(viewport={'width':640,'height':360});contexts.append(c);p=c.new_page();p.set_default_timeout(16000);pages.append(p)
    p.on('pageerror',lambda e:errors.append(str(e)))
    if i:
     def observe(r):
      nonlocal fail,t0
      q=parse_qs(urlparse(r.request.url).query)
      queries.append((q,'aborted' if fail else 'ok'))
      if fail:
       if t0 is None:t0=time.monotonic()
       if not prolonged or time.monotonic()-t0>=3:fail=False
       r.abort('failed')
      else:r.continue_()
     p.route('**/api/state?**',observe)
    p.goto(url);p.locator('#nick').fill('QA '+str(i));p.locator('.seat').nth(i).click();p.locator('#join').click()
   p=pages[1];deadline=time.monotonic()+12
   while time.monotonic()<deadline and (not game.s['display']['recoverEnabled'].get('vera') or int(p.locator('#stage').get_attribute('data-qa-time') or 0)<650):p.wait_for_timeout(40)
   assert game.s['display']['recoverEnabled'].get('vera')
   lost_before=p.evaluate('p52PollHealth().display.pfLostResets');start=len(queries);fail=True
   for x in pages:x.wait_for_selector('#choice-sheet:visible')
   tail=queries[start:];assert tail and any(status=='aborted' for q,status in tail)
   assert not any('fresh' in q for q,_ in tail),tail
   ack=[int(q['playedMs'][0]) for q,_ in tail if 'playedMs' in q and 'recover' in q and 'ackTag' in q]
   assert len(ack)>=2 and max(ack)>=5950,(tail,ack)
   report=p.evaluate('p52PollHealth()');assert report['display']['ack']>=5950 and not errors,(report,errors)
   if not prolonged:
    assert report['display']['pfLostResets']==lost_before, 'one failed GET interrupted the player'
   print(f'PASS {"expired" if prolonged else "single"}: {sum(x=="aborted" for _,x in tail)} failed state GET; 0 fresh re-entry; {len(ack)} scoped real frame ACKs; final {max(ack)}ms; both decisions.')
  finally:
   for b in browsers:b.close()
if __name__=='__main__':
 with sync_playwright() as pw:
  run(pw);run(pw,True)
