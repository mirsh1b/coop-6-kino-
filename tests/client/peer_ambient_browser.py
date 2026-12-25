"""Composited scene pixels move while the cut and both source receipts remain held.

Two independent player sessions, real lobby and synchronization server, deliberately
synthetic stage content. This tests browser behavior rather than production FPS.
"""
import io, os, time
from unittest.mock import patch
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
import player_browser as fixture

# Add spatial detail to the otherwise flat fixture and expose the stage's usual
# retention contract. Capture displayed pixels, not the browser geometry matrix.
STAGE = fixture.STAGE.replace('return {preload:', "canvas.dataset.stageBackend='software';return {canRetainFrame:()=>true,preload:").replace(
    'ctx.fillRect(0,0,canvas.width,canvas.height);',
    "ctx.fillRect(0,0,canvas.width,canvas.height);ctx.fillStyle='#f8b86a';for(let x=0;x<canvas.width;x+=12)ctx.fillRect(x,0,4,canvas.height);"
)
ACTIVE = "document.querySelector('#stage').getAnimations().some(a=>a.playState==='running')"

def wait_visible(page, test):
    end=time.monotonic()+12
    while time.monotonic()<end:
        if page.evaluate(test): return
        page.wait_for_timeout(30)
    raise AssertionError(f'No {test}; stage={page.locator("#stage").evaluate("(e)=>({...e.dataset})")}, hold={page.locator("#hold-title").inner_text()}')

def run():
    with patch.object(fixture, 'STAGE', STAGE), fixture.host() as (url, game), sync_playwright() as pw:
        kwargs = {'args': ['--disable-gpu', '--disable-dev-shm-usage', '--disable-background-timer-throttling', '--disable-backgrounding-occluded-windows']}
        if os.getenv('P52_BROWSER'): kwargs['executable_path'] = os.environ['P52_BROWSER']
        for shot in game.c.scenes[game.c.start]['shots']: shot['frame']='bodycam'
        browser = pw.chromium.launch(**kwargs)
        try:
            pages = []
            for i in range(2):
                ctx = browser.new_context(viewport={'width': 1000, 'height': 650}, reduced_motion='no-preference')
                p = ctx.new_page(); p.set_default_timeout(12000); p.goto(url)
                p.wait_for_selector('#link-status[data-online=true]'); p.locator('#nick').fill(f'QA {i+1}')
                p.locator('.seat').nth(i).click(); p.locator('#join').click(); pages.append(p)
            p, q = pages
            for player in pages: wait_visible(player, "parseInt(document.querySelector('#stage').dataset.qaTime)>380")
            q.close()
            wait_visible(p, ACTIVE)
            p.wait_for_timeout(650)
            def record():
                return (game.s['phase'], game.s['elapsedMs'], game.s['display']['confirmed'].copy(), len(game.s['world']['history']),
                        p.locator('#stage').get_attribute('data-qa-time'), p.locator('#stage').evaluate('(c)=>c.toDataURL()'))
            def screen():
                b = p.locator('#frame').bounding_box()
                return Image.open(io.BytesIO(p.screenshot(clip={'x':int(b['x']+b['width']*.14),'y':int(b['y']+b['height']*.43),
                     'width':int(b['width']*.25),'height':int(b['height']*.22)},animations='allow'))).convert('RGB')
            before=record(); a=screen();p.wait_for_timeout(1100);b=screen()
            h = ImageChops.difference(a,b).convert('L').histogram()
            assert sum(h[6:])>60, f'No visible motion inside projected picture ({sum(h[6:])} changed pixels)'
            after=record()
            assert before==after, f'Peer hold changed: {before[:5]} -> {after[:5]}; source unchanged={before[5]==after[5]}'
            assert before[0]=='playing' and before[2]['denis']>0
            # The structural stage logs whole milliseconds; the real pose is fractional.
            allowed={max(0,(int(before[4])+offset)//1000) for offset in (-1,0)}
            assert p.locator('#timecode').inner_text() in {f'{s//60:02d}:{s%60:02d}' for s in allowed}, 'Timecode did not identify displayed image'
            p.emulate_media(reduced_motion='reduce');wait_visible(p, '!('+ACTIVE+')')
            print(f'PASS: {sum(h[6:])} changed scene pixels, unchanged source pose and confirmed cursor {before[2]}, frozen film, reduced motion honored.')
        finally: browser.close()
if __name__=='__main__': run()
