import csv
import itertools
import json
import pathlib
import unittest

STORY=pathlib.Path(__file__).resolve().parents[1]
def data():
    campaign=json.loads((STORY/"campaign.json").read_text(encoding="utf-8"))
    return campaign,{sid:scene for file in campaign["episodes"]
                     for sid,scene in json.loads((STORY/file).read_text(encoding="utf-8"))["scenes"].items()}
def passes(cond,answers):
    if not cond: return True
    if "all" in cond: return all(passes(x,answers) for x in cond["all"])
    path,val=cond["eq"]
    return answers[path.split(".")[-1]] == val

class Pilot(unittest.TestCase):
    def test_four_joint_resolutions(self):
        manifest,shots=data()
        intro=shots[manifest["start"]]
        self.assertEqual(intro["decision"]["key"],"E01.C01")
        targets=set()
        for d,v in itertools.product(("D1","D2"),("V1","V2")):
            matches=[o for o in intro['outcomes'] if passes(o["when"],dict(denis=d,vera=v))]
            self.assertEqual(len(matches),1)
            target=matches[0]["next"]; targets.add(target)
            self.assertIn(target,shots)
            self.assertEqual(matches[0]["effects"]["set"]["opening.doc"],int(d[1]))
            self.assertEqual(matches[0]["effects"]["set"]["opening.radio"],int(v[1]))
            lines={c['lineId'] for c in shots[target]['cues'] if 'lineId' in c}
            self.assertIn("E01.L006" if d=="D1" else "E01.L007",lines)
            self.assertIn("E01.L008" if v=="V1" else "E01.L009",lines)
        self.assertEqual(len(targets),4)

    def test_two_different_observations(self):
        manifest,shots=data(); intro=shots[manifest['start']]
        def visible(seat): return {c['lineId'] for c in intro['cues'] if 'lineId' in c and c['visibility'] in ('both',seat)}
        self.assertIn('E01.L002',visible('denis') - visible('vera'))
        self.assertIn('E01.L003',visible('vera') - visible('denis'))
        self.assertEqual({c['id'] for c in intro['shots'] if c['visibility']=='denis'} &
                         {c['id'] for c in intro['shots'] if c['visibility']=='vera'},set())

    def test_pilot_projection_has_complete_video_tracks_and_text(self):
        _,all_scenes=data()
        with (STORY/"production/lines-E01-pilot.tsv").open(encoding="utf-8") as f:
            voice={r["id"]:r for r in csv.DictReader(f,delimiter="\t")}
        pilot_scenes=['E01.S01', *('E01.S02'+x for x in "ABCD")]
        for sid in pilot_scenes:
            scene=all_scenes[sid]
            for seat in ('denis','vera'):
                timeline=sorted((s['atMs'],s['atMs']+s['durationMs']) for s in scene['shots']
                                if s['visibility'] in ('both',seat))
                self.assertEqual(timeline[0][0],0)
                self.assertEqual(timeline[-1][1],scene['durationMs'])
                self.assertTrue(all(b==c for (_,b),(c,_) in zip(timeline,timeline[1:])))
            for cue in [c for c in scene['cues'] if c.get('lineId') in voice]:
                r=voice[cue['lineId']]
                self.assertEqual([cue['text'],cue['speaker'],cue['visibility']],[r['text'],r['speaker'],r['audience']])
                self.assertGreaterEqual(cue['atMs'],0);self.assertLess(cue['atMs'],scene['durationMs'])
if __name__=="__main__": unittest.main()
