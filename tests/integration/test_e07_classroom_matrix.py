"""E07.S01 reachable camera/audio/wardrobe matrix. No browser, saves or full runs."""
import hashlib
import itertools
import json
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'tools/qa'))
from checkpoint_preflight import _prefix
from server.campaign import Campaign


def signature(value):
    return hashlib.sha256(json.dumps(value,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode()).hexdigest()[:16]


def audit():
    c=Campaign.from_disk(ROOT);records=[]
    canonical='E07.S01'
    for ext,tag,absent,clear in itertools.product((False,True),'ABCD',('none','denis','vera'),('none','denis','vera')):
        r=json.loads((ROOT/'story/tests/routes/a.json').read_bytes())
        d,v={'A':('D1','V1'),'B':('D1','V2'),'C':('D2','V1'),'D':('D2','V2')}[tag]
        r['E01.C01']={'denis':d,'vera':v}
        d,v={'none':('D1','V1'),'denis':('D2','V2'),'vera':('D3','V2')}[absent];r['E06.C03']={'denis':d,'vera':v}
        d,v={'none':('D1','V1'),'denis':('D1','V4'),'vera':('D4','V1')}[clear];r['E06.C04']={'denis':d,'vera':v}
        # Prefix checks every selected option against actual currently granted
        # options. Do not assign wounded/clearance/opening directly in tests.
        w,steps,elapsed=_prefix(c,r,canonical,extended_cut=ext);w['visited'].append(canonical)
        assert w['flags']['opening.publicClip']==tag and (w['flags'].get('clearance') or 'none')==clear
        assert [x for x in ('denis','vera') if w['status'][x]=='wounded']==([] if absent=='none' else [absent])
        assert w['flags']['edit.trainingRadioV1'] is True
        for role,letter in [('denis','d'),('vera','v')]:
            view=c.project(canonical,role,w,{},lambda p:p)
            old=c.project('E01.S02'+tag,role,w,{},lambda p:p)
            shots=view['shots'];assert [(z['atMs'],z['durationMs']) for z in shots]==[(0,10600),(10600,3000),(13600,1400),(15000,11000),(26000,16000)]
            for now,past in zip(shots[:2],old['shots'][:2]):
                assert now['variant']==past['variant']==tag and now['visual']==past['visual']
            assert shots[2]['id']=='E07.S01.P'+str(30+'ABCD'.index(tag))
            assert shots[3]['id']=='E07.S01.P'+('15' if role=='denis' else '16')
            assert shots[4]['id']=='E07.S01.P'+('17' if role=='denis' else '18')
            for cut in shots[2:]:
                actors={a['role']:a for a in cut['visual']['cast']}
                live={'denis','vera'}-{absent};assert set(actors)&{'denis','vera'}==live
                assert all(actors[a]['uniformTier']=='patrol' for a in live)
            plates=[z['visual']['portraits'] for z in shots[2:4]]
            assert all(len(p)==1 and p[0]['photoUrl']==f'assets/visual/portraits/e07_archive_{tag.lower()}_{letter}.webp' for p in plates)
            assert shots[4]['visual']['dressing']['modelUrl']==f'assets/visual/e07_garage_{letter}_local.glb'
            audio=view['cues'];assert [z['atMs'] for z in audio[-4:]]==[10073,15773,28095,33274]
            assert [z.get('sampleOffsetMs',0) for z in audio[-4:]]==[0,0,5600,0];assert all(z.get('archive') for z in audio[:2])
            original_speech=sorted((z for z in old['cues'] if z.get('lineId')),key=lambda z:z['atMs'])
            assert [z['lineId'] for z in audio[:2]]==[z['lineId'] for z in original_speech[:2]]
            cards=c.options(canonical,role,w,{});optionset=[x['id'] for x in cards['options']]
            assert len(optionset)==(3 if role==clear else 2)
            records.append(dict(cut='extended' if ext else 'standard',archive=tag,absent=absent,clearance=clear,seat=role,validatedPrefixSteps=steps,shots=[signature(z) for z in shots],audio=signature(audio),cards=signature(cards)))
    return records


class ClassroomMatrix(unittest.TestCase):
    def test_reachable_archive_current_room_unavailable_cast_and_return(self):
        rows=audit()
        self.assertEqual(len(rows),144)
        for tag in 'ABCD':
            for seat in ('denis','vera'):
                group=[r for r in rows if r['archive']==tag and r['seat']==seat]
                self.assertEqual(len({(r['shots'][0],r['shots'][1]) for r in group}),1)
                self.assertEqual(len({(r['shots'][2],r['shots'][3]) for r in group}),3)
        for seat in ('denis','vera'):
            self.assertEqual(len({r['shots'][4] for r in rows if r['seat']==seat}),3)
if __name__=='__main__':unittest.main()
