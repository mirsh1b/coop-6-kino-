"""Reproducible, compact, spoiler-free QA work list. Does not publish media or data from saves."""
import argparse,collections,hashlib,json
from pathlib import Path
CATEGORIES={'head':('FaceSkinMm','ForearmCenterFaceMm'),'torso':('TorsoSkinMm',),'wrist':('wristDeflectionDeg',),'elbow':('elbowFlexDeg',),'fingers':('indexFlexDeg','thumbFlexDeg','middleFlexDeg','pinkyFlexDeg','ringFlexDeg'),'shoulder':('shoulderElevationDeg',),'pole':('elbowMedialPoleMm',)}
def group(kind):return next((k for k,endings in CATEGORIES.items()if any(kind.endswith(s)for s in endings)),None)
def build(inp,scan,build):
    # The full source-file fingerprints, numerical path and identity of the visible
    # actors are public game assets. No URLs, names of users or OS paths are copied.
    records=collections.defaultdict(list);counts=collections.Counter()
    for s in scan['shots']:
        target=(s['scene'],s['seat']);records[target].append(s)
    summary=[];ranked=collections.defaultdict(list)
    for (scene,seat),shots in sorted(records.items()):
        best={};candidate_shots=set()
        for h in shots:
            for c in h['candidates']:
                k=group(c['kind'])
                if not k or not c.get('inFrame'):continue
                candidate_shots.add((h['recipe'],h['shot']));key=(k,h['shot'],h['recipe'],c['actor'],c['hand'],c.get('target'))
                v={**{a:h[a]for a in ('recipe','cut','shot')},**{a:c[a]for a in ('actor','hand','kind','value','sceneMs','localMs','ndcXY','target','site','mesh')if a in c}}
                if key not in best or c['value']>best[key]['value']:best[key]=v
        for (k,*_),v in best.items():ranked[k].append(dict(scene=scene,seat=seat,**v))
        local={k:max((v for key,v in best.items()if key[0]==k),key=lambda d:d['value'],default=None)for k in CATEGORIES}
        summary.append(dict(scene=scene,seat=seat,projections=len(shots),sampledFrames=sum(s['frames']for s in shots),visibleActorFrames=sum(s['visibleActorFrames']for s in shots),candidateShots=len(candidate_shots),maxVisible={k:v for k,v in local.items()if v is not None}))
    for k in ranked: ranked[k].sort(key=lambda s:(-s['value'],s['scene'],s['seat'],s['shot'],s['actor']))
    return {'version':1,'build':build,'domain':'production-High geometry; no screenshot, smoothness, hearing or artistic sign-off','inputGenerator':'tools/qa/hand_pose_inputs.py','recipes':len(inp['routes'])//2,'partialReplays':inp['incomplete'],'openingOverrides':{'opening-b':'a+E01.C01:D1/V2','opening-c':'a+E01.C01:D2/V1','opening-d':'a+E01.C01:D2/V2'},'editions':['standard','extended'],'stepSeconds':scan['stepSeconds'],'torsoSkin':scan.get('torsoSkin',False),'screenedSceneIds':len(scan['sceneIds']),'seatShotProjections':scan['seatShots'],'sampledFrames':scan['samples'],'errors':scan['errors'],'sourceHashes':scan['sourceHashes'],'limits':scan['warning'],'ranking':'Each type sorted only within its own unit; top 16 in-frustum witnesses and one peak per type per scene/seat. No scenery occlusion, incomplete prefix or missing candidate is artistic clearance. Cuts with no 3D cast are counted without claiming a pose.','rankedTop':{k:v[:16] for k,v in ranked.items()},'bySceneSeat':summary}
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('inputs',type=Path);a.add_argument('scan',type=Path);a.add_argument('output',type=Path);a.add_argument('--build',required=True)
    opt=a.parse_args();d=build(json.loads(opt.inputs.read_bytes()),json.loads(opt.scan.read_bytes()),opt.build)
    opt.output.write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n');print(d['screenedSceneIds'],d['seatShotProjections'],len(d['bySceneSeat']))
