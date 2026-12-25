"""Measure two production clients' actual compositor-confirmed story cursors.

Tiny generated canvas/tone fixture, not authored WebGL performance or a VPN.
Both isolated Chromium processes run on the SAME host (comparable monotonic
epochs for *measurement* only). The game never uses that assumption. No
instrumentation advances the film, fakes frames, seeks or answers a decision.
"""
import argparse, bisect, json, math, os, time
from playwright.sync_api import sync_playwright
from player_browser import host

PROBE = """(() => {
 const mode=MODE, seat=SEAT, slow=seat===1, R=window.__measure={rows:[],holds:0,drops:0,rounds:0};
 let activeStart=null, i=0;
 const read=()=>{const h=globalThis.p52PollHealth?.().display;if(!h||!Number.isFinite(h.ack)||!h.rev)return;
   const v=globalThis.__qaScreen, s=v?.s;const now=performance.now(); if(activeStart===null&&h.phase==='playing'&&h.ack>0)activeStart=now;
   R.rows.push([Math.round(performance.timeOrigin+now),h.ack,h.rev,(s?.phase==='playing'&&!s.paused&&!s.endBarrier&&v.prepared&&!v.localError&&(!v.gate.id||v.gate.queued)&&!h.offline&&!h.hidden&&!h.stalled&&!h.needsLoad&&!h.recovery&&(!h.hold||h.hold==='none'))?1:0,
      h.offline?1:0,h.recovery?1:0,h.phase==='choice'?1:0]);
 };
 const observe=()=>{read();requestAnimationFrame(observe)};requestAnimationFrame(observe);
 const real=window.fetch, nap=ms=>ms?new Promise(r=>setTimeout(r,ms)):Promise.resolve();
 window.fetch=async(...args)=>{
  const path = new URL(String(args[0]),location.href).pathname;
  if(!path.startsWith('/api/'))return real(...args);
  const a=args[1]?.body&&JSON.parse(args[1].body);
  if(a?.type==='hold'&&a.reason==='drift'&&a.value)R.holds++;
  const k=i++%6,dt=activeStart===null?-1:performance.now()-activeStart;
  if(slow&&mode==='outage'&&path==='/api/state'&&dt>=4200&&dt<7400){R.drops++;await nap(30);throw TypeError('simulated unavailable link');}
  if(mode==='slow'&&slow)window.__qaSubmitInterval=80;
  const delay=mode!=='clean';
  const up=!delay?0:(slow&&mode==='long'?[310,290,210,270,120,350][k]:slow?[28,120,54,170,42,66][k]:[6,15,5,20,7,9][k]);
  const down=!delay?0:(slow&&mode==='long'?[110,220,330,160,340,100][k]:slow?[175,38,120,45,95,85][k]:[9,15,18,8,7,12][k]);
  await nap(up);if(args[1]?.signal?.aborted)throw new DOMException('Aborted','AbortError');
  const r=await real(...args);await nap(down);if(args[1]?.signal?.aborted)throw new DOMException('Aborted','AbortError');
  R.rounds++;return r;
 };
})();"""
def quantiles(xs):
    if not xs: return {'n':0}
    s=sorted(xs); at=lambda p:s[min(len(s)-1,math.ceil(p*len(s))-1)]
    return dict(n=len(s),p50=at(.5),p95=at(.95),maximum=s[-1])
def measure(rows):
    a,b=rows; keys=([x[0] for x in a],[x[0] for x in b])
    start=max(a[0][0],b[0][0]);end=min(a[-1][0],b[-1][0])
    active=[];held=[];all_skew=[];paired=[];after=[];missed=0;mismatch=0;worst=None
    lastout=max((x[0] for x in a+b if x[4] or x[5]),default=None)
    for t in range(int(start),int(end)+1,50):
        left=a[bisect.bisect_right(keys[0],t)-1];right=b[bisect.bisect_right(keys[1],t)-1]
        if max(t-left[0],t-right[0])>50:missed+=1;continue
        if left[2]!=right[2]:mismatch+=1;continue
        if left[6] or right[6]:continue
        skew=abs(left[1]-right[1]);all_skew.append(skew);paired.append(abs(left[0]-right[0]))
        if left[3] and right[3]:
            active.append(skew)
            if worst is None or skew>worst[0]:worst=[skew,left[1],right[1]]
            if lastout is not None and t>=lastout+1500:after.append(skew)
        else:held.append(skew)
    return dict(active=quantiles(active),held=quantiles(held),overall=quantiles(all_skew),
                afterRecovery=quantiles(after),observationOffsetMs=quantiles(paired),
                staleGridPoints=missed,crossRevision=mismatch,worstActive=worst)
def run(mode):
    with host(early_shared=True) as (origin,g),sync_playwright() as pw:
        launch={'headless':True,'args':['--disable-dev-shm-usage']}
        if os.getenv('P52_BROWSER'):launch['executable_path']=os.environ['P52_BROWSER']
        with g.lock:
            first=g.c.scenes[g.c.start];first['durationMs']=16000
            for shot in first['shots']:shot['durationMs']=first['durationMs']
        # Software low-output mode presents real frames at <=12.5 Hz for one
        # seat. It doesn't delay its HTTP thread or invent a rAF witness.
        stage=g.media.root/'visual'/'stage.mjs'
        src=stage.read_text();stage.write_text(src.replace('let desc={}','let desc={},last=-10000').replace('draw(t,pose){','draw(t,pose){const now=performance.now();if(!pose.finalFrame&&!pose.paused&&now-last<(globalThis.__qaSubmitInterval||0)) return false; last=now;'))
        browsers=[];pages=[];errors=[]
        try:
            for i in range(2):
                b=pw.chromium.launch(**launch);browsers.append(b)
                p=b.new_page(viewport={'width':640,'height':360});pages.append(p)
                p.add_init_script(script=PROBE.replace('MODE',json.dumps(mode)).replace('SEAT',str(i)))
                p.on('pageerror',lambda e: errors.append(str(e)))
                p.goto(origin);p.evaluate("""async()=>{const {Screen}=await import('/core/screen.mjs');const accept=Screen.prototype.accept;Screen.prototype.accept=function(...args){window.__qaScreen=this;return accept.apply(this,args)}}""");p.locator('#nick').fill(f'QA {i}');p.locator('.seat').nth(i).click();p.locator('#join').click()
            deadline=time.monotonic()+44
            while time.monotonic()<deadline and not all(p.locator('#choice-sheet').is_visible() for p in pages):pages[0].wait_for_timeout(120)
            data=[p.evaluate('window.__measure') for p in pages]
            finished=[p.locator('#choice-sheet').is_visible() for p in pages]
            r=measure([d['rows'] for d in data]) if all(d['rows'] for d in data) else {}
            out=dict(mode=mode,bothAtDecision=all(finished),pageErrors=errors,driftHolds=[d['holds'] for d in data],
                     droppedReads=[d['drops'] for d in data],**r)
            print(json.dumps(out),flush=True)
            return out
        finally:
            for b in browsers:b.close()
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('modes',nargs='*',default=['clean','jitter','slow','outage','long']);a=ap.parse_args()
    for mode in a.modes:
        if mode not in ('clean','jitter','slow','outage','long'):ap.error('unknown mode')
        result=run(mode)
        assert result['bothAtDecision'] and not result['pageErrors'], result
