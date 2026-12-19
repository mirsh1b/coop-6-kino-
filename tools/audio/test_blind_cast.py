"""QA harness correctness only. Synthetic calibration tones, no listener, no real audition responses."""
from __future__ import annotations
import argparse, csv, functools, hashlib, http.server, json, os, re, subprocess, tempfile, threading, urllib.request, urllib.error
from pathlib import Path
from blind_cast import prepare, score


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass


def fixture(d):
    a=d/'audio';(a/'casting/takes').mkdir(parents=True)
    voices={'fixture_alto':'fake:a','fixture_bass':'fake:b'};manifest={}
    for i,(k,v) in enumerate(voices.items()):
        wav=a/'casting/takes'/f'{i}.ogg'
        subprocess.run(['ffmpeg','-hide_banner','-nostdin','-loglevel','error','-f','lavfi','-i',f'sine=frequency={330+220*i}:sample_rate=24000:duration=0.72','-c:a','libvorbis','-q:a','3',str(wav)],check=True)
        sections=[{'take':s,'atMs':n*240,'endMs':n*240+190} for n,s in enumerate(['direct','comic','pressure'])]
        manifest[k]={'voiceId':v,'file':wav.name,'sections':sections,'sha256':hashlib.sha256(wav.read_bytes()).hexdigest()}
    (a/'voices.json').write_text(json.dumps(voices));(a/'casting/manifest.json').write_text(json.dumps(manifest))


def run(chrome):
    from playwright.sync_api import sync_playwright
    with tempfile.TemporaryDirectory(prefix='p52-tone-ui-test-') as name:
        d=Path(name);fixture(d/'fixture');b=d/'fixture-bundle';assert prepare(d/'fixture',b,7)==6
        page=(b/'public/index.html').read_text();assert 'fixture_alto' not in page and 'fixture_bass' not in page and 'private-key' not in page
        aliases=list((b/'public/sounds').glob('*.ogg'));assert len(aliases)==18 and all(re.fullmatch(r'[0-9a-f]{18}\.ogg',p.name) for p in aliases)
        h=functools.partial(Quiet,directory=b/'public');server=http.server.ThreadingHTTPServer(('127.0.0.1',0),h);threading.Thread(target=server.serve_forever,daemon=True).start();url=f'http://127.0.0.1:{server.server_port}/'
        try:
            try: urllib.request.urlopen(url+'private-key.json')
            except urllib.error.HTTPError as e: assert e.code==404
            else: raise AssertionError('answer key served to participant')
            with sync_playwright() as pw:
                br=pw.chromium.launch(headless=True,executable_path=chrome,args=['--disable-dev-shm-usage']);pg=br.new_page();err=[];pg.on('pageerror',lambda exc:err.append(str(exc)));pg.goto(url)
                for n in range(6):
                    assert f'{n+1} из 6' in pg.locator('#pos').inner_text();assert pg.locator('#ga').is_disabled()
                    pg.keyboard.press('a');assert f'{n+1} из 6' in pg.locator('#pos').inner_text()
                    for i,k in enumerate(['a','b','x']):
                        pg.locator('#'+k).click();pg.wait_for_function('which => heard.has(which)',arg=k)
                        assert pg.locator('#ga').is_disabled() == (i<2)
                    pg.locator('#ga').click()
                    if n==0:pg.reload()
                assert pg.locator('#save').is_visible()
                with pg.expect_download() as save:pg.locator('#save').click()
                result=d/'fixture-responses.json';save.value.save_as(result);assert len(json.loads(result.read_text())['answers'])==6
                assert not err,err;assert score(b,result)['of']==6
                raw=json.loads(result.read_text());raw['answers'].pop();result.write_text(json.dumps(raw))
                try:score(b,result)
                except AssertionError:pass
                else:raise AssertionError('incomplete test passed')
                br.close()
        finally:server.shutdown();server.server_close()
    print('PASS: 6 temporary tone-fixture trials; role-free aliases, no answer key exposed, 18 actual browser decodes/end events, answer gating, reload, download, incomplete rejection. No listener or real judgments.')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--chromium',required=True);run(a.parse_args().chromium)
