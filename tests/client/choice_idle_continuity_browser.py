"""Two real Chromium clients with the lightweight generated stage fixture.

On one client only, after a *real* first vote, deliver rAF callbacks at ~4 Hz to
exercise sustained slow scheduling deterministically. This is a structural
regression, not a hardware FPS benchmark. Host time, votes, HTTP receipts and
film time are not injected. Inspect the canvas' rendered pixels, not just rAF.
"""
import os
from unittest.mock import patch
from playwright.sync_api import sync_playwright
import player_browser as fixture

# Stand-in software stage paints its authorised local cursor and a simple
# waiting pulse. A retained surface produces neither a new count nor new pixels.
STAGE = '''export async function createStage(canvas) {
 const g=canvas.getContext('2d');canvas.dataset.stageBackend='software';let n=0;
 return {preload:async()=>{},prepare:async()=>{},canRetainFrame:()=>true,
   draw(t,pose){canvas.dataset.qaCursor=String(t);g.fillStyle='#182437';g.fillRect(0,0,canvas.width,canvas.height);
    if(pose.waiting){canvas.dataset.qaWaitDraws=String(++n);g.fillStyle=`rgb(${40+n%180},90,42)`;g.fillRect(0,0,4,4);}
    return true;},dispose(){}};}'''

# Delay *delivery*, not the timestamps provided by Chromium. A cancellation
# before the target beat must still cancel the real pending callback.
SLOW = '''(() => {const rav=window.requestAnimationFrame.bind(window),caf=window.cancelAnimationFrame.bind(window);
 const ids=new Map();let seq=0;window.requestAnimationFrame=cb=>{const key=++seq,t0=performance.now(),slow=!!window.__qaSlowBallot;
 function run(t){if(slow&&window.__qaSlowBallot&&t-t0<215){ids.set(key,rav(run));return;}ids.delete(key);cb(t);}
 ids.set(key,rav(run));return key;};window.cancelAnimationFrame=id=>{if(ids.has(id)){caf(ids.get(id));ids.delete(id);}};})();'''


def run():
    with patch.object(fixture, 'STAGE', STAGE), fixture.host() as (origin, game), sync_playwright() as pw:
        opts = {'headless': True, 'args': ['--disable-dev-shm-usage', '--disable-gpu']}
        if os.getenv('P52_BROWSER'):
            opts['executable_path'] = os.environ['P52_BROWSER']
        browsers = []; pages = []; errors = []
        try:
            for i in range(2):
                b = pw.chromium.launch(**opts); browsers.append(b)
                p = b.new_page(viewport={'width': 640, 'height': 360}); pages.append(p)
                p.set_default_timeout(20000); p.add_init_script(script=SLOW)
                p.on('pageerror', lambda e: errors.append(type(e).__name__))
                p.goto(origin); p.locator('#nick').fill('Seat '+str(i)); p.locator('.seat').nth(i).click(); p.locator('#join').click()
            p, q = pages
            for page in pages:
                page.locator('#choice-sheet').wait_for(state='visible')
            p.locator('#answers button').first.click(); p.locator('#confirm').click()
            p.locator('#choice-wait').wait_for(state='visible')
            p.wait_for_function('Number(document.querySelector("#stage").dataset.qaWaitDraws)>0')
            # A single callback can already be in flight when throttling starts.
            # Require two *additional* visual changes at the same story cursor.
            first = p.evaluate('''() => {window.__qaSlowBallot=true;const c=document.querySelector('#stage');
             return [Number(c.dataset.qaWaitDraws),c.dataset.qaCursor,c.getContext('2d').getImageData(0,0,1,1).data[0]];}''')
            p.wait_for_function('''([count,cursor,red])=>{const c=document.querySelector('#stage');return !c.hidden
             && !document.querySelector('#choice-wait').hidden && c.dataset.qaCursor===cursor
             && Number(c.dataset.qaWaitDraws)>=count+3 && c.getContext('2d').getImageData(0,0,1,1).data[0]!==red;}''',
                                arg=first, polling=100, timeout=8000)
            assert len(game.s['answers']) == 1 and not game.s['world']['history']
            assert q.locator('#choice-sheet').is_visible() and q.locator('#confirm').is_disabled()
            q.locator('#answers button').first.click(); q.locator('#confirm').click()
            for page in pages:
                page.locator('#hold-title:text("Конец сеанса")').wait_for(state='visible')
            assert len(game.s['world']['history']) == 1 and not errors
            print('PASS: slow-ballot client repainted real fixture pixels without moving story time or voting for its partner; exactly one outcome after both confirmations.')
        finally:
            for b in browsers:
                b.close()


if __name__ == '__main__':
    run()
