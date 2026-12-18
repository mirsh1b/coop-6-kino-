"""Audit runtime references from private authored scenes. Does not approve a performance.
Use --pilot for start and its four reachable immediate resolutions; never report that scope as the film.
"""
from __future__ import annotations
import argparse, hashlib, json, os, re, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from server.campaign import Campaign
def audit(root,scope,decode=False):
 campaign=Campaign.from_disk(root)
 voiceFile=root/'audio/voices.json';voices=json.loads(voiceFile.read_text()) if voiceFile.is_file() else {}
 original=list(campaign.scenes.values());cut=original
 if scope=='pilot':
  first=campaign.scenes[campaign.start];targets={o.get('next') for o in first.get('outcomes',[])};cut=[first]+[campaign.scenes[x] for x in sorted(targets) if x]
 report={'scope':scope,'scenes':len(cut),'shots':set(),'speech':set(),'foley':set(),'files':set(),'defects':{},'humanReview':False}
 decoded={};checks=set()
 def bad(category,ident):report['defects'].setdefault(category,set()).add(ident)
 def path(ref,identifier):
  if not isinstance(ref,str) or not ref:bad('absentRef',identifier);return
  ref=ref.lstrip('/');p=(root/ref).resolve()
  if not p.is_relative_to((root/'assets').resolve()) or not p.is_file():bad('missingFile',identifier);return
  report['files'].add(ref);return p
 def track_lid(lid,catalog,speech,cueId):
  report['speech' if speech else 'foley'].add(lid)
  entry=catalog.get(lid)
  if not entry:bad('missingSpeech' if speech else 'missingFoley',lid);return
  if speech:
   if not entry.get('text','').strip() or not entry.get('speaker'):bad('missingCaptionOrSpeaker',lid)
   if not entry.get('voiceId') or voices.get(entry['speaker'])!=entry['voiceId']:bad('voiceIdMismatch',lid)
  p=path(entry.get('url'),lid)
  if not p:return
  if (lid,p) in checks:return
  checks.add((lid,p));sha=entry.get('sha256','');data=p.read_bytes()
  if not re.fullmatch('[a-f0-9]{64}',sha) or hashlib.sha256(data).hexdigest()!=sha:bad('mediaHashMismatch',lid)
  duration=entry.get('durationMs'); 
  if type(duration) is not int or duration<=0:bad('invalidDuration',lid);return
  if decode:
   try:
    if p not in decoded:
     raw=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',str(p),'-f','s16le','-ac','1','-ar','24000','-'])
     if len(raw)<2 or not any(raw):raise ValueError('silent')
     decoded[p]=len(raw)/48
    if abs(duration-decoded[p])>2:bad('measuredLengthDiff',lid)
   except (ValueError,subprocess.CalledProcessError):bad('decodeFailureOrSilence',lid)
 for sc in cut:
  for sh in sc.get('shots',[]):
   sid=sh['id'];report['shots'].add(sid)
   if sh.get('kind')=='stage':
    v=sh.get('visual',campaign.visual.get(sid))
    if not v:bad('missingStage',sid);continue
    for desc in [v,*v.get('cast',[])]:
     ref=desc.get('model') or desc.get('modelUrl')
     if ref:path(ref,sid)
   elif sh.get('url'):path(sh['url'],sid)
   else:bad('unresolvedShot',sid)
  for cue in sc.get('cues',[]):
   if 'lineId'in cue:track_lid(cue['lineId'],campaign.audio,True,cue['id'])
   elif 'fxId'in cue:track_lid(cue['fxId'],campaign.foley,False,cue['id'])
  if sc.get('decision'):
   for role in ('denis','vera'):
    for o in sc['decision'][role].get('options',[]):
     if 'lineId'in o:track_lid(o['lineId'],campaign.audio,True,sc['id'])
 if len(set(voices.values()))!=len(voices):bad('reusedActorVoice','cast')
 if not (root/'assets/visual/stage.mjs').is_file():bad('missingStagePlayer','stage')
 for k in ('shots','speech','foley','files'):report[k]=len(report[k])
 report['defects']={k:sorted(v) for k,v in sorted(report['defects'].items())};report['measuredDecodedFiles']=len(decoded)
 return report
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--scope',choices=['pilot','all'],default='all');p.add_argument('--decode',action='store_true');p.add_argument('--emit',type=Path);args=p.parse_args()
 result=audit(args.root.resolve(),args.scope,args.decode)
 if args.emit:args.emit.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps({**result,'defects':{k:len(v) for k,v in result['defects'].items()}},ensure_ascii=False))
 raise SystemExit(1 if result['defects'] else 0)
