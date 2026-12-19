"""Reproduce the office finish + two hero surface maps. Offline in the game.
Only the pinned CC0 source bytes below may be used for the room geometry.
PATROL_ART_CACHE must already be prepared; PATROL_PBR_SOURCE optionally supplies
the six verified originals without network. This script does not execute downloads.
"""
from pathlib import Path
import os,json,hashlib,urllib.request
import numpy as np
from PIL import Image,ImageFilter
from scipy.ndimage import gaussian_filter
ROOT=Path(__file__).resolve().parents[2];C=Path(os.environ['PATROL_ART_CACHE']);out=C/'tex';out.mkdir(exist_ok=True)
manifest=json.loads((ROOT/'art/sources/office-surfaces.json').read_text())
src=Path(os.environ.get('PATROL_PBR_SOURCE',str(C/'surface-source')));src.mkdir(exist_ok=True)
def rgb(a):return Image.fromarray(np.uint8(np.clip(a,0,255)),'RGB')
def save(img,n,quality=94):img.save(out/n,'JPEG',quality=quality,subsampling=0,optimize=True)
for record in manifest:
 f=src/record['file']
 if not f.exists():
  with urllib.request.urlopen(record['source'],timeout=60) as u:f.write_bytes(u.read())
 assert hashlib.sha256(f.read_bytes()).hexdigest()==record['sha256']
rng=np.random.default_rng(520701)
for target,base,tint,amp in [('plaster','painted_plaster_wall',[178,172,147],.83),('lower','painted_plaster_wall',[78,108,101],.78),('oak','wood_table',[139,106,77],.75),('veneer','wood_table',[119,89,61],.86)]:
 a=np.array(Image.open(src/(base+'_diff_1k.jpg')).convert('RGB'),dtype='f')
 mean=np.median(a.reshape(-1,3),axis=0);ratio=(a/np.maximum(mean,10.))**amp
 if base=='wood_table':
  # This is institutional veneered ply, not raw reclaimed timber: retain the
  # anisotropic grain but not every white scratch and dark wet sap pocket.
  x=np.clip(ratio,.58,1.55);ratio=.58+.42*x
 alb=ratio*np.array(tint)
 save(rgb(alb),target+'-albedo.jpg',92)
 for map,suf in [('nor_gl','normal'),('rough','rough')]:
  backup=out/(base+'-'+suf+'.jpg')
  im=Image.open(src/(base+'_'+map+'_1k.jpg')).convert('RGB')
  if map=='rough':
   raw=np.array(im,dtype='f')/255.;im=rgb(255*(.39+.58*raw))
  save(im,backup.name,92)
def src_skin(name):return next((C/'assets/skins'/name).glob('*.png'))
for name,base,grade in [('actor01','young_caucasian_male',(1.0,.965,.948)),('actor02','young_caucasian_female',(.999,.958,.945))]:
 # Preserve the licensed albedo at source resolution. Only use high frequency
 # information as microrelief: never bake broad photograph shading into depth.
 im=Image.open(src_skin(base)).convert('RGB');im.thumbnail((2048,2048),Image.Resampling.LANCZOS)
 a=np.array(im,dtype='f')/255.;l=a@np.array([.22,.65,.13],dtype='f');shape=l.shape
 smooth=gaussian_filter(l,2.4);mid=(l-smooth);stipple=rng.normal(0,.0027,shape).astype('f');levels=mid*.44+stipple
 dx,dy=np.gradient(levels);norm=np.stack([-dy*.96,dx*.96,np.ones(shape,'f')],axis=-1);norm/=np.linalg.norm(norm,axis=-1,keepdims=True)
 save(rgb((norm*.5+.5)*255),name+'-skin-normal.jpg',96)
 m=np.clip(.565+.14*(1-l)+np.clip(-mid*1.65,-.045,.07)+stipple*1.9,.51,.75)
 save(Image.fromarray(np.uint8(255*m),'L'),name+'-skin-rough.jpg',91)
 # Variation is retained rather than autocontrasted: redness, faint beard and
 # naturally cooler retained highlights are not a uniform orange tint.
 chrom=a-a.mean(-1,keepdims=True);tone=(a+chrom*.13)*np.array(grade)
 save(rgb(tone*255),name+'-skin-albedo.jpg',94)
 # Explicitly keep sclera/pupil different from coloured iris. Do not recolour
 # the whole eye green; sclera should be ivory/grey even in daylight.
 eye=Image.open(C/'assets/eyes/materials'/('brown_eye.png' if name=='actor01' else 'bluegreen_eye.png')).convert('RGB');eye.thumbnail((768,768),Image.Resampling.LANCZOS)
 e=np.array(eye,dtype='f')/255;Y=e@np.array([.25,.62,.13],dtype='f');Yx=Y[:,:,None];rel=np.clip((np.max(e,axis=2)-np.min(e,axis=2)-.026)*9,0,1)[:,:,None]
 e=e*(1-rel)+(Yx*.73+e*.27)*rel; e*=np.array([.93,.913,.894]);e=e*(1-rel*.17)
 save(rgb(e*255),name+'-eyes.jpg',94)
print('Prepared six verified source maps and two distinct full-resolution actor surfaces.')
