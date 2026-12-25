"""Exercise the real lobby DOM at two viewport sizes with a synthetic API.

Usage: P52_BROWSER=/path/to/chrome python tests/client/lobby_browser.py
QA only; the campaign server does not expose this directory.
"""
import contextlib, http.server, json, os, pathlib, threading, time
from functools import partial
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[2]
class QuietFiles(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass

def run():
    sc=partial(QuietFiles,directory=ROOT/'client'); server=http.server.ThreadingHTTPServer(('127.0.0.1',0),sc)
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();origin=f'http://127.0.0.1:{server.server_port}'
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv('P52_BROWSER') or None,headless=True,args=['--disable-dev-shm-usage','--enable-unsafe-swiftshader'])
        for w,h in [(1280,720),(1920,1080)]:
            c=browser.new_context(viewport={'width':w,'height':h});page=c.new_page();failures=[];page.on('pageerror',lambda e:failures.append(str(e)));current=None;full=False;network_down=False;partner={'ready':False}
            def dispatch(r):
                nonlocal current
                path=r.request.url.split('/api/')[-1].split('?')[0];body=r.request.post_data_json if r.request.method=='POST' else {}; status=200; data={}
                if path=='lobby' and network_down: status=503;data={'error':'unavailable','message':'Хост временно недоступен.'}
                elif path=='lobby': data={'protocol':1,'seats':[{'role':a,'occupied':full} for a in ('denis','vera')],'links':[{'label':'Тестовый адаптер','url':origin,'preferred':True}]}
                elif path=='join': current={'role':body['role'],'character':body['role'],'nick':body['nick'],'ready':False}
                elif path=='action': current['ready']=body.get('value',False)
                if path!='lobby':
                    if current: data={'protocol':1,'rev':1,'sceneRev':0,'phase':'lobby','paused':False,'elapsedMs':0,'serverTimeMs':int(time.time()*1000),'self':current,'partner':partner}
                    else:status=401;data={'error':'need_join','message':'Присоединитесь'}
                r.fulfill(status=status,json=data)
            c.route('**/api/**',dispatch);page.goto(origin);page.wait_for_selector('#link-status[data-online=true]');
            assert page.locator('#join').is_enabled() and page.locator('#join').is_visible();
            box=page.locator('.right-panel').bounding_box(); assert box['x']>=0 and box['x']+box['width']<=w and box['y']+box['height']<=h
            if folder:=os.getenv('P52_QA_DIR'):
                pathlib.Path(folder).mkdir(parents=True,exist_ok=True);page.screenshot(path=str(pathlib.Path(folder)/f'lobby-{w}.png'))
            if w==1280:
                # Opt-in and device-local even before the first expensive frame.
                quality=page.locator('#lobby-render-mode');assert quality.input_value()=='native'
                quality.select_option('smooth');assert page.locator('#render-mode').input_value()=='smooth'
                page.reload();page.wait_for_selector('#link-status[data-online=true]')
                assert quality.input_value()=='smooth';quality.select_option('native')
                assert page.locator('#render-mode').input_value()=='native'
                # A stale warning can make a healthy room look permanently full.
                full=True;page.locator('#seats-note').wait_for(state='visible')
                assert page.locator('#join').is_disabled()
                full=False;page.locator('#seats-note').wait_for(state='hidden')
                assert page.locator('#join').is_enabled() and page.locator('#lobby-error').is_hidden()
                network_down=True;page.locator('#lobby-error').wait_for(state='visible')
                network_down=False;page.locator('#lobby-error').wait_for(state='hidden')
                assert page.locator('#join').is_enabled()
            page.locator('#nick').fill('QA');page.locator('.seat').nth(1).click();page.locator('#join').click();page.wait_for_selector('#waiting:visible');page.wait_for_selector('#partner-wait:focus');
            assert 'Вера Зорина' in page.locator('#my-seat').text_content();assert 'напарника' in page.locator('#partner-wait').text_content();
            if w==1280:
                partner.update(nick='QA2',ready=True,online=False)
                page.wait_for_function("document.querySelector('#partner-wait').textContent.includes('возвращения')")
                # Unchanged status polls must not keep re-announcing the same text.
                page.evaluate('window.noteWrites=0;new MutationObserver(records=>window.noteWrites+=records.length).observe(document.querySelector("#partner-wait"),{childList:true,subtree:true,characterData:true})')
                page.wait_for_timeout(1350);assert page.evaluate('window.noteWrites')==0
                partner['online']=True;page.wait_for_function("document.querySelector('#partner-wait').textContent.includes('Оба готовы')")
            page.get_by_text('Отменить готовность',exact=True).click();page.wait_for_selector('#leave-seat:visible');assert not failures,failures
            print(f'{w}x{h} lobby, both role controls, gesture, seats, ready, cancellation, no overflow: PASS');c.close()
        browser.close();server.shutdown();server.server_close();thread.join()
if __name__=='__main__':run()
