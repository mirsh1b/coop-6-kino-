"""Keep measured phone cord segments connected between E10.S04 keys.

The mesh's 1m cylinder points up. Its direction is encoded as elevation and
atan2 azimuth, so the first direction another lens samples must remain the
same and only the interpolation across that angular branch cut may change.
Use exclusively on physical cord segments, never wheels/reels/free rotations.
"""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]


def continuous_azimuth(track):
    previous=None
    for row in track:
        # Blender Z rotation is column 6 in both the six-parameter source
        # and the seven-parameter serialized prop transform (t is column 0).
        yaw=row[6]
        if previous is not None:
            unwrapped=round(yaw+360*round((previous-yaw)/360),8)
            if unwrapped!=yaw:
                row[6]=unwrapped
        previous=row[6]
    return track


def repair(root=ROOT):
    folder=Path(root)/'assets/visual/clips'
    changed=[]
    for p in sorted(folder.glob('e10_call_*.json')):
        raw=json.loads(p.read_bytes())
        edits=False
        for name,value in raw.get('props',{}).items():
            if not name.startswith('call_cable_'):continue
            track=value.get('transform')
            if not track:continue
            prior=[r[6] for r in track]
            continuous_azimuth(track)
            edits|=prior!=[r[6] for r in track]
        if edits:
            p.write_text(json.dumps(raw,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n')
            changed.append(p)
    return changed


if __name__=='__main__':
    import sys
    for p in repair(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT):
        print(p.name)
