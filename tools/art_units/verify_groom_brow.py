"""Check the brow-only pilot exact, then optionally reproduce the asset bytes."""
from pathlib import Path
import argparse,json
from tempfile import TemporaryDirectory
from real_groom_fit import Glb,SCOPED,named,fit


def verify(infile,outfile,key):
 a=Glb(infile.read_bytes());b=Glb(outfile.read_bytes());actor=key.split('_')[0]
 _,_,p=named(a,actor+'_eyebrows');index=p['attributes']['POSITION']
 x,y=[g.doc['accessors'][index] for g in (a,b)]
 assert x.keys()==y.keys() and x['count']==y['count']==124
 assert all(x[k]==y[k] for k in x if k not in ('min','max'))
 assert all(a.doc[k]==b.doc[k] for k in a.doc if k!='accessors')
 assert a.doc['accessors'][:index]==b.doc['accessors'][:index] and a.doc['accessors'][index+1:]==b.doc['accessors'][index+1:]
 view=a.doc['bufferViews'][x['bufferView']];off=view.get('byteOffset',0)+x.get('byteOffset',0);end=off+12*x['count']
 assert a.raw[:off]==b.raw[:off] and a.raw[end:]==b.raw[end:]
 assert a.raw[off:end]!=b.raw[off:end]
 return dict(asset=key,physicalPositionValuesTouched=x['count']*3,allOtherGeometryRigMapsBytesExact=True)


if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('candidate',type=Path);p.add_argument('--rebuild',action='store_true');u=p.parse_args();rows=[]
 for key in SCOPED:
  f=key+'.glb';a=u.source/f;b=u.candidate/f;x=verify(a,b,key)
  if u.rebuild:
   with TemporaryDirectory(prefix='p52-brow-check-') as name:
    dest=Path(name)/f;x['proof']=fit(key,a,dest)
    assert dest.read_bytes()==b.read_bytes()
  rows.append(x)
 print(json.dumps(rows,ensure_ascii=False,indent=2))
