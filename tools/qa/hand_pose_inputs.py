"""Generate offline pose-screen inputs from legal two-seat campaign projections.
No browser, credentials, sound, text of cues, saves, or counts of artistic acceptance.
Usage: python tools/qa/hand_pose_inputs.py inputs.json [--recipe a --recipe b]
"""
import argparse, json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from server.campaign import Campaign
from server.rules import initial_world, ROLES

def collect(root, recipes=()):
    c=Campaign.from_disk(root); rows={}; runs=[]; visits=set(); errors=[]
    files={p.stem:p for d in ('tools/qa/scene_recipes','story/tests/routes') for p in (root/d).glob('*.json')}
    # All stock complete QA books use the same opening answer. Use genuine alternative
    # E01 decisions without modifying the canonical 17 recipe files or the saved game.
    alternatives={'opening-b':('D1','V2'),'opening-c':('D2','V1'),'opening-d':('D2','V2')}
    for name in sorted(recipes or [*files,*alternatives]):
        r=json.loads(files['a' if name in alternatives else name].read_bytes())
        if name in alternatives:r['E01.C01']=dict(zip(('denis','vera'),alternatives[name]))
        for extended in (False,True):
            w=initial_world();sid=c.start;seen=set();clock=0
            if not extended:w['flags']['edition.standard50']=True
            while sid and sid not in seen:
                seen.add(sid);w['visited'].append(sid);s=c.scenes[sid]
                if c.chapter_number(sid):
                    visits.add(sid)
                    for seat in ROLES:
                        p=c.project(sid,seat,w,{},lambda resource:resource)
                        for shot in p['shots']:
                            d=shot.get('visual',{}); mark={k:shot[k] for k in ('id','atMs','durationMs','kind','cameraId','variant','frame','sourceOffsetMs','sourceTakeId') if k in shot}
                            visual={k:d[k] for k in ('modelUrl','dressing','cast','clipUrl','set','setup') if k in d};
                            # IDs of photo textures and text do not affect a limb pose; retain projected cast, tiers, optics and time.
                            record={'scene':sid,'seat':seat,'shot':mark,'visual':visual,'take':p.get('take',{})}
                            key=json.dumps(record,sort_keys=True,ensure_ascii=False)
                            if key not in rows:rows[key]={**record,'recipe':name,'cut':'extended' if extended else 'standard'}
                decision=s.get('decision');prev=dict(w['actors']);pair={}
                if decision:
                    key=decision['key'];pair=r.get(key,{})
                    if set(pair)!=set(ROLES):
                        errors.append([name,'extended' if extended else 'standard',sid,'incomplete recipe']);break
                    order=decision.get('order','parallel');first='vera' if order=='veraFirst' else 'denis'
                    if any(pair[seat] not in {o['id'] for o in c.options(sid,seat,w,{first:pair[first]} if order!='parallel' and seat!=first else {})['options']} for seat in ROLES):
                        errors.append([name,'extended' if extended else 'standard',sid,'unavailable answer']);break
                clock+=s['durationMs'];next_sid=c.transition(sid,w,pair)
                if decision:w['history'][key]={'scene':sid,'actors':prev,'answers':dict(pair),'sceneRev':len(seen)+1,'atMs':clock,'next':next_sid}
                sid=next_sid
            runs.append({'recipe':name,'extended':extended,'visited':len(seen),'terminal':not sid})
    return {'version':1,'scope':'selected legally projected scene/seat/shot/time/cast. No film viewing.','scenes':sorted(visits),'routes':runs,'incomplete':errors,'rows':list(rows.values())}
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('output',type=Path);a.add_argument('--recipe',action='append');args=a.parse_args()
    out=collect(ROOT,args.recipe);args.output.write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')));print(len(out['scenes']),'scene IDs;',len(out['rows']),'unique seat shots;',len(out['routes']),'replays;',len(out['incomplete']),'partial recipes')
