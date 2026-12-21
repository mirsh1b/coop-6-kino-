"""Public technical readout: how many legal two-seat route/scene entries can preload?
The full machine-readable measurement is the input, without any user session data.
"""
import argparse,json
from collections import Counter
from pathlib import Path
def summarize(d):
 roleloads={};epochs={};findings={}
 for name,scenes in d['routeScenes'].items():
  total=ok=0;badrows=[]
  for sid,roles in scenes.items():
   total+=1;both=True
   for role,key in roles.items():
    p=d['projections'][key];both &= not bool(p['preload'])
    for n in p['shots']:
     row=d['shotRows'][n]
     if row[7] or row[8]:findings.setdefault((sid,row[0],row[1],row[2],tuple(row[7]),tuple(row[8])),set()).add(role)
   if both and len(roles)==2:ok+=1
   else:badrows.append(sid)
  epochs[name]={'sceneEntries':total,'eligibleOnBothSeats':ok,'blockedScenes':sorted(badrows)}
 for sid,src in sorted(d['bothSeatsByScene'].items()):roleloads[sid]='all-sampled' if not src['blocked'] else 'none-sampled' if not src['eligible'] else 'route-dependent'
 return {'build':d['build'],'eligibleOnlyNotViewed':True,'acceptedScreenings':0,'canonicalPairs':len(epochs),'distinctScenes':len(roleloads),'distinctProjectedSeatEnvelopes':len(d['projections']),'distinctShotRows':len(d['shotRows']),'sceneClasses':dict(sorted(Counter(roleloads.values()).items())),'blockedInAtLeastOneRecipe':{k:v for k,v in roleloads.items() if v!='all-sampled'},'editionTotals':{end:{k:sum(r[k] for name,r in epochs.items() if name.endswith(end)) for k in ('sceneEntries','eligibleOnBothSeats')} for end in (':standard',':+archive')},'distinctFailingShotConfigurations':[{'scene':a,'shot':b,'variant':c,'camera':e,'preload':list(f),'draw':list(g),'seats':sorted(r)} for (a,b,c,e,f,g),r in sorted(findings.items())],'recipeTotals':epochs,'unwitnessedIds':sum(map(len,d.get('authoredIdsNotWitnessedBySelectedRoutes',{}).values())),'silentCues':sorted({cue for p in d['projections'].values() for cue in p['silentCueIds']}),'ownerHints':d.get('ownerHints',{})}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('output',type=Path);o=p.parse_args();d=summarize(json.loads(o.input.read_bytes()));o.output.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');print({k:d[k] for k in ('canonicalPairs','distinctScenes','sceneClasses','editionTotals','unwitnessedIds')})
