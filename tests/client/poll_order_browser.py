"""Real host, two browser processes and signed-in UI. Synthetic cut, not Windows/VPN certification."""
import copy
import json
import os
import tempfile
import time
from pathlib import Path
from playwright.sync_api import sync_playwright
from player_browser import host, Game, SaveStore


def until(p, predicate, timeout=16):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        if predicate(): return
        p.wait_for_timeout(40)
    raise AssertionError('condition did not become true before deadline')


def run():
    with host(include_server=True) as (url, game, server), tempfile.TemporaryDirectory() as save, sync_playwright() as pw:
        opts={'headless':True,'args':['--disable-dev-shm-usage']}
        if os.getenv('P52_BROWSER'):
            opts['executable_path']=os.environ['P52_BROWSER']
        browsers=[]
        try:
            pages=[]; errors=[]; pending=[]; delay=False
            def state_request(route):
                nonlocal delay
                if delay:
                    delay=False; pending.append(route)
                else:
                    route.continue_()
            for i in range(2):
                b=pw.chromium.launch(**opts); browsers.append(b)
                p=b.new_page(viewport={'width':640,'height':360}); pages.append(p)
                p.set_default_timeout(16000); p.on('pageerror',lambda e: errors.append(str(e)))
                if i==0: p.route('**/api/state?**',state_request)
                p.goto(url); p.wait_for_selector('#link-status[data-online=true]')
                p.locator('#nick').fill('QA '+str(i)); p.locator('.seat').nth(i).click(); p.locator('#join').click()
            p,peer=pages
            for x in pages: until(x,lambda: int(x.locator('#stage').get_attribute('data-qa-time') or 0)>250)
            previous=SaveStore(Path(save))
            with game.lock: previous.write(copy.deepcopy(game.s))
            lost_before=p.evaluate('p52PollHealth().display.pfLostResets'); delay=True
            until(p,lambda: bool(pending))
            # This action is confirmed before an older poll reports an error.
            p.locator('#pause').click(); p.wait_for_selector('#hold-title:text("Общая пауза")')
            pending.pop().fulfill(status=401,content_type='application/json',body=json.dumps({'error':'need_join'}))
            until(p,lambda: p.evaluate("p52PollHealth().recent.some(x => x.outcome === 'need_join')"))
            assert p.evaluate('p52PollHealth().display.pfLostResets')==lost_before
            assert not p.evaluate('p52PollHealth().display.offline') and p.locator('#lobby').is_hidden()
            peer.wait_for_selector('#hold-title:text("Общая пауза")')
            # Restore a real, older saved snapshot behind the same HTTP origin.
            # Neither browser sees a failed fetch/reload. Both must re-authorize
            # media from the restored host and must not keep the obsolete pause.
            revived=Game(game.c,previous,game.media.root)
            assert revived.s['rev']<game.s['rev'] and not revived.s['manual']
            server.game=revived
            for x in pages:
                x.wait_for_selector('#choice-sheet:visible')
                assert x.evaluate('p52PollHealth().display.ack')>=5950
            assert not errors,errors
            print('PASS: stale 401 after pause did not disconnect seat; both browsers recovered a lower-revision host checkpoint without reload, reaching the decision.')
        finally:
            for b in browsers: b.close()

if __name__=='__main__': run()
