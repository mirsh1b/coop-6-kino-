"""Physical source guard for terminal loss's public reaction (native QA is separate)."""
from pathlib import Path
import json
from e04_reels import at

root=Path(__file__).resolve().parents[2]
cat=json.loads((root/'art/catalog.json').read_text())['shots']
def clip(m,k):
    return json.loads((root/cat[f'E08.T01.{m}']['performances'][k]['clip']).read_text())
for n in ('safe','wound','loss'):
    key='N'+n+'_Tloss';ref=clip('M',key)
    for m in 'MKRV':
        a=clip(m,key);p=clip(m,'N'+n+'_Tpre')
        assert a['duration']==135 and a['clock']=='take' and a['camera'][0]==p['camera'][-1]
        assert a['actors']==ref['actors'] and a['props']==ref['props']
        assert a['actors']['timur']['freezeAt']==104.05
        assert a['actors']['vera']['neck'][0]==p['actors']['vera']['neck'][-1]
        assert a['actors']['vera']['neck'][-1][0]==135
    k=clip('K',key)
    assert min(q[-1] for q in k['camera'] if 98.5<=q[0]<=102)<22
    # The own east mount's short view over the public courtyard must not
    # overwrite the other two eastern injury histories.
    v=clip('V',key)
    if n=='safe':
        assert max(abs(a-b) for a,b in zip(at(v['camera'],112.2)[3:6],(-2.01,3.77,.68)))<.02
    else:
        assert v['camera']==clip('V','N'+n+'_Tsafe')['camera']
print('PASS: all 12 terminal mounts preserve clock, endpoint, frozen body and independent eastern history.')
