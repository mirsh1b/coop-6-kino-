"""Private, local test handoff for two independent role reviewers.
A reviewer gets the presentation of their own visible ballot; never polls a game
endpoint or reads the other role. No automated answer or delay. Not shipped.
"""
from pathlib import Path
import json,os,re
VALID=re.compile(r'^[A-Za-z0-9._-]{1,72}$')
def request(folder,seat,rev,decision):
 if seat not in ('denis','vera') or type(rev) is not int or not VALID.fullmatch(decision['key']):raise ValueError('bad ballot identity')
 out=Path(folder)/seat;out.mkdir(parents=True,exist_ok=True)
 q=out/(str(rev)+'-'+decision['key']+'.question.json')
 if not q.exists():
  visible={'sceneRev':rev,'key':decision['key'],'prompt':decision['prompt'],'options':[{'id':a['id'],'label':a['label']} for a in decision['options']]}
  # Private test output directory, never in the release or runtime service.
  tmp=q.with_suffix('.tmp');tmp.write_text(json.dumps(visible,ensure_ascii=False,indent=2));os.chmod(tmp,0o600);os.replace(tmp,q)
 reply=out/(str(rev)+'-'+decision['key']+'.answer.json')
 if not reply.is_file():return None
 data=json.loads(reply.read_text())
 if set(data)!=set(('key','sceneRev','option')) or data.get('sceneRev')!=rev or data.get('key')!=decision['key'] or data.get('option') not in [r['id'] for r in decision['options']]:raise ValueError('invalid visible answer')
 return data['option']
