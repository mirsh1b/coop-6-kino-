"""E02.S03 only; supplement the two already-dressed, private High street files.
Original moving passenger supports and an explicit locator for an existing public,
already-granted building. No network, external URI, alternate roles or story data.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import struct
from e02_street_crowns import crowns,leaf_atlas
from e02_street_depth import Model,align,js,unpack,ROOT,mapbytes

def seat_geometry(with_crowns=True):
    w=Model()
    for k,color,rough,metal in [('coach_cushion','59685e',.86,0),('coach_piping','404c45',.68,.04),('shop_wood','8f7860',.83,0),('shop_steel','7e827e',.41,.63),('shop_shadow','3e4745',.84,0)]:w.mat(k,color,rough,metal)
    # The moving roof's authored translation exactly tracks the open vehicle.
    # This child is therefore assembled in the existing roof pivot's frame;
    # neither passenger tracks nor a private motion grant are introduced.
    nseat='city_transit_seats'
    # (-x,+y) and (+x,+y) are two adjacent cushions; one independent seat on
    # the opposite side. Centres and heights are from the deformed cloth, not
    # from the skeleton pivot. Planted feet may hang naturally below the board.
    seats=[(.203,.494,-1.013,.355,.401),(-.193,.505,-.967,.377,.409),(.157,-.487,-.948,.408,.411)]
    # Seat lips face -X; an initially flat pan clipped the front thigh of
    # the shorter rider by 76mm. Shape each seat to the actual clothed body.
    fit=[(-.015,.010,.15),(-.025,-.040,.15),(.015,.017,.19)]
    for (x,y,top,width,depth),(shift,raise_by,slope) in zip(seats,fit):
        begin={k:len(v.p) for k,v in w.mesh[nseat].items()}
        y+=shift
        # Rounded upper corners, upholstery piping and a wood/steel pan.
        for z,dx,dy,dz,mat in [(top-.051,width-.012,depth-.012,.048,'shop_wood'),(top-.030,width,depth,.041,'coach_piping'),(top-.012,width-.014,depth-.010,.024,'coach_cushion')]:
            bevel=.030;pol=[(-dx/2+bevel,-dy/2),(dx/2-bevel,-dy/2),(dx/2,-dy/2+bevel),(dx/2,dy/2-bevel),(dx/2-bevel,dy/2),(-dx/2+bevel,dy/2),(-dx/2,dy/2-bevel),(-dx/2,-dy/2+bevel)]
            up=[(x+px,y+py,z+dz/2) for px,py in pol];lo=[(x+px,y+py,z-dz/2) for px,py in pol]
            w.mesh[nseat][mat].face(up);w.mesh[nseat][mat].face(lo[::-1])
            for i in range(len(pol)):w.quad(nseat,mat,lo[i],lo[(i+1)%len(pol)],up[(i+1)%len(pol)],up[i])
        floor=-1.392
        for sx in (-1,1):
            xx=x+sx*(width/2-.055)
            for sy in (-1,1):
                yy=y+sy*(depth/2-.070);w.tube(nseat,'shop_steel',(xx,yy,floor+.008),(xx,yy,top-.066),.014,8)
                w.box(nseat,'shop_shadow',(xx,yy,floor+.004),(.049,.053,.008))
            w.tube(nseat,'shop_steel',(xx,y-depth/2+.065,top-.068),(xx,y+depth/2-.065,top-.068),.012,8)

        # Transform only this passenger support. Lip angle is 8.5/10.8 degrees.
        # Floor mounts stay level; the leg tops reach the inclined seat pan.
        for mat,surf in w.mesh[nseat].items():
            for i in range(begin.get(mat,0),len(surf.p)):
                px,pz,py=surf.p[i];blend=max(0,min(1,(pz-floor-.020)/(.22)))
                surf.p[i]=(px,pz+(raise_by+slope*(px-x))*blend,py)
            # Each polygon was emitted with private vertices and flat normals.
            import math
            for j in range(0,len(surf.i),3):
                ia,ib,ic=surf.i[j:j+3]
                if ia<begin.get(mat,0):continue
                a,b,c=(surf.p[k] for k in (ia,ib,ic))
                u=[b[k]-a[k] for k in range(3)];v=[c[k]-a[k] for k in range(3)]
                n=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
                size=math.sqrt(sum(q*q for q in n));normal=tuple(q/size for q in n)
                for k in (ia,ib,ic):surf.n[k]=normal
    return crowns(w) if with_crowns else w

def finish(path):
    assert path.name in ('e02_s03_street_d.glb','e02_s03_street_v.glb')
    d,raw=unpack(path);names={n['name'] for n in d['nodes']}
    assert {'city_service_wing','city_court_wall_returns','street_cover'}<=names
    if 'city_transit_seats' in names:return
    with TemporaryDirectory() as td:
        tmp=Path(td)/'seats.glb';seat_geometry().emit(tmp);sub,bin_=unpack(tmp)
    raw=bytearray(raw);off=len(raw);raw.extend(bin_)
    ids={k:len(d[k]) for k in ('nodes','meshes','materials','bufferViews','accessors')}
    existing={m['name']:i for i,m in enumerate(d['materials'])}
    remap=[]
    for m in sub['materials']:
        if m['name'] not in existing:
            existing[m['name']]=len(d['materials']);d['materials'].append(m)
        remap.append(existing[m['name']])
    for v in sub['bufferViews']:v['byteOffset']=v.get('byteOffset',0)+off
    for a in sub['accessors']:a['bufferView']+=ids['bufferViews']
    for mesh in sub['meshes']:
        for p in mesh['primitives']:
            p['indices']+=ids['accessors'];p['material']=remap[p['material']]
            p['attributes']={k:i+ids['accessors'] for k,i in p['attributes'].items()}
    assert [n['name'] for n in sub['nodes']]==['city_transit_seats','city_e02_s03_yard_crowns']
    for n in sub['nodes']:n['mesh']+=ids['meshes']
    for k in ('nodes','meshes','bufferViews','accessors'):d[k].extend(sub[k])
    next(n for n in d['nodes'] if n['name']=='street_cover').setdefault('children',[]).append(ids['nodes'])
    d['scenes'][d.get('scene',0)]['nodes'].append(ids['nodes']+1)
    m=d['materials'][existing['e02_leaf_clusters']]
    m['doubleSided']=True;m['alphaMode']='MASK';m['alphaCutoff']=.46
    m['pbrMetallicRoughness']['baseColorTexture']={'index':mapbytes(d,raw,'e02_original_leaf_twigs',leaf_atlas(),'image/png')}
    raw.extend(b'\0'*(-len(raw)%4))
    # Shared neutral licensed module. The placement envelope remains between the
    # service wing and the old district. The actor corridor ends well before it.
    d['scenes'][d.get('scene',0)]['nodes'].append(len(d['nodes']))
    d['nodes'].append({'name':'city_e02_s03_east_house_locator','translation':[24.75,0,-1.30],
        'rotation':[0,0.7071067811865476,0,0.7071067811865476],'scale':[.72,.72,.72]})
    d['buffers'][0]['byteLength']=len(raw);h=align(js(d),b' ')
    path.write_bytes(struct.pack('<5I',0x46546c67,2,28+len(h)+len(raw),len(h),0x4e4f534a)+h+struct.pack('<2I',len(raw),0x004e4942)+raw)

if __name__=='__main__':
    for s in 'dv':finish(ROOT/f'assets/visual/e02_s03_street_{s}.glb')
