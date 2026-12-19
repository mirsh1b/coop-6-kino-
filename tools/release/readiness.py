"""Fail closed at the release boundary. This reports missing evidence; it never
creates a ZIP, signs a reviewer in, fixes a ledger, or certifies artistic merit.
Reviewers operate the actual candidate, then U records only what was witnessed.
"""
import argparse,csv,hashlib,json,re,zipfile
from pathlib import Path
REQUIRED=('complete_reachable_inventory','actual_motion_both_views','actual_listening_both_mixes',
          'all_variants_second_reviewer','unique_stable_voice_for_every_speaker','three_visible_rank_kits_on_both_leads_and_after_reconnect','u_critical_scene_replays','full_two_client_run',
          'two_distinct_completed_routes','two_clean_windows_extractions','windows_network_two_clients',
          'chosen_role_private_media','marked_open_differences_resolved','playback_without_scene_loss_or_blocking_freezes')
REV=re.compile(r'[a-f0-9]{40}')
def digest(p):
 with p.open('rb') as src:return hashlib.file_digest(src,'sha256').hexdigest()
def rows(base,name):
 with (base/name).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
def check(base,revision,review=None,candidate=None,evidence=None):
 blocked=set()
 if not REV.fullmatch(revision):blocked.add('exact_candidate_revision_missing')
 issues=rows(base,'ISSUES.tsv');scenes=rows(base,'SCENES.tsv')
 # Historical failed observations remain available; only an explicit relevant
 # supersession record can remove them from the active release inventory.
 review=review or {};active=review.get('activeRows',[])
 indexed={(r['scene'],r['variant'],r['view'],r['build']):r for r in scenes}
 if not isinstance(active,list) or not active:blocked.add('accepted_row_inventory_missing');active=[]
 for key in active:
  if not isinstance(key,list) or len(key)!=4 or not all(isinstance(v,str) for v in key):blocked.add('invalid_active_row');continue
  row=indexed.get(tuple(key))
  if not row or row.get('build')!=revision or row.get('status')!='проверено' or row.get('reviewer','—') in ('','—'):blocked.add('unaccepted_active_view')
 if {k[2] for k in active if isinstance(k,list) and len(k)==4 and isinstance(k[2],str)}!={'denis','vera'}:blocked.add('two_role_inventory_missing')
 if any(r['state']!='закрыт' and r.get('releaseGate','required')!='diagnostic' for r in issues):blocked.add('open_or_partly_retested_issues')
 if review.get('revision')!=revision:blocked.add('review_candidate_mismatch')
 if candidate is None or not candidate.is_file():blocked.add('tested_archive_missing')
 else:
  if digest(candidate)!=review.get('archiveSha256'):blocked.add('tested_archive_digest_mismatch')
  try:
   with zipfile.ZipFile(candidate) as z:
    meta=json.loads(z.read('Patrol52/build.json'));names=z.namelist()
    if meta.get('build')!=revision or len(names)!=len(set(names)) or z.testzip():blocked.add('archive_identity_or_integrity')
    expected={'Patrol52/'+p for p in meta['files']}|{'Patrol52/build.json'}
    if expected!=set(names):blocked.add('archive_manifest_members')
    for p,s in meta['files'].items():
     if hashlib.sha256(z.read('Patrol52/'+p)).hexdigest()!=s:blocked.add('archive_manifest_member_hash')
  except (OSError,ValueError,TypeError,KeyError,zipfile.BadZipFile):blocked.add('invalid_candidate_archive')
 gates=review.get('checks') or {}
 for name in REQUIRED:
  record=gates.get(name) if isinstance(gates,dict) else None
  if not isinstance(record,dict) or record.get('result')!='pass' or record.get('reviewer') not in ('U','M1','M2','M3','M4','M5'):
   blocked.add('missing_'+name);continue
  refs=record.get('evidence')
  if not isinstance(refs,list) or not refs or evidence is None:blocked.add('unverified_evidence_'+name);continue
  for ref in refs:
   path=ref.get('file') if isinstance(ref,dict) else None;sha=ref.get('sha256') if isinstance(ref,dict) else None
   if not isinstance(path,str) or not isinstance(sha,str) or not re.fullmatch('[a-f0-9]{64}',sha):blocked.add('unverified_evidence_'+name);continue
   p=(evidence/path).resolve()
   if not p.is_relative_to(evidence.resolve()) or not p.is_file() or digest(p)!=sha:blocked.add('unverified_evidence_'+name)
 return {'revision':revision,'registeredRows':len(scenes),'unresolvedIssues':sum(r['state']!='закрыт' for r in issues),'blockingIssueCount':sum(r['state']!='закрыт' and r.get('releaseGate','required')!='diagnostic' for r in issues),'blockingChecks':sorted(blocked),'readyForFinalUReview':not blocked,'archiveCreated':False}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--qa',type=Path,default=Path(__file__).resolve().parents[2]/'qa');p.add_argument('--revision',required=True);p.add_argument('--review',type=Path);p.add_argument('--candidate',type=Path);p.add_argument('--evidence-root',type=Path);a=p.parse_args()
 result=check(a.qa,a.revision,json.loads(a.review.read_text()) if a.review else None,a.candidate,a.evidence_root)
 print(json.dumps(result,ensure_ascii=False,indent=2));raise SystemExit(0 if result['readyForFinalUReview'] else 2)
