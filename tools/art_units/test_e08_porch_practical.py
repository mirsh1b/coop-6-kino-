"""The new housing actually contains the existing emitter and reaches its roof."""
import json,struct,sys,math
from pathlib import Path
from e08_porch_practical import NODE,KEY
p=Path(sys.argv[1] if len(sys.argv)>1 else 'assets/visual/e08_night_court.glb');raw=p.read_bytes();s=int.from_bytes(raw[12:16],'little');g=json.loads(raw[20:20+s])
nodes={n['name']:n for n in g['nodes']};light=nodes[KEY];pos=light['translation'];ls=g['extensions']['KHR_lights_punctual']['lights'];q=ls[light['extensions']['KHR_lights_punctual']['light']]
assert pos==[-.12,2.49,-4.62] and q['range']==4.85 and q['intensity']==11.4 and len(ls)==2
geom=g['meshes'][nodes[NODE]['mesh']]['primitives'];groups={g['materials'][p['material']]['name']:g['accessors'][p['attributes']['POSITION']] for p in geom}
lid=groups['court_porch_enamel'];glass=groups['court_porch_opal'];assert lid['max'][1]>=2.55 and all(lo<x<hi for lo,x,hi in zip(glass['min'],pos,glass['max']))
assert glass['min'][1] > 2.43 and glass['max'][1]<2.52
print(json.dumps({'lights':len(ls),'originalEmitter':pos,'rangeM':q['range'],'deltaStops':round(math.log2(q['intensity']/8.2),3),'meshGroups':len(geom),'undersideM':glass['min'][1]}))
