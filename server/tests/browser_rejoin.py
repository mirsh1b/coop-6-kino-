"""Manual integration: the actual entrypoint + two isolated browser cookie jars.

No preview flags, no shortened scene, no forced load/choice acknowledgments. Run
from a checkout with Chromium and Playwright installed on the QA host. The game /
Windows package itself does not depend on either test tool.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def host(directory, port):
    p = subprocess.Popen([sys.executable, "-u", str(ROOT / "server/main.py"), "--bind", "127.0.0.1",
                          "--port", str(port), "--data-dir", str(directory), "--no-browser"],
                         cwd=ROOT, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, text=True, encoding="utf-8")
    line = p.stdout.readline()
    u = re.search(r"http://127\.0\.0\.1:(\d+)/", line)
    if not u:
        p.terminate()
        raise RuntimeError("The host did not report a local lobby.")
    return p, int(u[1])


def end(p):
    p.terminate()
    try:
        p.wait(timeout=5)
    except subprocess.TimeoutExpired:
        p.kill(); p.wait()
    p.stdout.close(); p.stderr.close()


def run():
    from playwright.sync_api import sync_playwright
    executable=os.environ.get("CHROMIUM") or shutil.which("chromium") or shutil.which("chrome")
    with tempfile.TemporaryDirectory(prefix="patrol52-network-") as tmp, sync_playwright() as pw:
        d=Path(tmp)/"Два места сохранение"
        p, port = host(d,0)
        browser = None
        try:
            browser = pw.chromium.launch(headless=True, executable_path=executable, args=["--disable-dev-shm-usage"])
            contexts = [browser.new_context(viewport={"width":1280,"height":720}) for _ in range(2)]
            pages=[c.new_page() for c in contexts]
            origin=f"http://127.0.0.1:{port}"
            state=lambda page:page.evaluate("async()=>{const r=await fetch('/api/state',{cache:'no-store'});return await r.json()}")
            for page,r in zip(pages,("denis","vera")):
                page.goto(origin+"/")
                page.wait_for_function("() => !document.querySelector('#join').disabled")
                page.locator("#nick").fill("Тест "+r)
                # Select from the visible lobby form, not a crafted session cookie.
                page.locator("label.seat").filter(has=page.locator(f'input[value="{r}"]')).click()
                page.locator("#join").click()
                page.wait_for_function("async()=>{let r=await fetch('/api/state');return r.status===200}")
            ss=[state(page) for page in pages]
            assert [v["self"]["role"] for v in ss]==["denis","vera"], "incorrect seat"
            assert all(v["scene"] and v["scene"]["id"]==ss[0]["scene"]["id"] for v in ss)
            ids=[{c.get("lineId") for c in v["scene"]["cues"] if c.get("lineId")} for v in ss]
            assert ids[0]-ids[1] and ids[1]-ids[0], "no role-specific private cues in first scene"
            assert all(len([c for c in ctx.cookies() if c["name"]=="p52_seat" and c["httpOnly"]])==1 for ctx in contexts)
            # A reload cannot steal another seat or include its private track.
            pages[0].reload(wait_until="domcontentloaded")
            restored=state(pages[0])
            assert restored["self"]["role"]=="denis" and restored["partner"]["role"]=="vera"
            assert not ({c.get("lineId") for c in restored["scene"]["cues"]} & (ids[1]-ids[0]))
            # Actually remove one browser context from the wire for > heartbeat.
            contexts[0].set_offline(True)
            time.sleep(3.0)
            away=state(pages[1])
            assert not away["partner"]["online"] and "connection" in away["pauseReasons"],"no shared network pause"
            contexts[0].set_offline(False)
            back=state(pages[0])
            assert back["self"]["role"]=="denis" and back["sceneRev"]==away["sceneRev"]
            # A process restart cannot reset either player's seat. Use the same
            # address and real portable CLI; cookies remain only in the two browsers.
            end(p)
            p, used = host(d, port)
            assert used==port
            after=[state(page) for page in pages]
            assert [v["self"]["role"] for v in after]==["denis","vera"]
            assert all(v["scene"]["id"]==ss[0]["scene"]["id"] for v in after)
            assert all(v["sceneRev"]==ss[0]["sceneRev"] for v in after)
            print(json.dumps({"twoChromiumContexts":True,"entry":"server/main.py -> lobby",
                  "privateCueSetsDiffer":True,"freshReloadKeepsSeat":True,"offlinePausesBoth":True,
                  "processRestartKeepsSeats":True,"acceptedScene":False},sort_keys=True))
        finally:
            if browser:
                browser.close()
            if p.poll() is None: end(p)


if __name__=="__main__":
    run()
