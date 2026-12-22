"""Dense skinned inspection from both genuinely granted opening cuts; not a visual pass."""
import json
from pathlib import Path
import subprocess as sp
import sys
import tempfile
root=Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve()
sys.path.insert(0,str(root))
from tools.qa.hand_pose_inputs import collect
sc=collect(root,['a'])
sc['rows']=[r for r in sc['rows'] if r['shot']['id'] in ('E02.S02.P01','E02.S02.P02') and r['cut']=='standard']
assert sorted(r['seat'] for r in sc['rows'])==['denis','vera']
with tempfile.TemporaryDirectory() as work:
    inputs=Path(work)/'input.json'; out=Path(work)/'results.json';inputs.write_text(json.dumps(sc))
    sp.run(['node',root/'tools/qa/hand_pose_scan.mjs',inputs,out,'--root='+str(root),'--step=.04'],check=True)
    rep=json.loads(out.read_bytes());assert not rep['errors'] and rep['samples']==802
    for result in rep['shots']:
        peak=result['peaks'];assert 'otherFaceSkinMm' not in peak,peak.get('otherFaceSkinMm')
        assert peak['wristDeflectionDeg']['value']<90,peak['wristDeflectionDeg']
print('Two perspectives: 802 scanned poses; no fingertips crossed another face surface.')
