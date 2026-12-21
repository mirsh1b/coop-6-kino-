import argparse,json,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('checkout',type=Path);p.add_argument('recipe',type=Path);p.add_argument('output',type=Path);args=p.parse_args();r=args.checkout.resolve();sys.path[:0]=[str(r),str(r/'tools/qa')];import checkpoint_preflight as cp
c=cp.Campaign.from_disk(r);w,*_=cp._prefix(c,json.loads(args.recipe.read_bytes()),'E08.S03');out={}
for role in ('denis','vera'):
 v=c.project('E08.S03',role,w,{},lambda p:p)['shots'][0]['visual'];out[role]={'model':v['modelUrl'],'dressing':{'model':v['dressing']['modelUrl']},'clip':v['clipUrl'],'cast':[{'role':a['role'],'model':a['modelUrl'],'tier':a.get('uniformTier','trainee')} for a in v['cast']]}
args.output.write_text(json.dumps(out))
