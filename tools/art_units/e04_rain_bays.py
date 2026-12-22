"""Street-level details for the six E04.S01 cameras; dimensions in metres.
The shop bays stop at neutral, original objects; no role-specific text/items.
Reuse licenced CC0 material maps already embedded in the current game. No network.
"""
from pathlib import Path
import math,struct,json
from e03_court_model import ROOT,align,js

CENTRES=(-7.35,-2.12,.92)
FACADE='e04_rain_shop_front'
def add(m):
    for name,color,rough,metal in [
        ('rain_lime','c8c0aa',.92,0),('rain_dado','8d8a76',.89,0),
        ('rain_clinker','a58364',.84,0),('rain_reveal','9c978a',.91,0),
        ('rain_prof','5c6e69',.48,.47),('rain_zinc','919b91',.57,.62),
        ('rain_walnut','8b7055',.82,0),('rain_back','939889',.83,0),
        ('rain_dish','b0ad91',.71,.12),('rain_deep','505b58',.88,0),
        ('rain_gasket','394341',.9,0),('clear_glass','bbc7c0',.18,.06),
        ('rain_aggregate','b2b6af',.78,.015),('rain_water','8d9c9b',.21,.06),
        ('rain_paver','bbb3a0',.87,0),('rain_granite','9da699',.73,0)]:
        m.mat(name,color,rough,metal)
    def box(node,mat,x,y,z,w,d,h): m.box(node,mat,(x,y,z),(w,d,h))
    # Replace the two original blind wall runs, not the door leaf, jamb, light or letters.
    lo,hi=.415,1.855
    for a,b,holes in [(-8.295,-4.665,[CENTRES[0]]),(-3.605,1.645,list(CENTRES[1:]))]:
        cur=a
        for c in holes:
            j,k=c-.616,c+.616
            if j>cur:box(FACADE,'rain_lime',(j+cur)/2,3.57,1.61,j-cur,.15,3.22)
            box(FACADE,'rain_dado',c,3.57,lo/2,k-j,.15,lo)
            box(FACADE,'rain_lime',c,3.57,(hi+3.22)/2,k-j,.15,3.22-hi);cur=k
        if b>cur:box(FACADE,'rain_lime',(b+cur)/2,3.57,1.61,b-cur,.15,3.22)
        # Masonry splash row does not cross the original doorway.
        for row in range(3):
            cuts=[a]+[a+.19*(row%2)+i*.388 for i in range(1,60) if a+.19*(row%2)+i*.388 < b-.12]+[b]
            for i,(l,r) in enumerate(zip(cuts,cuts[1:])):
                box(FACADE,'rain_clinker' if (row+i)%6==0 else 'rain_dado',(l+r)/2,3.484,.075+row*.118,r-l-.006,.023,.108)
    box(FACADE,'rain_lime',-4.14,3.57,2.695,1.04,.15,1.05)
    # No change to existing door swing. Residential-scale sashes with protected
    # reveals and deep display niches; shelves are blanks (not game disclosures).
    for i,c in enumerate(CENTRES):
        n='e04_shop_display_'+str(i); depth=(1.03,1.25,1.76)[i]; yy=3.64+depth
        for s in (-1,1):
            box(n,'rain_reveal',c+s*.601,3.685,1.135,.031,.40,1.44)
            box(n,'rain_prof',c+s*.573,3.739,1.136,.055,.103,1.396)
            box(n,'rain_gasket',c+s*.542,3.704,1.136,.012,.048,1.335)
            box(n,'rain_back',c+s*.641,3.64+depth*.5,1.13,.052,depth,1.48)
        for z in (.448,1.353,1.823):box(n,'rain_prof',c,3.735,z,1.165,.096,.049)
        box(n,'rain_prof',c+(.13 if i==1 else -.07),3.727,1.135,.044,.086,1.34)
        box(n,'rain_zinc',c,3.551,.423,1.295,.428,.035)
        box(n,'rain_reveal',c,3.712,1.847,1.21,.477,.039)
        box(n,'rain_reveal',c,3.64+depth/2,.397,1.32,depth,.07)
        box(n,'rain_deep',c,3.64+depth/2,1.899,1.32,depth,.063)
        box(n,'rain_back',c,yy,1.14,1.33,.085,1.50)
        # One saturated painted backing would read flat. Full-depth, offset shelves
        # and a louvred interior shutter give measurable parallax across the move.
        if i==0:
            for k in range(10): box(n,'rain_walnut',c,yy-.102,.53+k*.121,1.18,.090,.061)
        else:
            for h in (.673,1.018,1.461):
                box(n,'rain_walnut',c+.018,yy-.26,h,1.13,.42,.032)
                for sx in (-.39,.38):box(n,'rain_zinc',c+sx,yy-.207,h-.028,.027,.29,.042)
            for k in range(9 if i==2 else 6):
                shelf=(.695,1.04,1.484)[k%3]; x=c-.402+.171*(k%5)
                height=.15+.036*((k*3+i)%4)
                box(n,'rain_dish' if (k+i)%3 else 'rain_clinker',x,yy-.28-.04*(k%2),shelf+height/2,.089+.013*(k%3),.119,height)
        # A true transparent pane, not a cutout painted on the stock blind wall.
        ps=[(c-.54,3.727,.478),(c+.54,3.727,.478),(c+.54,3.727,1.793),(c-.54,3.727,1.793)]
        m.quad('e04_shop_glazing','clear_glass',*ps)
    # Gutter and telescoping bracket with plausible cast profiles and wall fixings.
    for a,b in [(-8.28,-4.71),(-3.55,1.68)]:
        box(FACADE,'rain_zinc',(a+b)/2,3.452,3.13,b-a,.109,.081)
    for x in (-7.99,1.539):
        n='e04_shop_drainage';T=m.tube
        for p,q in [((x,3.445,3.15),(x,3.38,2.99)),((x,3.38,2.99),(x,3.364,.44)),((x,3.364,.44),(x,3.252,.32)),((x,3.252,.32),(x,3.249,.14))]:T(n,'rain_zinc',p,q,.032,11)
        for z in (.59,1.81,2.73):
            box(n,'rain_prof',x,3.395,z,.096,.112,.021)
    # Real free-standing street depth, with variable bays rather than stamped windows.
    n='e04_rain_arcade'
    # Across the street's side opening at x 1.7..5.5, behind pedestrians.
    for x in (2.20,4.78,7.36):
        box(n,'rain_lime',x,10.10,1.702,.214,.345,3.40)
        box(n,'rain_dado',x,10.044,.23,.287,.432,.46)
    box(n,'rain_reveal',4.78,10.13,3.35,5.51,.49,.29)
    box(n,'rain_deep',4.78,11.44,3.48,5.51,2.83,.15)
    for side in (2.14,7.42):box(n,'rain_lime',side,11.42,1.69,.13,2.59,3.38)
    box(n,'rain_walnut',4.78,12.70,1.68,5.40,.11,3.36)
    for x in (2.84,3.58,4.32,5.17,5.91,6.65):
        box(n,'rain_prof',x,12.55,1.70,.049,.16,2.72)
    for z in (.31,1.98,3.03):
        box(n,'rain_zinc',4.77,12.54,z,5.12,.18,.044)
    # Shallow samples mounted as part of the curb; also donate the actual maps
    # to the matching old ground and small puddles without overlapping geometry.
    for k,(mat,size) in enumerate([('rain_aggregate',.17),('rain_water',.12),('rain_paver',.1),('rain_granite',.09)]):
        box('e04_rain_survey_surfaces',mat,6.9+k*.24,10.60,.013,size,.13,.024)
    # Actual role-granted receiver: all details are authored in its LOCAL metres,
    # then parented underneath that same granted/moving object, never at world zero.
    for name,color,rough,metal in [('cab_radio_skin','3d484b',.64,.045),('cab_keypad','566164',.68,.03),('cab_radio_screen','253a3f',.27,.14),('cab_radio_rim','828883',.48,.57),('cab_seat_weave','a7b0aa',.95,.01),('cab_dash_grain','424c4d',.88,.02)]:
        m.mat(name,color,rough,metal)
    n='e04_receiver_relief'
    def ring(z,w,d,rad):
        return [(sx*(w-rad)+rad*math.cos(ang),sy*(d-rad)+rad*math.sin(ang),z)
                for sx,sy,a in [(1,1,0),(-1,1,math.pi/2),(-1,-1,math.pi),(1,-1,3*math.pi/2)]
                for ang in [a+j*math.pi/12 for j in range(7)]]
    rr=[ring(z,w,d,r)for z,w,d,r in [(-.0825,.025,.018,.006),(-.079,.0294,.0225,.0075),(-.074,.030,.0235,.008),(.074,.030,.0235,.008),(.0798,.029,.0227,.007),(.0825,.024,.018,.006)]]
    m.mesh[n]['cab_radio_skin'].face(rr[-1]);m.mesh[n]['cab_radio_skin'].face(rr[0][::-1])
    for low,high in zip(rr,rr[1:]):
        for i in range(len(low)):j=(i+1)%len(low);m.quad(n,'cab_radio_skin',low[i],low[j],high[j],high[i])
    # Rear battery door: a visible perimeter, tactile ribs with open ends, tiny
    # countersunk heads and worn edges. Surface never expands the grip >1.6mm.
    box(n,'cab_keypad',0,.0237,-.015,.043,.0011,.090)
    for x in (-.0217,.0217):box(n,'cab_radio_skin',x,.0244,-.014,.0013,.0009,.092)
    for z in (-.0599,.0313):box(n,'cab_radio_skin',0,.0244,z,.044,.0009,.0011)
    for j in range(7):
        z=.036+j*.0041
        box(n,'cab_keypad',0,.0240,z,.037-abs(j-3)*.002,.0016,.0023)
        box(n,'cab_radio_rim',0,.02483,z+.00075,.032-abs(j-3)*.002,.00027,.00025)
    for x in (-.0185,.0185):
        for z in (-.068,.068):
            m.tube(n,'cab_radio_rim',(x,.02349,z),(x,.02408,z),.00155,8)
            box(n,'cab_radio_skin',x,.02413,z,.0018,.00019,.00038)
    # Front earpiece sits inside the original faceplate volume.
    for j in range(5):box(n,'cab_radio_rim',0,-.0291,.043+.0048*j,.031-abs(j-2)*.0019,.00045,.0011)
    box(n,'cab_radio_screen',0,-.0290,.009,.038,.0009,.027)
    for row in range(3):
        for col in range(3):box(n,'cab_keypad',(col-1)*.0125,-.0290,-.015-row*.008,.0092,.00093,.0056)
    # Donors are existing curb stones in the arcade under the sill. Their image
    # maps are subsequently used by the original moving car on this scene alone.
    box('e04_rain_survey_surfaces','cab_seat_weave',7.0,10.72,.016,.06,.06,.031)
    box('e04_rain_survey_surfaces','cab_dash_grain',7.1,10.72,.016,.06,.06,.031)
    for node,surfs in m.mesh.items():
        if not (node.startswith('e04_shop') or node.startswith('e04_rain')):continue
        for material,surf in surfs.items():
            ratio=1.8 if material in ('rain_lime','rain_back','rain_reveal','rain_dado') else 3.
            surf.uv=[(u/(.83*ratio),v/(.83*ratio)) for u,v in surf.uv]

def pack(path,root=ROOT):
    def unpack(p):
        r=p.read_bytes();n=struct.unpack_from('<I',r,12)[0];return json.loads(r[20:20+n]),r[28+n:]
    source,sraw=unpack(root/'assets/visual/e02_s03_street_d.glb')
    doc,raw=unpack(path);raw=bytearray(raw)
    keys={'asphalt_02_damp_albedo','asphalt_02_aggregate_normal','asphalt_02_damp_roughness','yard_plaster-albedo','yard_painted_plaster_wall-normal','yard_painted_plaster_wall-rough'}
    indices={}
    for im in source['images']:
        n=im['name']
        if n not in keys:continue
        v=source['bufferViews'][im['bufferView']];o=v.get('byteOffset',0);data=sraw[o:o+v['byteLength']]
        raw.extend(bytes(-len(raw)%4));k=len(raw);raw.extend(data)
        doc['bufferViews'].append({'buffer':0,'byteOffset':k,'byteLength':len(data)})
        doc['images'].append({'name':n,'mimeType':im['mimeType'],'bufferView':len(doc['bufferViews'])-1});idx=len(doc['textures']);doc['textures'].append({'source':len(doc['images'])-1});indices[n]=idx
    if set(indices)!=keys:raise ValueError('Missing CC0 shipped surface map')
    # Original textile study: crossing cotton warp/weft with a restrained herringbone
    # in the yarn. Periodic height-derived normals align with the individual threads.
    from io import BytesIO
    from PIL import Image
    from random import Random
    seed=Random(520401);N=192;cols=[[],[],[]]
    for y in range(N):
        for x in range(N):
            phase=1 if (x//24)%2 else -1
            weave=math.cos(2*math.pi*(x+phase*(y//5))/9)*.58+math.cos(2*math.pi*y/5)*.42
            relief=math.sin(2*math.pi*(x+phase*(y//5))/9)
            yarn=(8 if (x//12+(y//9)*phase)%5==0 else 0)+weave*15+seed.uniform(-3.2,3.2)
            cols[0].append(tuple(max(0,min(255,round(i+yarn)))for i in [153,158,150]))
            cols[1].append((round(127+42*relief),round(127+25*math.sin(2*math.pi*y/5)),247))
            cols[2].append((255,round(181+10*weave),0))
    cabin=[]
    for imname,array in zip(('e04_original_twill_color','e04_original_twill_normal','e04_original_twill_roughness'),cols):
        im=Image.new('RGB',(N,N));im.putdata(array);buf=BytesIO();im.save(buf,'JPEG',quality=84,optimize=True,subsampling=0);data=buf.getvalue()
        raw.extend(bytes(-len(raw)%4));o=len(raw);raw.extend(data);doc['bufferViews'].append({'buffer':0,'byteOffset':o,'byteLength':len(data)})
        doc['images'].append({'name':imname,'mimeType':'image/jpeg','bufferView':len(doc['bufferViews'])-1});cabin.append(len(doc['textures']));doc['textures'].append({'source':len(doc['images'])-1})
    for m in doc['materials']:
        n=m['name'];p=m['pbrMetallicRoughness']
        if n in ('cab_seat_weave','cab_dash_grain'):
            p['baseColorTexture']={'index':cabin[0]};p['metallicRoughnessTexture']={'index':cabin[2]}
            m['normalTexture']={'index':cabin[1],'scale':.69 if n=='cab_seat_weave' else .23}
        if n=='clear_glass':p['baseColorFactor'][3]=.13;m.update(alphaMode='BLEND',doubleSided=True)
        road=n in ('rain_aggregate','rain_water','rain_granite','rain_paver','road')
        if not road and n not in ('rain_reveal','rain_clinker','rain_lime','rain_dado','rain_back','cement','street_brick'):continue
        # Preserve distinctive original brick courses on distant blocks, enrich only their relief.
        if n!='street_brick':p['baseColorTexture']={'index':indices['asphalt_02_damp_albedo' if road else 'yard_plaster-albedo']}
        p['metallicRoughnessTexture']={'index':indices['asphalt_02_damp_roughness' if road else 'yard_painted_plaster_wall-rough']}
        m['normalTexture']={'index':indices['asphalt_02_aggregate_normal' if road else 'yard_painted_plaster_wall-normal'],'scale':.095 if n=='rain_water' else .61 if road else .51}
    raw.extend(bytes(-len(raw)%4));doc['buffers'][0]['byteLength']=len(raw);h=align(js(doc),b' ')
    path.write_bytes(struct.pack('<5I',0x46546c67,2,28+len(h)+len(raw),len(h),0x4e4f534a)+h+struct.pack('<2I',len(raw),0x004e4942)+raw)

def block_with_reveals(m,node,x,y,w,d,h,finish,k):
    """Two outward elevations, actual inset bays rather than panes on a closed box.
    Three nearest background blocks only. South/east share one roof and real rear.
    """
    B=m.box;Q=lambda mat,a,b,c,e:m.quad(node,mat,a,b,c,e)
    x0,x1,y0,y1=x-w/2,x+w/2,y-d/2,y+d/2
    B(node,finish,(x0+.10,y,h/2),(.20,d,h));B(node,finish,(x,y1-.10,h/2),(w,.20,h))
    B(node,'tar',(x,y,h+.12),(w+.26,d+.25,.25))
    B(node,'metal',(x+w*.21,y+d*.16,h+.51),(w*.24,d*.26,.78))
    B(node,'joint',(x,y,.39),(w+.11,d+.12,.78))
    levels=max(2,int(h/2.57))
    for side,span in ((0,w),(1,d)):
        # Outward normal from the combined front/east elevation. Positive inset
        # means into the building: west on its east face, north on its south face.
        def xyz(u,z,dep=0):
            return (x0+u,y0+dep,z) if side==0 else (x1-dep,y0+u,z)
        def panel(material,u0,u1,z0,z1,dep=0):
            if u1>u0 and z1>z0:Q(material,xyz(u0,z0,dep),xyz(u1,z0,dep),xyz(u1,z1,dep),xyz(u0,z1,dep))
        cols=max(2,int(span/2.70));step=span/cols;prev=0
        for f in range(levels):
            a=1.34+2.48*f-.56;b=a+1.13
            panel(finish,0,span,prev,a);prev=b
            cuts=[(step*(i+.5)-.57,step*(i+.5)+.57)for i in range(cols)];last=0
            for i,(l,r) in enumerate(cuts):
                panel(finish,last,l,a,b);last=r
                depth=.41+(.34 if (i+k+f)%3==0 else .03*(f%2))
                # Quad order preserves inward-facing reveals, back and dark sill.
                Q('joint',xyz(l,a),xyz(l,a,depth),xyz(l,b,depth),xyz(l,b))
                Q('joint',xyz(r,b),xyz(r,b,depth),xyz(r,a,depth),xyz(r,a))
                Q('tar',xyz(l,b),xyz(l,b,depth),xyz(r,b,depth),xyz(r,b))
                Q('metal',xyz(l,a),xyz(r,a),xyz(r,a,depth),xyz(l,a,depth))
                panel('warm_glass' if (f+2*i+k)%5==0 else 'deep_glass',l,r,a,b,depth)
                # Recessed transom, surface not an emissive rectangular sheet.
                panel('metal',l,r,a+.77,a+.808,depth-.075)
                if (f+i+k)%3==0:panel('metal',(l+r)/2-.023,(l+r)/2+.023,a,b,depth-.071)
            panel(finish,last,span,a,b)
        panel(finish,0,span,prev,h)
    # Rain pipes and physical plinth at the conspicuous corner.
    for z in (.9,3.8,h-.72):B(node,'metal',(x1+.061,y0+.20,z),(.124,.107,.04))
    m.tube(node,'metal',(x1+.077,y0+.20,.38),(x1+.077,y0+.20,h-.18),.044,8)
