"""Private production audit: cast bindings, not a likeness or perceptual signoff."""
import json
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
# Existing production roster (art/CAST.md) and original reading hall cast sheet.
STEMS=dict(zip(('denis','vera','anton','worker','major','lida','timur','asya',
                'nina','marina','gleb','older','archivist','adulta','adultb','portera',
                'porterb','porterc','porterd','portere','hall_lev','hall_zoya','hall_miron'),
               (f'actor{n:02d}' for n in range(1,24))))
STEMS.update(inspector='e06_inspector',support_lida='actor06',support_asya='actor08',
             reserve_lead='actor04',care_worker='actor04',driver='actor04',
             daughter='actor17',hall_receiver='actor15')
# Documented fitted hair/wardrobe takes, never a fallback for other shots.
VARIANTS={('asya',f'E06.S02.P{n:02}'):'e06_r2_braid' for n in (3,4)}
VARIANTS.update({('timur','E08.T01.'+letter):'actor07_e08_take' for letter in 'MRKV'})
# Only the three real-person photo sources with traceable in-repository credits.
STILLS={'e01_queue.webp':'monitor_face','g03.webp':'court_monitor_still','e10_g06_official.webp':'ceremony_g06'}
def audit(root=ROOT):
    counts=Counter(); photos=Counter(); shots=set()
    def visit(node,sid=None):
        if isinstance(node,list):
            for row in node: visit(row,sid)
            return
        if not isinstance(node,dict):return
        if isinstance(node.get('id'),str) and node['id'].startswith('E'):sid=node['id']
        for row in node.get('cast',[]):
            if not isinstance(row,dict):continue
            r=row['role']; stem=VARIANTS.get((r,sid),STEMS.get(r))
            if stem is None or row.get('model')!=f'assets/visual/{stem}.glb':
                raise ValueError(f'{sid}: unexpected on-screen identity for {r}')
            if 'lite' in row and row['lite']!=f'assets/visual/lod/{stem}.glb':
                raise ValueError(f'{sid}: low/detail identity drift for {r}')
            counts[r]+=1;shots.add(sid)
        for row in node.get('portraits',[]):
            f=Path(row['photo']).name
            if f in STILLS:
                if row['node']!=STILLS[f]:raise ValueError(f'{sid}: still on wrong mount')
                photos[f]+=1
        for key,v in node.items():
            visit(v,key if key.startswith('E') and '.' in key else sid)
    for p in (root/'art/catalog.json',*sorted((root/'art/units').glob('*.json')),*sorted((root/'story/episodes').glob('*.json'))):
        visit(json.loads(p.read_bytes()))
    if counts.keys()!=STEMS.keys():raise ValueError('missing or new cast identity needs production review')
    if photos.keys()!=STILLS.keys():raise ValueError('missing established guest still')
    for f in set(STEMS.values())|set(VARIANTS.values()):
        if not (root/'assets/visual'/f'{f}.glb').is_file():raise ValueError(f'missing {f}')
    return len(shots),sum(counts.values()),len(counts),len(photos)
if __name__=='__main__':
    s,b,r,p=audit()
    print(f'{s} cast-bearing shot IDs, {b} authored cast bindings (includes branch alternatives), {r} role keys; {p} credited guest-photo mounts verified.')
