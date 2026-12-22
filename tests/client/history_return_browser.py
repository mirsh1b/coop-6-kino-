"""Real client + disposable Python host. Navigate away, release QA seat, then Back.

By default, explicitly deliver the persisted PageTransitionEvents (headless
shell does not support real BFCache). Set P52_NATIVE_BFCACHE=1 to require an
actual browser history-cache round trip on a capable engine. The held /api/state response models the interval before the browser
learns the new seat. Does not advance or render any game scene.
"""
import json
import os
import sys
import tempfile
import threading
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from server.campaign import Campaign
from server.game import Game
from server.main import Handler, LANServer
from server.store import SaveStore


def run():
    hold = threading.Event()
    release = threading.Event()
    pending = threading.Event()
    with tempfile.TemporaryDirectory() as tmp:
        fixture = json.loads((ROOT / "shared/example.json").read_text())
        game = Game(Campaign(fixture), SaveStore(Path(tmp)), ROOT / "assets")
        original = Handler._get
        def get(handler):
            if hold.is_set() and urlsplit(handler.path).path == "/api/state":
                pending.set()
                if not release.wait(5):
                    raise AssertionError("state response held too long")
            return original(handler)
        with patch.object(Handler, "_get", get), LANServer(("127.0.0.1", 0), ROOT, game) as server:
            t = threading.Thread(target=server.serve_forever, daemon=True)
            t.start()
            origin = "http://127.0.0.1:" + str(server.server_port)
            try:
                with sync_playwright() as pw:
                    b = pw.chromium.launch(executable_path=os.getenv("P52_BROWSER") or None,
                        headless=True, ignore_default_args=["--disable-back-forward-cache"],
                        args=["--enable-features=BackForwardCache", "--disable-dev-shm-usage"])
                    ctx = b.new_context()
                    pg = ctx.new_page()
                    # Sample the original BFCache frame on history restoration
                    # BEFORE the app's pageshow handler or a new state response.
                    pg.add_init_script("""addEventListener('pageshow', e=>{
                        if(e.persisted) sessionStorage.setItem('test-history-witness',JSON.stringify({
                          oldSeatVisible:!!document.querySelector('#my-seat')?.getClientRects().length,
                          oldFilmVisible:!!document.querySelector('#screen')?.getClientRects().length
                        }));
                    });""")
                    pg.goto(origin, wait_until="domcontentloaded")
                    pg.wait_for_selector("#link-status[data-online=true]")
                    pg.locator("#nick").fill("HistoryQA")
                    pg.locator('label.seat').first.click()
                    pg.locator("#join").click()
                    pg.wait_for_selector("#my-seat:visible")
                    pg.wait_for_selector("#ready-toggle:has-text('Отменить готовность')")
                    native=os.getenv("P52_NATIVE_BFCACHE")=="1"
                    if native:
                        pg.goto(origin+"/icon.svg", wait_until="load")
                    else:
                        pg.evaluate("dispatchEvent(new PageTransitionEvent('pagehide',{persisted:true}))")
                    # These are ordinary lobby operations under the test profile's
                    # own cookie, just as moving seats in a second tab would do.
                    for body in [{"type":"ready","value":False},{"type":"leave"}]:
                        r=ctx.request.post(origin+"/api/action",data=body,headers={"Origin":origin})
                        assert r.status==200, r.status
                    hold.set()
                    if native:
                        pg.go_back(wait_until="commit")
                    else:
                        pg.evaluate("dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}))")
                    assert pending.wait(4), "no fresh state request on history return"
                    release.set()
                    pg.wait_for_selector("#join-form:visible")
                    pg.wait_for_function("() => !document.querySelector('#my-seat').getClientRects().length")
                    w=pg.evaluate("JSON.parse(sessionStorage.getItem('test-history-witness'))")
                    assert w is not None, "browser did not exercise BFCache"
                    assert not w["oldSeatVisible"] and not w["oldFilmVisible"], "prior private view painted before fresh seat check"
                    print(("native BFCache" if native else "explicit persisted event") + ": prior view masked, real host and lobby restored, no AV claim")
                    b.close()
            finally:
                release.set(); server.shutdown(); t.join(2)


if __name__ == "__main__":
    run()
