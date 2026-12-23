"""Author the relief trolley’s reusable public folding deck.

Uses the already-distributed oak scan from set01. The mesh remains parented to
its moving chassis; licensed artwork, transforms, wheels and role-specific
role-specific inserts remain byte-for-byte unchanged in their original GLBs.
"""
from pathlib import Path
from math import sin, cos, pi
import random, io
from PIL import Image, ImageOps
from e03_court_model import Model
from e06_wait_props import unpack
V=Path('assets/visual')
NODE='shelter_folded_platform'

def grain(root):
    g,b=unpack(root/V/'set01.glb');im=next(x for x in g['images'] if x['name']=='oak-albedo');view=g['bufferViews'][im['bufferView']];off=view.get('byteOffset',0)
    original=Image.open(io.BytesIO(b[off:off+view['byteLength']])).convert('RGB')
    # Each board takes one uninterrupted strip, never a repeated set of painted seams.
    # Horizontal grain and real pore detail are preserved, with a lightly greyed worn finish.
    crop=original.crop((0,160,original.width,216));crop=Image.blend(crop,ImageOps.grayscale(crop).convert('RGB'),.32)
    out=io.BytesIO();crop.save(out,'JPEG',quality=92,subsampling=0);return out.getvalue()

def build(root):
    m=Model();m.maps['cartgrain']=('image/jpeg',grain(root));m.mat('cart_deck_wood','e0d9c8',.79,0,'cartgrain');m.mat('cart_deck_ply','a79478',.82);m.mat('cart_side_zinc','798480',.41,.63);m.mat('cart_dark_frame','45534f',.57,.48);m.mat('cart_pin','a9aba3',.37,.61);m.mat('cart_slot','393934',.88);m.mat('cart_scuff','82796b',.86);m.mat('cart_reflector','bc773b',.41,.12)
    oak='cart_deck_wood';rng=random.Random(60602)
    # Milled top edges are tiny but catch light as a board turns through the lens.
    for i in range(7):
        x=(i-3)*.153;dx=.074;dy=.284;z=.295+(.00045*sin(2.1*i)); bevel=.0024
        base=[(x-dx,-dy,.231),(x+dx,-dy,.231),(x+dx,dy,.231),(x-dx,dy,.231)]
        edge=[(xx,yy,z-bevel)for xx,yy,zz in base];top=[(x+(xx-x)*(1-bevel/dx),yy*(1-bevel/dy),z)for xx,yy,zz in base];u0=rng.uniform(.012,.275);u1=u0+.675;v0=rng.uniform(.035,.18);v1=v0+.79
        uv=[(u0,v0),(u0,v1),(u1,v1),(u1,v0)]
        if i%2:uv=[(1-u,1-v)for u,v in uv]
        m.quad(NODE,oak,*top,uv);m.quad(NODE,'cart_deck_ply',*base[::-1]);
        for k in range(4):
            j=(k+1)%4;m.quad(NODE,'cart_deck_ply',base[k],base[j],edge[j],edge[k]);m.quad(NODE,'cart_deck_ply',edge[k],edge[j],top[j],top[k])
        for side in (-1,1):
            y=side*.209;dia=.008;h=z+.0008;m.tube(NODE,'cart_dark_frame',(x,y,z-.0005),(x,y,h),dia,14);m.tube(NODE,'cart_pin',(x,y,h),(x,y,h+.001),dia*.83,12)
            # Recessed slotted cap, varied natural orientation; no floating decals.
            q=rng.random()*pi;cx=.0043*cos(q);cy=.0043*sin(q);th=.0008
            m.quad(NODE,'cart_slot',(x-cx+th*sin(q),y-cy-th*cos(q),h+.0011),(x+cx+th*sin(q),y+cy-th*cos(q),h+.0011),(x+cx-th*sin(q),y+cy+th*cos(q),h+.0011),(x-cx-th*sin(q),y-cy+th*cos(q),h+.0011))
    # Fold line cleats sit in two board joins and can actually take the load;
    # two separate leaves and a jointed pin instead of a texture mark.
    for cx in (-.2295,.2295):
        cy=.025
        for s in (-1,1):
            m.box(NODE,'cart_side_zinc',(cx+s*.024,cy,.298),(.042,.078,.004));
            for yy in (cy-.024,cy+.024):m.tube(NODE,'cart_dark_frame',(cx+s*.028,yy,.299),(cx+s*.028,yy,.3022),.0044,10)
        for j in range(3):m.tube(NODE,'cart_pin',(cx,cy-.039+j*.026,.305),(cx,cy-.015+j*.026,.305),.0058,12)
    # Braced rails, bolted feet and inset amber reflectors. Wheel rotation remains on its original axles.
    for s in (-1,1):
        x=s*.43;m.box(NODE,'cart_side_zinc',(x,-.223,.235),(.068,.118,.008));
        for xx in (x-.026,x+.026):m.tube(NODE,'cart_pin',(xx,-.208,.239),(xx,-.208,.244),.0054,8)
        m.tube(NODE,'cart_side_zinc',(x,-.272,.379),(x,-.185,.239),.007,12);m.tube(NODE,'cart_dark_frame',(x,-.361,.791),(x,-.367,.82),.019,16)
        x=s*.568;m.box(NODE,'cart_dark_frame',(x,-.046,.283),(.004,.15,.035));m.box(NODE,'cart_reflector',(x+s*.003,-.046,.284),(.003,.136,.022));
    return m

if __name__=='__main__':
    # The deck is stored in the shared public shell, never replicated in role files.
    from e06_cart_district import create
    print('updated public locations:',create())
