"""Validate the QA-only framebuffer sampling observer. No desktop capture."""
import base64, io, os, pathlib, tempfile, threading, http.server
from functools import partial
from playwright.sync_api import sync_playwright
from PIL import Image
ROOT=pathlib.Path(__file__).resolve().parents[2]
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
with tempfile.TemporaryDirectory() as td:
    p=pathlib.Path(td);(p/'index.html').write_text('''<meta charset="utf-8"><title>Патруль 52 · Fixture</title><canvas id="stage" width="96" height="54"></canvas><script>const g=stage.getContext('webgl2');let x=0;function draw(){g.clearColor(0,0.68,0.12,1);g.clear(g.COLOR_BUFFER_BIT);x++;requestAnimationFrame(draw);}requestAnimationFrame(draw);</script>''');server=http.server.ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=p));thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    try:
        with sync_playwright() as pw:
            opts={'headless':True,'args':['--disable-dev-shm-usage','--enable-unsafe-swiftshader','--use-angle=swiftshader']}
            if os.getenv('P52_BROWSER'):opts['executable_path']=os.environ['P52_BROWSER']
            b=pw.chromium.launch(**opts);pg=b.new_page(viewport={'width':320,'height':240});pg.add_init_script(path=ROOT/'tests/client/frame_probe.js');pg.goto(f'http://127.0.0.1:{server.server_port}');r=pg.evaluate('window.__p52SampleCurrentCanvas()');img=Image.open(io.BytesIO(base64.b64decode(r['jpeg'])));rr,gg,bb=img.getpixel((40,27));assert list(img.size)==[96,54] and gg>100 and rr<30 and bb<80,(img.size,(rr,gg,bb));b.close();print('PASS: capture from actual 96x54 non-preserved WebGL framebuffer, not the 320x240 browser surface.')
    finally:server.shutdown();server.server_close();thread.join()
