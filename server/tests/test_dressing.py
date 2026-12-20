"""One fixed auxiliary high-quality scenery GLB; no alternate URL or role disclosure."""
import json, tempfile, unittest
from pathlib import Path
from server.campaign import Campaign
from server.rules import initial_world, StoryError
from server.media import MediaAccess
from tools.release.candidate import published_visual_media
ROOT=Path(__file__).resolve().parents[2]

class Dressing(unittest.TestCase):
    def setUp(self):
        story=json.loads((ROOT/'shared/example.json').read_text());self.sid=story['start'];shots=story['scenes'][self.sid]['shots']
        self.row={'model':'assets/visual/main.glb','dressing':{'model':'/assets/visual/street_props.glb'}}
        self.unit={'schema':1,'shots':{shots[0]['id']:self.row,shots[1]['id']:{'model':'assets/visual/main.glb'}}}
        self.c=Campaign(story,visual=self.unit);self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);(self.root/'visual').mkdir();(self.root/'visual/street_props.glb').write_bytes(b'local scene layer')
        self.media=MediaAccess(self.root);self.w=initial_world()
    def view(self,seat,rev):
        self.media.begin(seat,rev);return self.c.project(self.sid,seat,self.w,{},
            lambda p:self.media.issue(seat,p),lambda p:self.media.cache_key(seat,p))['shots'][0]['visual']
    def test_only_visible_shot_gets_opaque_grant_not_cache_or_previous_scope(self):
        first=self.view('denis',1)['dressing'];other=self.view('vera',1)
        self.assertEqual(set(first),{'modelKey','modelUrl'});self.assertNotIn('dressing',other)
        self.assertNotIn('street_props',str(first));token=first['modelUrl'].split('/')[-1]
        self.assertEqual(self.media.resolve('denis',token).read_bytes(),b'local scene layer')
        self.assertIsNone(self.media.resolve('denis',first['modelKey']));self.assertIsNone(self.media.resolve('vera',token))
        next_=self.view('denis',2)['dressing'];self.assertNotEqual(first['modelUrl'],next_['modelUrl'])
        self.assertEqual(first['modelKey'],next_['modelKey']);self.assertIsNone(self.media.resolve('denis',token))
    def test_package_only_resolves_the_referenced_layer_and_deduplicates(self):
        files,photos=published_visual_media(self.unit,[]);self.assertEqual(files,{'assets/visual/main.glb','assets/visual/street_props.glb'});self.assertEqual(photos,set())
        del self.row['dressing'];self.assertEqual(published_visual_media(self.unit,[])[0],{'assets/visual/main.glb'})
    def test_invalid_or_unanchored_layer_fails_both_paths(self):
        for d in ([],None,{'model':'assets/audio/not.glb'},{'model':'assets/visual/lod/x.glb'},
                  {'model':'assets/visual/../outside.glb'},{'model':'assets/visual/x.png'},
                  {'model':'assets/visual/ok.glb','another':'private'}, {'model':'https://example.invalid/a.glb'}):
            with self.subTest(d=d):
                self.row['dressing']=d
                with self.assertRaises(StoryError):self.view('denis',1)
                with self.assertRaises(ValueError):published_visual_media(self.unit,[])
        self.row['dressing']={'model':'assets/visual/okay.glb'};del self.row['model']
        with self.assertRaises(StoryError):self.view('denis',1)
        with self.assertRaises(ValueError):published_visual_media(self.unit,[])
if __name__=='__main__':unittest.main()
