"""Normal-speed, two-process renderer/host reconnect check, without capture.

Use only a clean QA copy. No mocked routes, debug seeks, synthetic frame ACKs,
fake loaded operations or reads of another user's storage. Measures network and
presenter recovery, not visual or listening acceptance.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
import tempfile
import time
from pathlib import Path
from urllib.parse import parse_qs,urlsplit
from playwright.async_api import async_playwright

DEFAULT=Path(__file__).resolve().parents[2]


async def run(root,browser_path,w,h,output=None):
    with tempfile.TemporaryDirectory(prefix="p52-recovery-") as tmp:
        host=await asyncio.create_subprocess_exec(sys.executable,"-u",str(root/"server/main.py"),"--no-browser",
              "--bind","127.0.0.1","--port","0","--data-dir",tmp,stdout=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.PIPE)
        browsers=[];contexts=[];pages=[];active={};acks={0:[],1:[]};jobs=set();issues=[]
        report={"mode":"production-entry-network-recovery","viewport":[w,h],"speed":1,"acceptedScenes":0,"audioPerceptualReview":False}
        history={0:[],1:[]}
        def emit():
            if output:output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        def log_ack(r,i):
            u=urlsplit(r.url);q=parse_qs(u.query)
            if u.path=="/api/state" and q.get("recover")==["1"] and q.get("playedMs"):
                acks[i].append((time.monotonic(),int(q["rev"][0]),int(q["playedMs"][0])))
        async def watch(r,i):
            if "/api/" not in r.url or r.status!=200:return
            try:x=await r.json()
            except Exception:return
            if "self" in x and (x["rev"],x["serverTimeMs"])>=(active.get(i,{}).get("rev",-1),active.get(i,{}).get("serverTimeMs",-1)):
                if x.get("sceneUnchanged"):
                    old=active.get(i,{})
                    if not old.get("scene") or old.get("sceneTag")!=x.get("sceneTag"):return
                    x={**x,"scene":old["scene"]}
                state=(x["phase"],tuple(x.get("pauseReasons",[])))
                if not history[i] or history[i][-1][1]!=state:history[i].append((time.monotonic(),state))
                active[i]=x
        def submit(c):
            t=asyncio.create_task(c);jobs.add(t);t.add_done_callback(jobs.discard)
        async def wait(check,timeout,error):
            until=time.monotonic()+timeout
            while time.monotonic()<until:
                if issues:raise AssertionError("Browser runtime error")
                if check():return
                await asyncio.sleep(.035)
            raise AssertionError(error)
        try:
            line=(await asyncio.wait_for(host.stdout.readline(),12)).decode("utf8").strip()
            origin="http://127.0.0.1:"+str(int(line.rsplit(":",1)[1].strip("/")))
            async with async_playwright() as pw:
                args=["--disable-dev-shm-usage","--enable-unsafe-swiftshader","--disable-backgrounding-occluded-windows","--disable-renderer-backgrounding"]
                for i,seat in enumerate(("denis","vera")):
                    b=await pw.chromium.launch(headless=True,executable_path=browser_path,args=args);browsers.append(b)
                    context=await b.new_context(viewport={"width":w,"height":h},device_scale_factor=1,locale="ru-RU")
                    contexts.append(context);page=await context.new_page();pages.append(page)
                    page.on("pageerror",lambda e:issues.append(type(e).__name__))
                    page.on("request",lambda req,idx=i:log_ack(req,idx))
                    page.on("response",lambda resp,idx=i:submit(watch(resp,idx)))
                    await page.goto(origin+"/",wait_until="domcontentloaded")
                    await page.locator("#nick").fill("QA "+seat)
                    await page.locator("label.seat").filter(has=page.locator('input[value="'+seat+'"]')).click()
                    await page.locator("#join").click()
                await wait(lambda:len(active)==2 and all(x["phase"]=="playing" and not x["paused"] for x in active.values()),55,"both production renderers did not reach playback")
                sid=active[0]["scene"]["id"];rev=active[0]["sceneRev"]
                await wait(lambda:all(any(t[1]==rev and t[2]>=1500 for t in acks[i]) for i in (0,1)),28,"no two real presented frame ACKs")
                report.update({"actualScene":sid,"sceneRev":rev,"browser":browsers[0].version,"twoProcesses":True})
                # No capture, separate performance benchmark, seeks or synthetic
                # acknowledgements. A single status sample proves which actual
                # renderer and viewport were present when the connection went away.
                async def profile(pg):
                    return await pg.evaluate("""() => {const e=document.getElementById('stage'),d=e.dataset;
                    return {viewport:[innerWidth,innerHeight],dpr:devicePixelRatio,buffer:d.stageBuffer||null,
                    backend:d.stageBackend||null,renderFrames:Number(d.stageFrameCount||0)};}""")
                readings=await asyncio.gather(*(profile(p) for p in pages))
                report["beforeLoss"]=readings
                assert all(x["scene"]["id"]==sid for x in active.values()),"opening advanced before planned single disconnect"
                assert all(v["viewport"]==[w,h] for v in readings),"requested viewport mismatch"
                pre=acks[1][-1][2]
                emit()
                await contexts[1].set_offline(True)
                try:
                    await wait(lambda:"connection" in active[0]["pauseReasons"],12,"missing common disconnect pause")
                    halt=active[0]["elapsedMs"];holdtime=time.monotonic()
                    await asyncio.sleep(.85)
                    assert active[0]["elapsedMs"]==halt,"healthy authoritative position moved during network pause"
                    healthy=[pos for tm,rr,pos in acks[0] if tm>=holdtime+.30 and rr==rev]
                    report["healthyFrozenSubmittedRangeMs"]=max(healthy)-min(healthy) if healthy else None
                    report["healthyFrozenSamples"]=len(healthy)
                    if healthy:assert max(healthy)-min(healthy)<=70,"healthy rendered position advanced during explicit network hold"
                finally:
                    await contexts[1].set_offline(False)
                await wait(lambda:bool(active[1]["self"].get("recovery")),12,"missing individual recovery window")
                recovery=dict(active[1]["self"]["recovery"])
                assert active[0]["self"].get("recovery") is None
                assert recovery["toMs"]==halt and recovery["fromMs"]<=halt and recovery["sceneRev"]==rev
                await wait(lambda:all(x["scene"]["id"]==sid and not x["paused"] and not x["self"].get("recovery") for x in active.values()),20,"cursors did not resume the same cut")
                await wait(lambda:all(a[i][-1][2]>halt+200 for a in [acks] for i in (0,1)),8,"no subsequent real frames on both screens")
                report.update({"actualScene":sid,"browser":browsers[0].version,"twoProcesses":True,
                              "commonFreezeMs":halt,"returnedFromMs":recovery["fromMs"],
                              "missedIntervalMs":halt-recovery["fromMs"],"beforeLossPresentedMs":pre,
                              "realAcksPerSeat":[len(acks[i]) for i in (0,1)],"recoveryOnlyForMissingSeat":True,
                              "runtimeErrors":len(issues),"bothResumedSameCut":True,"audioPerceptualReview":False})
                for c in contexts:await c.close()
                for b in browsers:await b.close()
                if jobs:await asyncio.gather(*list(jobs),return_exceptions=True)
                report["status"]="passed";emit();return report
        except Exception as e:
            report["status"]="blocked";report["failure"]=str(e)[:200]
            report["lastState"]=[{"phase":x.get("phase"),"reasons":x.get("pauseReasons"),
                 "positionMs":x.get("elapsedMs"),"acked":len(acks[i]),
                 "selfRecovering":bool(x.get("self",{}).get("recovery"))} for i,x in sorted(active.items())]
            report["transitions"]=[[(ph,list(rs)) for _,(ph,rs) in history[i][-20:]] for i in (0,1)]
            for pg in pages:
                if pg.is_closed():continue
                try:
                    d=await pg.evaluate("""()=>{const c=document.getElementById('stage');return {
                         backend:c?.dataset.stageBackend||null,buffer:c?.dataset.stageBuffer||null,
                         windows:performance.getEntriesByName('p52:render-window').length}}""")
                    report.setdefault("lastRenderer",[]).append(d)
                except Exception:pass
            emit();raise
        finally:
            if host.returncode is None:
                host.terminate()
                try:await asyncio.wait_for(host.wait(),4)
                except asyncio.TimeoutError:host.kill();await host.wait()


if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__);a.add_argument("--root",type=Path,default=DEFAULT)
    a.add_argument("--browser",default=os.getenv("P52_BROWSER"));a.add_argument("--width",type=int,default=1280);a.add_argument("--height",type=int,default=720)
    a.add_argument("--output",type=Path,help="QA JSON, including measurements if the recovery assertion fails")
    opt=a.parse_args();print(json.dumps(asyncio.run(run(opt.root.resolve(),opt.browser,opt.width,opt.height,opt.output)),sort_keys=True))
