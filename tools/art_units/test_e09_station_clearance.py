"""Station cameras retain distinct private views but never emerge inside their owner."""
import json, math, unittest
from pathlib import Path
R=Path(__file__).resolve().parents[2]/'assets/visual/clips'
def sample(track,t):
    if t<=track[0][0]:return track[0][1:]
    for a,b in zip(track,track[1:]):
        if t<=b[0]:
            f=(t-a[0])/(b[0]-a[0]);f=f*f*(3-2*f);return [x+(y-x)*f for x,y in zip(a[1:],b[1:])]
    return track[-1][1:]
class StationLens(unittest.TestCase):
    def test_return_and_two_working_stations(self):
        for role,nums in [('denis',[7,3,5]),('vera',[8,4,6])]:
            previous=None
            for n in nums:
                d=json.loads((R/f'e09_print_{role}_{n:02d}.json').read_text())
                if previous:self.assertEqual(previous['camera'][-1][1:],d['camera'][0][1:])
                times=[9.4,9.68,9.99] if n in [7,8] else [0,.28,.8,2,4.2,5.9,7.5,9.8]
                for t in times:
                    eye=sample(d['camera'],t);body=sample(d['actors'][role]['root'],t)
                    self.assertGreater(math.dist(eye[:2],body[:2]),.65,(role,n,t))
                previous=d
if __name__=='__main__':unittest.main()
