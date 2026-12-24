"""Keep the relay insert untouched. On returning to the print desks, film beside
rather than within the primary character, without moving their mark or subject.
"""
from pathlib import Path
import json

def shifted(rows, role, number):
    result=[]
    for key in rows:
        t,x,y,z,tx,ty,tz,lens=key
        # In P07/P08 the off-site archive and its near-hand insert are deliberate.
        if number in (7,8) and t < (8.445 if role=='denis' else 8.766): result.append(key);continue
        # All desk rails share world-space cut anchors; the two stations have distinct marks.
        if role=='denis': dx,dy,dz=1.02,-.82,.28
        else: dx,dy,dz=-1.04,-.82,.28
        result.append([t,round(x+dx,6),round(y+dy,6),round(z+dz,6),tx,ty,tz,min(lens,36)])
    return result

def fit_baked_station_rails(root):
    # Called once after all contiguous rails are regenerated from their raw scores.
    for number,role in ((3,'denis'),(4,'vera'),(5,'denis'),(6,'vera'),(7,'denis'),(8,'vera')):
        name=root/'assets/visual/clips'/f'e09_print_{role}_{number:02d}.json'
        authored=json.loads(name.read_text())
        authored['camera']=shifted(authored['camera'],role,number)
        name.write_text(json.dumps(authored,ensure_ascii=False,separators=(',',':'))+'\n')
