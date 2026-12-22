"""Reproducible, material-only High pass on original licensed Patrol52 GLBs.

The existing CC0 actor textures (see art/SOURCES.md) are the only image input;
no visual reference screenshot, outside artwork, model, rig or motion is copied.
No UV, geometry, skeleton, LOD, camera or runtime change.
Read the original versions from a pristine checkout or a pinned Git ref.
"""
from pathlib import Path
import argparse, io, json, re, subprocess
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

ACTORS=('actor01','actor07_e08_take','actor08','actor09','actor15')
ASSETS='assets/visual/'
SEED=520410

from glb_material_io import Glb, packet, im_rgb, luma, smooth

def profile(n,stem):
 if n==stem+'_skin':return 'skin'
 if n.startswith(stem+'_eyebrow'):return 'brow'
 if n==stem+'_low-poly':return 'eye'
 if re.fullmatch(stem+'_(?:short|bob|braid|ponytail|long|afro)[a-z0-9_]*',n):return 'hair'
 if n.startswith(stem+'_') and ('suit' in n or 'shorts' in n):return 'cloth'
 if n.startswith(('Municipal vest |','Kit canvas |','Kit serge |','Kit wax shell |')):return 'cloth'
 return None

def albedo(im,kind,rng):
 x=im_rgb(im);l=luma(x);raw=x.copy();a=None
 if kind in ('brow','hair'):
  assert 'A' in im.getbands(),'no alpha texture'
  a=np.asarray(im.getchannel('A'),dtype='f')/255
  # The shipping stage's .31 mask used to discard almost every soft edge.
  # Recover only authored nonzero strands, not an enlarged silhouette.
  d=(.30 if kind=='brow' else .23)*smooth(a,.14,.39)*(1-smooth(a,.65,.95))
  a=np.minimum(1,a+d)
  strands=l-gaussian_filter(l,1.8)
  # Individual strands pick up subtle shade instead of looking lacquered.
  out=l[:,:,None]+(x-l[:,:,None])*.81+strands[:,:,None]*(.52 if kind=='hair' else .16)
  out*=.91 if kind=='brow' else .96
  out=np.where((a>0)[:,:,None],out,x)
 elif kind=='eye':
  # Keep the original painted iris and pupil in the same UV positions.
  chrom=x.max(2)-x.min(2);sclera=smooth(l,.51,.89)*(1-smooth(chrom,.07,.29))
  cool=1-smooth(l,.44,.74)
  out=x*(1-.073*sclera[:,:,None]);out=l[:,:,None]+(out-l[:,:,None])*(1-.17*cool[:,:,None])
  out=np.clip(out,0,1)
 elif kind=='skin':
  # Keep actual skin/age/colour differences. Pick up delicate photograph
  # pores and existing warm/cool variation, rather than a foundation tint.
  detail=np.clip(l-gaussian_filter(l,1.52),-.038,.044)
  tone=np.clip(l-gaussian_filter(l,15),-.11,.14)
  var=gaussian_filter(rng.normal(0,1,l.shape).astype('f'),2.1)*.013
  out=(x+detail[:,:,None]*np.array([.38,.33,.31],dtype='f')+
       tone[:,:,None]*np.array([.055,.042,.049],dtype='f')+var[:,:,None])
  oversat=smooth(x.max(2)-x.min(2),.15,.42);out=l[:,:,None]+(out-l[:,:,None])*(1-.08*oversat[:,:,None])
 elif kind=='cloth':
  # Show the true seam/crease positions on the clothing map. Fibre content is
  # in its differentiated normal/roughness maps, not a sharp painted overlay.
  h,w=l.shape
  shape=rng.normal(0,1,(h,w)).astype('f')
  irregular=gaussian_filter(shape,6.1)*.062
  seams=np.clip(l-gaussian_filter(l,3.8),-.06,.06)
  out=x*(1+np.clip(irregular,-.025,.025)[:,:,None]) + .29*seams[:,:,None]
  out=l[:,:,None]+(out-l[:,:,None])*.92
 else:raise ValueError(kind)
 return out,a,float(np.abs(out-raw).mean())

def surface(im,kind,rng):
 q=im.convert('RGB');q.thumbnail((512,512),Image.Resampling.LANCZOS)
 x=im_rgb(q);l=luma(x)
 fine=l-gaussian_filter(l,1.48);fold=l-gaussian_filter(l,6.3)
 h,w=l.shape
 if kind=='cloth':
  v,u=np.meshgrid(np.linspace(0,1,h,endpoint=False),np.linspace(0,1,w,endpoint=False),indexing='ij')
  phase=gaussian_filter(rng.normal(0,1,(h,w)),4.9)
  grain=.009*np.sin(2*np.pi*(u*79+v*5)+phase*1.9)+.005*np.sin(2*np.pi*(v*103-u*8)+phase*2.7)
  height=fold*.64+fine*.34+grain
  r=np.clip(.87+.16*(1-l)+ np.clip(-fold*.63,-.085,.078)+grain*.87,.75,.995)
  scale=.58
 else:
  pores=gaussian_filter(rng.normal(0,1,(h,w)).astype('f'),.64)*.009
  height=fold*.125+fine*.36+pores
  r=np.clip(.48+.19*(1-l)+np.clip(-fold*.61,-.064,.081)+pores*.60,.46,.74)
  scale=.46
 sy,sx=np.gradient(height)
 sx=np.clip(-1.88*sx,-.31,.31);sy=np.clip(1.88*sy,-.31,.31)
 normal=np.stack([sx,sy,np.ones_like(sx)],axis=-1);normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
 # glTF uses the green slot for roughness and blue for metallic. These are
 # dielectric cloth and skin, so B stays exactly black; R is unused.
 orm=np.repeat(np.ones(r.shape)[...,None],3,axis=-1);orm[:,:,1]=r;orm[:,:,2]=0
 return normal*.5+.5,orm,scale

def pass_one(path,source,out):
 g=Glb(source);stem=path.split('_e08_')[0];summary=[];count=0
 for i,m in enumerate(g.doc['materials']):
  kind=profile(m.get('name','').lower() if not m.get('name','').startswith(('Municipal','Kit')) else m['name'],stem)
  p=m.get('pbrMetallicRoughness',{});base=p.get('baseColorTexture')
  if not kind or not base:continue
  # The candidate is defined relative to original material names. Detect an
  # already-applied media file rather than increasing maps on every rebuild.
  marker=(m.get('extras') or {}).get('p52RealMaterial')
  if marker is not None:raise ValueError('rebuild from original bytes, not a previous derivative')
  im=g.source_for(base['index']);rng=np.random.default_rng(SEED+i*177+sum(ord(x) for x in stem))
  if kind in ('brow','hair') and 'A' not in im.getbands():continue
  rgb,alpha,delta=albedo(im,kind,rng)
  mat_name=m['name'];sz=im.size
  cooked,mime=packet(rgb,alpha,91)
  baseidx=base['index'];base['index']=g.replace_albedo(baseidx,cooked,mime,mat_name+' | natural tone')
  if kind in ('brow','hair'):
   m['alphaMode']='MASK';m['alphaCutoff']=.31
  maps=[]
  if kind in ('skin','cloth'):
   need_n='normalTexture' not in m;need_r='metallicRoughnessTexture' not in p
   if need_n or need_r:
    nrm,mr,scale=surface(im,kind,rng)
    if need_n:
     raw,mime=packet(nrm,quality=95)
     m['normalTexture']={'index':g.texture(raw,mime,mat_name+' | tactile relief',baseidx),'scale':scale}
     maps.append('normal')
    if need_r:
     # Roughness varies across cloth panels, not at geometric pore frequency.
     # A quarter-RGBA sheet preserves that response and caps texture residency.
     rounded=Image.fromarray(np.uint8(np.rint(mr*255)),'RGB')
     rounded.thumbnail((256,256),Image.Resampling.LANCZOS)
     with io.BytesIO() as data:
      rounded.save(data,'PNG',optimize=True)
      raw,mime=data.getvalue(),'image/png'
     p['metallicRoughnessTexture']={'index':g.texture(raw,mime,mat_name+' | dry or worn roughness',baseidx)}
     # Source finishMaterial already governs the stage's velvet/canvas base.
     # Map data expresses variation where the existing renderer's roughness
     # is not overridden. Existing hero normal/roughness maps stay untouched.
     p['roughnessFactor']=1.
     p['metallicFactor']=0.
     maps.append('roughness')
  m.setdefault('extras',{})['p52RealMaterial']=1
  item=dict(material=mat_name,kind=kind,albedoSize=sz,meanAlbedoDeltaSRGB=round(255*delta,2),added=maps)
  if alpha is not None:
   a0=np.asarray(im.getchannel('A'))/255;item.update(aboveStageCutoff=[int((a0>=.31).sum()),int((alpha>=.31).sum())],blankPixelsKept=bool(np.all(alpha[a0==0]==0)))
  summary.append(item);count+=1
 if count==0:raise ValueError('no eligible original textured materials in '+path)
 data=g.finish();out.write_bytes(data)
 return {'asset':path,'sourceBytes':len(source),'candidateBytes':len(data),
         'addedImageBytes':len(data)-len(source),'surfaces':summary}

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('assets',nargs='*',choices=ACTORS)
 p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[2]);p.add_argument('--from-ref')
 p.add_argument('--output',type=Path,required=True,help='generate .glb files in this directory (not source tree by default)')
 a=p.parse_args();a.output.mkdir(exist_ok=True,parents=True)
 reports=[]
 for k in a.assets or ACTORS:
  basename=k+'.glb';rel=ASSETS+basename
  raw=(subprocess.check_output(['git','-C',str(a.root),'show',a.from_ref+':'+rel])
       if a.from_ref else (a.root/rel).read_bytes())
  reports.append(pass_one(k,raw,a.output/basename))
 print(json.dumps(reports,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
