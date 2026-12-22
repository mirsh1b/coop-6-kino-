"""Both legitimate views of the carried joint. Check deformation, not just bone positions."""
import json
from pathlib import Path
import subprocess as sp
import sys
import tempfile
root=Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve()
sys.path.insert(0,str(root))
from tools.qa.hand_pose_inputs import collect
book=collect(root,['a','c'])
book['rows']=[r for r in book['rows'] if r['scene']=='E01.S06' and r['cut']=='standard']
assert {r['shot']['id'] for r in book['rows']}=={f'E01.S06.P{n:02}' for n in range(1,13)}
with tempfile.TemporaryDirectory() as work:
    inp=Path(work)/'inputs.json';out=Path(work)/'seen.json'
    inp.write_text(json.dumps(book))
    sp.run(['node',root/'tools/qa/hand_pose_scan.mjs',inp,out,'--root='+str(root),'--step=.05','--torso=true'],check=True)
    rep=json.loads(out.read_bytes());assert not rep['errors'] and rep['samples']>=2700
    for shot in rep['shots']:
        if shot['variant']!='R1':continue
        for key in ('ownFaceSkinMm','ownForearmCenterFaceMm'):
            assert key not in shot['peaks'],(shot['shot'],shot['peaks'][key])
print('All 12 perspectives checked; no detected hand or forearm through own face during the lift.')
