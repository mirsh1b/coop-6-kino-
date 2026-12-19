"""QA-only paired real-time retail HTTP liveness check.

No fake frame receipts, seek, time injection, preload speech or test-only route.
Legacy empty 'loaded' operations exercise the network controller, not a renderer.
New browser behavior must separately pass two independently rendered clients.
"""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import threading
import time
from queue import Queue
from prepare_checkpoint import Peer

ROLES=("denis","vera")


def run(root):
    with tempfile.TemporaryDirectory(prefix="p52-real-heartbeats-") as data:
        host=subprocess.Popen([sys.executable,"-B","-u",str(root/"server/main.py"),"--no-browser",
             "--bind","127.0.0.1","--port","0","--data-dir",data],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        peers=[]
        try:
            q=Queue()
            threading.Thread(target=lambda:q.put(host.stdout.readline()),daemon=True).start()
            m=re.search(rb"http://127\.0\.0\.1:(\d+)/",q.get(timeout=12))
            if not m:raise AssertionError("shipping process did not start")
            port=int(m.group(1))
            for r in ROLES:
                p=Peer(port);peers.append(p)
                p.call("/api/join",{"protocol":1,"role":r,"nick":"QA "+r});p.action("ready",value=True)
            stable,wire=peers
            scene=stable.call("/api/state")["sceneRev"]
            for p in peers:p.action("loaded",rev=scene)
            def stable_for(duration):
                begin=time.monotonic();records=[]
                while not records or time.monotonic()-begin<duration:
                    records.append(stable.call("/api/state"))
                    time.sleep(.095)
                return records,round((time.monotonic()-begin)*1000)
            def drop_and_return(fresh):
                before=wire.call("/api/state")
                assert not before["paused"] and before["sceneRev"]==scene
                # A new TCP connection uses the original session, no player reload.
                wire.http.close();readings,wall=stable_for(.52)
                assert not any("connection" in x["pauseReasons"] for x in readings)
                status=wire.call("/api/state"+("?fresh=1" if fresh else ""))
                other=stable.call("/api/state")
                assert status["self"]["role"]=="vera" and not other["self"]["needsLoad"]
                assert all(x["sceneRev"]==scene for x in (before,status,other))
                assert (status["self"]["needsLoad"],other["paused"])==(fresh,fresh)
                assert ("loading" in other["pauseReasons"])==fresh
                assert not status["endBarrier"] and not other["endBarrier"]
                assert other["elapsedMs"]>before["elapsedMs"]
                if fresh:wire.action("loaded",rev=scene)
                return wall
            brief=drop_and_return(False)
            wrong_fresh=drop_and_return(True)
            wire.call("/api/state");wire.http.close()
            # Ensure two healthy reads agree after the overdue heartbeat. Their
            # wall-time calls do not manufacture a displayed frame or extend film.
            readings,long=stable_for(3.12)
            missed=[r for r in readings if "connection" in r["pauseReasons"]]
            assert len(missed)>=2 and len({r["elapsedMs"] for r in missed})==1
            hold=missed[-1]["elapsedMs"]
            back=wire.call("/api/state")
            assert back["elapsedMs"]==hold and back["self"]["needsLoad"]
            assert "loading" in back["pauseReasons"] and not back["endBarrier"]
            assert not stable.call("/api/state")["self"]["needsLoad"]
            for _ in range(3):
                again=wire.call("/api/state")
                assert again["elapsedMs"]==hold and again["self"]["needsLoad"]
            settled=wire.action("loaded",rev=scene)
            assert not settled["paused"] and not settled["self"]["needsLoad"]
            continued,_=stable_for(.16)
            assert continued[-1]["elapsedMs"]>hold and continued[-1]["sceneRev"]==scene
            return {"actualRetailClock":True,"shortGapWallMs":brief,"shortSameSeatNoLoading":True,
                    "sameGapWithDocumentFreshRequiresBothToHoldMs":wrong_fresh,"longGapWallMs":long,
                    "confirmedCommonHoldMs":hold,"healthyHeartbeatStillResponding":len(missed),
                    "returningSeatAloneNeedsLoad":True,"stateAdvancedAfterSameSeatReload":True,
                    "frameReceiptsInvented":0,"acceptedScenes":0}
        finally:
            for peer in peers:peer.http.close()
            host.terminate()
            try:host.wait(4)
            except subprocess.TimeoutExpired:host.kill();host.wait()
            host.stdout.close();host.stderr.close()


if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__);a.add_argument("--root",type=Path,required=True)
    print(json.dumps(run(a.parse_args().root.resolve()),sort_keys=True))
