"""Prepare the pinned first-party production inputs and game-size texture maps.
No installer, runner or downloaded code is executed by this script.
"""
from pathlib import Path
from urllib.request import urlopen
import shutil, tarfile, zipfile, os, hashlib
from PIL import Image,ImageOps,ImageDraw,ImageEnhance
CACHE=Path(os.environ['PATROL_ART_CACHE']).resolve();CACHE.mkdir(parents=True,exist_ok=True)
PACKS=[
 ('https://codeload.github.com/makehumancommunity/mpfb2/tar.gz/232321450cb8f1090efb30dd70465c6749dc94d6','mpfb.tgz','cfe41d173f9d9f7ae8b7fa84d12b82e71ea15d10068ab848e70b29f442405b81'),
 ('https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip','system-assets.zip','b542127a8e25547c7c29c19f2d1d2adb9a664c80396ecd694095dbc8028a0107')]
for url,name,digest in PACKS:
 p=CACHE/name
 if not p.exists():
    with urlopen(url,timeout=120) as src,p.open('wb') as dst:shutil.copyfileobj(src,dst)
 with p.open('rb') as s:assert hashlib.file_digest(s,'sha256').hexdigest()==digest,f'{name} hash mismatch'
plugin=CACHE/'plugin/mpfb'
if not (plugin/'__init__.py').exists():
    with tarfile.open(CACHE/'mpfb.tgz') as f:
        for i in f:
            if '/src/mpfb/' not in i.name or not i.isfile():continue
            rel=i.name.split('/src/mpfb/',1)[1]; dest=(plugin/rel).resolve();assert dest.is_relative_to(plugin.resolve())
            dest.parent.mkdir(parents=True,exist_ok=True)
            with f.extractfile(i) as s,dest.open('wb') as t:shutil.copyfileobj(s,t)
A=CACHE/'assets'
with zipfile.ZipFile(CACHE/'system-assets.zip') as f:
 for i in f.infolist():
    dest=(A/i.filename).resolve();assert dest.is_relative_to(A.resolve())
    if not dest.exists():f.extract(i,A)
T=CACHE/'tex';T.mkdir(exist_ok=True)
def source(dirkey,mhname=None):
    find=next((A/dirkey).glob(mhname or '*.mhmat'));doc=find.read_text(errors='replace');assert 'CC0' in doc[:2000],str(find)
    return find.parent/next(i.split(maxsplit=1)[1] for i in doc.splitlines() if i.startswith('diffuseTexture '))
def process(src,output,limit=768,recolor=None,slit=False):
    image=Image.open(src).convert('RGBA' if str(output).endswith('.png') else 'RGB');image.thumbnail((limit,limit),Image.Resampling.LANCZOS)
    if recolor:
        alpha=image.getchannel('A') if 'A' in image.getbands() else None
        image=ImageOps.colorize(ImageOps.grayscale(image),*recolor)
        if alpha:image.putalpha(alpha)
    if slit:
        w,h=image.size;d=ImageDraw.Draw(image);d.line((.73*w,.3*h,.69*w,.7*h),fill=(0,0,0,0),width=max(1,int(.008*w)))
    image.save(T/output,quality=88,optimize=True)
for nm in ('young_caucasian_male','young_caucasian_female','middleage_caucasian_male'):process(source('skins/'+nm),nm+'.jpg',1536)
for nm in ('brown','bluegreen','brownlight'):process(source('eyes/materials',nm+'.mhmat'),'eye_'+nm+'.jpg',512)
for nm in ('eyebrow001','eyebrow005','eyebrow011'):process(source('eyebrows/'+nm),nm+'.png',512)
process(source('eyebrows/eyebrow005'),'eyebrow005_slit.png',512,slit=True)
for nm in ('short01','ponytail01','short02'):
 process(source('hair/'+nm),nm+'.png',768,recolor=(('#171517','#795d46') if nm!='ponytail01' else ('#251f1e','#91785f')))
process(source('clothes/male_casualsuit01'),'male_casualsuit01.jpg',1024,recolor=('#151f2c','#708599'))
process(source('clothes/male_worksuit01'),'male_worksuit01.jpg',1024)
process(source('clothes/shoes03'),'boots.jpg',512)
process(source('teeth/teeth_base'),'teeth.jpg',512)
# Original uniform palettes, using the licensed source weave/creases; the
# same garment's explicitly named CC0 tangent normal supplies stitched relief.
for key,palette in {'trainee':('#2e414a','#8ca3a4'),'patrol':('#1e323d','#7a92a2'),'elite':('#1d2c31','#626f70')}.items():
 process(source('clothes/male_casualsuit01'),'uniform-'+key+'.jpg',1024,recolor=palette)
clothDef=(A/'clothes/male_casualsuit01/male_casualsuit01.mhmat').read_text();assert 'CC0' in clothDef[:1600]
normalname=next(l.split(maxsplit=1)[1] for l in clothDef.splitlines() if l.startswith('normalmapTexture '))
process(A/'clothes/male_casualsuit01'/normalname,'uniform-normal.jpg',1024)
# Original closely woven fabric, chalked edges, horizontal pockets and seam pairs.
import random
rng=random.Random(52);w,h=352,512
weave=Image.new('RGB',(w,h));pix=weave.load()
for y in range(h):
 for x in range(w):
  fade=5*(1-max(0,min(1,min(x,w-1-x,y,h-1-y)/14)))
  n=rng.randrange(-3,4)+(2 if (x+y%3)%4<2 else -1)+(2 if y%5<2 else -1)+round(fade)
  pix[x,y]=(36+n,47+n,52+n)
dr=ImageDraw.Draw(weave)
for yy in (72,176,248,326,405):
 dr.rounded_rectangle((13,yy,339,yy+22),radius=4,fill=(45,55,59),outline=(24,31,34),width=2)
 for xx in range(20,333,10):
  dr.line((xx,yy+3,xx+5,yy+3),fill=(83,89,85),width=1)
for xx in (7,11,340,344):
 for y in range(5,507,8):dr.line((xx,y,xx,y+4),fill=(74,83,83))
weave.save(T/'vest-weave.jpg',quality=92,optimize=True)
# Fresher grey-green iris for V; luminance/pupil and iris structure stay intact.
eye=T/'eye_bluegreen.jpg';pupil=Image.open(eye).convert('RGB');ImageEnhance.Color(pupil).enhance(.47).save(eye,quality=93,optimize=True)
from cast_profiles import CAST,COATS
for key,v in CAST.items():
 name=v['skin'];dest=T/(name+'.jpg')
 if not dest.exists():process(source('skins/'+name),name+'.jpg',1536)
 name=v['eyes'];dest=T/('eye_'+name+'.jpg')
 if not dest.exists():process(source('eyes/materials',name+'.mhmat'),'eye_'+name+'.jpg',512)
 name=v['brow'];dest=T/(name+'.png')
 if not dest.exists():process(source('eyebrows/'+name),name+'.png',512)
 name=v['hair'];tag=v.get('hairtex',name);dest=T/(tag+'.png')
 if not dest.exists():process(source('hair/'+name),tag+'.png',768,recolor=('#414146','#b4b1a6') if tag.startswith('silver') else (('#353333','#99958c') if tag.startswith('grey') else ('#201d1b','#8e765d')))
 name=v['clothes'];tag=v.get('coat',name);dest=T/(tag+'.jpg')
 if not dest.exists():process(source('clothes/'+name),tag+'.jpg',1024,recolor=COATS.get(tag))
print('verified inputs; prepared',len(list(T.iterdir())),'local texture maps')
