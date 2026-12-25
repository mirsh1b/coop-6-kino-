"""Two independent Chromium sessions through real LAN HTTP + game logic.

This test uses the generated, explicitly synthetic structural fixture, synthesizes
one short tone, and never opens a campaign save or production cut. It verifies
player integration, NOT cinematic quality or intelligibility of spoken lines.
"""
import contextlib, json, math, os, pathlib, shutil, struct, sys, tempfile, threading, time, wave
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0,str(ROOT))
from server.game import Game
from server.main import LANServer
from server.campaign import Campaign
from server.store import SaveStore

STAGE='''export async function createStage(canvas){const ctx=canvas.getContext('2d');let desc={};return {preload:async()=>{},prepare:async d=>{desc=d},draw(t,pose){canvas.dataset.qaRole=desc.role;canvas.dataset.qaShot=desc.shotId;canvas.dataset.qaTime=String(Math.round(t));ctx.fillStyle=desc.role==='denis'?'#34553d':'#3e455d';ctx.fillRect(0,0,canvas.width,canvas.height);ctx.fillStyle='white';ctx.fillRect(t/30,15,12,8);return true;},dispose(){}};}'''

@contextlib.contextmanager
def host(ordered=False,early_shared=False,include_server=False,duration_ms=6000):
    with tempfile.TemporaryDirectory(prefix='p52-client-') as name:
        d=pathlib.Path(name);shutil.copytree(ROOT/'client',d/'client');a=d/'assets';(a/'visual').mkdir(parents=True);(a/'audio').mkdir();(a/'visual'/'stage.mjs').write_text(STAGE)
        tone=a/'audio'/'fixture.wav';rate=16000
        with wave.open(str(tone),'wb') as out:
            out.setparams((1,2,rate,0,'NONE','not compressed'));out.writeframes(b''.join(struct.pack('<h',int(2000*math.sin(2*math.pi*220*i/rate))) for i in range(rate)))
        fixture=json.loads((ROOT/'shared'/'example.json').read_text());first=fixture['scenes'][fixture['start']];first['durationMs']=duration_ms
        for sh in first['shots']: sh['durationMs']=duration_ms
        first['cues'][0]['atMs']=350 if early_shared else 1400
        if early_shared:first['cues'][0]['visibility']='both'
        if ordered:
            first['durationMs']=1600
            for sh in first['shots']:
                sh['durationMs']=1600;sh['frame']='archive';sh['insert']={'kind':'archive','title':'Запись','lines':['Сохранённое наблюдение.']}
            first['cues']=[];first['decision']['order']='denisFirst'
            for opt in first['decision']['denis']['options']:opt['relay']={'lineId':'TEST.L01'}
        cat={'TEST.L01':{'url':'assets/audio/fixture.wav','durationMs':1000,'speaker':'qa','text':'Проверка канала.','bus':'radio'}}
        game=Game(Campaign(fixture,cat),SaveStore(d/'save'),a)
        server=LANServer(('127.0.0.1',0),d,game);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        pair=(f'http://127.0.0.1:{server.server_port}/',game)
        try:yield (*pair,server) if include_server else pair
        finally:server.shutdown();server.server_close();thread.join()

def run():
    with host() as (url,game),sync_playwright() as pw:
        kwargs={'headless':True,'args':['--disable-dev-shm-usage','--enable-unsafe-swiftshader']}
        if os.getenv('P52_BROWSER'):kwargs['executable_path']=os.environ['P52_BROWSER']
        browsers=[pw.chromium.launch(**kwargs) for _ in range(2)]
        try:
            pages=[];errors=[];states=[[],[]];assets=[[],[]]
            for i,b in enumerate(browsers):
                c=b.new_context(viewport={'width':1280,'height':720});p=c.new_page();p.set_default_timeout(12000);p.on('pageerror',lambda e: errors.append(str(e)));p.goto(url)
                p.wait_for_selector('#link-status[data-online=true]');p.locator('#nick').fill('QA '+str(i+1));p.locator('.seat').nth(i).click();
                p.on('response',lambda r,i=i: assets[i].append(r.status) if '/media/' in r.url else None)
                p.locator('#join').click();pages.append(p)
            p,q=pages
            for i,x in enumerate(pages):
                x.wait_for_selector('#stage[data-qa-time]');deadline=time.monotonic()+9
                while int(x.locator('#stage').get_attribute('data-qa-time') or '0')<50 and time.monotonic()<deadline: x.wait_for_timeout(30)
                assert int(x.locator('#stage').get_attribute('data-qa-time'))>=50
                assert x.locator('#stage').get_attribute('data-qa-role')==('denis','vera')[i]
            p.locator('#pause').focus();p.locator('#pause').click();q.wait_for_selector('#hold-title:text("Общая пауза")');pos=int(q.locator('#stage').get_attribute('data-qa-time'));q.wait_for_timeout(330);assert abs(int(q.locator('#stage').get_attribute('data-qa-time'))-pos)<=1
            p.locator('#hold-button').click();p.wait_for_selector('#subtitles:visible');assert 'Проверка канала.' in p.locator('#subtitles').inner_text();assert q.locator('#subtitles').is_hidden();assert assets[0] and not assets[1],assets
            for x in pages:x.wait_for_selector('#choice-sheet:visible');assert x.locator('#confirm').is_disabled()
            p.locator('#answers button').nth(1).click();p.locator('#confirm').click();p.wait_for_selector('#choice-wait:visible');assert 'напарника' in p.locator('#choice-wait').inner_text();assert 'Второй' not in p.locator('#choice-wait').inner_text()
            q.reload();q.wait_for_selector('#hold-button:visible');q.locator('#hold-button').click();q.wait_for_selector('#choice-sheet:visible');q.locator('#answers button').first.click();q.locator('#confirm').click();
            for x in pages: x.wait_for_selector('#hold-title:text("Конец сеанса")')
            assert len(game.s['world']['history'])==1 and not game.s['world']['flags']['testMatched']; assert not errors,errors
            print('PASS 2 Chromium processes: join, role-filtered moving picture and audio request, gesture, own subtitles, exact shared pause, private confirm, refresh/unlock/resume, both outcomes committed once, shared end. Synthetic fixture, not cutscene acceptance.')
        finally:
            for b in browsers:b.close()
if __name__=='__main__':run()
