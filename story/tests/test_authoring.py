import importlib.util
import pathlib
import tempfile
import unittest
BASE=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('story_draft',BASE/'authoring/draft.py');draft=importlib.util.module_from_spec(spec);spec.loader.exec_module(draft)
class Author(unittest.TestCase):
    def test_scoped_pair_projection(self):
        e=draft.Episode(99);s=e.scene(1,'X',3)
        e.pair(s,1,0,3,"x","x","x","x","x")
        e.say(s,0,1,'lida','Слышу.','vera','radio',owner='vera')
        c=s['cues'][0]; self.assertEqual((c['visibility'],c['ownerCharacter']), ('vera','vera'))
        self.assertEqual([x['cameraId'] for x in s['shots']],['left','right'])
        self.assertEqual(len({x['id'] for x in s['shots']}),2)
    def test_selection_replies_have_saved_guards(self):
        e=draft.Episode(99);s=e.scene(1,'X',3);n=e.scene(2,'X',3)
        d=e.option(1,n['id'],'denis','a','A','A')
        v=e.option(2,n['id'],'vera','b','B','B')
        key=e.dec(s,1,'x',[d],'y',[v]);e.reply(n,key,0,1)
        self.assertEqual([x['when'] for x in n['cues']],[draft.F(key+'.denis','a'),draft.F(key+'.vera','b')])
        self.assertEqual(len(s['rules']),2)
        with tempfile.TemporaryDirectory() as t:
            e.write(t);self.assertTrue((pathlib.Path(t)/'episodes/E99.json').is_file())
