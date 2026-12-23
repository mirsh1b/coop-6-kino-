"""Metre-scale shoulder leads for the two-person return-office paper pickup.

Field values are millimetres: advance toward the authorised hand target and
vertical travel. Same physical movement for the four alternative ink sheets.
"""
from pathlib import Path
import json

KEYS = {
    "denis": {
        "focus":"l",
        "l":[[0,0,0],[5.70,0,0],[6.58,4,-.8],[7.24,14,-2.5],[7.84,29,-5.0],[8.43,23,-2.6],[9.52,13,1.3],[11.27,5,1.4],[13.46,0,0],[20,0,0]],
        "r":[[0,0,0],[6.13,0,0],[7.32,-3,1.4],[7.91,-8,2.4],[9.55,-4,.8],[12.10,0,0],[20,0,0]],
    },
    "vera": {
        "focus":"r",
        "l":[[0,0,0],[5.53,0,0],[6.70,-2,.7],[7.57,-7,2.4],[8.44,-5,1.9],[10.61,-2,.4],[12.55,0,0],[20,0,0]],
        "r":[[0,0,0],[5.18,0,0],[6.14,4,-.4],[7.10,15,-1.7],[7.71,30,-4.5],[8.40,23,-2.0],[9.54,14,1.4],[11.36,5,1.8],[13.12,0,0],[20,0,0]],
    },
}
def apply(cast):
    for role, track in KEYS.items():
        assert cast[role]['hands'][track['focus']]['space']=='world'
        cast[role]['shoulderLead']=track
    return cast
if __name__=='__main__':
    root=Path(__file__).resolve().parents[2];p=root/'assets/visual/clips/e10_final_printer_ma.json'
    c=json.loads(p.read_bytes());apply(c['actors']);p.write_text(json.dumps(c,ensure_ascii=False,separators=(',',':'))+'\n')
