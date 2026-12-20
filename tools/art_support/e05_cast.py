"""Three original civilian performances from the project's three licensed, unrelated CC0 production rigs.
Build: blender -b -t 2 -P tools/art_support/e05_cast.py -- actor21 [or actor22 / actor23].
The underlying body and expression shapes are retained; all new sewing, fit, hardware, head contours and props are authored.
"""
from pathlib import Path
import math, json, struct, sys, tempfile
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import sin,cos,pi,exp
ROOT=Path(__file__).resolve().parents[2];DIR=ROOT/'assets/visual'
actor=sys.argv[sys.argv.index('--')+1]
old,role={'actor21':('actor04','hall_lev'),'actor22':('actor13','hall_zoya'),'actor23':('actor18','hall_miron')}[actor]
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete()
bpy.ops.import_scene.gltf(filepath=str(DIR/(old+'.glb')))
arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
for n in ('Service_ID','Woven_harness'):
    if n in bpy.data.objects:bpy.data.objects.remove(bpy.data.objects[n],do_unlink=True)
parts=[o for o in arm.children_recursive if o.type=='MESH']
get=lambda end:next(o for o in parts if o.name.endswith(end))
faceobj=get('_face');hair=get('_hair');eyes=get('_eyes')
clothing=next(o for o in parts if any(q in o.name for q in ('casualsuit','elegantsuit','worksuit')))
calc=lambda o:(min(v.co.z for v in o.data.vertices),max(v.co.z for v in o.data.vertices))
eye=sum(calc(eyes))*.5
# A smooth, local identity edit; copy exactly the same rest offset to every facial-expression key.
# Mouth closure, separate eyeballs and the eyelid ring are deliberately left untouched.
z0=eye-.071
def sculpt(co):
    x,y,z=co
    if y>-.02 or abs(x)>.15 or not eye-.18<z<eye+.13:return Vector((0,0,0))
    def ga(a,b):return exp(-a*a/(b*b))
    cheek=ga(z-z0,.037)*ga(abs(x)-.055,.031)
    jaw=ga(z-(eye-.119),.031)*ga(abs(x)-.053,.040)
    nose=ga(z-(eye-.034),.024)*ga(x,.019)
    sign=1 if x>=0 else -1
    if actor=='actor21':return Vector((sign*(.0051*cheek+.0040*jaw),-.0082*nose+.0018*cheek,.0016*jaw))
    if actor=='actor22':return Vector((sign*(.0047*cheek-.0035*jaw),.005*nose-.0023*cheek,-.0026*jaw))
    return Vector((sign*(-.0031*cheek+.0044*jaw),-.0048*nose-.0021*jaw,.0012*cheek))
keys=faceobj.data.shape_keys.key_blocks
deltas=[sculpt(pt.co.copy()) for pt in keys[0].data]
for key in keys:
    for pt,off in zip(key.data,deltas):pt.co+=off
for v,off in zip(faceobj.data.vertices,deltas):v.co+=off
# The hairstyle itself changes shape, rather than only changing the tint.
for v in hair.data.vertices:
    x,y,z=v.co
    if actor=='actor21':
        t=max(0,min(1,(z-eye+.017)/.145));v.co.x+=.010*t*(.3+t);v.co.z+=.008*t*sin((x+.08)*19);v.co.y+=.004*t
    elif actor=='actor22':
        t=max(0,min(1,(eye+.054-z)/.145));v.co.x*=1-.14*t;v.co.y+=.027*t;v.co.z+=.037*t
    else:
        t=max(0,min(1,(z-eye+.045)/.17));v.co.x*=1-.09*t;v.co.y=(y+.046)*(1-.095*t)-.046;v.co.z-=.042*t
bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get();bvh=BVHTree.FromObject(clothing,deps)
def front(x,z):
    hit,n,idx,d=bvh.ray_cast(Vector((x,-1.,z)),Vector((0,1,0)),2.0)
    if hit is None:return -.135
    return hit.y
def col(hexstr):
    def f(i):
        x=int(hexstr[i:i+2],16)/255;return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
    return (f(0),f(2),f(4),1)
mats={};tints={};tex={}
# Embedded original cloth maps already shipped with this set; independent of online caches or source fonts.
raw=(DIR/'e05_reading.glb').read_bytes();nj=struct.unpack_from('<I',raw,12)[0];doc=json.loads(raw[20:20+nj]);tmp=tempfile.TemporaryDirectory()
for im in doc['images']:
    k=im['name']
    if k not in ('cloth-albedo','cloth-normal','cloth-rough'):continue
    view=doc['bufferViews'][im['bufferView']];off=28+nj+view.get('byteOffset',0);p=Path(tmp.name)/(k+'.png');p.write_bytes(raw[off:off+view['byteLength']])
    img=bpy.data.images.load(str(p));img.name=k
    if k!='cloth-albedo':img.colorspace_settings.name='Non-Color'
    img.pack();tex[k]=img
def mat(key,color,rr=.7,metal=0,fabric=False):
    m=bpy.data.materials.new(role+'_'+key);m.use_nodes=True;m.diffuse_color=col(color);bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=col(color);bs.inputs['Roughness'].default_value=rr;bs.inputs['Metallic'].default_value=metal
    if fabric:
        n=m.node_tree.nodes;L=m.node_tree.links
        for suf in ('albedo','normal','rough'):
            t=n.new('ShaderNodeTexImage');t.image=tex['cloth-'+suf]
            if suf=='albedo':L.new(t.outputs['Color'],bs.inputs['Base Color']);tints[m.name]=m.diffuse_color[:]
            elif suf=='normal':
                q=n.new('ShaderNodeNormalMap');q.inputs['Strength'].default_value=.22;L.new(t.outputs['Color'],q.inputs['Color']);L.new(q.outputs['Normal'],bs.inputs['Normal'])
            else:
                q=n.new('ShaderNodeSeparateColor');L.new(t.outputs['Color'],q.inputs['Color']);L.new(q.outputs['Green'],bs.inputs['Roughness'])
    mats[key]=m
mat('brass','ac8959',.28,.72);mat('horn','48382f',.27,.06);mat('ivory','c1bba8',.8,.0,True);mat('seam','bda881',.86,0,True)
for k,c in {'denim':'3f5865','warp':'2d3f4a','mulberry':'66414f','weft':'a4797b','ochre':'845331','rib':'74482e','hide':'645343'}.items():mat(k,c,.84,.0,True)
NEW=[]
def mesh(name,verts,faces,material,bone=None):
    data=bpy.data.meshes.new(role+'_'+name);data.from_pydata(verts,[],faces);data.materials.append(mats[material]);data.update()
    lay=data.uv_layers.new(name='Cloth grain')
    for f in data.polygons:
        f.use_smooth=True
        for ix in f.loop_indices:
            p=data.vertices[data.loops[ix].vertex_index].co;lay.data[ix].uv=(p.x*3.1+(p.y*.23),p.z*3.1+p.y*.21)
    obj=bpy.data.objects.new(role+'_'+name,data);bpy.context.collection.objects.link(obj);obj.parent=arm
    mod=obj.modifiers.new('Skin','ARMATURE');mod.object=arm
    gr={}
    def bind(i,weights):
        for name,w in weights:
            if w<=.00001:continue
            if name not in gr:gr[name]=obj.vertex_groups.new(name=name)
            gr[name].add([i],w,'REPLACE')
    for i,pt in enumerate(verts):
        if bone:bind(i,[(bone,1)]);continue
        pos,normal,fi,distance=bvh.find_nearest(Vector(pt));verts0=clothing.data.polygons[fi].vertices
        nearest=min(verts0,key=lambda j:(clothing.data.vertices[j].co-Vector(pt)).length_squared)
        bind(i,[(clothing.vertex_groups[b.group].name,b.weight) for b in clothing.data.vertices[nearest].groups if b.weight>.001])
    NEW.append(obj);return obj
def tube(name,pts,r,material,bone=None,n=7):
    vs=[];fs=[]
    for i,p in enumerate(pts):
        tangent=(Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(0,i-1)])).normalized();up=Vector((0,0,1)) if abs(tangent.z)<.88 else Vector((0,1,0));a=tangent.cross(up).normalized();b=tangent.cross(a).normalized()
        for j in range(n):vs.append(tuple(Vector(p)+r*(a*cos(j*2*pi/n)+b*sin(j*2*pi/n))))
    for i in range(len(pts)-1):
        for j in range(n):
            k=(j+1)%n;fs.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
    fs.append(tuple(reversed(range(n))));fs.append(tuple(range(len(vs)-n,len(vs))))
    return mesh(name,vs,fs,material,bone)
def oval(name,c,r,material,bone,steps=24):
    vs=[];fs=[]
    for j in range(13):
        b=-pi/2+j*pi/12
        for i in range(steps):
            a=2*pi*i/steps;vs.append((c[0]+r[0]*max(.009,cos(b))*cos(a),c[1]+r[1]*max(.009,cos(b))*sin(a),c[2]+r[2]*sin(b)))
    for j in range(12):
        for i in range(steps):
            k=(i+1)%steps;fs.append((j*steps+i,j*steps+k,(j+1)*steps+k,(j+1)*steps+i))
    return mesh(name,vs,fs,material,bone)
def apronfront(x,z):
    # A stiff canvas bib bridges buttons, pockets and the gap between trouser legs.
    # A convex transverse drape fitted to the jacket's sampled envelope, not its detailed imprint.
    path=[(.625,-.184,.27),(.78,-.188,.31),(.93,-.202,.34),(1.05,-.206,.32),
          (1.17,-.201,.30),(1.29,-.182,.23),(1.37,-.148,.22)]
    j=next((i for i in range(len(path)-1) if z<=path[i+1][0]),len(path)-2)
    a,b=path[j:j+2];t=max(0,min(1,(z-a[0])/(b[0]-a[0])));t=t*t*(3-2*t)
    y=(1-t)*a[1]+t*b[1]+((1-t)*a[2]+t*b[2])*((abs(x)/.195)**2)*.14
    return min(y,front(x,z)-.0007)
def textile(name,rows,material,depth=.009,seams=True):
    # Rows (z,centreX,halfWidth); drape each point against the actual underlying coat at this X/Z.
    anchors=rows;rows=[anchors[0]]
    # Small enough to conform over real buttons and lapels rather than drawing a chord through them.
    for a,b in zip(anchors,anchors[1:]):
        n=max(1,math.ceil(abs(b[0]-a[0])/.009))
        for j in range(1,n+1):rows.append(tuple(v+(w-v)*j/n for v,w in zip(a,b)))
    vs=[];fs=[];count=max(11,math.ceil(2*max(r[2] for r in rows)/.009)+1)
    for j,(z,x0,w) in enumerate(rows):
        for i in range(count):
            u=i/(count-1);x=x0+w*(u*2-1);zz=z+.002*sin(u*pi*2+z*13);y=(apronfront(x,zz) if actor=='actor21' and z<1.38 else front(x,zz))-depth-.0038*cos(u*3*pi+z*16)
            vs.append((x,y,zz))
        if j:
            for i in range(count-1):a=(j-1)*count+i;fs.append((a,a+1,a+count+1,a+count))
    o=mesh(name,vs,fs,material)
    if seams:
        for i,side in ((0,'L'),(count-1,'R')):tube(name+'Hem'+side,[tuple(Vector(vs[j*count+i])+Vector((0,-.0012,0))) for j in range(len(rows))],.002,'seam',n=5)
    return o
def snaps(name,x,z,r=.009):
    y=front(x,z)-.014;oval(name,(x,y,z),(r,.003,r),'brass',None,12)
if actor=='actor21':
    # Working bookbinder's vest/bib with a small two-level pocket, brass clips and split straps.
    textile('binders_apron',[(.63,0,.167),(.72,.006,.180),(.91,.001,.194),(1.05,0,.187),(1.18,0,.158),(1.29,.004,.119),(1.355,.005,.112)],'denim',.016)
    textile('apron_pocket',[(1.078,-.027,.058),(1.094,-.028,.069),(1.177,-.029,.064)],'warp',.026)
    for sg in (-1,1):
        textile('webbing'+str(sg),[(1.32,sg*.093,.014),(1.38,sg*.105,.014),(1.43,sg*.107,.014),(1.482,sg*.079,.012)],'hide',.017,False)
        snaps('tab'+str(sg),sg*.088,1.329,.0065)
    ex=.035;fy=min(v.co.y for v in eyes.data.vertices)-.012
    for sg in (-1,1):
        pts=[(sg*ex+.0285*cos(i*2*pi/36),fy+.007*cos(i*2*pi/36)**2,eye+.0165*sin(i*2*pi/36)) for i in range(37)]
        tube('reading_frames_'+str(sg),pts,.00225,'horn','head',8)
        tube('reading_temple_'+str(sg),[(sg*.064,fy+.006,eye+.005),(sg*.072,fy+.033,eye+.007),(sg*.076,-.049,eye+.010),(sg*.075,-.02,eye-.011)],.0019,'brass','head')
    tube('bridge',[(-.008,fy,eye+.003),(0,fy-.004,eye+.008),(.008,fy,eye+.003)],.0018,'brass','head')
elif actor=='actor22':
    # Soft wrapped cowl around her own shoulders. Separate brooch and tapered scarf tail.
    hz=eye-.137;yy=-.018
    vs=[];fs=[];n=44
    for j,(rx,ry,zoff) in enumerate(((.121,.089,-.052),(.116,.090,-.038),(.119,.093,-.012),(.099,.082,.014),(.079,.067,.034),(.068,.063,.029))):
        for i in range(n):
            a=i*2*pi/n;x=rx*cos(a);z=hz+zoff+.014*sin(a+.45)+.004*sin(a*5+j)+.024*(cos(a)**2)
            # Fit around the actual jacket circumference, not a hollow collar inside the lapels.
            d=Vector((cos(a),sin(a),0));origin=Vector((0,yy,z))+d*.45
            hit,*_=bvh.ray_cast(origin,-d,.52);r=max(.001,math.hypot(x,ry*sin(a)))
            if hit is not None:r=max(r,min(.149,math.hypot(hit.x,hit.y-yy)+.009+.003*sin(a*4+j*.7)))
            vs.append((r*cos(a),yy+r*sin(a),z))
        if j:
            for i in range(n):k=(i+1)%n;fs.append(((j-1)*n+i,(j-1)*n+k,j*n+k,j*n+i))
    mesh('wrapped_cowl',vs,fs,'mulberry','neck_01')
    textile('tapered_scarf',[(hz-.250,-.061,.026),(hz-.207,-.050,.039),(hz-.146,-.041,.035),(hz-.110,-.047,.048),(hz-.044,-.056,.042)],'mulberry',.018)
    snaps('enamel_brooch',-.061,hz-.071,.016)
    oval('tucked_bun',(0,.048,eye+.023),(.061,.049,.043),'hide','head')
    for i in range(8):
        pts=[(.055*sin(-1.22+j*.205),.078+.018*cos(-1.22+j*.205),eye+.006+i*.0048+.007*cos(j*.24)) for j in range(13)]
        tube('hairpin_'+str(i),pts,.0019,'hide' if i%3 else 'horn','head',5)
else:
    # Compressed knit cap on top of curly hair, separate turned brim and raised rib stitches.
    ctr=(0,-.034,eye+.060);vs=[];fs=[];n=40
    profile=[(.099,.113,-.018),(.102,.115,-.012),(.102,.115,.008),(.094,.106,.031),(.082,.091,.065),(.056,.067,.092),(.020,.028,.101),(.003,.004,.096)]
    for j,(rx,ry,zoff) in enumerate(profile):
        for i in range(n):
            a=2*pi*i/n;vs.append((ctr[0]+rx*cos(a)+j*.0018,ctr[1]+ry*sin(a)+j*.0009,ctr[2]+zoff+.003*sin(a*3+j*.24)))
        if j:
            for i in range(n):k=(i+1)%n;fs.append(((j-1)*n+i,(j-1)*n+k,j*n+k,j*n+i))
    mesh('fisherman_cap',vs,fs,'ochre','head')
    for i in range(32):
        a=2*pi*i/32
        pts=[(ctr[0]+profile[j][0]*1.009*cos(a+.016*j)+j*.0018,ctr[1]+profile[j][1]*1.009*sin(a+.016*j)+j*.0009,ctr[2]+profile[j][2]+.003*sin(a*3+j*.24)) for j in range(6)]
        tube('knit_rib_'+str(i),pts,.0019,'rib','head',5)
    cz=eye-.385
    for sg in (-1,1):
        textile('work_pocket_'+str(sg),[(cz-.070,sg*.092,.041),(cz-.060,sg*.092,.056),(cz+.026,sg*.092,.055),(cz+.034,sg*.092,.053)],'warp',.012)
        textile('pocket_flap_'+str(sg),[(cz+.001,sg*.092,.045),(cz+.014,sg*.092,.054),(cz+.042,sg*.092,.056)],'denim',.022,False)
        snaps('pocket_snap_'+str(sg),sg*.092,cz+.016,.006)
# Dispatch the original rigid/skin naming to a new independent identity. No runtime source links.
for o in [arm,*parts]:o.name=o.name.replace(old,actor)
for m in list(bpy.data.materials):
    if old in m.name:
        before=m.name;m.name=m.name.replace(old,actor)
        if any(s in before for s in ('casualsuit','elegantsuit')):
            tint={'actor21':'b7a89c','actor22':'cbbbaf','actor23':'acc1c5'}[actor];tints[m.name]=col(tint)
        if actor=='actor22' and 'bob02' in before:tints[m.name]=col('b3ac9d')
bpy.ops.object.select_all(action='DESELECT')
for ob in [arm,*parts,*NEW]:ob.select_set(True)
bpy.context.view_layer.objects.active=arm
path=DIR/(actor+'.glb')
bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,export_extras=False,export_animations=False,export_morph=True,export_morph_normal=False,export_lights=False,export_cameras=False,export_image_format='AUTO',export_yup=True)
b=path.read_bytes();slen=struct.unpack_from('<I',b,12)[0];out=json.loads(b[20:20+slen])
for m in out['materials']:
    if m['name'] in tints:m['pbrMetallicRoughness']['baseColorFactor']=list(tints[m['name']])
jb=json.dumps(out,separators=(',',':'),ensure_ascii=False).encode();jb+=b' '*(-len(jb)%4);rest=b[20+slen:];path.write_bytes(struct.pack('<4sIIII',b'glTF',2,20+len(jb)+len(rest),len(jb),0x4e4f534a)+jb+rest)
print(actor,role,'height anchor',round(eye,3),'m, new skinned parts',len(NEW),'bytes',path.stat().st_size)
