"""Repeatable loopback transport timing; not a visual, FPS or VPN benchmark."""
import argparse
import http.client
import json
import statistics
import sys
import tempfile
import threading
import time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from server.campaign import Campaign
from server.game import Game
from server.main import LANServer,Handler
from server.store import SaveStore


def measure(n, iterations=30):
    with tempfile.TemporaryDirectory() as d:
        game=Game(Campaign.from_disk(ROOT),SaveStore(Path(d)),ROOT/"assets")
        class SocketOption(Handler):
            disable_nagle_algorithm=n
        server=LANServer(("127.0.0.1",0),ROOT,game)
        server.RequestHandlerClass=SocketOption
        t=threading.Thread(target=lambda:server.serve_forever(poll_interval=.02),daemon=True);t.start()
        connection=http.client.HTTPConnection(*server.server_address,timeout=5);elapsed=[]
        try:
            for i in range(iterations+1):
                begin=time.perf_counter();connection.request("GET","/api/lobby")
                response=connection.getresponse();response.read();assert response.status==200
                if i:elapsed.append((time.perf_counter()-begin)*1000)
        finally:
            connection.close();server.shutdown();server.server_close();t.join()
        return {"tcpNoDelay":n,"samples":len(elapsed),"medianMs":round(statistics.median(elapsed),2),
                "p95Ms":round(sorted(elapsed)[min(len(elapsed)-1,int(.95*len(elapsed)))],2),
                "maxMs":round(max(elapsed),2)}


if __name__=="__main__":
    print(json.dumps([measure(False),measure(True)]))
