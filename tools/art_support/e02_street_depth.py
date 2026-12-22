"""E02.S03 departure only: wet aggregate at scale, recessed access cover and deep service entrance.
Rebuild offline: PATROL_ASPHALT_SOURCE=/path/to/three/pinned/maps python tools/art_support/e02_street_depth.py
Source/terms/hashes: art/sources/e02-street-asphalt.json. No runtime links or downloaded code.
"""
from pathlib import Path
from io import BytesIO
from tempfile import TemporaryDirectory
import hashlib,json,math,os,random,struct,sys
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/art_units'))
from e03_court_model import Model,align,js
from e02_street_surround import unpack,SURROUND


def jpg(im,quality):
    out=BytesIO();im.save(out,'JPEG',quality=quality,optimize=True,subsampling=0);return out.getvalue()


def maps(src):
    manifest=json.loads((ROOT/'art/sources/e02-street-asphalt.json').read_bytes()); out={}
    for key,ref in manifest['maps'].items():
        data=(src/ref['file']).read_bytes()
        if len(data)!=ref['bytes'] or hashlib.sha256(data).hexdigest()!=ref['sha256']:
            raise ValueError('unverified asphalt input: '+key)
        im=Image.open(BytesIO(data));im.load()
        if key=='Diffuse': out[key]=jpg(im.convert('RGB'),83)
        elif key=='nor_gl':out[key]=jpg(im.resize((768,768),Image.Resampling.LANCZOS).convert('RGB'),77)
        else:
            rough=im.convert('L').resize((512,512),Image.Resampling.LANCZOS).point(lambda x:round(48+x*.56))
            white=Image.new('L',rough.size,255);black=Image.new('L',rough.size,0)
            out[key]=jpg(Image.merge('RGB',(white,rough,black)),82)
    return out


def add_geometry():
    w=Model()
    for name,color,rough,metal in [('yard_aggregate','d6d9d4',.98,0),('court_return_render','a1ad9d',.87,0),('court_base_a','83817a',.91,0),('court_base_b','89867f',.89,0),('court_header_render','c3b9a2',.89,0),('dripped_oxide','61594d',.75,.13),('rain_film','c3cdd0',.41,0),('clinker_a','b59c86',.88,0),('clinker_b','a78f7c',.84,0),('clinker_c','b49c89',.91,0),('cast_drain','474b47',.69,.55),('worn_ridge','686c63',.57,.54),('joint_moss','3b4136',.89,0),('wet_silt','3d3b31',.88,0),('plinth_coping','8e9087',.85,0),('mortar_damp','69685e',.91,0),('shop_plaster','cec6ae',.86,0),('shop_base','767b72',.85,0),('shop_brick','a88b76',.86,0),('shop_oxide','775f50',.81,.10),('shop_steel','7e827e',.41,.63),('shop_enamel','4a625f',.55,.19),('shop_reveal','9c9b89',.86,0),('shop_room','837c64',.88,0),('shop_wood','8f7860',.83,0),('shop_shadow','3e4745',.84,0),('shop_transom','9da89c',.41,.08),('shop_window','9db4b1',.19,.10),('shop_bolt','767875',.46,.60)]:w.mat(name,color,rough,metal)
    # The original slab runs from -21 to +21; its top is at -10mm. Our finished
    # surface is 3mm above it, still 7mm below the actors' floor. Old puddles,
    # tracks, paint, footprints and the role-local reflection remain ABOVE it.
    a,b,c,d=(-20.96,-20.47,-.007),(20.96,-20.47,-.007),(20.96,20.47,-.007),(-20.96,20.47,-.007)
    # One physical survey tile per 3m, as published by the scan author. Rotate
    # slightly off the action axis so cracks do not read like road markings.
    def uv(p):return ((p[0]*.9689+p[1]*.2474)/3+.212,(p[1]*.9689-p[0]*.2474)/3+.351)
    w.quad('city_apron_wearing_course','yard_aggregate',a,b,c,d,[uv(p) for p in (a,b,c,d)])
    # The common base contains five flat opaque blue standing-water polygons
    # at +10mm. Give the same shallow pools their visible mineral bed and an
    # alternate physical roughness; the old reflection strokes stay above 15mm.
    scene,shell=unpack(ROOT/'assets/visual/set06.glb')
    pond=next(o for o in scene['nodes'] if o['name']=='set_puddle')
    assert set(pond)=={'name','mesh'}
    prim,=scene['meshes'][pond['mesh']]['primitives']
    def read(acc,fmt):
        a=scene['accessors'][acc];v=scene['bufferViews'][a['bufferView']]
        n=struct.calcsize(fmt);return [struct.unpack_from(fmt,shell,v.get('byteOffset',0)+a.get('byteOffset',0)+i*v.get('byteStride',n)) for i in range(a['count'])]
    xyz=read(prim['attributes']['POSITION'],'<3f');idx=read(prim['indices'],'<H')
    for j in range(0,len(idx),3):
        p=[(xyz[i][0],-xyz[i][2],xyz[i][1]+.0008) for i, in idx[j:j+3]]
        w.mesh['city_shallow_water']['rain_film'].face(p,[uv(q) for q in p])
    # The original close plinth carried raised mortar stripes over one cuboid.
    # Preserve that support and all hand/prop transforms. Set these separate,
    # chamfered clinker faces 7–12mm into its dressing, leaving the measured old
    # joint pattern visible between them. Wet stone and old deposits underneath
    # now have a readable lip even where the private signal is off camera.
    rng=random.Random(995);ox=-.70;perim='city_apron_clinker'
    for row in range(4):
        divisions=([-.52,-.20,.15,.52] if row%2==0 else [-.52,-.38,-.03,.33,.52])
        z0=row*.119+.004;z1=min(.478,(row+1)*.119-.003)
        for k,(lo,hi) in enumerate(zip(divisions,divisions[1:])):
            left=ox+lo+.004;right=ox+hi-.004
            inset=.0028;radius=rng.uniform(.004,.012);face=.18+rng.uniform(-.002,.002);mat=('clinker_a','clinker_b','clinker_c')[(row+2*k)%3]
            pts=[(left+radius,z0),(right-radius*.87,z0),(right,z0+radius),(right,z1-radius*.68),(right-radius*.65,z1),(left+radius,z1),(left,z1-radius*.81),(left,z0+radius)]
            normal_front=[(x,face,z) for x,z in pts];tx=lambda p:((p[0]+k*.215)/.91,(p[2]+row*.17)/.91)
            w.mesh[perim][mat].face(normal_front,[tx(p) for p in normal_front])
            center=((left+right)/2,(z0+z1)/2)
            for i,(x,z) in enumerate(pts):
                xx,zz=pts[(i+1)%len(pts)]
                edge=lambda px,pz:(px+(inset if px>center[0] else -inset),.191,pz+(inset if pz>center[1] else -inset))
                ps=[normal_front[(i+1)%len(pts)],normal_front[i],edge(x,z),edge(xx,zz)]
                w.quad(perim,mat,*ps,[tx(p) for p in ps])
    # Worn cast-iron inspection cover set in a saw-cut, not a plot item. The
    # gasket, lid, casting ribs and seated fasteners occupy separate surfaces.
    n='city_apron_cover';cx,cy=-.70,-1.33
    def box(m,x,y,z,dx,dy,dz):w.box(n,m,(cx+x,cy+y,z),(dx,dy,dz))
    box('mortar_damp',0,0,-.004,.475,.288,.006);box('joint_moss',0,0,-.0012,.438,.251,.005)
    box('cast_drain',0,0,.0010,.426,.239,.004)
    for h in (-1,1):
        box('worn_ridge',0,h*.110,.0031,.401,.004,.0023);box('worn_ridge',h*.202,0,.0031,.004,.221,.0023)
    for i in range(-6,7):
        x=i*.027
        for y in (-.0535,.049):
            w.tube(n,'worn_ridge',(cx+x-.009,cy+y-.023,.004),(cx+x+.009,cy+y+.022,.004),.0025,5)
    for x in (-.181,.181):
        for y in (-.087,.087):w.tube(n,'shop_bolt',(cx+x,cy+y,.0031),(cx+x,cy+y,.0048),.0072,6)
    # The genuinely close, inherited room wall has two working door holes,
    # including a private intercom. Restrict lime render and base masonry to
    # the three existing SOLID sections, 3.45m from origin. Do not paper over
    # any aperture, panel, key pad or accessible step. Draw tiles in physical
    # coordinates for an unbroken texture over the segmented front.
    nr='city_court_wall_returns'
    bays=((-3.71,2.38),(-.08,2.55),(3.66,2.48))
    def panel(mat,x0,x1,y,z0,z1):
        ps=[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)]
        w.quad(nr,mat,*ps,[(x/1.8,z/1.8) for x,y,z in ps])
    for mid,width in bays:
        lo,hi=mid-width/2+.011,mid+width/2-.011
        # A regular troweled field above a masonry splash band, narrow vertical
        # expansion joints. Subdivision allows local soft shade beneath trim.
        cols=math.ceil((hi-lo)/.42)
        for k in range(cols):
            x0=lo+(hi-lo)*k/cols;x1=lo+(hi-lo)*(k+1)/cols
            for z0,z1 in zip([.67,.76,1.08,1.75,2.4,3.10],[.76,1.08,1.75,2.4,3.10,3.305]):panel('court_return_render',x0,x1,3.440,z0,z1)
        for row in range(3):
            cuts=[lo]+[lo+.515*j+(.24 if row%2 else 0) for j in range(1,8) if lo+.515*j+(.24 if row%2 else 0)<hi-.1]+[hi]
            for k,(x0,x1) in enumerate(zip(cuts,cuts[1:])):
                zlo=.071+row*.207;zhi=zlo+.198
                w.box(nr,'court_base_b' if (row+2*k)%3==0 else 'court_base_a',((x0+x1)/2,3.389,(zlo+zhi)/2),(x1-x0-.006,.014,zhi-zlo))
        w.box(nr,'plinth_coping',(mid,3.383,.689),(width-.012,.041,.028))
    for mid,width in ((-1.85,1.31),(1.72,1.20)):
        panel('court_header_render',mid-width/2+.016,mid+width/2-.016,3.425,2.132,3.304)
    # Ordinary weathered service meter/vertical conduit, not interactive.
    # Place it away from both passages: room occupies x=2.42..4.90 here.
    meter=3.10
    w.box(nr,'shop_shadow',(meter,3.427,1.57),(.36,.086,.455))
    w.box(nr,'shop_steel',(meter,3.367,1.57),(.339,.059,.429))
    w.box(nr,'shop_enamel',(meter,3.331,1.627),(.273,.017,.19))
    w.box(nr,'shop_shadow',(meter,3.319,1.628),(.215,.009,.101))
    w.box(nr,'shop_transom',(meter,3.312,1.635),(.188,.007,.062))
    for k in range(4):w.box(nr,'shop_oxide',(meter,3.329,1.417+k*.022),(.196,.015,.006))
    for x in (meter-.132,meter+.132):
        for z in (1.395,1.747):w.tube(nr,'shop_bolt',(x,3.334,z),(x,3.326,z),.008,6)
    for x in (meter-.074,meter+.075):
        for a,b in [((x,3.395,.70),(x,3.395,1.35)),((x,3.395,1.784),(x,3.395,2.13)),((x,3.395,2.13),(x+.078,3.397,2.23)),((x+.078,3.397,2.23),(x+.078,3.397,3.302))]:
            w.tube(nr,'dripped_oxide',a,b,.015,8)
        for z in (.80,1.16,2.75,3.17):
            xx=x if z<2.2 else x+.078
            w.box(nr,'shop_steel',(xx,3.399,z),(.054,.028,.010))
    # Open, recessed 3D service entrance, on the other side of the passing
    # vehicle. The doorway/window have actual holes: no opaque facade behind.
    n='city_service_wing'
    def b(m,x,y,z,dx,dy,dz):w.box(n,m,(x,y,z),(dx,dy,dz))
    def line(m,a,b,r):w.tube(n,m,a,b,r,10)
    front=13.70;back=17.42;ymin=-4.80;ymax=7.92;top=3.68
    door=(.60,1.76);window=(2.63,6.14)
    for lo,hi,zlo,zhi in [(ymin,door[0],0,top),(door[1],window[0],0,top),(window[1],ymax,0,top),(*door,2.25,top),(*window,0,.95),(*window,2.55,top)]:
        b('shop_plaster',front,(lo+hi)/2,(zlo+zhi)/2,.33,hi-lo,zhi-zlo)
        if zlo==0:b('shop_base',front-.175,(lo+hi)/2,.252,.047,hi-lo,.486)
    # Small return wing, interior back wall/floor, ceiling and rear workbench;
    # inner shelves and the door at the end of the vestibule respond to a pan.
    for yy in (ymin,ymax):b('shop_brick',(front+back)/2,yy,top/2,back-front,.22,top)
    b('shop_room',back,(ymin+ymax)/2,top/2,.20,ymax-ymin,top);b('shop_reveal',(front+back)/2,(ymin+ymax)/2,.02,back-front,ymax-ymin,.08)
    b('shop_shadow',(front+back)/2,(ymin+ymax)/2,top,back-front+.22,ymax-ymin+.24,.17)
    for i,z in enumerate([.91,1.48,1.93]):
        b('shop_wood',back-.51,4.27,z,.74,3.8,.047)
        for j in range(3+i):b('shop_room' if j%2 else 'shop_wood',back-.46,2.79+j*.45,z+.16,.32,.27+.06*(j%3),.28)
    # Turned jambs and lower reveals: the previous holes ended at narrow
    # edges with no useful sidewall. Four continuous sides give raised frames
    # and the deep door a physically anchored, naturally shaded surround.
    for yy in door:
        b('shop_reveal',front+.57,yy,1.12,1.10,.058,2.25)
    b('shop_reveal',front+.57,sum(door)/2,2.258,1.10,door[1]-door[0]+.04,.074)
    b('shop_reveal',front+.57,sum(door)/2,.064,1.10,door[1]-door[0]+.04,.069)
    for yy in window:
        b('shop_reveal',front+.31,yy,1.747,.51,.063,1.59)
    b('shop_reveal',front+.31,sum(window)/2,.951,.51,window[1]-window[0]+.03,.057)
    # Steel window frame and a real partial sash tilted inwards. Open window bays
    # expose the fourth plane in the room instead of an opaque uniform rectangle.
    for z in (.97,1.91,2.53):b('shop_enamel',front+.053,sum(window)/2,z,.088,window[1]-window[0],.053)
    for y in [window[0]+.03,3.81,5.08,window[1]-.03]:b('shop_enamel',front+.053,y,1.75,.081,.047,1.62)
    b('plinth_coping',front-.116,sum(window)/2,.927,.55,window[1]-window[0]+.14,.065)
    for lo,hi in [(2.70,3.76),(3.86,5.03),(5.13,6.07)]:
        # Dusty high panes collect sky, lower openings remain clear to the bench.
        b('shop_transom',front+.098,(lo+hi)/2,2.21,.016,hi-lo,.54)
    # One hopper pane leans 17 degrees into the room, with its own narrow
    # perimeter. The other lower bays give a clear sight line to the workbench.
    sash=[(front+.108,2.694,1.016),(front+.108,3.765,1.016),
          (front+.368,3.765,1.863),(front+.368,2.694,1.863)]
    w.quad(n,'shop_window',*sash)
    for k in range(4):line('shop_enamel',sash[k],sash[(k+1)%4],.017)
    for y in (2.78,3.65):line('shop_steel',(front+.111,y,1.024),(front+.111,y+.086,1.024),.023)
    for y in door:b('shop_enamel',front+.23,y,1.13,.14,.075,2.24)
    b('shop_enamel',front+.23,sum(door)/2,2.252,.15,1.25,.075)
    b('shop_enamel',front+1.12,sum(door)/2,1.079,.054,1.075,2.145)
    b('shop_shadow',front+1.084,sum(door)/2,1.51,.018,.595,.457)
    b('shop_steel',front+1.065,door[1]-.218,.96,.095,.086,.029)
    b('plinth_coping',front-.18,sum(door)/2,.054,.66,1.48,.112)
    b('shop_shadow',front-.31,sum(door)/2,2.55,.97,1.66,.08)
    for y in (.63,1.74):line('shop_oxide',(front-.12,y,2.07),(front-.74,y,2.53),.018)
    # Wall-scale anchors, sill drips, downpipe bends and individual masonry infill.
    for y in (-3.81,6.68):
        line('shop_oxide',(front-.21,y,.39),(front-.21,y,3.69),.043)
        line('shop_oxide',(front-.21,y,.39),(front-.43,y,.21),.043)
        for z in (.65,2.44,3.35):b('shop_steel',front-.215,y,z,.112,.115,.019)
    # Visible roof edge: folded fascia over a lower gutter, its actual outlets
    # at the two existing pipes. A plain infinitely thin black roof edge would
    # reveal the set even behind an actor in this camera.
    b('shop_steel',front-.179,(ymin+ymax)/2,3.645,.087,ymax-ymin+.17,.084)
    for lo,hi in [(ymin,-3.81),(-3.81,1.39),(1.39,6.68),(6.68,ymax)]:
        line('shop_oxide',(front-.21,lo,3.58),(front-.21,hi,3.57),.048)
    for yy in (-3.81,6.68):
        b('shop_oxide',front-.21,yy,3.52,.133,.182,.118)
    # Plaster/mortar roughness continues from the old colour-graded CC0
    # masonry atlas already shipped with the project. Its physical pitch is
    # 1.8m like the original survey; no bevel-wide stretching on shorter pieces.
    rr=random.Random(12202)
    for row in range(9):
        for col in range(11):
            if ((row-4.1)/5.5)**2+((col-4.8)/6.7)**2>rr.uniform(.51,.96):continue
            b('shop_brick' if rr.random()>.23 else 'shop_oxide',front-.171,-3.50+col*.267+(row%2)*.132,.58+row*.085,.027,.257,.077)
    for material in ('shop_plaster','shop_base','shop_reveal'):
        surf=w.mesh[n][material];surf.uv=[(u/(.83*1.8),v/(.83*1.8)) for u,v in surf.uv]
    return w


def plaster_maps():
    doc,raw=unpack(ROOT/'assets/visual/set01.glb')
    published={}
    for im in doc['images']:
        v=doc['bufferViews'][im['bufferView']];o=v.get('byteOffset',0)
        if im['name'] not in ('plaster-albedo','painted_plaster_wall-normal','painted_plaster_wall-rough'):continue
        tile=Image.open(BytesIO(raw[o:o+v['byteLength']])).convert('RGB')
        tile=tile.resize((384,384),Image.Resampling.LANCZOS)
        if im['name']=='plaster-albedo':
            # Reuse the photographed luminance, not the office's interior paint.
            surface=tile.convert('L').point(lambda x:min(255,73+round(x*.92)))
            tile=Image.merge('RGB',(surface,surface,surface))
        published[im['name']]=jpg(tile,78)
    assert len(published)==3
    return published


def mapbytes(doc,raw,key,bytes_,mime):
    raw.extend(b'\0'*(-len(raw)%4));o=len(raw);raw.extend(bytes_);i=len(doc['bufferViews']);doc['bufferViews'].append({'buffer':0,'byteOffset':o,'byteLength':len(bytes_)})
    images=doc.setdefault('images',[]);images.append({'name':key,'mimeType':mime,'bufferView':i});ts=doc.setdefault('textures',[]);ts.append({'source':len(images)-1});return len(ts)-1


def append_depth(path,source):
    assert path.name in {'e02_s03_street_v.glb','e02_s03_street_d.glb'}
    base,old=unpack(path);names={n['name'] for n in base['nodes']};assert SURROUND<=names
    if 'city_apron_wearing_course' in names:return
    asphalt=maps(source)
    with TemporaryDirectory() as td:
        f=Path(td)/'stage.glb';add_geometry().emit(f);addon,tail=unpack(f)
    raw=bytearray(old);offset=len(raw);raw.extend(tail)
    for v in addon['bufferViews']:v['byteOffset']=v.get('byteOffset',0)+offset
    for a in addon['accessors']:a['bufferView']+=len(base['bufferViews'])
    for m in addon['meshes']:
        for p in m['primitives']:
            p['indices']+=len(base['accessors']);p['material']+=len(base['materials']);p['attributes']={k:v+len(base['accessors']) for k,v in p['attributes'].items()}
    for n in addon['nodes']:n['mesh']+=len(base['meshes'])
    base['scenes'][base.get('scene',0)]['nodes'].extend(i+len(base['nodes']) for i in addon['scenes'][0]['nodes'])
    for a in ('nodes','meshes','materials','bufferViews','accessors'):base[a].extend(addon[a])
    m=next(m for m in base['materials'] if m['name']=='yard_aggregate');p=m['pbrMetallicRoughness'];p['baseColorTexture']={'index':mapbytes(base,raw,'asphalt_02_damp_albedo',asphalt['Diffuse'],'image/jpeg')};m['normalTexture']={'index':mapbytes(base,raw,'asphalt_02_aggregate_normal',asphalt['nor_gl'],'image/jpeg'),'scale':.69};p['metallicRoughnessTexture']={'index':mapbytes(base,raw,'asphalt_02_damp_roughness',asphalt['Rough'],'image/jpeg')}
    rain=next(m for m in base['materials'] if m['name']=='rain_film')
    rain['pbrMetallicRoughness'].update(baseColorTexture=p['baseColorTexture'].copy(),metallicRoughnessTexture=p['metallicRoughnessTexture'].copy())
    rain['normalTexture']={**m['normalTexture'],'scale':.16}
    wall={k:mapbytes(base,raw,'yard_'+k,v,'image/jpeg') for k,v in plaster_maps().items()}
    for sm in base['materials']:
        if sm['name'] in ('shop_plaster','shop_base','shop_reveal','clinker_a','clinker_b','clinker_c','court_return_render','court_base_a','court_base_b','court_header_render'):
            p=sm['pbrMetallicRoughness'];p['baseColorTexture']={'index':wall['plaster-albedo']}
            p['metallicRoughnessTexture']={'index':wall['painted_plaster_wall-rough']}
            sm['normalTexture']={'index':wall['painted_plaster_wall-normal'],'scale':.57}
        elif sm['name']=='shop_window':
            sm['pbrMetallicRoughness']['baseColorFactor'][3]=.27
            sm['alphaMode']='BLEND';sm['doubleSided']=True
    # Bake local sky accessibility into the room/reveal vertices. The dark
    # interior is caused by distance from the actual apertures and ceiling,
    # not a screen overlay or a global exposure change. The two open windows
    # remain distinct; little sky reaches the deep door or storage shelves.
    clamp=lambda x:max(0,min(1,x))
    for node in base['nodes']:
        if node['name'] not in ('city_service_wing','city_court_wall_returns'):continue
        for primitive in base['meshes'][node['mesh']]['primitives']:
            material=base['materials'][primitive['material']]['name']
            acc=base['accessors'][primitive['attributes']['POSITION']]
            view=base['bufferViews'][acc['bufferView']];o=view.get('byteOffset',0)+acc.get('byteOffset',0)
            colors=bytearray()
            for k in range(acc['count']):
                x,z,y=struct.unpack_from('<3f',raw,o+k*view.get('byteStride',12));y=-y
                if node['name']=='city_service_wing':
                    excess=max(0,x-13.515)
                    # Visibility falloff from front to room back, slightly
                    # stronger high under the roof, with no black interior.
                    factor=.33+.67*math.exp(-excess*(.95+.19*clamp(z/3.6)))
                    if y<.66 or y>6.12:
                        factor*=.99-.08*math.exp(-max(0,z)/.36)
                    if material=='shop_window':factor=max(.85,factor)
                else:
                    # In this close returning bay, the original lip and canopy
                    # keep the lowest lime face cooler/wetter than the open top.
                    factor=.99-.19*math.exp(-abs(z-.68)/.27)
                    if material=='court_header_render':factor-=.13*math.exp(-abs(z-2.14)/.23)
                value=max(56,min(255,round(255*factor)));colors.extend((value,value,value,0))  # VEC3, fourth byte aligns vertex rows.
            raw.extend(b'\0'*(-len(raw)%4));off=len(raw);raw.extend(colors)
            base['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':len(colors),'byteStride':4,'target':34962})
            base['accessors'].append({'bufferView':len(base['bufferViews'])-1,'componentType':5121,'type':'VEC3','count':acc['count'],'normalized':True})
            primitive['attributes']['COLOR_0']=len(base['accessors'])-1
    raw.extend(b'\0'*(-len(raw)%4));base['buffers'][0]['byteLength']=len(raw);h=align(js(base),b' ');path.write_bytes(struct.pack('<5I',0x46546c67,2,28+len(h)+len(raw),len(h),0x4e4f534a)+h+struct.pack('<2I',len(raw),0x004e4942)+raw)


if __name__=='__main__':
    from e02_transit_finish import finish
    for seat in ('d','v'):
        path=ROOT/f'assets/visual/e02_s03_street_{seat}.glb'
        append_depth(path,Path(os.environ['PATROL_ASPHALT_SOURCE']));finish(path)
