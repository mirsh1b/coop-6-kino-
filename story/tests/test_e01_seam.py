import unittest
from route_oracle import *
class E01Seam(unittest.TestCase):
    def test_persistent_equipment_after_phone_insert(self):
        _,scenes=load();s=scenes['E01.S06'];ids=set()
        for v in (False,True):
            for seat in SEATS:
                w=World(flag={'brace.checked':v})
                active_timeline(s,w,seat)
                cam=sorted((c for c in s['shots'] if visible(c,w,seat)),key=lambda c:c['atMs'])
                ids.add(cam[-1]['id']);self.assertEqual(cam[-1]['atMs'],30000)
                self.assertEqual(cam[-2]['frame'],'phone')
                self.assertEqual(cam[-1]['variant'],cam[-2]['variant'])
                self.assertEqual(cam[-1]['variant'],cam[0]['variant'])
        self.assertEqual(len(ids),4)
