"""Ordered private speech + personal archived card through the real player.
The tone and sample camera are intentionally QA-only, never shipped."""
import os
from playwright.sync_api import sync_playwright
from player_browser import host

def run(drop_relay=False):
    with host(ordered=True) as (url,game),sync_playwright() as pw:
        opts={'headless':True,'args':['--disable-dev-shm-usage']}
        if os.getenv('P52_BROWSER'):opts['executable_path']=os.environ['P52_BROWSER']
        bs=[pw.chromium.launch(**opts) for _ in range(2)];pages=[];acks=[0,0];counts=[0,0];err=[];dropped=0
        try:
            def response(r,i):
                if '/api/state?rev=' in r.url and 'playedMs=' in r.url and r.status==200:acks[i]+=1
                if '/media/' in r.url and r.status==200:counts[i]+=1
            for i,b in enumerate(bs):
                page=b.new_page(viewport={'width':1280,'height':720});page.set_default_timeout(10000);page.on('response',lambda r,i=i:response(r,i));page.on('pageerror',lambda e:err.append(str(e)));page.goto(url);page.wait_for_selector('#link-status[data-online=true]');page.locator('#nick').fill('QA '+str(i+1));page.locator('.seat').nth(i).click();page.locator('#join').click();pages.append(page)
            a,b=pages
            for p in pages:p.wait_for_selector('.scene-insert[data-kind=archive]:visible');assert 'Сохранённое наблюдение.' in p.locator('.scene-insert').inner_text()
            if drop_relay:
                def route_media(route):
                    nonlocal dropped
                    if not dropped:
                        assert route.request.method=='GET'
                        dropped+=1;route.abort('failed')
                    else:route.continue_()
                b.route('**/media/**',route_media)
            a.wait_for_selector('#choice-sheet:visible');b.wait_for_selector('#choice-wait:visible');assert b.locator('#choice-sheet').is_hidden();assert counts==[0,0],counts
            a.locator('#answers button').first.click();a.locator('#confirm').click();b.wait_for_selector('#subtitles:visible');assert 'Проверка канала.' in b.locator('#subtitles').inner_text();assert b.locator('#choice-sheet').is_hidden();assert 'Проверка канала.' in a.locator('#subtitles').inner_text();assert a.locator('#choice-wait').is_hidden()
            b.wait_for_selector('#choice-sheet:visible');assert counts==[1,1],counts;b.locator('#answers button').first.click();b.locator('#confirm').click()
            for p in pages:p.wait_for_selector('#hold-title:text("Конец сеанса")')
            assert dropped==int(drop_relay)
            if drop_relay:print('PASS: one private relay media GET aborted; hearing, second ballot and final resolution still completed.')
            assert all(x>0 for x in acks),acks;assert not err,err;print('PASS: two drawn-frame ACKs, archived card, first-seat-only prompt, one outgoing and one incoming copy with respective subtitles, second prompt after hearing, one committed resolution; test fixture.')
        finally:
            for b in bs:b.close()
if __name__=='__main__':
    run();run(drop_relay=True)
