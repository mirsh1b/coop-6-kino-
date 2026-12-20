"""QA-only: earn a fresh two-seat checkpoint at a scene entrance by legal HTTP choices.

Usage: python server/tests/prepare_checkpoint.py --root CLEAN_BUILD --build SHA --repo CHECKOUT
       --scene E06.S01 --recipe PATH_TO_JSON --out NEW_PRIVATE_DIR
CLEAN_BUILD is the extracted package or a clean git archive of the runtime directories from SHA.
Only preparation uses virtual film time. Nobody is to render or review from that server.
For normal-speed playback copy <out>/saves to a private per-run folder, run the *unchanged*
CLEAN_BUILD/server/main.py --bind 127.0.0.1 --no-browser --data-dir COPY, and open the two
real browser contexts with storage_state=<out>/denis.json and <out>/vera.json. Both must
actually unlock audio and submit frames via the genuine page. Never ship this tool or its output.
"""
from __future__ import annotations
import argparse
import hashlib
import http.client
from http.cookies import SimpleCookie
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from urllib.parse import urlparse

ROLES=("denis","vera")
PROJECT=Path(__file__).resolve().parents[2]


def runtime(path):
    parts=path.split("/")
    return ("__pycache__" not in parts and (path.startswith(("client/","assets/")) or
            len(parts)==2 and parts[0]=="server" and path.endswith(".py") or
            path.startswith("story/episodes/") and path.endswith(".json") or
            re.fullmatch(r"art/units/E[0-9]{2}\.json",path) is not None or
            path in {"story/campaign.json","story/cast.json","story/ranks.json","audio/catalog.json","audio/foley.json","art/catalog.json"}))


def verify(root,repo,build):
    if not re.fullmatch(r"[a-fA-F0-9]{40}|[a-fA-F0-9]{64}",build):
        raise ValueError("--build must be the full immutable commit ID")
    git=["git","-C",str(repo)]
    commit=subprocess.check_output([*git,"rev-parse","--verify",build+"^{commit}"],text=True).strip()
    if commit!=build.lower():raise ValueError("not a commit")
    tree=subprocess.check_output([*git,"ls-tree","-r","-z",commit,"--","server","story","client","art","audio","assets"])
    expected={}
    for entry in tree.split(b"\0"):
        if not entry:continue
        info,name=entry.split(b"\t",1);mode,kind,objid=info.decode().split();name=name.decode()
        if runtime(name):
            if kind!="blob" or mode not in ("100644","100755"):raise ValueError("nonregular runtime asset")
            expected[name]=objid
    found={f.relative_to(root).as_posix() for parent in ("server","story","client","art","audio","assets")
           for f in (root/parent).rglob("*") if f.is_file() and runtime(f.relative_to(root).as_posix())}
    if set(expected)!=found:raise ValueError(f"source differs: missing={len(set(expected)-found)}, extra={len(found-set(expected))}")
    for name,objid in expected.items():
        p=root/name
        if p.is_symlink() or not p.resolve().is_relative_to(root):raise ValueError("invalid runtime path")
        h=hashlib.new("sha1" if len(objid)==40 else "sha256")
        h.update(b"blob "+str(p.stat().st_size).encode()+b"\0")
        with p.open("rb") as f:
            for block in iter(lambda:f.read(1024*1024),b""):h.update(block)
        if h.hexdigest()!=objid:raise ValueError("runtime content differs: "+name)
    return commit,len(expected)


class Peer:
    def __init__(self,port,cookie=""):
        self.port=port;self.cookie=cookie
        self.http=http.client.HTTPConnection("127.0.0.1",port,timeout=8)
    def call(self,path,data=None):
        headers={"Cookie":self.cookie}
        if data is not None:headers.update({"Content-Type":"application/json","Origin":f"http://127.0.0.1:{self.port}"})
        self.http.request("GET" if data is None else "POST",path,headers=headers,
                          body=None if data is None else json.dumps(data).encode())
        resp=self.http.getresponse();body=json.loads(resp.read())
        if resp.status!=200:raise ValueError(f"checkpoint request {resp.status}: "+str(body.get("error","unknown")))
        if val:=resp.getheader("Set-Cookie"):
            jar=SimpleCookie();jar.load(val);self.cookie="p52_seat="+jar["p52_seat"].value
        return body
    def action(self,op,**kw):return self.call("/api/action",{"type":op,**kw})


def save_auth(folder,role,peer):
    # These are disposable credentials of the QA run; never print them or commit them.
    val=peer.cookie.split("=",1)[1]
    row=dict(name="p52_seat",value=val,domain="127.0.0.1",path="/",expires=-1,
             httpOnly=True,secure=False,sameSite="Strict")
    (folder/(role+".json")).write_text(json.dumps({"cookies":[row],"origins":[]}),encoding="utf-8")


def check_reopen(root,data,peers,scene,rev):
    # Reopen an exact COPY with the production CLI's real clocks. Do not mark
    # either browser loaded, submit frame claims, or count this as a visual pass.
    with tempfile.TemporaryDirectory(prefix="p52-1x-reopen-") as tmp:
        dst=Path(tmp)/"saves";shutil.copytree(data,dst)
        p=subprocess.Popen([sys.executable,"-B","-u",str(root/"server/main.py"),"--no-browser","--bind","127.0.0.1",
                            "--data-dir",str(dst),"--port","0"],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        opened=[]
        try:
            import queue
            q=queue.Queue();threading.Thread(target=lambda:q.put(p.stdout.readline()),daemon=True).start()
            try:line=q.get(timeout=12).decode("utf-8")
            except queue.Empty:raise ValueError("production host did not start in time") from None
            m=re.search(r"http://127\.0\.0\.1:(\d+)/",line)
            if not m:raise ValueError("production host did not announce a port")
            port=int(m.group(1))
            for role in ROLES:
                v=Peer(port,peers[role].cookie);opened.append(v)
                a=v.call("/api/state?fresh=1")
                assert a["phase"]=="loading" and a["elapsedMs"]==0 and a["scene"]["id"]==scene
                assert a["sceneRev"]==rev and a["self"]["role"]==role and a["self"]["needsLoad"]
        finally:
            for v in opened:v.http.close()
            p.terminate()
            try:p.wait(4)
            except subprocess.TimeoutExpired:p.kill();p.wait()
            p.stdout.close();p.stderr.close()


def prepare(root,repo,build,scene,recipe_path,out):
    root,repo,recipe_path,out=(Path(p).resolve() for p in (root,repo,recipe_path,out))
    if out.exists() or out.is_relative_to(repo) or out.is_relative_to(root):
        raise ValueError("output must be a NEW private directory outside the checkout and build")
    build,verified=verify(root,repo,build)
    if not re.fullmatch(r"E\d{2}\.S\d{2}[A-Z]?",scene):raise ValueError("invalid scene ID")
    raw=recipe_path.read_bytes();recipe=json.loads(raw)
    if not isinstance(recipe,dict):raise ValueError("recipe must be an object")
    # Resolve each server import from the verified immutable package, not the
    # possibly newer checkout containing this utility.
    sys.path.insert(0,str(root))
    from server import main as package
    from server.campaign import Campaign
    from server.game import Game
    from server.store import SaveStore
    if Path(package.__file__).resolve()!=root/"server/main.py":raise ValueError("wrong runtime module")
    camp=Campaign.from_disk(root)
    if scene not in camp.scenes:raise ValueError("target not in build")
    out.parent.mkdir(parents=True,exist_ok=True)
    mask=os.umask(0o077)
    try:
        with tempfile.TemporaryDirectory(prefix=".prepare-",dir=out.parent) as tmp:
            folder=Path(tmp)/"private";folder.mkdir();data=folder/"saves";clock=[100_000]
            game=Game(camp,SaveStore(data),root/"assets",clock=lambda:clock[0])
            server=package.LANServer(("127.0.0.1",0),root,game)
            runner=threading.Thread(target=lambda:server.serve_forever(poll_interval=.02),daemon=True);runner.start()
            peers={r:Peer(server.server_port) for r in ROLES};choices={};visited=[]
            def both(path="/api/state"):return {r:p.call(path) for r,p in peers.items()}
            try:
                for r,p in peers.items():
                    p.call("/api/join",{"protocol":1,"role":r,"nick":"QA "+r});p.action("ready",value=True)
                while len(visited)<len(camp.scenes)+1:
                    states=both();sid=(states["denis"].get("scene") or {}).get("id")
                    if not sid:raise ValueError("recipe ended without reaching "+scene)
                    if sid in visited:raise ValueError("cycle in authored route")
                    if any(s["scene"]["id"]!=sid or s["phase"]!="loading" or s["elapsedMs"]!=0 for s in states.values()):
                        raise ValueError("not a two-seat scene entrance")
                    rev=states["denis"]["sceneRev"]
                    if sid==scene:break
                    visited.append(sid)
                    for r,p in peers.items():p.action("loaded",rev=rev)
                    dur=states["denis"]["scene"]["durationMs"];pos=0
                    both(f"/api/state?rev={rev}&playedMs=0")
                    while pos<dur:
                        step=min(1900,dur-pos);pos+=step;clock[0]+=step
                        states=both(f"/api/state?rev={rev}&playedMs={pos}")
                    for _ in range(2):
                        states=both()
                        avail=[(r,s["decision"]) for r,s in states.items()
                               if s["phase"]=="choice" and not s["self"]["submitted"] and s.get("decision")]
                        if not avail:break
                        r,dec=avail[0];key=dec["key"];ids=[o["id"] for o in dec["options"]]
                        want=recipe.get(key,{}).get(r,ids[0])
                        if want not in ids:raise ValueError(f"unavailable choice for {key}/{r}")
                        peers[r].action("choice",rev=rev,key=key,option=want)
                        choices.setdefault(key,{})[r]=want
                else:raise ValueError("scene unreachable")
                loaded=SaveStore(data).load()
                assert loaded["scene"]==scene and loaded["phase"]=="loading" and loaded["elapsedMs"]==0
                assert loaded["world"]["visited"]==visited+[scene]
                assert {k:h["answers"] for k,h in loaded["world"]["history"].items()}==choices
                for role,peer in peers.items():save_auth(folder,role,peer)
                check_reopen(root,data,peers,scene,rev)
                meta={"build":build,"verifiedRuntimeFiles":verified,"scene":scene,"sceneRev":rev,"previousScenes":len(visited),
                      "earnedChoices":len(choices),"priorFilmMs":loaded["metrics"]["cinemaMs"],"recipeSha256":hashlib.sha256(raw).hexdigest(),
                      "retailReopenAtMs":[0,0],"acceptedScenes":0}
                (folder/"checkpoint.json").write_text(json.dumps(meta,indent=2)+"\n",encoding="utf-8")
                os.rename(folder,out)
                return meta
            finally:
                for peer in peers.values():peer.http.close()
                server.shutdown();server.server_close();runner.join(2)
    finally:os.umask(mask)


if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    for k in ("root","recipe","out"):a.add_argument("--"+k,type=Path,required=True)
    a.add_argument("--repo",type=Path,default=PROJECT);a.add_argument("--build",required=True)
    a.add_argument("--scene",required=True);v=a.parse_args()
    print(json.dumps(prepare(v.root,v.repo,v.build,v.scene,v.recipe,v.out),sort_keys=True))
