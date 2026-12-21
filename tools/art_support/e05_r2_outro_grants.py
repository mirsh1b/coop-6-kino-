"""Exercise the normal route against production disk catalogs and seat-private media.
Run after integrator's add-only merge: python tools/art_support/e05_r2_outro_grants.py
"""
from pathlib import Path
import sys,json,struct,math
ROOT=Path(__file__).resolve().parents[2];sys.path.extend([str(ROOT),str(Path(__file__).parent)]);from server.campaign import Campaign; from server.rules import initial_world; from server.media import MediaAccess;from e05_r2_outro_score import generate,ROOTS

def route(c,answers):
 recipe=json.loads((ROOT/'story/tests/routes/a.json').read_text());recipe['E05.C04']=dict(zip(('denis','vera'),answers));w=initial_world();sid=c.start;clock=0
 while sid!='E05.S05':
  sc=c.scenes[sid];w['visited'].append(sid);old=dict(w['actors']);d=sc.get('decision');k=d['key'] if d else None;a=recipe[k] if k else {};clock+=sc['durationMs'];
  if d:
   first='vera' if d.get('order')=='veraFirst' else 'denis'
   for r in ('denis','vera'):
    pending={first:a[first]} if d.get('order','parallel')!='parallel' and first!=r else {};assert a[r] in {v['id'] for v in c.options(sid,r,w,pending)['options']}
  nxt=c.transition(sid,w,a)
  if k:w['history'][k]={'answers':dict(a),'scene':sid,'actors':old,'next':nxt,'atMs':clock}
  sid=nxt
 return w

def glb(file):
 b=file.read_bytes();assert b[:4]==b'glTF';return json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]])
def main():
 c=Campaign.from_disk(ROOT);rows,files=generate();assert set(rows['shots'])=={'E05.S05.P01','E05.S05.P02','E05.S05.P05','E05.S05.P06'};assert all(c.visual[k]==v for k,v in rows['shots'].items())
 for name,want in files.items():assert json.loads((ROOT/name).read_text())==want
 for options,starts in [(('D1','V1'),(1,2)),(('D2','V1'),(3,4)),(('D3','V1'),(7,8))]:
  w=route(c,options);media=MediaAccess(ROOT/'assets')
  for i,(r,o,doc) in enumerate([('denis','vera','d'),('vera','denis','v')]):
   media.begin(r,('E05',r,tuple(options)));p=c.project('E05.S05',r,w,{},lambda x:media.issue(r,x),lambda x:media.cache_key(r,x));assert [j['id'] for j in p['shots']]==[f'E05.S05.P{starts[i]:02}',f'E05.S05.P{5+i:02}'];assert [(j['atMs'],j['durationMs']) for j in p['shots']]==[(0,22000),(22000,16000)];assert len(p['cues'])==5 and all(v.get('url') for v in p['cues']);assert not p.get('decision');assert not any(cue.get('missingAudio') for cue in p['cues']);
   def own(url):
    token=url.rsplit('/',1)[1];file=media.resolve(r,token);assert file and file.is_file() and not media.resolve(o,token);return file
   if starts==(1,2):
    v=p['shots'][0]['visual'];assert own(v['clipUrl']).name==f'e05_r2_outro_p{1+i:02}.json';j=glb(own(v['dressing']['modelUrl']));names={n.get('name') for n in j['nodes']};assert {'review_blue_case','review_blue_lid','out_original','out_excerpt','out_original_tray','out_extract_tray','out_paper_seal'}<=names;assert not {'out_manifest_d','out_manifest_v'}&names
   else:
    v=p['shots'][0]['visual'];clip=own(v['clipUrl']);fresh=json.loads(clip.read_text());j=glb(own(v['dressing']['modelUrl']));names={n.get('name') for n in j['nodes']}
    assert clip.name==f'e05_r2_outro_p{starts[i]:02}.json' and fresh['duration']==22
    assert not {'out_manifest_d','out_manifest_v','out_original','out_excerpt','out_paper_seal'}&names
    if starts==(3,4):
     assert {'s05_return_wallet','s05_empty_rail','s05_short_tray','s05_short_excerpt'}<=names
     assert not ({'s05_common_original','s05_common_copy','s05_empty_promise'}&names)
    else:
     assert {'s05_common_original','s05_common_copy','s05_dry_stamp','s05_dry_index_a','s05_dry_index_b'}<=names
     assert ('s05_empty_promise' in names)==(r=='denis')
     assert ('s05_empty_promise' in fresh['props'])==(r=='denis')
     assert 's05_return_wallet' not in names and 's05_short_excerpt' not in names
    splice=json.loads((ROOT/c.visual[f'E05.S05.P{5+i:02}']['clip']).read_text())
    for person in ('denis','vera','archivist'):
     x,y=fresh['actors'][person],splice['actors'][person]
     for k in ('root','neck','spine'):assert x[k][-1][1:]==y[k][0][1:]
     for k in ('l','r'):assert x['feet'][k][-1][1:]==y['feet'][k][0][1:]
     for h in x.get('hands',{}):assert x['hands'][h]['keys'][-1][1:]==y['hands'][h]['keys'][0][1:]

   v=p['shots'][1]['visual'];assert own(v['clipUrl']).name==f'e05_r2_outro_p{5+i:02}.json';j=glb(own(v['dressing']['modelUrl']));nn={n.get('name') for n in j['nodes']};assert {f'out_manifest_{doc}','out_manifest_glass','out_stamp1','out_stamp2','out_stamp3','out_threshold'}<=nn;assert not ({'out_original','out_excerpt','out_manifest_'+('v' if i==0 else 'd')}&nn)
   assert own(v['modelUrl']).name=='e05_reading.glb' and {a['role'] for a in v['cast']}=={'denis','vera','archivist'};assert all(own(a['modelUrl']) for a in v['cast']);assert all(a['uniformTier']=='trainee' for a in v['cast'] if a['role'] in ['denis','vera']);assert c.transition('E05.S05',w,{})=='E05.S06'
 initial=files['assets/visual/clips/e05_r2_outro_p01.json'];final=files['assets/visual/clips/e05_r2_outro_p05.json'];assert initial['camera']!=files['assets/visual/clips/e05_r2_outro_p02.json']['camera'] and final['camera']!=files['assets/visual/clips/e05_r2_outro_p06.json']['camera'];
 for actor in ('denis','vera','archivist'):
  x,y=initial['actors'][actor],final['actors'][actor]
  for k in ('root','neck','spine'):assert x[k][-1][1:]==y[k][0][1:]
  for side in ['r','l']:assert x['feet'][side][-1][1:]==y['feet'][side][0][1:]
  for side in x.get('hands',{}):assert x['hands'][side]['keys'][-1][1:]==y['hands'][side]['keys'][0][1:]
 assert all(final['actors'][r]['root'][-1][2]>3.90 for r in ('denis','vera'));print('6 production projections / 3 legal outcomes. All 8 declared plans have a role-exact real clip; 38 s/seat in all 3 routes. Cast, hand/foot/editor seam, opposite-role and alternatives remain isolated. Not an artistic screening.')
if __name__=='__main__':main()
