"""Hit-test actual choice buttons across narrow and desktop viewports.
Uses the real host, player modules, DOM input, and isolated sessions. Media are
the structural test's local synthetic tone/2D renderer; not cutscene QA.
"""
import os,time
from playwright.sync_api import sync_playwright
from player_browser import host
def run(sizes):
    with host() as (url,game),sync_playwright() as pw:
        launch={'headless':True,'args':['--disable-dev-shm-usage','--disable-gpu']}
        if os.getenv('P52_BROWSER'):launch['executable_path']=os.environ['P52_BROWSER']
        browsers=[];pages=[];errors=[]
        try:
            for i,(w,h) in enumerate(sizes):
                b=pw.chromium.launch(**launch);browsers.append(b)
                p=b.new_page(viewport={'width':w,'height':h});p.on('pageerror',lambda e:errors.append(str(e)))
                p.goto(url);p.locator('#nick').fill('Seat '+str(i));p.locator('label.seat').nth(i).click();p.locator('#join').click();pages.append(p)
            for p in pages:p.locator('#choice-sheet').wait_for(state='visible',timeout=20000)
            for i,p in enumerate(pages):
                # scroll_into_view avoids testing a control that lives legitimately
                # below a scrolling choice panel; no DOM click/force/world writes.
                for target in p.locator('#answers button').all():
                    target.scroll_into_view_if_needed()
                    assert target.evaluate("""el=>{const b=el.getBoundingClientRect(),at=document.elementFromPoint(b.left+b.width/2,b.top+b.height/2);return at===el||el.contains(at)}"""),sizes[i]
                assert p.locator('#confirm').is_disabled()
                p.locator('#answers button').nth(1-i).click(timeout=5000)
                c=p.locator('#confirm');assert c.is_enabled();c.click(timeout=5000)
                if i==0:
                    p.locator('#choice-wait').wait_for(state='visible',timeout=7000);assert pages[1].locator('#choice-sheet').is_visible()
            for p in pages:p.locator('#hold-title:text("Конец сеанса")').wait_for(state='visible',timeout=8000)
            assert not errors and len(game.s['world']['history'])==1
            print('PASS native hit tests, two actual buttons, single committed decision:',sizes,flush=True)
        finally:
            for b in browsers:b.close()
if __name__=='__main__':
    run([(480,270),(1920,1080)])
    run([(1280,720),(480,270)])
