"""A manifest can be internally consistent yet fail to start the game on extraction."""
import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from tools.release.install_layout import GAME_FILES, NOTICES, game_layout, installed_layout
from tools.release.readiness import check

CAMPAIGN = {'episodes':['episodes/E01.json']}
PTH = b'python314.zip\r\n.\r\n..\r\n'

def names():
    return (set(GAME_FILES)|set(NOTICES.values())|
            {'story/episodes/E01.json','КАК_ЗАПУСТИТЬ.txt','assets/visual/vendor/three.LICENSE.txt',
             'runtime/python.exe','runtime/LICENSE.txt','runtime/python314._pth',
             'runtime/python314.dll','runtime/python314.zip'})

class InstallationPolicy(unittest.TestCase):
    def test_complete_composition(self):
        installed_layout(names(),CAMPAIGN,lambda p:PTH)
        self.assertIn('licenses/sources/scene-modules.json',NOTICES.values())
    def test_absent_stage_submodule_invalidates_even_a_self_consistent_manifest(self):
        for name in ("assets/visual/court_paper_grip.mjs", "assets/visual/stage_space.mjs", "assets/visual/stage_lighting.mjs", "assets/visual/stage_paths.mjs", "assets/visual/stage_props.mjs", "assets/visual/stage_ticket.mjs", "assets/visual/stage_retirement.mjs"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                game_layout(names()-{name}, CAMPAIGN)

    def test_missing_game_component_or_referenced_episode(self):
        for name in ['audio/catalog.json','story/episodes/E01.json','server/playback_clock.py','server/seat_projection.py','server/catalog_files.py','client/app.mjs','client/ui.css','launcher/main.py','LAUNCH.bat']:
            with self.subTest(name=name),self.assertRaises(ValueError):
                game_layout(names()-{name},CAMPAIGN)
    def test_missing_embedded_runtime_dependency_or_notice(self):
        for name in ['runtime/python314.dll','runtime/python.exe','runtime/python314.zip',
                     'runtime/python314._pth','licenses/sources/scene-modules.json','КАК_ЗАПУСТИТЬ.txt']:
            with self.subTest(name=name),self.assertRaises(ValueError):
                installed_layout(names()-{name},CAMPAIGN,lambda p:PTH)
    def test_no_low_detail_package_or_isolated_python_without_game_root(self):
        with self.assertRaisesRegex(ValueError,'High-only'):
            installed_layout(names()|{'assets/visual/lod/demo.glb'},CAMPAIGN,lambda p:PTH)
        with self.assertRaisesRegex(ValueError,'resolve'):
            installed_layout(names(),CAMPAIGN,lambda p:b'python314.zip\n.\n')
    def test_gate_requires_layout_independently_of_manifest_agreement(self):
        with tempfile.TemporaryDirectory() as loc:
            d=Path(loc);rev='a'*40
            (d/'SCENES.tsv').write_text('scene\tvariant\tview\tbuild\tstatus\treviewer\n')
            (d/'ISSUES.tsv').write_text('issue\tstate\n')
            tiny=d/'layout-fixture.zip'
            with ZipFile(tiny,'w') as archive:
                archive.writestr('Patrol52/build.json',json.dumps({'build':rev,'files':{}}))
            checks=check(d,rev,candidate=tiny)['blockingChecks']
            self.assertNotIn('archive_manifest_members',checks)
            self.assertIn('incomplete_windows_installation',checks)
