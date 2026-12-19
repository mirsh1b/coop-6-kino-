"""Measure full versus receipt-based state at the real opening; local transport only."""
import argparse
import http.client
import json
import statistics
import sys
import tempfile
import threading
import time
from pathlib import Path
from http.cookies import SimpleCookie
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from server.campaign import Campaign
from server.game import Game
from server.main import LANServer
from server.store import SaveStore


def run(root,rounds):
    with tempfile.TemporaryDirectory(prefix="p52-bytes-") as tmp:
        fixed=lambda:20000
        game=Game(Campaign.from_disk(root),SaveStore(Path(tmp)),root/"assets",fixed,fixed)
        with LANServer(("127.0.0.1",0),root,game) as host:
            thread=threading.Thread(target=lambda:host.serve_forever(.01),daemon=True);thread.start()
            base="http://127.0.0.1:"+str(host.server_port)
            seats=("denis","vera")
            peers={r:http.client.HTTPConnection("127.0.0.1",host.server_port,timeout=5) for r in seats}
            ids={r:"" for r in seats};tags={}
            def ask(role,path,body=None):
                hd={"Cookie":ids[role],"Origin":base,"Content-Type":"application/json"}
                t=time.perf_counter_ns()
                peers[role].request("GET" if body is None else "POST",path,headers=hd,
                                    body=None if body is None else json.dumps(body).encode())
                reply=peers[role].getresponse();raw=reply.read();ms=(time.perf_counter_ns()-t)/1e6
                assert reply.status==200,reply.status
                if header:=reply.getheader("Set-Cookie"):
                    c=SimpleCookie();c.load(header);ids[role]="; ".join(k+"="+v.value for k,v in c.items())
                return json.loads(raw),len(raw),ms
            samples={mode:[] for mode in ("full","receipt")}
            try:
                for r in seats:ask(r,"/api/join",{"role":r,"nick":"QA","protocol":1})
                for r in seats:ask(r,"/api/action",{"type":"ready","value":True})
                for r in seats:
                    st,_,_=ask(r,"/api/state");tags[r]=st["sceneTag"]
                    ask(r,"/api/action",{"type":"loaded","rev":st["sceneRev"]})
                for i in range(rounds+10):
                    modes=("full","receipt") if i%2==0 else ("receipt","full")
                    for mode in modes:
                        for r in seats:
                            path="/api/state" + ("?seen="+tags[r] if mode=="receipt" else "")
                            data,size,delay=ask(r,path)
                            assert data["phase"]=="playing" and bool(data.get("sceneUnchanged"))==(mode=="receipt")
                            if i>=10:samples[mode].append((size,delay))
                out={}
                for kind,values in samples.items():
                    sizes,ms=zip(*values)
                    out[kind]={"packets":len(sizes),"bytes":sum(sizes),"avgBodyBytes":round(sum(sizes)/len(sizes),1),
                               "medianLocalMs":round(statistics.median(ms),3),"p95LocalMs":round(statistics.quantiles(ms,n=20)[18],3)}
                out["byteReductionPct"]=round((1-out["receipt"]["bytes"]/out["full"]["bytes"])*100,1)
                return out
            finally:
                for peer in peers.values():peer.close()
                host.shutdown();thread.join(2)
if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--root",type=Path,default=ROOT)
    ap.add_argument("--rounds",type=int,default=90);args=ap.parse_args()
    if not 2<=args.rounds<=5000:ap.error("rounds outside 2..5000")
    print(json.dumps(run(args.root.resolve(),args.rounds),sort_keys=True))
