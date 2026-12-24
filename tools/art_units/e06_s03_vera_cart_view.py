"""Public reverse view of the handoff dolly. Do not copy the other seat's lens."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
FILE='assets/visual/clips/ce06s03p10.json'
# Camera stands in the empty near-side approach. It tracks the existing dolly,
# hands and the free end, not the eye position of the moving performer.
def new_camera(data):
    keys=[]
    for t,x,y,*_ in data['props']['handoff_dolly']['transform']:
        f=t/11
        keys.append([t,round(.42-.15*f,6),round(4.81+.12*f,6),round(1.76-.12*f,6),
                     round(x-.06,6),round(y+.04,6),round(1.00-.09*f,6),round(27.-.8*f,6)])
    return keys
if __name__=='__main__':
    dest=ROOT/FILE;before=dest.read_bytes();data=json.loads(before)
    assert data['clock']=='shot' and data['duration']==11 and 'vera' in data['actors']
    data['camera']=new_camera(data)
    dest.write_bytes(json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()+ (b'\n' if before.endswith(b'\n') else b''))
