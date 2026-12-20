"""QA checkpoint source ID includes the actual chapter staging files."""
import os,subprocess,tempfile,unittest
from pathlib import Path
from server.tests.prepare_checkpoint import verify,runtime

class SourceUnits(unittest.TestCase):
    def test_art_after_commit_cannot_impersonate_immutable_source(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d).resolve();env={**os.environ,'GIT_AUTHOR_NAME':'fixture','GIT_AUTHOR_EMAIL':'fixture@invalid','GIT_COMMITTER_NAME':'fixture','GIT_COMMITTER_EMAIL':'fixture@invalid'}
            def git(*args):return subprocess.check_output(['git','-C',str(root),*args],env=env,stderr=subprocess.DEVNULL,text=True).strip()
            git('init','-q','-b','qa-identity-fixture');unit=root/'art/units/E05.json';unit.parent.mkdir(parents=True)
            unit.write_text('{"schema":1,"shots":{}}\n');git('add','--','art');commit=git('commit-tree',git('write-tree'),'-m','isolated QA tool fixture')
            self.assertEqual(verify(root,root,commit),(commit,1));unit.write_text('{"schema":1,"shots":{"E05.S06.P01":{}}}\n')
            with self.assertRaisesRegex(ValueError,'runtime content differs: art/units/E05.json'):verify(root,root,commit)
            unit.unlink()
            with self.assertRaisesRegex(ValueError,'missing=1, extra=0'):verify(root,root,commit)
    def test_only_exact_chapter_filenames_are_runtime(self):
        self.assertTrue(runtime('art/units/E05.json'))
        for p in ('art/units/E5.json','art/units/EAA.json','art/units/E05.json.bak','art/units/E05-private.json','art/support/E05.json'):
            self.assertFalse(runtime(p),msg=p)
