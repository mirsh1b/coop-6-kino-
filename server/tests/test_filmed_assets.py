"""Role-scoped still surface and selected performance contracts, not rendered QA."""
import json
from pathlib import Path
import tempfile
import unittest
from server.campaign import Campaign
from server.media import MediaAccess
from server.rules import StoryError,initial_world

ROOT=Path(__file__).resolve().parents[2]

class FilmedAssets(unittest.TestCase):
    def setUp(self):
        story=json.loads((ROOT/'shared/example.json').read_text());self.sid=story['start']
        sc=story['scenes'][self.sid];self.shot=dict(sc['shots'][0],visibility='both',variant='Nsafe/Tpre')
        sc['shots']=[self.shot];self.art={'set':'valid','model':'assets/visual/base.glb','cast':[],
            'clip':'assets/visual/clips/base.json','portraits':[{'visibility':'both','node':'fallback','photo':'assets/visual/portraits/g07.webp'}],
            'performances':{'Nsafe/Tpre':{'clip':'assets/visual/clips/a.json','model':'assets/visual/unrelated.glb',
                'portraits':[{'visibility':'denis','ownerCharacter':'denis','node':'screen_face','photo':'assets/visual/portraits/g01.webp'},
                             {'visibility':'vera','node':'reverse_paper','photo':'assets/visual/portraits/g02.webp'}]},
                'Nloss/Tpre':{'clip':'assets/visual/clips/b.json','portraits':[{'visibility':'both','node':'note','photo':'assets/visual/portraits/g03.webp'}]}}}
        self.c=Campaign(story,visual={'schema':1,'shots':{self.shot['id']:self.art}});self.w=initial_world()
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        for f in ('visual/base.glb','visual/unrelated.glb','visual/clips/base.json','visual/clips/a.json','visual/clips/b.json',
                  'visual/portraits/g01.webp','visual/portraits/g02.webp','visual/portraits/g03.webp','visual/portraits/g07.webp'):
            path=self.root/f;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(b'host asset fixture')
        self.m=MediaAccess(self.root)
    def vis(self,role):
        self.m.begin(role,(self.shot['variant'],self.w['actors'][role]))
        return self.c.project(self.sid,role,self.w,{},lambda p:self.m.issue(role,p),lambda p:self.m.cache_key(role,p))['shots'][0].get('visual')
    def target(self,r,url):return self.m.resolve(r,url.rsplit('/',1)[-1])
    def test_real_http_resolves_only_this_set_cast_clip_and_still(self):
        import threading
        from server.game import Game
        from server.main import LANServer
        from server.store import SaveStore
        try:from .test_http import Client
        except ImportError:from test_http import Client
        actors={"denis":"tech-left","vera":"tech-right"}
        self.art["cast"]=[{"role":actor,"model":"assets/visual/"+actor+".glb","visibility":seat} for seat,actor in actors.items()]
        # A performance is NOT capable of changing the common model or cast.
        self.art["performances"]["Nsafe/Tpre"]["cast"]=[{"role":"hidden-other","model":"assets/visual/unrelated.glb"}]
        for name in ("base.glb","tech-left.glb","tech-right.glb","clips/a.json","portraits/g01.webp","portraits/g02.webp"):
            (self.root/"visual"/name).write_bytes(("fixture:"+name).encode())
        game=Game(self.c,SaveStore(self.root/"saves"),self.root,clock=lambda:1000,wall=lambda:1000)
        server=LANServer(("127.0.0.1",0),self.root,game);thread=threading.Thread(target=lambda:server.serve_forever(poll_interval=.01),daemon=True);thread.start()
        peers={r:Client(f"http://127.0.0.1:{server.server_port}") for r in actors}
        try:
            for r,peer in peers.items():
                peer.post("/api/join",protocol=1,role=r,nick=r);peer.post("/api/action",type="ready",value=True)
            for seat,other,face in (("denis","vera","g01.webp"),("vera","denis","g02.webp")):
                peer=peers[seat];vis=peer.call("/api/state")[1]["scene"]["shots"][0]["visual"]
                self.assertEqual([q["role"] for q in vis["cast"]],[actors[seat]])
                urls={vis["modelUrl"]:"base.glb",vis["cast"][0]["modelUrl"]:actors[seat]+".glb",
                      vis["clipUrl"]:"clips/a.json",vis["portraits"][0]["photoUrl"]:"portraits/"+face}
                self.assertEqual(len(urls),4)
                for url,marker in urls.items():
                    status,received,_=peer.call(url,raw=True)
                    self.assertEqual((status,received),(200,("fixture:"+marker).encode()))
                    self.assertEqual(peers[other].call(url,raw=True)[0],404)
                self.assertNotIn("hidden-other",json.dumps(vis))
        finally:server.shutdown();server.server_close();thread.join(2)

    def test_performance_cannot_emit_an_audio_or_unrelated_json_as_motion(self):
        current=self.art["performances"]["Nsafe/Tpre"]
        for path in ("assets/audio/line.ogg","assets/visual/else.json","assets/visual/clips/sub/01.json"):
            current["clip"]=path
            with self.assertRaises(StoryError):self.vis("denis")
    def test_selected_branch_and_each_roles_still_only(self):
        a,b=self.vis('denis'),self.vis('vera')
        for seat,view,other,name in [('denis',a,'vera','g01.webp'),('vera',b,'denis','g02.webp')]:
            self.assertEqual(self.target(seat,view['modelUrl']).name,'base.glb')
            self.assertEqual(self.target(seat,view['clipUrl']).name,'a.json')
            self.assertEqual(len(view['portraits']),1);photo=view['portraits'][0]
            self.assertEqual(set(photo),{'node','photoUrl','photoKey'})
            self.assertEqual(self.target(seat,photo['photoUrl']).name,name)
            self.assertIsNone(self.target(other,photo['photoUrl']));self.assertIsNone(self.target(seat,photo['photoKey']))
            raw=json.dumps(view);self.assertNotIn('g03.webp',raw);self.assertNotIn('performances',raw);self.assertNotIn('assets/visual',raw)
        self.w['actors']['denis']='lida';self.assertNotIn('portraits',self.vis('denis'))
    def test_unknown_exact_key_optional_base_or_no_visual_never_other_performance(self):
        self.shot['variant']='Nsafe/T';self.assertEqual(self.target('denis',self.vis('denis')['clipUrl']).name,'base.json')
        self.art['variantOnly']=True;self.assertIsNone(self.vis('denis'))
        self.shot['variant']='Nloss/Tpre';vis=self.vis('vera')
        self.assertEqual(self.target('vera',vis['clipUrl']).name,'b.json')
        self.assertEqual(self.target('vera',vis['portraits'][0]['photoUrl']).name,'g03.webp')
    def test_no_external_faces_path_traversal_motion_format_or_unlabelled_still(self):
        rows=self.art['performances']['Nsafe/Tpre']['portraits'];baseline=dict(rows[0])
        for bad in ('https://example.invalid/a.webp','assets/visual/portraits/../x.webp','assets/visual/portraits/g01.glb','assets/visual/portraits/sub/a.webp'):
            rows[0]={**baseline,'photo':bad}
            with self.assertRaises(StoryError):self.vis('denis')
            self.assertEqual(len(self.vis('vera')['portraits']),1)
        rows[0]={**baseline,'node':'hidden/path'}
        with self.assertRaises(StoryError):self.vis('denis')
        rows[0]=dict(baseline);del rows[0]['visibility'];self.assertNotIn('portraits',self.vis('denis'))
