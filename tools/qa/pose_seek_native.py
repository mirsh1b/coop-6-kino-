"""Cross-layer E02.S03 High seek regression with both ordinary role grants.

Run: python tools/qa/pose_seek_native.py --chromium /path/to/chrome [--software]
Requires Playwright; this diagnostic compares pixels, not artistic AV acceptance.
It never prints or writes credentials, tickets, private text or screenshot content.
"""
import argparse, sys, threading
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from checkpoint_preflight import prepare
from server.main import LANServer,COOKIE

def verify(browser_path, software=False):
    from playwright.sync_api import sync_playwright
    with prepare(ROOT,'E02.S03','a') as ready, LANServer(('127.0.0.1',0),ROOT,ready.game) as s:
        worker=threading.Thread(target=s.serve_forever,daemon=True);worker.start()
        origin='http://127.0.0.1:'+str(s.server_port)
        try:
            with sync_playwright() as p:
                args=['--disable-dev-shm-usage']
                if software:args+=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']
                browser=p.chromium.launch(executable_path=browser_path,args=args)
                for role,plan in (('denis','P01'),('vera','P02')):
                    ctx=browser.new_context(viewport={'width':800,'height':450})
                    ctx.add_cookies([dict(name=COOKIE,value=ready.credential_for(role),url=origin,httpOnly=True,sameSite='Strict')])
                    page=ctx.new_page();page.route('**/pose-proof',lambda route:route.fulfill(content_type='text/html',body='<html></html>'));page.goto(origin+'/pose-proof')
                    page.set_content('<canvas id="frame" width="800" height="450" style="width:800px;height:450px"></canvas>')
                    result=page.evaluate("""async ([role,plan])=>{
                      const s=await(await fetch('/api/state?fresh=1')).json();if(s.self.role!==role)throw Error('wrong seat');
                      const shot=s.scene.shots.find(x=>x.id==='E02.S03.'+plan);const stage=await(await import('/assets/visual/stage.mjs')).createStage(frame);
                      try{await stage.prepare(shot.visual);const pics=[];for(const t of [1313,16900,16900]){
                        if(!stage.draw(t,{sceneTimeMs:t,finalFrame:true}))throw Error('not drawn');
                        pics.push(frame.toDataURL());await new Promise(r=>requestAnimationFrame(r));}
                        return {changed:pics[0]!==pics[1],stable:pics[1]===pics[2],quality:frame.dataset.stageQuality,backend:frame.dataset.stageBackend};
                      }finally{stage.dispose();}}""",[role,plan])
                    print(role, result)
                    if result['quality']!='high' or not result['changed'] or not result['stable']:raise AssertionError('stale or empty first submitted pose')
                    ctx.close()
                browser.close()
        finally:s.shutdown();worker.join(2)

if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__);args.add_argument('--chromium',required=True);args.add_argument('--software',action='store_true');opt=args.parse_args();verify(opt.chromium,opt.software)
