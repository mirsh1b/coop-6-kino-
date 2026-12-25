"""One failed ordinary fetch vs a true seat expiry. Real host/Chromium paths,
synthetic stage: no route, cinematography, Windows or network certification."""
import contextlib,os,time
from urllib.parse import urlparse,parse_qs
from playwright.sync_api import Error as PlaywrightError, sync_playwright
from player_browser import host

def run(pw, prolonged=False, stalled=False):
 duration=12000 if stalled else 6000
 with host(duration_ms=duration) as (url,game):
  opts={'headless':True,'args':['--disable-dev-shm-usage']}
  if os.getenv('P52_BROWSER'):opts['executable_path']=os.environ['P52_BROWSER']
  browsers=[pw.chromium.launch(**opts) for _ in range(2)];pages=[];contexts=[];queries=[];errors=[];t0=None;fail=False;hung=[];times=[];drifts=[]
  try:
   for i,b in enumerate(browsers):
    c=b.new_context(viewport={'width':640,'height':360});contexts.append(c);p=c.new_page();p.set_default_timeout(24000);pages.append(p)
    p.on('pageerror',lambda e:errors.append(str(e)))
    if i:
     def observe_action(req):
      if req.method=='POST' and urlparse(req.url).path=='/api/action':
       action=req.post_data_json
       if action.get('type')=='hold' and action.get('reason')=='drift' and action.get('value') is True:drifts.append(time.monotonic())
     p.on('request',observe_action)
     def observe(r):
      nonlocal fail,t0
      times.append(time.monotonic())
      q=parse_qs(urlparse(r.request.url).query)
      # Intercept the actual shortened live read rather than racing the next
      # JS timer after sampling three good responses from the test process.
      selected=fail
      if stalled and fail:
       active=p.evaluate('p52PollHealth().pending') or {}
       selected=bool(active.get('deadlineMs')) and not active.get('retry')
      queries.append((q,'aborted' if selected else 'ok'))
      if selected:
       if t0 is None:t0=time.monotonic()
       if not prolonged or time.monotonic()-t0>=3:fail=False
       if stalled:hung.append(r) # simulate one state request whose callback never arrives
       else:r.abort('failed')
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
   assert len(ack)>=2 and max(ack)>=duration-50,(tail,ack)
   report=p.evaluate('p52PollHealth()');assert report['display']['ack']>=duration-50 and not errors,(report,errors)
   if not prolonged:
    assert report['display']['pfLostResets']==lost_before, 'one failed GET interrupted the player'
   if stalled:
    assert len(hung)==1
    at=next(i for i,(_,status) in enumerate(tail) if status=='aborted')
    first,next_read=tail[at][0],tail[at+1][0]
    assert first['rev']==next_read['rev'] and first['ackTag']==next_read['ackTag']
    observed=int(next_read['playedMs'][0])-int(first['playedMs'][0]);assert observed>0, 'no displayed motion during the withheld state request'
    begin,end=times[start+at:start+at+2];delay=round((end-begin)*1000)
    assert delay<1100 and not any(begin<=t<=end for t in drifts), f'stuck GET blocked {delay} ms or froze the common clock'
    print(f'PASS: stuck GET replaced in {delay} ms, no shared drift hold; renderer witnessed +{observed} ms during the missing response.')
   print(f'PASS {"expired" if prolonged else "stuck" if stalled else "single"}: {sum(x=="aborted" for _,x in tail)} failed state GET; 0 fresh re-entry; {len(ack)} scoped real frame ACKs; final {max(ack)}ms; both decisions.')
  finally:
   for route in hung:
    with contextlib.suppress(PlaywrightError):route.abort('aborted')
   for b in browsers:b.close()
if __name__=='__main__':
 with sync_playwright() as pw:
  run(pw);run(pw,True);run(pw,stalled=True)
