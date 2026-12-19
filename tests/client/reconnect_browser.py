"""Drop just one real HTTP browser context and verify the submitted-frame gap is
shown locally at real time, while the other context stays on its common frame.
This synthetic cut is not cinematic/Windows/Radmin acceptance."""
import os,time
from playwright.sync_api import sync_playwright
from player_browser import host

with host() as (url,game),sync_playwright() as pw:
    opts={'headless':True,'args':['--disable-dev-shm-usage']}
    if os.getenv('P52_BROWSER'):opts['executable_path']=os.environ['P52_BROWSER']
    browsers=[pw.chromium.launch(**opts) for _ in range(2)];pages=[];contexts=[];errors=[];recovery=[[],[]]
    try:
        for i,b in enumerate(browsers):
            c=b.new_context(viewport={'width':640,'height':360});contexts.append(c);p=c.new_page();p.set_default_timeout(12000);pages.append(p)
            def seen(r,i=i):
                if '/api/state' not in r.url or r.status!=200:return
                try:s=r.json()
                except: return
                rc=s.get('self',{}).get('recovery')
                if rc:recovery[i].append(dict(rc))
            p.on('response',seen);p.on('pageerror',lambda e:errors.append(str(e)));p.goto(url);p.wait_for_selector('#link-status[data-online=true]');p.locator('#nick').fill(f'QA {i}');p.locator('.seat').nth(i).click();p.locator('#join').click()
        lead,late=pages;role='vera';deadline=time.monotonic()+7
        while time.monotonic()<deadline and (not game.s['display']['recoverEnabled'].get(role) or int((late.locator('#stage').get_attribute('data-qa-time') or '0'))<600): late.wait_for_timeout(55)
        assert game.s['display']['recoverEnabled'].get(role),'render capability was not confirmed'
        contexts[1].set_offline(True)
        lead.wait_for_selector('#sync-pill[data-reason=link]:visible');late.wait_for_selector('#sync-pill[data-reason=offline]:visible');assert lead.locator('#hold').is_hidden() and late.locator('#hold').is_hidden();
        cutoff=game.s['elapsedMs'];before=int(late.locator('#stage').get_attribute('data-qa-time'));assert cutoff-before>600,(cutoff,before)
        contexts[1].set_offline(False);late.wait_for_selector('#cut-note:visible');lead.wait_for_selector('#sync-pill[data-reason=recovery]:visible');assert lead.locator('#hold').is_hidden();a=int(late.locator('#stage').get_attribute('data-qa-time'));freeze=int(lead.locator('#stage').get_attribute('data-qa-time'));start=time.monotonic()
        late.wait_for_timeout(420);bpos=int(late.locator('#stage').get_attribute('data-qa-time'));wall=(time.monotonic()-start)*1000
        assert 120<bpos-a<=wall+180,(a,bpos,wall);assert abs(int(lead.locator('#stage').get_attribute('data-qa-time'))-freeze)<3
        assert not recovery[0] and any(x['ready'] for x in recovery[1]),recovery
        late.wait_for_selector('#cut-note',state='hidden');lead.wait_for_selector('#choice-sheet:visible');late.wait_for_selector('#choice-sheet:visible');assert not errors,errors
        print(f'PASS: one seat recovered its own missed interval ({cutoff-before} ms); in {wall:.0f} ms it displayed {bpos-a} ms while partner stayed within 2 ms; both saw the next decision. HTTP plus two native browser processes, synthetic content.')
    finally:
        for b in browsers:b.close()
