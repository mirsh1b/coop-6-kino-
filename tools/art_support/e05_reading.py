"""Build the E05 public reading room. Blender Z-up, metres; no network or new external inputs.

blender -b -t 2 -P tools/art_support/e05_reading.py -- assets/visual/e05_reading.glb
Static details are batched by room band. Each story object has one named pivot, at
the contact point specified in art/support/e05_reading.json. No names on receipts.
"""
from pathlib import Path
import math, json, os, struct, sys, tempfile, random, zlib
import bpy
from mathutils import Vector
from math import sin, cos, pi

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(sys.argv[sys.argv.index('--')+1]).resolve() if '--' in sys.argv else ROOT/'assets/visual/e05_reading.glb'
OUT.parent.mkdir(exist_ok=True,parents=True)
rng=random.Random(520506)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete()
tmp=tempfile.TemporaryDirectory()
# Same shipped, licensed CC0 scanned surface source as the duty room; no downloads.
raw=(ROOT/'assets/visual/set01.glb').read_bytes();nj=struct.unpack_from('<I',raw,12)[0];doc=json.loads(raw[20:20+nj])
binat=20+nj+8
images={}
for im in doc['images']:
    k=im['name']
    if k not in ('oak-albedo','wood_table-normal','wood_table-rough','plaster-albedo','painted_plaster_wall-normal','painted_plaster_wall-rough'):continue
    view=doc['bufferViews'][im['bufferView']];off=binat+view.get('byteOffset',0)
    p=Path(tmp.name)/(k+('.jpg' if im['mimeType']=='image/jpeg' else '.png'));p.write_bytes(raw[off:off+view['byteLength']])
    image=bpy.data.images.load(str(p));image.name=k
    if 'albedo' not in k:image.colorspace_settings.name='Non-Color'
    image.pack();images[k]=image
# Authored repeating cardboard fibres and irregular woven cloth, in addition to the licensed scans.
def png_rgb(name,rows,side):
    def chunk(tag,data):return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data)&0xffffffff)
    data=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',side,side,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(b'\0'+v for v in rows),6))+chunk(b'IEND',b'')
    p=Path(tmp.name)/(name+'.png');p.write_bytes(data);im=bpy.data.images.load(str(p));im.name=name
    if not name.endswith('albedo'):im.colorspace_settings.name='Non-Color'
    im.pack();images[name]=im
for k in ('kraft','cloth'):
    n=256;pr=random.Random(582 if k=='kraft' else 647)
    height=[]
    for y in range(n):
        row=[]
        for x in range(n):
            weave=(sin(2*pi*x*69/n+.45*sin(2*pi*y*3/n))*sin(2*pi*y*43/n+.48*sin(2*pi*x*5/n)))
            grain=.22*sin(2*pi*y*51/n+.7*sin(2*pi*x*3/n))+.17*sin(2*pi*y*31/n+.17*sin(2*pi*x*2/n))+.15*sin(2*pi*x*11/n)
            row.append((grain if k=='kraft' else .7*weave+.18*sin(2*pi*y*24/n))+.16*pr.uniform(-1,1))
        height.append(row)
    al=[];norm=[];rou=[]
    for y in range(n):
        a,b,c=bytearray(),bytearray(),bytearray()
        for x in range(n):
            h=height[y][x];av=int(max(0,min(255,(226 if k=='kraft' else 232)+h*24)))
            a.extend((av,av,av));dx=height[y][(x+1)%n]-height[y][(x-1)%n];dy=height[(y+1)%n][x]-height[(y-1)%n][x]
            v=Vector((-dx*.34,-dy*.34,1)).normalized();b.extend(tuple(int(127.5+127.5*t) for t in v))
            val=int(203+min(35,max(-35,h*28)));c.extend((val,val,val))
        al.append(a);norm.append(b);rou.append(c)
    for suf,d in [('albedo',al),('normal',norm),('rough',rou)]:png_rgb(k+'-'+suf,d,n)
def lin(v):
    x=v/255;return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
def colour(s):
    return (*[lin(int(s[i:i+2],16)) for i in (0,2,4)],1)
materials={}
def addmat(key,c,rough=.7,metal=0,emit=0,maps=None):
    m=bpy.data.materials.new(key);m.use_nodes=True;m.diffuse_color=colour(c);p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=colour(c);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    if emit:p.inputs['Emission Color'].default_value=colour(c);p.inputs['Emission Strength'].default_value=emit
    n=m.node_tree.nodes;L=m.node_tree.links
    if maps:
        alb,nor,rr=maps
        t=n.new('ShaderNodeTexImage');t.image=images[alb];mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=colour(c);L.new(t.outputs['Color'],mix.inputs[1]);L.new(mix.outputs[0],p.inputs['Base Color'])
        norm=n.new('ShaderNodeNormalMap');norm.inputs['Strength'].default_value=.21 if 'oak' in alb else .17
        t=n.new('ShaderNodeTexImage');t.image=images[nor];L.new(t.outputs['Color'],norm.inputs['Color']);L.new(norm.outputs['Normal'],p.inputs['Normal'])
        t=n.new('ShaderNodeTexImage');t.image=images[rr];sep=n.new('ShaderNodeSeparateColor');L.new(t.outputs['Color'],sep.inputs['Color']);L.new(sep.outputs['Green'],p.inputs['Roughness'])
    materials[key]=m
wood=('oak-albedo','wood_table-normal','wood_table-rough'); render=('plaster-albedo','painted_plaster_wall-normal','painted_plaster_wall-rough')
for k,c,rr,mt,em,mp in [
 ('oak','fff5e3',.48,0,0,wood),('walnut','ab977a',.53,0,0,wood),('honey','e4cbaa',.57,0,0,wood),
 ('chalk','fffbed',.94,0,0,render),('sage','8daaa0',.85,0,0,render),('stone','a9aca5',.81,0,0,None),
 ('gilt','bd9657',.36,.71,0,None),('copper','b07951',.34,.73,0,None),('patina','41544b',.57,.32,0,None),
 ('wrought','3b4541',.58,.44,0,None),('paint','c6cebd',.62,.12,0,None),('leaf','7e8d7c',.85,0,0,None),('leaflit','93a18d',.87,0,0,None),('leaffog','a8b2a1',.88,0,0,None),
 ('celadon','6f8674',.29,.19,0,None),('linen','d5ceba',.93,0,0,None),('pages','d6c6a9',.92,0,0,None),
 ('kraft','ad8865',.83,0,0,None),('cardedge','c9aa80',.91,0,0,None),('thread','436486',.87,0,0,None),
 ('ceramic','dcd9c8',.22,.04,0,None),('tea','704d32',.18,0,0,None),('opal','fff1c5',.32,0,.52,None),
 ('outside','c5d5d7',.93,0,.28,None),('distance','9aaeb0',.88,0,.13,None),('glass','809b9c',.26,.28,0,None),
 ('wool','705848',.98,0,0,None),('bagcloth','727e70',.94,0,0,None),('claret','6a3e46',.76,0,0,None),
 ('pine','455c53',.76,0,0,None),('slate','4e626c',.82,0,0,None),('russet','94664a',.83,0,0,None),
 ('ochre','ab8c58',.75,0,0,None),('charcoal','414646',.83,0,0,None),('cover','817b69',.77,0,0,None)
]:
    if k in ('kraft','cardedge'):mp=('kraft-albedo','kraft-normal','kraft-rough')
    if k in ('wool','bagcloth','linen'):mp=('cloth-albedo','cloth-normal','cloth-rough')
    addmat(k,c,rr,mt,em,mp)

ORIG={}; buckets={}; fsmooth={}
def pivot(g,p):ORIG[g]=tuple(p)
def face(g,vs,mat,uv=None,smooth=False):
    geom=buckets.setdefault(g,[[],[],[],[]]);V,F,M,U=geom;start=len(V);V.extend(vs);F.append(tuple(range(start,start+len(vs))));M.append(mat)
    if uv is None:
        normal=(Vector(vs[1])-Vector(vs[0])).cross(Vector(vs[2])-Vector(vs[0]));axis=max(range(3),key=lambda j:abs(normal[j]))
        inds={0:(1,2),1:(0,2),2:(0,1)}[axis];scale=.85 if mat in ('oak','walnut','honey') else .7
        uv=[(v[inds[0]]*scale,v[inds[1]]*scale) for v in vs]
    U.extend(uv);fsmooth.setdefault(g,[]).append(smooth)
def box(g,p,d,mat,yaw=0):
    x,y,z=p;sx,sy,sz=[v*.5 for v in d];c,s=cos(yaw),sin(yaw)
    vs=[(x+c*xx-s*yy,y+s*xx+c*yy,z+zz) for xx,yy,zz in ((-sx,-sy,-sz),(sx,-sy,-sz),(sx,sy,-sz),(-sx,sy,-sz),(-sx,-sy,sz),(sx,-sy,sz),(sx,sy,sz),(-sx,sy,sz))]
    for inds in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):face(g,[vs[i] for i in inds],mat)
def profile(g,p,section,mat,n=24,fac=(1,1),ang=0):
    x,y,z=p;rings=[]
    for rad,h in section:rings.append([(x+rad*fac[0]*cos(a*2*pi/n+ang),y+rad*fac[1]*sin(a*2*pi/n+ang),z+h) for a in range(n)])
    face(g,list(reversed(rings[0])),mat)
    for a,b in zip(rings,rings[1:]):
        for i in range(n):j=(i+1)%n;face(g,[a[i],a[j],b[j],b[i]],mat,smooth=True)
    face(g,rings[-1],mat)
def tube(g,points,r,mat,n=8):
    rings=[]
    for i,pt in enumerate(points):
        off=Vector(pt);t=(Vector(points[min(i+1,len(points)-1)])-Vector(points[max(0,i-1)])).normalized()
        up=Vector((0,0,1)) if abs(t.z)<.88 else Vector((0,1,0));u=t.cross(up).normalized();v=t.cross(u).normalized()
        # Stable sections for flat hoops; straight struts and closed curves have round ends in silhouette.
        rings.append([tuple(off+r*(u*cos(a*2*pi/n)+v*sin(a*2*pi/n))) for a in range(n)])
    face(g,list(reversed(rings[0])),mat)
    for a,b in zip(rings,rings[1:]):
        for i in range(n):j=(i+1)%n;face(g,[a[i],a[j],b[j],b[i]],mat,smooth=True)
    face(g,rings[-1],mat)
def plate(g,p,rx,ry,mat,tilt=0):
    a=tuple((p[0]+rx*cos(i*pi/12),p[1]+ry*sin(i*pi/12),p[2]+tilt*cos(i*pi/12)) for i in range(24));face(g,a,mat)
def ell(g,p,r,mat,n=16):
    x,y,z=p;rx,ry,rz=r;section=[(max(.012,cos(i*pi/12)),rz*sin(i*pi/12)) for i in range(-6,7)];profile(g,(x,y,z),section,mat,n,(rx,ry))
def arch(g,x1,x2,cycz,r,w,mat,n=28):
    # trim extruded in X around a tall arched window on the east wall
    cy,cz=cycz
    for i in range(n):
        a,b=i*pi/n,(i+1)*pi/n
        q=lambda x,rr,t:(x,cy+rr*cos(t),cz+rr*sin(t))
        face(g,[q(x1,r,a),q(x1,r,b),q(x1,r+w,b),q(x1,r+w,a)],mat)
        face(g,[q(x1,r,b),q(x1,r,a),q(x2,r,a),q(x2,r,b)],mat)
        face(g,[q(x1,r+w,a),q(x1,r+w,b),q(x2,r+w,b),q(x2,r+w,a)],mat)
def text_mesh(body,p,size,rx=90,rz=0):
    font=next((x for x in (Path('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'),Path(os.environ.get('P52_READING_FONT',''))) if x.is_file()),None)
    if not font:raise RuntimeError('Set P52_READING_FONT to DejaVu Sans Condensed.')
    cv=bpy.data.curves.new('Public lettering','FONT');cv.body=body;cv.size=size;cv.align_x='CENTER';cv.align_y='CENTER';cv.extrude=.00065;cv.resolution_u=3;cv.font=bpy.data.fonts.get(font.name) or bpy.data.fonts.load(str(font));cv.font.name=font.name
    o=bpy.data.objects.new('room_public_lettering',cv);bpy.context.collection.objects.link(o);o.location=p;o.rotation_euler=(math.radians(rx),0,math.radians(rz));cv.materials.append(materials['gilt'])
    bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o.select_set(False)

# 9.0 x 7.8 m civic interior. The fourth wall is outside all planned angles.
box('architecture',(0,0,-.071),(9.05,7.85,.13),'walnut')
for row in range(34):
    yy=-3.87+row*.228;j=0;xx=-4.46
    while xx<4.445:
        length=(.48+(.44 if row%3==2 else 0)) if j==0 and row%3 else (1.22+rng.uniform(-.18,.18))
        length=min(length,4.46-xx)
        if length>.014:box('parquet',(xx+length/2,yy+.113,-.0005),(length-.006,.224,.015),rng.choice(('walnut','honey','honey','oak')))
        xx+=length;j+=1
# Paint breaks, skirting profile, wainscot rails and framed end wall.
for y in (3.85,):
    # A true doorway: no solid wall behind the leaf when it swings.
    for left,right in ((-4.49,1.562),(3.042,4.49)):
        mid=(left+right)*.5;dx=right-left
        box('architecture',(mid,y,2.52),(dx,.20,3.54),'chalk');box('architecture',(mid,y-.025,.53),(dx,.20,1.08),'sage')
        for z,dep,h,mat in ((.09,.22,.14,'walnut'),(.18,.205,.035,'honey'),(1.04,.23,.09,'honey'),(1.099,.21,.022,'paint')):box('architecture',(mid,y-.03,z),(dx,dep,h),mat)
    box('architecture',(2.302,y,3.234),(1.485,.2,1.64),'chalk')
    for z,dep,h,mat in ((3.90,.26,.09,'paint'),(3.99,.31,.045,'chalk')):box('architecture',(0,y-.03,z),(8.98,dep,h),mat)
    box('hallway',(2.30,5.25,-.035),(3.2,3.0,.07),'honey')
    box('hallway',(2.30,6.69,2.03),(3.35,.2,4.12),'chalk')
    for x in (.71,3.92):box('hallway',(x,5.24,2.0),(.14,3.0,4),'sage')
    for x in (1.43,2.48,3.44):box('hallway',(x,6.56,1.57),(.72,.035,.92),'walnut');box('hallway',(x,6.53,1.57),(.64,.016,.83),'pages')
for xx in (-4.48,4.48):
    box('architecture',(xx,0,.51),(.2,7.8,1.01),'sage')
    box('architecture',(xx*.988,0,.085),(.23,7.8,.145),'walnut');box('architecture',(xx*.988,0,.995),(.24,7.8,.08),'paint')
    box('architecture',(xx*.988,0,3.98),(.25,7.8,.10),'paint')
box('architecture',(-4.48,0,2.55),(.19,7.82,3.12),'chalk')
box('architecture',(0,0,4.09),(9.10,7.82,.16),'chalk')
# Actual east window apertures, mullions and reveals; no sheets of solid blue glass across the view.
for low,high in ((-3.91,-3.32),(-1.58,-.87),(.87,1.58),(3.32,3.91)):
    box('architecture',(4.46,(low+high)*.5,2.50),(.23,high-low,3.0),'chalk')
for cy in (-2.45,0,2.45):
    x=4.46;r=.87;cz=2.57;left=cy-r;right=cy+r
    box('architecture',(x,cy,3.83),(.25,1.75,.48),'chalk')
    for kk in range(18):
        yy=left+(kk+.5)*2*r/18;top=cz+math.sqrt(max(0,r*r-(yy-cy)**2))
        box('arch_reveals',(x,yy,(top+3.62)/2),(.23,2*r/18+.003,3.62-top),'chalk')
    for yy in (left,right):box('arch_reveals',(x-.07,yy,1.81),(.27,.066,1.57),'stone')
    arch('arch_reveals',x-.21,x+.14,(cy,cz),r,.083,'stone')
    for yy in (left+.034,right-.034,cy):box('mullions',(x-.005,yy,1.81),(.087,.043,1.49),'paint')
    box('mullions',(x-.005,cy,2.54),(.09,1.69,.06),'paint');box('mullions',(x-.005,cy,1.60),(.09,1.73,.049),'paint')
    for a in (pi/4,pi/2,3*pi/4):tube('mullions',[(x,cy,cz),(x,cy+(r-.025)*cos(a),cz+(r-.025)*sin(a))],.018,'paint')
    box('arch_reveals',(x-.10,cy,1.031),(.45,1.89,.063),'stone')
# Real exterior depth seen through the apertures, independently occluding sunwards trees and window stacks.
box('outside_depth',(12.4,.0,2.48),(.18,22,10),'outside')
for i in range(7):
    cx=8.5+rng.uniform(0,1.6);yy=-7.8+i*2.35;h=2.65+rng.uniform(.25,2.3)
    box('outside_depth',(cx,yy,h*.44),(.47,1.8,h),'distance')
    for row in range(int(h/.82)):
        for dy in (-.48,0,.48):box('outside_depth',(cx-.26,yy+dy,.45+row*.83),(.025,.25,.40),'glass')
for yy in (-3.75,.9,3.20):
    tube('outside_depth',[(6.17,yy,-1.2),(6.1,yy+.12,.75),(6.22,yy+.10,2.22)],.078,'walnut')
    for i in range(7):
        a=i*2*pi/7;end=(6.15+.49*cos(a),yy+.57*sin(a),2.1+rng.uniform(-.2,.37));tube('outside_depth',[(6.18,yy+.06,1.15),end],.033,'walnut')
        ex,ey,ez=end
        # Branch tips have irregular crowns and individual leaves at the contour. Keep distance pale.
        for j in range(19):
            a=2*pi*j/19+i*.29;z=ez+(.42*sin(j*2.39))-.11
            rad=.16+.21*(1-abs(sin(j*2.39)))
            tx2=ex+rad*cos(a);ty2=ey+rad*sin(a);co=('leaf','leaflit','leaf','leaffog')[j%4]
            ell('outside_depth',(tx2,ty2,z),(.15+.04*sin(a),.16+.03*cos(a),.13+.03*sin(a*.6)),co,7)
            for n2 in range(3):
                theta=a+n2*2.1;ld=(tx2+.165*cos(theta),ty2+.16*sin(theta),z+.025*sin(theta))
                f=[(ld[0]-.009,ld[1]-.015,ld[2]),(ld[0]+.024,ld[1],ld[2]+.051),(ld[0]+.009,ld[1]+.015,ld[2]),(ld[0]-.012,ld[1],ld[2]-.031)]
                face('outside_depth',f,co);face('outside_depth',list(reversed(f)),co)
# North wall shelving: full backs and spaces for irregular volumes, independent boards, inset plinth and stepped cornices.
bookcols=('pine','claret','slate','russet','ochre','charcoal','cover')
for bx in (-3.35,-1.88,-.41):
    gy=3.54;w=1.35;d=.48
    box('stacks',(bx,gy+.15,1.37),(w,.12,2.59),'walnut')
    for dx in (-w/2,w/2):box('stacks',(bx+dx,gy-.02,1.36),(.055,d,2.58),'oak')
    box('stacks',(bx,gy,.12),(w+.11,d+.055,.20),'walnut')
    for h in (.28,.72,1.17,1.64,2.1,2.59):
        box('stacks',(bx,gy-.01,h),(w,d,.043),'honey')
    box('stacks',(bx,gy-.015,2.65),(w+.13,d+.09,.076),'oak')
    for shelf,base in enumerate((.31,.75,1.20,1.67,2.13)):
        xx=bx-w*.46
        while xx<bx+w*.44:
            width=rng.uniform(.029,.069);height=rng.uniform(.21,.368);depth=rng.uniform(.185,.24);x=xx+width/2;y=gy-.15+rng.uniform(-.028,.016)
            if rng.random()<.033:xx+=.066;continue
            co=rng.choice(bookcols)
            box('books',(x,y,base+height/2),(width,depth,height),co)
            box('books',(x,y-.002,base+height+.001),(max(.012,width-.006),depth-.014,.003),'pages')
            if rng.random()<.73:
                yy=y-depth/2-.0006
                for zz in (base+height*.20,base+height*.79,base+height*.82):box('spine_foil',(x,yy,zz),(width*.81,.002,.0031),'gilt')
            xx+=width+.0045
# Used noticeboard without plot/character names. Door is a civic reading room door, no tactical markings.
pivot('hall_door',(3.005,3.59,0))
box('hall_door',(2.30,3.61,1.20),(1.41,.10,2.33),'oak')
box('entry',(2.30,3.60,2.385),(1.57,.14,.12),'walnut')
for xx in (1.55,3.05):box('entry',(xx,3.52,1.19),(.084,.16,2.36),'honey')
for dx in (-.33,.33):
    for zz,hh in ((.48,.58),(1.28,.68),(1.93,.36)):box('hall_door',(2.30+dx,3.55,zz),(.50,.055,hh),'walnut')
box('hall_door',(1.83,3.492,1.10),(.075,.023,.24),'gilt');tube('hall_door',[(1.83,3.47,1.13),(1.83,3.42,1.13),(1.98,3.42,1.13)],.013,'gilt')
box('entry',(2.30,3.67,2.77),(1.64,.075,.29),'pine');text_mesh('ЧИТАЛЬНЫЙ ЗАЛ',(2.30,3.626,2.77),.153)
# Cast-iron radiator, not a featureless flat plane.
for yy in (-2.45,0,2.45):
    for i in range(15):
        y=yy-.62+i*.088
        box('radiators',(4.20,y,.54),(.12,.046,.53),'paint')
        for z in (.27,.81):ell('radiators',(4.20,y,z),(.070,.025,.060),'paint',8)
    for z in (.29,.79):tube('radiators',[(4.20,yy-.66,z),(4.20,yy+.70,z)],.028,'paint')
# Worktable with thickness, two rails, turned legs and worn edge strip.
tx,ty=-.05,.10;top=.802
box('table',(tx,ty,top-.033),(3.10,1.06,.066),'oak')
box('table',(tx,ty,top-.075),(3.01,1.006,.032),'honey')
for x in (tx-1.36,tx+1.36):
    for y in (ty-.37,ty+.37):
        profile('table',(x,y,0),[(.045,.012),(.053,.028),(.035,.075),(.043,.112),(.035,.38),(.053,.48),(.043,.55),(.069,.61),(.057,.705)],'walnut',16)
        box('table',(x,y,.697),(.125,.125,.11),'walnut')
for y in (ty-.39,ty+.39):box('table',(tx,y,.678),(2.80,.05,.106),'walnut')
for x in (tx-1.40,tx+1.40):box('table',(x,ty,.678),(.05,.81,.106),'walnut')
# Structured padded reading chairs with curved slatted shell. +Y means backrest is on local +Y.
def chair(g,x,y,theta):
    def xy(a,b,h):return (x+a*cos(theta)-b*sin(theta),y+a*sin(theta)+b*cos(theta),h)
    box(g,xy(0,0,.433),(.496,.462,.056),'walnut',theta)
    ell(g,xy(0,-.008,.471),(.239,.206,.037),'pine',20)
    for sign in (-1,1):
        for v in (-1,1):tube(g,[xy(sign*.224,v*.20,.015),xy(sign*.192,v*.172,.43)],.023,'walnut')
        tube(g,[xy(sign*.192,.177,.426),xy(sign*.203,.218,.76),xy(sign*.195,.253,.91)],.024,'walnut')
    for a in (-.133,-.064,0,.064,.133):
        tube(g,[xy(a,.183,.48),xy(a,.207,.66),xy(a,.239,.877)],.013,'honey')
    tube(g,[xy(a,.25+.026*(1-(a/.23)**2),.885+.018*(1-(a/.23)**2)) for a in (-.21,-.14,-.07,0,.07,.14,.21)],.043,'walnut',12)
chair('chairs',-1.96,.14,-pi/2)
pivot('hall_chair',(1.75,-.53,0));chair('hall_chair',1.75,-.53,-pi*.36)
pivot('coat_chair',(1.88,.75,0));chair('coat_chair',1.88,.75,-pi*.55)
# Opaline pendants and two green-shaded side lamps; integral geometry gives highlights when lit by the stage.
for x,y in ((-2.85,1.80),(1.00,1.70),(-1.00,-2.05),(2.65,-1.90)):
    profile('luminaires',(x,y,0),[(.055,3.98),(.093,3.99),(.103,4.025)],'patina',20)
    tube('luminaires',[(x,y,3.97),(x,y,3.15)],.009,'wrought')
    profile('luminaires',(x,y,0),[(.043,3.06),(.075,3.13),(.029,3.20)],'gilt',20)
    profile('luminaires',(x,y,0),[(.030,2.86),(.149,2.89),(.20,2.95),(.195,3.016),(.132,3.066),(.054,3.096)],'opal',32)
for x,y in ((-3.45,1.28),(-2.61,2.06)):
    box('period_side_table',(x,y,.715),(.75,.55,.051),'oak')
    for a in (-.29,.29):
        for b in (-.20,.20):tube('period_side_table',[(x+a,y+b,.025),(x+a*.92,y+b*.92,.708)],.025,'walnut')
    profile('lightstands',(x,y,.74),[(.145,0),(.14,.02),(.084,.04),(.028,.075),(.019,.28),(.032,.306)],'gilt',20)
    profile('lightstands',(x,y,1.034),[(.178,.002),(.172,.015),(.121,.112),(.064,.135)],'celadon',24,(1,.68))
# A closed corrugated collection box; each movable part has one identifiable local origin (no dummy copies).
bx,by=-.23,.20;bz=top;bw,bd,bh=.58,.40,.245
pivot('return_box',(bx,by,bz))
box('return_box',(bx,by,bz+.007),(bw-.025,bd-.025,.014),'kraft')
# Blue thread is on the outside lower seam; its end rises to the false insert.
for i in range(7):
    xx=bx-.20+i*.054;tube('return_box',[(xx,by-bd*.51,bz+.034),(xx+.026,by-bd*.511,bz+.045)],.0025,'thread',6)
for sign in (-1,1):
    box('return_box',(bx,by+sign*(bd/2-.006),bz+bh/2),(bw,.012,bh),'kraft')
    box('return_box',(bx+sign*(bw/2-.006),by,bz+bh/2),(.012,bd-.026,bh),'kraft')
    box('return_box',(bx,by+sign*(bd/2-.006),bz+bh-.002),(bw,.014,.006),'cardedge')
pivot('box_lid',(bx,by+bd/2,bz+bh))
box('box_lid',(bx,by,bz+bh+.007),(bw+.017,bd+.012,.014),'kraft')
box('box_lid',(bx,by-.008,bz+bh+.0147),(.315,.127,.002),'pages')
# Scored fold lines and a slightly uneven little packing label, no person's name.
for x in (bx-bw*.34,bx+bw*.34):box('box_lid',(x,by,bz+bh+.0147),(.0018,bd*.92,.0006),'cardedge')
for j in range(3):box('box_lid',(bx-.036+j*.034,by-.012,bz+bh+.016),(.0018,.071,.0009),'cardedge')
pivot('box_insert',(bx,by,bz+.097));box('box_insert',(bx,by,bz+.094),(bw-.042,bd-.036,.015),'cardedge')
pivot('blue_thread',(bx+.181,by-bd*.512,bz+.046));tube('blue_thread',[(bx+.181,by-bd*.512,bz+.046),(bx+.219,by-bd*.515,bz+.044),(bx+.238,by-bd*.548,bz+.057),(bx+.253,by-bd*.56,bz+.048)],.0033,'thread')
# Paper claims and a pencil are set apart; no printed personal information.
for g,x,y,a in (('card_denis',-1.15,-.085,.06),('card_vera',.83,.335,-.12)):
    pivot(g,(x,y,top+.001));box(g,(x,y,top+.002),(.202,.142,.003),'linen',a)
    for i,w in enumerate((.098,.131,.118)):
        yy=y+.032-i*.023;box(g,(x,yy,top+.0041),(w,.0017,.0008),'stone',a)
pivot('common_form',(-.74,-.155,top+.001));box('common_form',(-.74,-.155,top+.0015),(.255,.182,.0024),'pages')
for j in range(5):box('common_form',(-.74,-.183+j*.017,top+.0031),(.190,.001,.0005),'stone')
pivot('pencil',(-.98,.151,top+.006));tube('pencil',[(-1.05,.15,top+.008),(-.914,.153,top+.008)],.0046,'ceramic',6);tube('pencil',[(-.914,.153,top+.008),(-.907,.153,top+.008)],.0021,'charcoal',6)
# Glazed cup and saucer with fine enamel lip and handle.
cx,cy=.35,.395
pivot('tea_cup',(cx,cy,top));profile('tea_cup',(cx,cy,top),[(.060,.004),(.067,.008),(.052,.012),(.034,.009)],'ceramic',28)
profile('tea_cup',(cx,cy,top+.011),[(.026,.001),(.031,.005),(.041,.045),(.043,.073),(.041,.075),(.036,.073),(.034,.022)],'ceramic',30)
tube('tea_cup',[(cx+.037+.026*sin(a*pi/12),cy,top+.050+.025*cos(a*pi/12)) for a in range(13)],.0065,'ceramic')
# One brass thimble, with embossed rings and a stippled crown; sized for a real finger.
sys.path.insert(0,str(ROOT/'tools/art_support'))
from e05_coat import dent,forms
th=(bx+.09,by-.045,bz+.019);pivot('thimble',th)
profile('thimble',th,[(.012,0),(.0126,.002),(.011,.005),(.01085,.007),(.01070,.009),(.01063,.011),(.01048,.0122),(.01043,.0134),(.01030,.0152),(.0102,.017),(.0084,.021),(.0032,.0223)],'copper',48)
for h in (.002,.006,.013,.017):
    radius=.012-(h*.11)
    tube('thimble',[(th[0]+radius*cos(i*pi/12),th[1]+radius*sin(i*pi/12),th[2]+h) for i in range(25)],.00062,'gilt',5)
# A real asymmetric dent, also indents the actual raised bands; it never becomes a second copper object.
v0=buckets['thimble'][0]
for index,xyz in enumerate(v0):
    d=dent(*(xyz[k]-th[k] for k in range(3)));v0[index]=tuple(th[k]+d[k] for k in range(3))
# Napkin is folded and creased. A single pair of wool mittens, distinct handed thumbs.
nx,ny=.556,-.215;pivot('napkin',(nx,ny,top))
for i in range(5):
    xa=nx-.109+i*.044;xb=xa+.045
    face('napkin',[(xa,ny-.073,top+.006+.003*(i%2)),(xb,ny-.077,top+.008+.003*((i+1)%2)),(xb,ny+.078,top+.009+.004*((i+1)%2)),(xa,ny+.081,top+.005+.003*(i%2))],'linen')
for i,s in enumerate((-1,1)):
    g='mitten_l' if i==0 else 'mitten_r';x=.42+s*.059;y=-.049+.010*i;pivot(g,(x,y,top))
    ell(g,(x,y,top+.018),(.047,.079,.019),'wool');ell(g,(x+s*.040,y-.008,top+.019),(.021,.040,.016),'wool')
    box(g,(x,y-.078,top+.015),(.074,.042,.022),'claret')
    for n in range(6):box(g,(x+(n-2.5)*.010,y-.08,top+.028),(.002,.032,.002),'wool')
    tube(g,[(x-.015,y-.092,top+.02),(x-.014,y-.113,top+.018),(x,y-.124,top+.017),(x+.017,y-.112,top+.02),(x+.014,y-.092,top+.021)],.0022,'thread',6)
    if g=='mitten_r':
        for j in range(4):
            st=x+s*.047+j*.002;tube(g,[(st-.005,y-.002+j*.003,top+.030),(st+.005,y+.002+j*.003,top+.030)],.00135,'linen',5)
# A softly collapsed canvas bag with one open mouth; handles are not solid hoops.
agx,agy=1.16,-.08;pivot('cloth_bag',(agx,agy,top));profile('cloth_bag',(agx,agy,top),[(.108,.008),(.156,.026),(.167,.157),(.14,.212),(.152,.218),(.144,.224),(.128,.206),(.126,.057)],'bagcloth',22,(1,.56))
for sg in (-1,1):tube('cloth_bag',[(agx+.084*cos(pi*a/12),agy+sg*.047,top+.21+.124*sin(pi*a/12)) for a in range(13)],.006,'walnut')
# A wool coat draped from a chair back. Its cut and separate cloth panels stay readable in medium shots.
kx,ky=1.93,.90;pivot('wool_coat',(kx,ky,.86))
coat_shape={}
def cloth_face(pairs,mat):
    rest=[p[0] for p in pairs]
    for base,dressed in pairs:coat_shape[tuple(round(x,7) for x in base)]=dressed
    pts=[(x+kx,y+ky,z+.86) for x,y,z in rest];face('wool_coat',pts,mat,smooth=True)
forms(cloth_face)

# Two angled pocket bags can turn out independently in the opening performance.
for side,g in ((-1,'coat_pocket_l'),(1,'coat_pocket_r')):
    pc=(kx+side*.121,ky+.056,.673);pivot(g,pc)
    x,y,z=pc;box(g,(x,y+.003,z),(.101,.012,.075),'wool')
    tube(g,[(x-.048,y-.005,z+.030),(x,y-.009,z+.043),(x+.048,y-.005,z+.025)],.004,'claret')
# Low dry shelving beside the table with a visible, irregular historical water mark.
lx,ly=-2.51,.91
box('archive_case',(lx,ly,.37),(.83,.42,.045),'walnut');box('archive_case',(lx,ly,.105),(.83,.42,.045),'walnut')
for dx in (-.39,.39):box('archive_case',(lx+dx,ly,.252),(.054,.42,.377),'honey')
for i in range(19):
    xx=lx-.371+i*.039;h=.238+.006*sin(i*.80)
    box('archive_case',(xx,ly-.218,h),(.039,.004,.006+.004*(i%3)),'ochre')
# Enclosed exhibit trays behind a glass-fronted case away from the dry sorting table.
sx,sy=.83,3.49
box('archive_case',(sx,sy,.74),(1.05,.46,1.41),'honey')
for h in (.63,.93,1.22):
    box('archive_case',(sx,sy-.237,h),(.91,.03,.20),'pine')
    for dx in (-.23,.23):
        box('archive_case',(sx+dx,sy-.255,h-.06),(.38,.025,.052),'kraft')
        box('archive_case',(sx+dx,sy-.273,h-.055),(.12,.008,.024),'linen')
for dx in (-.48,0,.48):box('archive_case',(sx+dx,sy-.285,.94),(.021,.017,.85),'gilt')
for h in (.517,1.363):box('archive_case',(sx,sy-.285,h),(.98,.017,.019),'gilt')
# Build one object for each moving pivot / architectural band. UVs are in metres, not scaled per cube.
for g,(verts,faces,used,uv) in buckets.items():
    center=ORIG.get(g,(0,0,0));mesh=bpy.data.meshes.new(g)
    seen={};unique=[];remap=[]
    for pt in verts:
        key=tuple(round(a-b,7) for a,b in zip(pt,center));idx=seen.get(key)
        if idx is None:idx=len(unique);seen[key]=idx;unique.append(key)
        remap.append(idx)
    mesh.from_pydata(unique,[],[tuple(remap[i] for i in row) for row in faces]);mesh.update()
    palette=list(dict.fromkeys(used))
    for k in palette:mesh.materials.append(materials[k])
    indices={v:i for i,v in enumerate(palette)};mesh.polygons.foreach_set('material_index',[indices[v] for v in used]);mesh.polygons.foreach_set('use_smooth',fsmooth[g])
    layer=mesh.uv_layers.new(name='MetreUV');layer.data.foreach_set('uv',[x for pair in uv for x in pair])
    ob=bpy.data.objects.new(g,mesh);bpy.context.collection.objects.link(ob);ob.location=center
    if g=='wool_coat':
        ob.shape_key_add(name='Basis',from_mix=False);worn=ob.shape_key_add(name='worn',from_mix=False)
        for i,k in enumerate(unique):worn.data[i].co=coat_shape[k]
bpy.ops.export_scene.gltf(filepath=str(OUT),export_format='GLB',export_cameras=False,export_lights=False,export_yup=True,export_animations=False,export_extras=False)
# Blender's node exporter sometimes simplifies Multiply-with-a-constant to texture only.
# Restore the *linear* material tint on exported glTF entries explicitly: cloth and
# grey cardboard templates must not become identical white items on real WebGL clients.
glb=OUT.read_bytes();jsize=struct.unpack_from('<I',glb,12)[0];outdoc=json.loads(glb[20:20+jsize])
for mat in outdoc['materials']:
    name=mat.get('name');pbr=mat.get('pbrMetallicRoughness',{})
    if name in materials and 'baseColorTexture' in pbr:pbr['baseColorFactor']=list(materials[name].diffuse_color)
jdata=json.dumps(outdoc,separators=(',',':'),ensure_ascii=False).encode('utf-8');jdata+=b' '*(-len(jdata)%4)
remaining=glb[20+jsize:];OUT.write_bytes(struct.pack('<4sIIII',b'glTF',2,20+len(jdata)+len(remaining),len(jdata),0x4e4f534a)+jdata+remaining)
print('E05_READING_BUILT',OUT,len(buckets),'batches,',len(ORIG),'movable pivots')
