"""E09.S06 six legal saved handoffs: both entry tickets, distinct cameras and speech.
Uses disposable LAN host slots; checks real HTTP entry and scoped media, not client AV.
"""
import hashlib
from http.client import HTTPConnection
import json
from pathlib import Path
import subprocess
import sys
import threading
import unittest

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT),str(ROOT/'tools/qa'),str(Path(__file__).resolve().parent)]
from checkpoint_preflight import _prefix, prepare
from e09_return_handoff import HEROES,LEGACY_FIELDS,NAMES,PAIRS,VOICES,prologue
from server.campaign import Campaign
from server.main import COOKIE, LANServer

SCENE='E09.S06'
RECIPE={('denis','timur'):'h1',('denis','asya'):'h2',('denis','lida'):'h3',
        ('vera','timur'):'returnvt',('vera','asya'):'returnva',('vera','lida'):'d'}
BASE={'timur':'h1','asya':'h2','lida':'h3'}

def read(path):return json.loads(Path(path).read_bytes())
def route(name):
    for directory in (ROOT/'story/tests/routes',ROOT/'tools/qa/scene_recipes'):
        f=directory/(name+'.json')
        if f.is_file():return read(f)
    raise FileNotFoundError(name)

def mirrored(kind):
    updated=route(BASE[kind]);updated['E09.C01']={'denis':'D2','vera':'V2'}
    updated['E09.C02']={'denis':'READ','vera':'S1'}
    updated['E09.C03']={'denis':'CREW','vera':'HELP' if kind=='asya' else 'LISTEN'}
    updated['E09.C04']={'denis':'MOVE','vera':'RETURN'}
    return updated

class Handoffs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c=Campaign.from_disk(ROOT)
        cls.initial=prologue(ROOT)

    def test_recipes_reachable_in_both_editions(self):
        for kind in ('timur','asya'):
            self.assertEqual(route(RECIPE['vera',kind]),mirrored(kind))
        for extended in (False,True):
            for name in NAMES:
                for seat,variant,n in PAIRS[name]:
                    with self.subTest(extended=extended,seat=seat,successor=name):
                        w,_,_=_prefix(self.c,route(RECIPE[seat,name]),SCENE,extended_cut=extended)
                        self.assertEqual(w['flags']['handoff.seat'],seat)
                        self.assertEqual(w['status'][seat],'dead')
                        self.assertEqual(w['actors'][seat],name)
                        self.assertEqual(w['flags']['lead.result'],'loss')
                        cams=[];states=[];packed_voices=[]
                        for view,num in zip(HEROES,(n,n+1)):
                            dto=self.c.project(SCENE,view,w,{},lambda p:p)
                            self.assertEqual(dto['durationMs'],32000)
                            self.assertEqual([(x['atMs'],x['durationMs']) for x in dto['shots']],[(0,10000),(10000,22000)])
                            shot=dto['shots'][-1]; g=shot['visual']
                            self.assertEqual((shot['variant'],shot['id']),(variant,f'{SCENE}.P{num:02}'))
                            self.assertTrue(g['modelUrl'].endswith('/e09_printworks_return.glb'))
                            self.assertTrue(g['dressing']['modelUrl'].endswith(f'/e09_return_handoff_{seat[0]}_{name}.glb'))
                            self.assertNotIn('portraits',g)
                            self.assertFalse(any(a['role'] in (seat,) for a in g['cast']))
                            cue=dto['cues'][-1];code=VOICES[name][HEROES.index(seat)]
                            if view==seat:
                                self.assertEqual((cue['lineId'],cue['speaker'],cue['atMs'],cue['bus']),(f'E09.L{code}',name,21500,'radio'))
                            else:
                                self.assertEqual(cue['lineId'],'E09.L144' if seat=='denis' else 'E09.L145')
                                self.assertFalse(any(c['atMs']==21500 for c in dto['cues']))
                            self.assertLessEqual(cue['atMs']+cue['durationMs'],32000)
                            self.assertFalse(any(not c.get('archive') and c.get('speaker')==seat for c in dto['cues']))
                            self.assertTrue(cue['text'] and all(s['atMs']<s['endMs']<=cue['durationMs'] for s in cue['segments']))
                            clip=read(ROOT/g['clipUrl']);self.assertEqual(clip['duration'],22)
                            self.assertEqual(set(clip['actors']),{p['role'] for p in g['cast']})
                            self.assertIn(name,clip['actors']);self.assertNotIn(seat,clip['actors'])
                            self.assertEqual(set(g),{'type','shotId','role','set','setup','variant','cameraId','modelUrl','dressing','clipUrl','cast'})
                            cams.append(clip.pop('camera')); states.append(clip); packed_voices.append(cue)
                            for p in LEGACY_FIELDS:
                                prior=self.initial[view]['props'][p]['transform'][-1][1:]
                                self.assertEqual(clip['props'][p]['transform'],[[0,*prior],[22,*prior]])
                            for r in clip['actors']:
                                if r not in self.initial[view]['actors']:continue
                                old=self.initial[view]['actors'][r]
                                self.assertEqual(clip['actors'][r]['root'][0][1:],old['root'][-1][1:])
                                for side,v in clip['actors'][r]['feet'].items():
                                    self.assertEqual(v[0][1:],old['feet'][side][-1][1:])
                            if view==seat:self.assertEqual(clip['props']['handoff_signal']['visible'][2],[11.53,1.0])
                            else:self.assertEqual(clip['props']['handoff_signal']['visible'],[[0,0],[22,0]])
                            clip['props'].pop('handoff_signal')
                        self.assertNotEqual(cams[0],cams[1]);self.assertEqual(states[0],states[1])
                        self.assertNotEqual(packed_voices[0]['lineId'],packed_voices[1]['lineId'])

    def test_disposable_lan_entry_and_each_role_media(self):
        for (seat,name),fixture in RECIPE.items():
            with self.subTest(fixture=fixture),prepare(ROOT,SCENE,fixture) as q:
                with LANServer(('127.0.0.1',0),ROOT,q.game) as server:
                    runner=threading.Thread(target=server.serve_forever,args=(.015,),daemon=True);runner.start()
                    def get(role,url,byte_range=None):
                        h={'Cookie':f'{COOKIE}={q.credential_for(role)}','Connection':'close'}
                        if byte_range:h['Range']=byte_range
                        with_http=HTTPConnection('127.0.0.1',server.server_port,timeout=5)
                        try:
                            with_http.request('GET',url,headers=h);reply=with_http.getresponse()
                            return reply.status,reply.read()
                        finally:with_http.close()
                    try:
                        bodies={}
                        for view in HEROES:
                            st,b=get(view,'/');self.assertEqual(st,200);self.assertIn(b'id="stage"',b)
                            st,b=get(view,'/api/state?fresh=1');self.assertEqual(st,200)
                            world=json.loads(b);self.assertEqual((world['self']['role'],world['scene']['id'],world['elapsedMs']),(view,SCENE,0))
                            bodies[view]=world['scene']
                        for view in HEROES:
                            mate=next(x for x in HEROES if x!=view); s=bodies[view]
                            sh=s['shots'][-1]['visual'];cue=s['cues'][-1]
                            link=sh['clipUrl'];st,b=get(view,link)
                            self.assertEqual(st,200);self.assertEqual(json.loads(b)['duration'],22)
                            self.assertNotEqual(link,bodies[mate]['shots'][-1]['visual']['clipUrl'])
                            self.assertIn(get(mate,link)[0],(403,404))
                            self.assertEqual(get(view,sh['dressing']['modelUrl'],'bytes=0-3'),(206,b'glTF'))
                            st,a=get(view,cue['url']);self.assertEqual(st,200)
                            asset=self.c.audio[cue['lineId']]
                            self.assertEqual(hashlib.sha256(a).hexdigest(),asset['sha256'])
                            self.assertIn(get(mate,cue['url'])[0],(403,404))
                    finally:server.shutdown();runner.join(timeout=3)

    def test_exact_recorded_voice_files_decode(self):
        for kind in NAMES:
            for n in VOICES[kind]:
                code=f'E09.L{n}'; a=self.c.audio[code];p=ROOT/a['url'].lstrip('/')
                b=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',str(p),'-f','s16le','-ac','1','-ar','24000','-'])
                self.assertGreater(len(b),24000)
                self.assertLessEqual(abs(len(b)/48-a['durationMs']),1.1)
                self.assertNotEqual(set(b),{0})

if __name__=='__main__':unittest.main()
