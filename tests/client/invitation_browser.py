"""A visible host fallback does not expose host interface selection to a guest."""
import contextlib,functools,http.server,os,pathlib,threading
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[2]
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*_):pass
with http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root/'client'))) as server,sync_playwright() as pw:
    th=threading.Thread(target=server.serve_forever,daemon=True);th.start();origin=f'http://127.0.0.1:{server.server_port}'
    browser=pw.chromium.launch(executable_path=os.getenv('P52_BROWSER') or None,headless=True,args=['--disable-dev-shm-usage']);ext=[]
    for host in (True,False):
        page=browser.new_page(viewport={'width':1280,'height':720});page.on('request',lambda r:ext.append(r.url) if not r.url.startswith(origin) else None)
        def route(r):
            if '/api/lobby' in r.request.url:r.fulfill(status=200,json=dict(protocol=1,seats=[],links=[],canInvite=host,**({'port':41234} if host else {})))
            else:r.fulfill(status=401,json={'error':'need_join'})
        page.route('**/api/**',route);page.goto(origin);page.wait_for_selector('#link-status[data-online=true]')
        if host:
            page.locator('#invite summary').click();page.locator('#manual-ip').fill('127.0.0.1');assert not page.locator('#invite-url').input_value() and page.locator('#manual-ip-note').is_visible();page.locator('#manual-ip').fill('26.12.45.90');assert page.locator('#invite-url').input_value()=='http://26.12.45.90:41234/' and page.locator('#known-links').is_hidden()
        else:assert page.locator('#invite').is_hidden() and page.locator('#manual-ip').is_hidden()
        page.close()
    assert not ext,ext;browser.close();server.shutdown();th.join();print('PASS: host with no detected NIC composes exactly actual-port Radmin URL; guest sees no addresses; no network probe.')
