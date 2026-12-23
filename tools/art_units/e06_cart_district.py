"""One public equipment kit per civic location, zero copies in private role GLBs.

Add a practical service-panel assembly to the two parked buses, original drain
castings and a scanned yard surface. Only the public shared locations change;
no cameras, private text, model grants or clocks are replaced.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from math import sin,cos,exp,pi
import struct,io,random
from PIL import Image
from e03_court_model import ROOT, Model, js, align
from e06_wait_props import unpack
from e06_cart_finish import build as cart_model
V=Path('assets/visual');SETS=('e06_shelter_district','e06_s02_transfer_context');KIT='s6_cart_joinery_unmounted';APRON='s6_loading_apron'

def bus_parts(m,node,x,y,length,sgn,tone):
    # Rear engine access panel follows the body plane of each specific bus.
    # Inset gaskets, different depth grille lips, recessed lamp housings,
    # bumper returns, hinges and two painted panels exist in real metres.
    end=x+sgn*.5*length
    def box(mat,dx,dy,z,sx,sy,sz):m.box(node,mat,(end+sgn*dx,y+dy,z),(sx,sy,sz))
    def lateral(mat,dx,dy,z,rad,width,n=12):m.tube(node,mat,(end+sgn*dx,y+dy,z),(end+sgn*(dx+width),y+dy,z),rad,n)
    box('bus_seam',.011,0,1.08,.015,1.17,.54);box(tone,.023,0,1.083,.020,1.143,.515)
    for offs in (-.43,.43):
        box('bus_cast',.044,offs,1.316,.032,.090,.026);lateral('bus_head',.052,offs,1.315,.008,.007,10)
        box('bus_seam',.035,offs,1.240,.013,.067,.039);box('bus_head',.045,offs,1.239,.008,.044,.010)
    box('bus_shroud',.047,0,1.048,.035,.689,.266)
    for i in range(7):
        cz=.946+i*.033;cy=0;z=cz;w=.641
        # Open shadowed slots with upper folded metal lip, not flat black stripes.
        pts=[(end+sgn*.064,y-w/2,z+.006),(end+sgn*.082,y-w/2,z-.006),(end+sgn*.082,y+w/2,z-.006),(end+sgn*.064,y+w/2,z+.006)]
        if sgn<0:pts.reverse()
        m.quad(node,'bus_brush',*pts);box('bus_cast',.078,cy,cz-.007,.008,w,.004)
    for side in (-1,1):
        cy=side*.665;box('bus_seam',.050,cy,1.064,.037,.244,.142);box('bus_red_lens',.075,cy,1.079,.024,.216,.072);box('bus_opal',.075,cy,1.018,.024,.211,.024)
        for k in range(7):box('bus_refractor',.089,cy-.087+k*.029,1.08,.004,.004,.060)
        box('bus_rubstrip',.055,side*.59,.671,.104,.43,.115);box('bus_cast',.060,side*.65,.609,.079,.26,.014)
    box('bus_shroud',.061,0,.689,.091,.76,.122);box('bus_tag',.111,0,.695,.009,.31,.069)
    for z in (.678,.71):
        for dy in (-.130,.130):lateral('bus_head',.115,dy,z,.004,.003,8)
    # Worn lower splash flap and curved wheel-lip lining on the rear wheel at both sides.
    for side in (-1,1):
        wx=x+sgn*length*.32;wy=y+side*.923
        for i in range(14):
            a=pi*(i/14);b=pi*((i+1)/14);p=[(wx+rad*cos(t),wy, .478+rad*sin(t)) for rad,t in [( .464,a),(.485,a),(.485,b),(.464,b)]]
            if side<0:p.reverse()
            m.quad(node,'bus_wheel_lip',*p)
        m.box(node,'bus_rubstrip',(wx+sgn*.455,wy-side*.068,.390),(.028,.155,.31));
        # Radial lug covers with enough projection to read in grazing light.
        for k in range(8):
            a=pi*k*.25;cx=wx+.106*cos(a);cz=.478+.106*sin(a);m.tube(node,'bus_cast',(cx,wy-side*.006,cz),(cx,wy+side*.012,cz),.009,8)

def public_geometry(root):
    m=cart_model(root);m.mesh[KIT]=m.mesh.pop('shelter_folded_platform');materials={'bus_seam':('333935',.77,.08),'bus_shroud':('303b3e',.69,.2),'bus_brush':('697675',.49,.62),'bus_cast':('899492',.46,.60),'bus_head':('b1b2a9',.43,.7),'bus_recovery_blue':('496f7d',.54,.21),'bus_recovery_cream':('b7ad88',.55,.18),'bus_rubstrip':('323a38',.84,.02),'bus_red_lens':('993d39',.28,.05),'bus_opal':('baad87',.32,.08),'bus_refractor':('ae5149',.39,.12),'bus_tag':('a69e83',.71,.12),'bus_wheel_lip':('3e4947',.68,.22),'apron_slot':('383a32',.88,.18),'apron_rim':('776f58',.69,.51),'apron_rib':('89816b',.65,.47),'apron_stripe':('b4a57e',.89,.01)}
    for k,(tone,r,metal)in materials.items():m.mat(k,tone,r,metal)
    bus_parts(m,'s6_bus_blue_finish',-5.73,3.42,5.24,1,'bus_recovery_blue');bus_parts(m,'s6_bus_cream_finish',6.77,4.78,5.72,-1,'bus_recovery_cream')
    # Low-profile cast grate, existing supporting slab remains unchanged for feet and wheels.
    for x,y in [(-.56,3.48),(-3.53,1.86),(4.44,4.87)]:
        m.box(APRON,'apron_slot',(x,y,.0028),(.165,.443,.004));
        for side in (-1,1):
            m.box(APRON,'apron_rim',(x+side*.080,y,.0059),(.009,.446,.0038));m.box(APRON,'apron_rim',(x,y+side*.219,.0059),(.160,.007,.0038));
        for k in range(12):m.box(APRON,'apron_rib',(x,y-.195+.0355*k,.0051),(.147,.015,.0042))
        for dx in (-.056,.056):
            for dy in (-.209,.209):m.tube(APRON,'bus_head',(x+dx,y+dy,.0053),(x+dx,y+dy,.0071),.0033,7)
    # Short, worn parking-bay dashes stay out of the heroes' passing lane.
    rng=random.Random(60637)
    for x,y,direction in [(-3.27,1.83,-1),(4.05,3.19,1)]:
        for i in range(7):
            a=x+direction*(.04+i*.46);w=.29*rng.uniform(.77,1.0);dy=.027
            m.quad(APRON,'apron_stripe',(a,y-dy,.0018),(a+w,y-dy*.76,.0018),(a+w-.006,y+dy,.0018),(a+.007,y+dy*.82,.0018))
    return m

def append_primitive_part(g,raw,addon,tail):
    ofs={k:len(g.get(k,[]))for k in ('bufferViews','accessors','images','textures','materials','samplers','meshes','nodes')};addon=deepcopy(addon)
    for v in addon['bufferViews']:v['byteOffset']=v.get('byteOffset',0)+len(raw)
    for a in addon['accessors']:a['bufferView']+=ofs['bufferViews']
    for a in addon.get('images',[]):a['bufferView']+=ofs['bufferViews']
    for a in addon.get('textures',[]):
        a['source']+=ofs['images'];
        if 'sampler'in a:a['sampler']+=ofs['samplers']
    for m in addon['materials']:
        q=m['pbrMetallicRoughness'].get('baseColorTexture');
        if q:q['index']+=ofs['textures']
    for mesh in addon['meshes']:
        for p in mesh['primitives']:
            p['indices']+=ofs['accessors'];p['material']+=ofs['materials'];p['attributes']={k:v+ofs['accessors']for k,v in p['attributes'].items()}
    for i,n in enumerate(addon['nodes']):
        n['mesh']+=ofs['meshes'];idx=ofs['nodes']+i
        # Equipment detailed in the public shell is disabled until a separately
        # granted dressed trolley exists, and physically follows only that trolley.
        if n['name']==KIT:n['scale']=[0,0,0]
        if n['name'].startswith('s6_bus_'):
            owner='shelter_blue_bus' if 'blue' in n['name'] else 'shelter_cream_bus';next(z for z in g['nodes']if z['name']==owner).setdefault('children',[]).append(idx)
        else:g['scenes'][g.get('scene',0)]['nodes'].append(idx)
    for k in ofs:
        if addon.get(k):g.setdefault(k,[]).extend(addon[k])
    return raw+tail

def moisture(x,y):
    # Local wetness comes from the apron falls, not diamonds painted over the floor.
    drains=[(-.56,3.48),(-3.53,1.86),(4.44,4.87)];val=.20+.105*sin(.9*x+.34*sin(1.3*y))+.09*cos(.73*y-.39*x)+.055*sin(2.4*x+1.6*y)
    for px,py in drains:val+=.49*exp(-((x-px)/.55)**2-((y-py)/1.05)**2)
    return max(0,min(1,val))

def resurface(root,g,raw):
    surf=next(n for n in g['nodes']if n['name']=='shelter_civic');pr=g['meshes'][surf['mesh']]['primitives'];wet=next(p for p in pr if g['materials'][p['material']]['name']=='wet');pr[:]=[p for p in pr if g['materials'][p['material']]['name']!='puddle'];out=bytearray(raw)
    def blob(data,target=None):
        i=len(g['bufferViews']);pos=len(out);out.extend(align(data));view=dict(buffer=0,byteOffset=pos,byteLength=len(data));
        if target:view['target']=target
        g['bufferViews'].append(view);return i
    def tex(name,data):
        bv=blob(data);ix=len(g.setdefault('images',[]));g['images'].append(dict(name=name,mimeType='image/jpeg',bufferView=bv));t=len(g.setdefault('textures',[]));g['textures'].append(dict(source=ix));return t
    def acc(vals,fmt,typ,n,ind=False):
        component={'f':5126,'H':5123}[fmt];flat=[z for row in vals for z in row];b=struct.pack('<'+str(len(flat))+fmt,*flat);idx=len(g['accessors']);a=dict(bufferView=blob(b,34963 if ind else 34962),componentType=component,count=len(vals),type=typ);
        if typ=='VEC3' or ind:a.update(min=list(map(min,zip(*vals))),max=list(map(max,zip(*vals))))
        g['accessors'].append(a);return idx
    src,b=unpack(root/V/'e02_s03_street_d.glb');maps={}
    for tag in ('albedo','normal','roughness'):
        data_im=next(a for a in src['images']if a.get('name')=={'albedo':'asphalt_02_damp_albedo','normal':'asphalt_02_aggregate_normal','roughness':'asphalt_02_damp_roughness'}[tag]);bv=src['bufferViews'][data_im['bufferView']];pos=bv.get('byteOffset',0);im=Image.open(io.BytesIO(b[pos:pos+bv['byteLength']])).convert('RGB');im.thumbnail((512,512),Image.Resampling.LANCZOS);maps[tag]=im
    def jpg(im):
        z=io.BytesIO();im.save(z,'JPEG',quality=84,subsampling=0,optimize=True);return z.getvalue()
    albedo=tex('apron_cc0_damp_albedo',jpg(maps['albedo']));normal=tex('apron_cc0_aggregate_nor_gl',jpg(maps['normal']));
    # The scan's roughness supplies aggregate variation; the second UV set
    # carries broad non-repeating wheel/damp falloff across the full apron.
    coarse=maps['roughness'].resize((72,72)).getchannel('G');rough=Image.new('RGB',(256,256));pixels=[]
    for yy in range(256):
        y=-13+28*yy/255
        for xx in range(256):
            x=-15.5+31*xx/255;grain=coarse.getpixel((int((x/3%1)*71),int((y/3%1)*71)))/255;w=moisture(x,y);pixels.append((255,round(255*max(.24,min(.94,.74+.16*(grain-.5)-.49*w))),0))
    rough.putdata(pixels);rr=tex('apron_drainage_roughness',jpg(rough));mat=len(g['materials']);g['materials'].append({'name':'apron_scanned_aggregate','pbrMetallicRoughness':{'baseColorFactor':[.76,.78,.79,1.],'metallicFactor':0,'roughnessFactor':1,'baseColorTexture':{'index':albedo},'metallicRoughnessTexture':{'index':rr,'texCoord':1}},'normalTexture':{'index':normal,'scale':.68}})
    verts=[];nrm=[];uv=[];uv1=[];col=[];idx=[];nx=62;ny=56
    for iy in range(ny+1):
        y=-13+28*iy/ny
        for ix in range(nx+1):
            x=-15.5+31*ix/nx;w=moisture(x,y);verts.append((x,0,-y));nrm.append((0,1,0));uv.append((x/3,y/3));uv1.append((ix/nx,iy/ny));col.append((1-.34*w,1-.29*w,1-.23*w))
    for iy in range(ny):
        for ix in range(nx):
            i=iy*(nx+1)+ix;idx.extend([(i,),(i+1,),(i+nx+2,),(i,),(i+nx+2,),(i+nx+1,)])
    # Slab's old side faces stay below grade. Its original top is removed,
    # avoiding co-planar geometry and fake diamond cutouts.
    iv=g['accessors'][wet['indices']];view=g['bufferViews'][iv['bufferView']];ii=struct.unpack_from('<'+str(iv['count'])+'H',out,view.get('byteOffset',0)+iv.get('byteOffset',0));assert len(ii)==36 and ii[6:9]==(4,5,6);wet['indices']=acc([(i,)for i in (*ii[:6],*ii[12:])],'H','SCALAR',1,True)
    pr.append({'attributes':{'POSITION':acc(verts,'f','VEC3',3),'NORMAL':acc(nrm,'f','VEC3',3),'TEXCOORD_0':acc(uv,'f','VEC2',2),'TEXCOORD_1':acc(uv1,'f','VEC2',2),'COLOR_0':acc(col,'f','VEC3',3)},'indices':acc(idx,'H','SCALAR',1,True),'material':mat});return bytes(out)

def create(root=ROOT):
    # The historic tests deliberately require exact extension prefixes, not just
    # scenes that happen to look equal. Build the public common surfaces FIRST.
    # No private dressing, role texture or actor enters this donor or either layer.
    from e06_observer_yard import yard,extend
    from e06_service_quarter import district
    root=Path(root);base=root/V/'e06_shelter.glb';g,raw=unpack(base);updated=0
    with TemporaryDirectory() as td:
        tmp=Path(td)/'public.glb'
        if not any(z.get('name')==KIT for z in g['nodes']):
            public_geometry(root).emit(tmp);q,tail=unpack(tmp)
            raw=append_primitive_part(g,raw,q,tail);raw=resurface(root,g,raw)
            g['buffers'][0]['byteLength']=len(raw);head=align(js(g),b' ')
            base.write_bytes(struct.pack('<5I',0x46546c67,2,len(head)+len(raw)+28,len(head),0x4e4f534a)+head+struct.pack('<2I',len(raw),0x004e4942)+raw);updated+=1
        stem=base.read_bytes()
        for name,make in (('e06_s02_transfer_context',yard),('e06_shelter_district',district)):
            make().emit(tmp);layer=extend(stem,tmp.read_bytes());target=root/V/(name+'.glb')
            if target.read_bytes()!=layer:target.write_bytes(layer);updated+=1
            stem=layer
    return updated
if __name__=='__main__':print('updated common donor/observer/district:',create())
