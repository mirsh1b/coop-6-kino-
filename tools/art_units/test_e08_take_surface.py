"""Numerical E08 material regression; rendering and viewing are separate."""
import hashlib,json,sys
from pathlib import Path
import numpy as np
from e08_take_surface import Glb

def inspect(source,reference=None):
 def obj(p):return Glb(Path(p).read_bytes())
 a=obj(source);h=next(m for m in a.doc['materials'] if m['name']=='actor07_short03');eye=next(m for m in a.doc['materials'] if m['name']=='actor07_low-poly')
 assert h.get('normalTexture') and h['pbrMetallicRoughness'].get('metallicRoughnessTexture') and h['extensions']['KHR_materials_anisotropy']['anisotropyStrength']<.4
 assert .07<eye['extensions']['KHR_materials_clearcoat']['clearcoatRoughnessFactor']<.15 and not eye.get('emissiveFactor')
 report={'verticesChangedByMaterialPass':None,'rigUnchangedCompared':False,'hairAlphaIdentical':None,'irisScleraImageIdentical':None}
 if reference:
  b=obj(reference);name=lambda d,n:next(m for m in d.doc['materials'] if m['name']==n)
  def base(g,m):return np.array(g.source_for(m['pbrMetallicRoughness']['baseColorTexture']['index']).convert('RGBA'))
  def buf(g,v):
   o=v.get('byteOffset',0);return bytes(g.raw[o:o+v['byteLength']])
  ba=base(a,h);bb=base(b,name(b,h['name']))
  assert np.array_equal(ba[:,:,3],bb[:,:,3]);valid=bb[:,:,3]>200
  diff=np.abs(ba[:,:,:3].astype('i2')-bb[:,:,:3].astype('i2'))[valid];assert 3<float(np.mean(diff))<18
  assert np.array_equal(base(a,eye),base(b,name(b,eye['name'])))
  for k in ('nodes','skins','meshes','accessors'):assert a.doc[k]==b.doc[k],k
  # The source contains sparse facial morphs as well as ordinary accessor
  # buffers. Compare all existing non-image views, not just rest vertices.
  imageviews={v.get('bufferView') for v in b.doc['images']}
  for i,v in enumerate(b.doc['bufferViews']):
   if i not in imageviews:assert buf(a,a.doc['bufferViews'][i])==buf(b,v),i
  report.update(verticesChangedByMaterialPass=0,rigUnchangedCompared=True,hairAlphaIdentical=True,irisScleraImageIdentical=True,opaqueHairAverageAbsByteChange=round(float(diff.mean()),2))
 print(json.dumps(report))
if __name__=='__main__':inspect(*sys.argv[1:3])
