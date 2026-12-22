"""E06.S05 two workrooms; independent of public bus set or private actor/decision tracks.
Geometry in metres, Blender XYZ. Normal/rough maps are downsamples of the already
distributed CC0 Poly Haven office surfaces; no outside download at build/runtime.
"""
import io,json,struct
from PIL import Image
from e03_court_model import ROOT,align,js

def fitout(m,clinic):
    m.mat('clear_glass','c4d2cc',.18,.08)
    m.mat('profile','a1a39b',.46,.36);m.mat('gasket','434643',.87,.02)
    m.mat('grille','92988d',.56,.31);m.mat('strip_cover','eddec1',.33,.02)
    m.mat('underside','ccc8b7',.90,0,'p');m.mat('desk_oak','d0c0a3',.70,0,'w')
    m.mat('desk_lip','a9a28d',.62,.12)
    B=m.box;T=m.tube
    # True 2.062 x 1.18m opening, 290mm plaster reveal. Four wall blocks,
    # never a pane on a solid backing. Neither actor uses this space.
    left,right,lo,hi=-2.266,-.194,1.228,2.44
    for a,b,z0,z1 in [(-2.627,left,0,3.04),(right,2.627,0,3.04),(left,right,0,lo),(left,right,hi,3.04)]:
        B('room_wall_reveals','paint',((a+b)*.5,2.515,(z0+z1)*.5),(b-a,.29,z1-z0))
    B('ceiling_slab','underside',(0,.18,3.086),(5.26,4.96,.092))
    B('return_sill','desk_oak',((left+right)*.5,2.443,lo+.018),(right-left+.145,.49,.038))
    for j in range(4):
        x=left+.032+j*(right-left-.064)/3
        B('inner_window_frames','profile',(x,2.544,1.835),(.053,.081,1.205))
        B('inner_window_beads','gasket',(x,2.502,1.835),(.026,.017,1.17))
    for z in [lo+.051,hi-.039]:
        B('inner_window_frames','profile',((left+right)/2,2.55,z),(right-left-.037,.094,.048))
    for j in range(3):
        x=left+.032+(j+.5)*(right-left-.064)/3
        m.quad('glazing_return','clear_glass',(x-.308,2.577,lo+.068),(x+.308,2.577,lo+.068),(x+.308,2.577,hi-.068),(x-.308,2.577,hi-.068))
        # Narrow latches seated into the casement; no freestanding trim.
        B('window_latches','frame',(x+.289,2.474,1.71),(.020,.036,.087))
        B('window_latches','profile',(x+.27,2.445,1.738),(.055,.027,.014))
    # A maintenance gallery beyond the glazing gives genuine motion parallax.
    # Layered tile skirting / wall liner and a real recessed door, not a texture.
    B('service_gallery','tile',(-.75,4.61,-.064),(6.1,4.04,.126))
    B('service_gallery','underside',(-.75,4.61,3.08),(6.1,4.04,.15))
    for xx in [-3.76,2.11]:B('service_gallery','paint',(xx,4.59,1.53),(.15,4.05,3.06))
    for x0,x1,a,b in [(-3.8,-1.89,0,3.04),(-.86,2.19,0,3.04),(-1.89,-.86,2.09,3.04)]:
        B('gallery_rear','paint',((x0+x1)/2,6.51,(a+b)/2),(x1-x0,.18,b-a))
    B('gallery_door','enamel',(-1.375,6.691,1.038),(.995,.093,2.07))
    for x in [-1.905,-.845]:B('gallery_jambs','profile',(x,6.57,1.05),(.061,.32,2.10))
    B('gallery_jambs','profile',(-1.375,6.55,2.105),(1.128,.33,.068))
    B('gallery_door','glass',(-1.37,6.631,1.57),(.44,.03,.43))
    B('gallery_door','steel',(-.992,6.592,.967),(.118,.050,.022))
    for x0,x1 in [(-3.72,-1.94),(-.80,2.05)]:
        B('gallery_skirting','rail',((x0+x1)/2,6.397,.081),(x1-x0,.046,.162))
        B('gallery_skirting','enamel',((x0+x1)/2,6.383,.93),(x1-x0,.072,.089))
    # Physical light fittings: three housings hang at separate depths in metres.
    for i,(x,y,sz) in enumerate([(0,-.55,1.21),(.68,1.47,.94),(-1.16,4.93,1.29)]):
        n='return_practical_'+str(i)
        B(n,'frame',(x,y,2.993),(sz,.212,.060));B(n,'strip_cover',(x,y,2.95),(sz-.055,.167,.031))
        for end in [-1,1]:B(n,'profile',(x+end*(sz*.5-.014),y,2.96),(.028,.215,.055))
    # Solid tabletop with a radiused corner profile, separate facing and rebated
    # underside. Upper level stays exactly 1.000m for existing contacts.
    from math import pi,cos,sin
    def rim(z,a,b,r):
        return [(sx*(a-r)+r*cos(angle),.03+sy*(b-r)+r*sin(angle),z)
                for sx,sy,rot in [(1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,3*pi/2)]
                for angle in [rot+k*pi/10 for k in range(6)]]
    levels=[rim(.954,.85,.386,.033),rim(.959,.86,.395,.035),rim(.995,.86,.395,.035),rim(1.0,.855,.390,.034)]
    m.mesh['return_desktop']['desk_oak'].face(levels[-1]);m.mesh['return_desktop']['underside'].face(levels[0][::-1])
    for loRing,hiRing in zip(levels,levels[1:]):
        for i in range(len(loRing)):
            j=(i+1)%len(loRing);m.quad('return_desktop','desk_lip',loRing[i],loRing[j],hiRing[j],hiRing[i])
    for x in [-.76,.76]:
        for y in [-.23,.29]:B('desk_bolts','steel',(x,y,.947),(.086,.076,.018))
    # Separate radiator panels, anchored piping and shutoff collar; sidewall,
    # below the opening, with no change to walking lanes.
    B('radiator_back','grille',(-1.24,2.322,.627),(1.42,.067,.642))
    for i in range(26):
        x=-1.91+i*.053
        B('radiator_fins','sill',(x,2.27,.626),(.036,.073,.634))
        B('radiator_fins','profile',(x,2.229,.625),(.023,.026,.598))
    for z in [.318,.927]:
        T('radiator_plumbing','pipe',(-2.12,2.29,z),(-1.91,2.29,z),.015,10)
    T('radiator_plumbing','pipe',(-2.14,2.29,.032),(-2.14,2.29,.93),.017,10)

def pack_detail(path):
    d=path.read_bytes();n=struct.unpack_from('<I',d,12)[0];g=json.loads(d[20:20+n]);out=bytearray(d[28+n:])
    source=(ROOT/'assets/visual/set01.glb').read_bytes();k=struct.unpack_from('<I',source,12)[0];s=json.loads(source[20:20+k]);maps={}
    for nm in ['painted_plaster_wall-normal','painted_plaster_wall-rough','wood_table-normal','wood_table-rough']:
        im=next(i for i in s['images'] if i['name']==nm);v=s['bufferViews'][im['bufferView']];o=28+k+v.get('byteOffset',0)
        rgb=Image.open(io.BytesIO(source[o:o+v['byteLength']])).convert('RGB');rgb.thumbnail((512,512),Image.Resampling.LANCZOS)
        bf=io.BytesIO();rgb.save(bf,'JPEG',quality=90,subsampling=0,optimize=True);u=bf.getvalue();start=len(out);out.extend(align(u))
        g['bufferViews'].append(dict(buffer=0,byteOffset=start,byteLength=len(u)));g['images'].append(dict(name=nm,mimeType='image/jpeg',bufferView=len(g['bufferViews'])-1));g['textures'].append(dict(source=len(g['images'])-1));maps[nm]=len(g['textures'])-1
    for mat in g['materials']:
        pn=mat['name'];p=mat['pbrMetallicRoughness']
        if pn in ('paint','underside','floor','desk_oak'):
            map_='painted_plaster_wall' if pn in ('paint','underside') else 'wood_table'
            mat['normalTexture']={'index':maps[map_+'-normal'],'scale':.25 if map_=='wood_table' else .31}
            p['metallicRoughnessTexture']={'index':maps[map_+'-rough']};p['roughnessFactor']=.92;p['metallicFactor']=0
        if pn=='clear_glass':mat.update(alphaMode='BLEND',doubleSided=True);p['baseColorFactor'][3]=.13
        if pn=='strip_cover':mat['emissiveFactor']=[.64,.57,.40]
    g['buffers'][0]['byteLength']=len(out);j=align(js(g),b' ');path.write_bytes(struct.pack('<III',0x46546c67,2,28+len(j)+len(out))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(out),0x004e4942)+out)
