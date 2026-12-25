"""Both real browser players traverse a cut over slow, successful state polls.

This is the public client and real HTTP/state machine with the existing small
synthetic canvas/tone fixture. It is not a GPU, Windows, authored-film or VPN
benchmark. Delay GETs only; never inject inputs, frame acknowledgements or
responses. Increase delay gradually after both players start receiving motion.
"""
import json
import os
import time
from playwright.sync_api import sync_playwright
from player_browser import host

PROBE = """(() => {
  const meter = window.__slowPoll = {start:null, end:null, holds:0, fullDelay:0, active:0, peak:0};
  let delay = 0;
  const real = window.fetch;
  window.fetch = async (...args) => {
    const path = new URL(String(args[0]), location.href).pathname;
    if(path !== '/api/state' && path !== '/api/action') return real(...args);
    const get = path === '/api/state';
    const action = !get && args[1]?.body && JSON.parse(args[1].body);
    if(action?.type === 'hold' && action.reason === 'drift' && action.value) meter.holds++;
    if(get) {
      meter.peak = Math.max(meter.peak, ++meter.active);
      if(meter.start !== null && meter.end === null) {
        delay = Math.min(925, delay + 100);
        if(delay === 925) meter.fullDelay++;
        await new Promise(resolve => setTimeout(resolve,delay));
      }
    }
    try {
      const response = await real(...args);
      const state = await response.clone().json().catch(() => ({}));
      if(state.phase === 'playing' && !state.startPlan && !state.paused && meter.start === null)
        meter.start = performance.now();
      if(state.phase === 'choice' && meter.end === null) meter.end = performance.now();
      return response;
    } finally { if(get) meter.active--; }
  };
})();"""

def run():
    with host() as (url, game), sync_playwright() as pw:
        # Keep the cooperating private views and actual frame barriers. A
        # longer first shot gives the artificial transport time to ramp up.
        with game.lock:
            first = game.c.scenes[game.c.start]
            first["durationMs"] = 15000
            for shot in first["shots"]:
                shot["durationMs"] = 15000
        opts = {"headless":True, "args":["--disable-dev-shm-usage"]}
        if os.getenv("P52_BROWSER"):
            opts["executable_path"] = os.environ["P52_BROWSER"]
        browsers, pages, errors = [], [], []
        try:
            for i in range(2):
                browser = pw.chromium.launch(**opts)
                browsers.append(browser)
                page = browser.new_page(viewport={"width":640, "height":360})
                pages.append(page)
                page.add_init_script(script=PROBE)
                page.on("pageerror", lambda e: errors.append(str(e)))
                page.goto(url)
                page.locator("#nick").fill(f"QA {i}")
                page.locator(".seat").nth(i).click()
                page.locator("#join").click()

            deadline = time.monotonic() + 34
            while time.monotonic() < deadline:
                if all(p.locator("#choice-sheet").is_visible() for p in pages):
                    break
                pages[0].wait_for_timeout(120)
            rows = [p.evaluate("""() => {
              const m=window.__slowPoll, d=p52PollHealth().display;
              return {phase:d.phase, displayedMs:d.ack, peak:m.peak,
                driftHolds:m.holds, fullDelaySamples:m.fullDelay,
                toDecisionMs:m.end===null?null:Math.round(m.end-m.start)};
            }""") for p in pages]
            print(json.dumps({"clients":rows,"pageErrors":errors}), flush=True)
            assert all(p.locator("#choice-sheet").is_visible() for p in pages), rows
            assert not errors and all(r["peak"] == 1 and r["fullDelaySamples"] >= 4
                and r["displayedMs"] >= 14950 and r["phase"] == "choice" for r in rows), rows
        finally:
            for browser in browsers:
                browser.close()

if __name__ == "__main__":
    run()
