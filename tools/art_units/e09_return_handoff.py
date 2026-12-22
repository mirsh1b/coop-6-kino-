"""E09.S06 10–32s: one physical performance per handoff, independently framed seats.

Original press hall and its two working tables remain in place. The incoming
operator uses new equipment rather than the relinquished person's microphone.
A closed floor log, a clamped field list, and a seated dispatch console are
three different operations, all synchronized to existing voice events. No
new scene/cue/choice, grant format, or change to the recorded lines.
"""
from pathlib import Path
from math import cos, sin, radians
from e02_street_reels import ROOT, MODELS, load, write, hand, tr, rig
from e04_balance import bake
from e04_reels import at
from e09_print_set import V, model
from merge_unit import write as merge

D=22
HEROES=('denis','vera')
NAMES=('timur','asya','lida')
VARIANTS={'timur':('DT','VT'),'asya':('DA','VA'),'lida':('DL','VL')}
PAIRS={name:[(seat,variant,7+2*j+6*i) for i,(seat,variant) in enumerate(zip(HEROES,VARIANTS[name]))]
       for j,name in enumerate(NAMES)}
VOICES={'timur':(150,153),'asya':(151,154),'lida':(152,155)}
LEGACY_FIELDS=('p09_exit_lamp','p09_exit_frame','p09_exit_leaf','record_pouch','field_recorder','p09_mic_a','p09_mic_b')
MIC={'denis':(-1.145,.468,.878),'vera':(1.143,.433,.878)}

def fmt(values):return [round(float(x),6) for x in values]
def keys(*rows):return [fmt(row) for row in rows]
def stop(base):return keys((0,*base),(D,*base))
def snap(raw):return raw[-1][1:]
def route_side(seat):return -1 if seat=='denis' else 1
def console(seat,person):
    return (-3.34,2.52,.998,-1) if person=='lida' else (.68*route_side(seat),.665,.877,1)

def prologue(root):
    unit=load(root/'art/units/E09.json')['shots']; rows={}
    for seat,num in zip(HEROES,(1,2)):
        rows[seat]=load(root/unit[f'E09.S06.P{num:02}']['clip'])
    # Principal actors and these permanent material endpoints are identical
    # at all three existing 10s cuts. Camera now cuts to a different station.
    for role,nums in zip(HEROES,((1,3,5),(2,4,6))):
        for num in nums:
            row=load(root/unit[f'E09.S06.P{num:02}']['clip'])
            assert all(row['actors'][w]['root'][-1][1:]==rows[role]['actors'][w]['root'][-1][1:] for w in HEROES+('older','adultb'))
            assert all(sum(abs(a-b) for a,b in zip(snap(row['props'][p]['transform']),snap(rows[role]['props'][p]['transform'])))<.001 for p in LEGACY_FIELDS)
    return rows

def set_table(root,seat,person):
    w=model()
    for label,col,rough,metal in (
        ('webbing','515c53',.91,.01),('salt','afa690',.86,0),('olive','596254',.79,.02),
        ('darkglass','243039',.38,.21),('ink_cold','5b7776',.72,.1),('lampglass','c7ba70',.30,.26),
        ('nickel','989f9a',.43,.44),('scrape','bca78e',.86,0),('barewood','795b48',.87,0)):
        w.mat(label,col,rough,metal)
    b=w.box;t=w.tube;s=route_side(seat)
    # Bounded physical background: old glazed transoms, limewash above
    # a scuffed enamel dado and pipework. The previous base is open south
    # and east, which otherwise produces a featureless sky at eye level.
    wall='handoff_back_wall'
    b(wall,'plaster',(0,-4.20,1.55),(11.76,.18,3.1))
    b(wall,'tile',(0,-4.096,.402),(11.60,.025,.804))
    b(wall,'darkmetal',(0,-4.073,.82),(11.61,.045,.032))
    b(wall,'plaster',(5.79,-.415,1.55),(.19,7.53,3.10))
    b(wall,'tile',(5.685,-.415,.402),(.024,7.48,.804))
    b(wall,'brick',(-5.65,-2.904,1.505),(.27,2.51,3.01))
    for k,cx in enumerate((-4.45,-2.47,-.5,1.60,3.55,5.03)):
        # Glass is tinted by the dry atrium, not a featureless wall shader.
        b(wall,'darkmetal',(cx,-4.079,1.91),(.99,.034,1.31))
        for j in range(3):
            b(wall,('window','ink_cold','window')[j],(cx-.315+.315*j,-4.052,1.945),(.273,.017,1.14))
        b(wall,'nickel',(cx,-4.035,1.94),(1.00,.035,.027))
        b(wall,'oak',(cx,-3.993,1.34),(1.08,.18,.042))
        if k%2==0:
            t(wall,'steel',(cx+.52,-4.027,.03),(cx+.52,-4.027,3.05),.026,9)
            for h in (.28,.95,2.41):
                t(wall,'darkmetal',(cx+.52,-4.027,h),(cx+.52,-4.027,h+.048),.040,9)
    for k,cy in enumerate((-3.31,-.92,1.42)):
        b(wall,'darkmetal',(5.668,cy,1.95),(.039,1.36,1.46))
        for j in range(4):
            b(wall,('window','ink_cold')[j%2],(5.640,cy-.495+j*.33,1.97),(.016,.257,1.29))
        b(wall,'nickel',(5.627,cy,1.84),(.031,1.34,.031))
        b(wall,'oak',(5.558,cy,1.29),(.196,1.45,.042))
    t(wall,'steel',(-5.45,-4.030,2.68),(5.60,-4.030,2.68),.018,9)
    for i in range(9):
        x=-5.24+i*1.29
        b(wall,'darkmetal',(x,-3.999,2.68),(.039,.035,.077))
    # No extra portrait or private document is painted onto this shared layer.
    # The vacated and still-active wired microphones are physically the
    # same size and remain at the exact anchors from all filmed prologues.
    for n in ('p09_mic_a','p09_mic_b'):
        b(n,'ink',(0,0,.022),(.155,.130,.042));b(n,'darkmetal',(0,0,.051),(.150,.123,.021))
        dx=-.02 if n.endswith('a') else .024
        t(n,'rubber',(dx,.042,.059),(dx,.037,.129),.009,10)
        t(n,'rubber',(dx,.037,.129),(dx+.018,-.015,.181),.009,10)
        t(n,'type',(dx+.018,-.015,.181),(dx+.031,-.052,.194),.021,12)
        for k in range(7):b(n,'nickel',(-.062+k*.019,-.041,.062),(.011,.005,.003))
    n='recovery_shelf'
    b(n,'rubber',(2.92,-.30,.981),(.417,.22,.030))
    for x in (2.74,3.10):
        for y in (-.381,-.219):t(n,'nickel',(x,y,.015),(x,y,.967),.011,8)
    n='record_pouch';b(n,'olive',(0,0,0),(.153,.032,.136));b(n,'webbing',(0,-.018,.032),(.151,.009,.057));b(n,'nickel',(0,-.023,.024),(.024,.005,.012))
    for i in range(12):
        x=-.066+i*.012;t(n,'salt',(x,-.021,-.054),(x+.005,-.021,-.054),.0014,6)
    for x in (-.062,.062):t(n,'olive',(x,0,.068),(x,0,.086),.005,8)
    n='field_recorder';b(n,'rubber',(0,0,0),(.064,.037,.113));b(n,'nickel',(0,-.017,.031),(.038,.004,.031));b(n,'darkglass',(.017,-.022,-.031),(.010,.003,.006))
    # Keep physical traces if a wide reverse sees the far workbench.
    n='portable_lamp_dock';b(n,'rubber',(3.72,-.78,1.014),(.213,.20,.030))
    for x in (3.65,3.79):
        for y in (-.84,-.72):t(n,'nickel',(x,y,.015),(x,y,.999),.014,8)
    n='p09_exit_lamp';b(n,'olive',(0,0,0),(.146,.10,.138));b(n,'salt',(0,-.053,.008),(.104,.008,.075));t(n,'type',(-.042,0,.071),(.042,0,.071),.009,8)
    n='p09_exit_frame'
    for x in (-.312,.312):b(n,'darkmetal',(x,0,.407),(.026,.028,.825))
    for z in (.104,.792):b(n,'darkmetal',(0,0,z),(.64,.028,.026))
    b('p09_exit_leaf','paper',(0,0,0),(.197,.128,.004))
    x,y,z,direction=console(seat,person)
    base='handoff_console'
    if person=='lida':
        # A non-field listening post with a second strip for reports;
        # low side flanges leave the actor's face clear in both framing axes.
        b(base,'oak',(x,y-.025,z+.06),(.62,.31,.110));b(base,'darkmetal',(x,y-.04,z+.12),(.59,.27,.030))
        for dx in (-.22,.19):b(base,'darkglass',(x+dx,y-.067,z+.138),(.102,.063,.008))
        for i in range(13):
            b(base,'ink_cold',(x-.226+i*.033,y+.057,z+.137),(.012,.036,.009))
        for i in range(3):
            b(base,'paper',(x+.107+i*.023,y-.16,z+.009),(.194,.089,.009))
        n='dispatch_corner'
        b(n,'ink',(x-.66,2.76,.94),(.062,.96,1.85))
        b(n,'steel',(x-.623,2.76,.89),(.017,.92,.035))
        b(n,'porcelain',(x+.19,3.215,1.46),(.56,.026,.29))
        for i in range(6):
            b(n,'nickel',(x-.024+i*.08,3.197,1.45),(.014,.007,.109))
        n='dispatch_stool'
        b(n,'webbing',(x-.022,2.045,.618),(.36,.35,.078))
        for dx in (-.14,.14):
            for dy in (-.132,.132):t(n,'darkmetal',(x+dx,2.045+dy,.019),(x+dx*.92,2.045+dy*.92,.575),.017,10)
        t(n,'steel',(x-.16,2.166,.315),(x+.16,2.166,.315),.011,8)
    else:
        b(base,'barewood',(x,y,z+.020),(.49,.26,.043));b(base,'rubber',(x,y,z+.044),(.47,.246,.021))
        b(base,'nickel',(x,y+.026,z+.067),(.409,.08,.019))
        for i in range(9):b(base,'ink',(x-.122+i*.026,y+.051,z+.081),(.012,.022,.006))
    button='handoff_button'
    b(button,'darkglass',(0,0,-.013),(.055,.042,.027));b(button,'nickel',(0,0,0),(.049,.036,.009));b(button,'ink_cold',(0,0,.005),(.019,.007,.003))
    n='handoff_tally'
    if person=='timur':
        b(n,'olive',(0,0,0),(.242,.158,.019));b(n,'salt',(0,0,.015),(.222,.146,.006))
        t(n,'webbing',(-.103,-.080,.015),(-.103,.080,.015),.013,8)
        for i in range(8):b(n,'ink',(.012,-.056+i*.015,.019),(.148,.003,.001))
        for i in range(3):b(n,'scrape',(-.039+i*.065,.071,.020),(.016,.038,.007))
        e='handoff_lens'
        b(e,'rubber',(0,0,0),(.091,.090,.061));t(e,'darkglass',(0,-.043,.005),(0,-.060,.005),.025,14)
        b(e,'nickel',(0,-.064,.005),(.032,.004,.024))
    elif person=='asya':
        b(n,'steel',(0,0,0),(.213,.281,.011));b(n,'paper',(0,-.003,.009),(.198,.264,.006))
        t(n,'darkmetal',(-.078,.098,.018),(.078,.098,.018),.009,10)
        b(n,'ochre',(0,.123,.016),(.070,.046,.006))
        for i in range(8):
            b(n,'ink',(.018,-.091+i*.022,.013),(.131,.003,.001))
            b(n,'ink_cold',(-.070,-.091+i*.022,.013),(.012,.009,.001))
        b('handoff_clamp','darkglass',(0,0,0),(.162,.037,.029))
        t('handoff_clamp','nickel',(-.07,0,.018),(.07,0,.018),.007,8)
    else:
        b(n,'paper',(0,0,0),(.172,.096,.008));b(n,'salt',(0,0,.006),(.157,.088,.004))
        for i in range(5):b(n,'ink_cold',(0,-.031+i*.013,.010),(.133,.003,.001))
        n='handoff_fader';b(n,'darkglass',(0,0,0),(.040,.027,.014));b(n,'nickel',(0,0,.009),(.022,.014,.008))
    n='handoff_signal'
    b(n,'lampglass',(0,0,0),(.052,.026,.010))
    e='handoff_receiver'
    rx=-.76*s
    b(e,'darkmetal',(rx,.702,.892),(.24,.124,.050))
    for i in range(5):b(e,'nickel',(rx-.081+i*.023,.66,.924),(.006,.026,.005))
    b(e,'ink',(rx+.065,.686,.920),(.069,.025,.013))
    b('handoff_rx_lamp','ink_cold',(0,0,0),(.039,.017,.007))
    b('handoff_copy','paper',(0,0,0),(.192,.128,.008))
    for i in range(5):b('handoff_copy','ink',(0,-.042+i*.018,.006),(.145,.004,.002))
    path=V+f'e09_return_handoff_{seat[0]}_{person}.glb'
    w.emit(root/path)
    return path

def actor_from(base,path,face,lean,drop):
    prev=lambda k,default:snap(base[k]) if base and k in base else default
    a=rig(path,[(0,*prev('neck',(3,3,0))),*face],
          [(0,*prev('spine',(2,0,0))),*lean],[(0,*prev('drop',(0,))),*drop])
    feet={k:tuple(snap(v)) for k,v in base['feet'].items()} if base and 'feet' in base else None
    bake(a,D,feet)
    if feet:
        for side,v in feet.items():a['feet'][side][0]=[0,*v]
    return a

def prepare(seat,kind,old,clock):
    mate='vera' if seat=='denis' else 'denis';s=route_side(seat);x,y,z,d=console(seat,kind)
    before=old['actors'];cast={}
    outx=-.64*s
    # Existing witness position through the 10s boundary, then along a dry
    # foreground lane. Leave the old operator's mic where it was found.
    if mate=='denis':
        p=[(0,*snap(before[mate]['root'])),(2.5,1.41,-1.185,-99),(5.85,.40,-1.02,-105),
           (8.60,-.60,-.33,169),(11.4,-.78,.017,174),(14.6,-.785,.028,168),(18.1,-.745,.022,173),(22,-.75,.024,174)]
    else:
        p=[(0,*snap(before[mate]['root'])),(2.1,2.56,.225,-84),(5.6,1.48,.065,-96),
           (8.5,.87,-.110,172),(11.0,.76,.01,-175),(14.4,.745,.021,-168),(17.65,.767,.029,-172),(22,.75,.029,-175)]
    cast[mate]=actor_from(before[mate],p,
      [(3.1,-1,8*s,-1),(7.7,7,-8*s,0),(11.55,9,10*s,1),(14.6,3,15*s,0),(18.2,13,-8*s,1),(22,7,5*s,0)],
      [(3.8,4,0,0),(8.2,7,-1,0),(13,6,0,1),(18.3,9,-2*s,0),(22,3,0,0)],
      [(6.55,-.024),(10.75,-.035),(13.6,-.022),(18.2,-.057),(22,-.030)])
    if kind=='timur':
        # Entry from separate shelter aisle, own bodycam visible as an object
        # rather than repurposing the former camera. He retrieves his floor log.
        src=None
        p=[(0,-2.62 if s<0 else 4.65,-2.75,105 if s<0 else -102),
           (2.65,-2.54 if s<0 else 4.55,-2.68,105 if s<0 else -102),
           (4.7,-2.12 if s<0 else 3.47,-2.31,129 if s<0 else -65),
           (7.65,x-.10*s,-1.07,174),(10.2,x-.08*s,.027,178),(12.2,x,.057,174),
           (16.7,x+.01*s,.058,170),(20.2,x-.02*s,.034,178),(22,x-.025*s,.045,177)]
        cast[kind]=actor_from(src,p,
          [(3.7,3,-8*s,0),(7.7,12,6*s,1),(10.2,15,-9*s,-1),(11.62,3,-5*s,-1),
           (14.2,2,6*s,1),(16.65,6,3*s,0),(18.4,15,-8*s,0),(22,4,4*s,0)],
          [(4.5,7,0,0),(8.7,11,0,1),(11.2,5,-2*s,0),(17.1,5,0,0),(20.6,8,2*s,0),(22,3,0,0)],
          [(6.9,-.03),(10.2,-.048),(16.9,-.033),(19.9,-.063),(22,-.02)])
    elif kind=='asya':
        # Starts at her original shelf, does not teleport from it into the
        # controller's slot or touch the other person's recorder.
        src=before[kind];p=[(0,*snap(src['root'])),(2.65,2.76,-.55,128),(4.55,2.31,-.92,-117),
           (6.45,1.16,-1.30,-94),(8.45,x-.08*s,-.94,174),(10.28,x-.015*s,.025,171),
           (12.45,x-.030*s,.043,176),(15.2,x-.010*s,.044,179),(18.3,x-.055*s,.041,-179),(22,x-.047*s,.043,177)]
        cast[kind]=actor_from(src,p,
          [(2.6,13,-8*s,2),(5.7,6,9*s,0),(9.2,11,-7*s,1),(11.64,3,10*s,-1),
           (13.73,2,7*s,0),(16.7,11,-12*s,2),(18.3,9,-6*s,0),(22,4,0,0)],
          [(4.8,5,-2*s,1),(9.4,10,0,0),(11.65,4,2*s,0),(17.4,8,-2*s,2),(22,4,0,0)],
          [(6,-.019),(10.5,-.05),(14.9,-.023),(17.7,-.064),(22,-.03)])
    else:
        # Distinct seated dispatch work: input fader and case copy. Lida is
        # the same performer as the preceding radio voice, not another field officer.
        src=before[kind];p=[(0,*snap(src['root'])),(2.4,.11,1.244,96),(5.0,-.85,1.47,120),
           (7.5,-2.01,1.83,98),(9.5,-3.04,1.989,116),(10.72,x-.015,2.048,174),
           (13.25,x-.019,2.048,174),(16.1,x-.001,2.056,172),(19.1,x-.006,2.049,175),(22,x-.006,2.048,174)]
        cast[kind]=actor_from(src,p,
          [(2.6,3,8,-1),(5.9,6,-5,2),(8.2,1,-9,-1),(10.92,12,6,0),(12.25,4,10,1),
           (15.8,3,8,-1),(17.5,10,-8,-1),(19.6,11,6,2),(22,6,8,1)],
          [(3.1,4,0,1),(7.4,7,1,1),(10.85,13,-1,0),(13.65,7,1,0),(18.8,13,-2,1),(22,8,0,0)],
          [(8.5,-.018),(9.2,-.065),(10.18,-.21),(11.17,-.274),(13.45,-.272),(17.3,-.273),(22,-.275)])
    for name in ('older','adultb'):
        src=before[name];vx,vy,a0=snap(src['root']);p=[(0,vx,vy,a0),(3.25,vx+.07,vy+.08,119),(6.1,vx+.26,vy+.48,134),
           (10.4,vx+.62,vy+.82,144),(15.65,vx+.64,vy+.83,132),(22,vx+.67,vy+.87,130)]
        cast[name]=actor_from(src,p,[(3,9,-5,0),(7,3,8,1),(12,4,5,0),(19,7,-6,0),(22,5,-4,0)],
                              [(5,4,0,0),(13,5,1,0),(22,4,0,0)],[(9,-.018),(22,-.022)])
    # No opaque clip may contain either fallen controller, even as a hidden
    # actor. No current path or grant contains the older private recording.
    props={k:{'transform':stop(snap(old['props'][k]['transform']))} for k in LEGACY_FIELDS}
    note='handoff_tally';pz=z+.132 if kind=='lida' else z+.013
    xshift=-.146 if kind=='lida' else -.132*s
    tx,ty=x+xshift,y+(.014 if kind=='lida' else -.154)
    p0=(tx,ty,pz)
    onset=clock['at']; switch_end=onset+clock['file']; words_in=onset+clock['start'];words_out=onset+clock['end']
    # Under the first PTT the other seat retains its own space. The second
    # transmission drives a physical button, not unrelated generic animation.
    btn=(x+(.132 if kind=='lida' else .139*s),y-(.098 if kind=='lida' else .155),z+(.147 if kind=='lida' else .097))
    press=[(0,0),(onset-.52,0),(onset,1),(switch_end-.11,1),(switch_end+.22,0),(D,0)]
    voice_weight=[(0,0),(onset-.82,0),(onset-.03,1),(switch_end-.09,1),(switch_end+.62,0),(D,0)]
    first=(words_in+max(.7,(words_out-words_in)*.28))
    if kind=='timur':
        path=[(0,*p0,0,0,-8),(10.15,*p0,0,0,-8),(10.39,x-.183*s,y-.313,1.081,-17,0,-9),
              (10.66,x-.205*s,y-.299,1.144,-32,0,-9),(13.7,x-.208*s,y-.282,1.168,-34,0,-9),
              (16.62,x-.189*s,y-.335,1.072,-29,0,-9),(18.20,*p0,0,0,-7),(D,*p0,0,0,-7)]
        lift=[(0,0),(9.79,0),(10.15,1),(18.20,1),(19.01,0),(D,0)]
    elif kind=='asya':
        path=[(0,*p0,0,0,4),(10.19,*p0,0,0,4),(10.58,x-.182*s,y-.286,1.08,-38,0,4),
              (12.45,x-.197*s,y-.293,1.177,-55,0,3),(15.0,x-.183*s,y-.276,1.196,-48,0,3),
              (17.05,x-.178*s,y-.303,1.081,-43,0,3),(18.93,*p0,0,0,4),(D,*p0,0,0,4)]
        lift=[(0,0),(9.83,0),(10.19,1),(18.93,1),(19.45,0),(D,0)]
    else:
        path=[(0,*p0,0,0,4),(10.61,*p0,0,0,4),(11.15,tx+.06,ty-.105,pz,-2,0,3),
              (first,tx+.032,ty-.12,pz,-3,0,2),(21.0,tx+.032,ty-.12,pz,-3,0,2),(D,tx+.032,ty-.12,pz,-3,0,2)]
        lift=[(0,0),(10.35,0),(10.61,1),(11.4,1),(11.76,0),(D,0)]
    ts=sorted({i/7 for i in range(D*7+1)}|{p[0] for p in path+lift+press+voice_weight})
    assert len(ts)<=192
    transforms=[];holding=[];buttons=[];tapping=[]
    for t in ts:
        u,v,w,rx,ry,rz=at(path,t);gx,gy=.091*s,-.020
        ang=radians(rz); val=at(lift,t)[0]
        transforms.append((t,u,v,w,rx,ry,rz));holding.append((t,u+gx*cos(ang)-gy*sin(ang),v+gx*sin(ang)+gy*cos(ang),w+.014,val))
        q=at(press,t)[0]; h=at(voice_weight,t)[0]; bx,by,bz=btn
        buttons.append((t,bx,by,bz-.012*q,0,0,0));tapping.append((t,bx+s*.015,by-.008,bz+.012-.012*q,h))
    props[note]=tr(*keys(*transforms)); props['handoff_button']=tr(*keys(*buttons))
    # Cut the exchange on the power indicator and keep the visual speaking
    # interval separate from carrier noise. No guessed duration is introduced.
    props['handoff_signal']={**tr((0,btn[0]-s*.061,btn[1]+.021,btn[2]+.006),(D,btn[0]-s*.061,btn[1]+.021,btn[2]+.006)),
                             'visible':keys((0,0),(onset-.01,0),(onset+.03,1),(switch_end-.01,1),(switch_end+.04,0),(D,0))}
    props['handoff_rx_lamp']={**tr((0,-.76*s+.067,.69,.932),(D,-.76*s+.067,.69,.932)),
                             'visible':keys((0,1),(clock['commonEnd']-.04,1),(clock['commonEnd']+.10,0),(D,0))}
    # Stage a true two-handed distinction: the copy never follows a ghost.
    right='r' if kind=='lida' or s>0 else 'l';left='l' if right=='r' else 'r'
    hand(cast[kind],left,keys(*holding),keys(*[(r[0],r[4]*(.52 if kind=='asya' else .42)) for r in holding]));cast[kind]['hands'][left]['pad']='palm_locked'
    hand(cast[kind],right,keys(*tapping),keys((0,0),(onset,.16),(switch_end,.15),(D,0)));cast[kind]['hands'][right]['pad']='palm_locked'
    if kind=='timur':
        # The camera is already clipped to the new operator's harness. In the
        # game it is only a casing; it does not mint a camera capability.
        props['handoff_lens']={'worn':{'actor':'timur','bone':'upperarm_l','offset':[.062,.089,.001],'rotation':[12,90,0]}}
    elif kind=='asya':
        # The metal bracket opens with the top of the list and comes to rest
        # with it, never animates through the former controller's equipment.
        props['handoff_clamp']=tr(*keys(*[(t,px,py+.104*cos(radians(r)),pz+.014+.104*sin(radians(r)),r,j,k) for t,px,py,pz,r,j,k in transforms]))
    else:
        # A real groove guides the horizontal fader before the separate talk switch.
        f=[(0,0),(10.61,0),(11.05,.07),(D,.07)]
        props['handoff_fader']=tr(*keys(*[(t,x-.072+at(f,t)[0],y-.018,z+.151,0,0,0) for t in sorted({p[0] for p in f})]))
    lx,ly,lz=outx,.478,.885
    slide=[(0,lx,ly,lz,0,0,2),(16.2,lx,ly,lz,0,0,2),
           (17.35,lx-s*.06,ly-.040,lz,0,0,0),(18.96,lx-s*.11,ly-.068,lz,0,0,0),(D,lx-s*.11,ly-.068,lz,0,0,0)]
    props['handoff_copy']=tr(*keys(*slide))
    contact=[]
    for t in sorted({i/8 for i in range(D*8+1)}|{16.2,18.96,19.5}):
        x0,y0,z0,*_=at(slide,t);w=at([(0,0),(15.68,0),(16.19,1),(18.96,1),(19.5,0),(D,0)],t)[0]
        contact.append((t,x0+s*.05,y0-.012,z0+.014,w))
    hand(cast[mate],'l' if s<0 else 'r',keys(*contact),keys(*[(r[0],r[4]*.28) for r in contact]))
    case=cast[mate]['hands']['l' if s<0 else 'r'];case['pad']='palm_locked'
    return cast,props

def cameras(seat,kind,cast,props):
    s=route_side(seat);mate='vera' if s<0 else 'denis';x,y,z,_=console(seat,kind)
    if kind=='lida':
        # The dispatch angle begins at the shared wall, then settles clear of
        # the furniture on the reverse. The partner never sees confidential text.
        first=[(0,-1.05,2.63,1.63,.19,1.25,1.45,38),(2.70,-1.55,2.39,1.57,-.09,1.29,1.46,38),
               (5.0,-1.72,2.94,1.57,-1.05,1.58,1.37,36),(7.65,-2.71,2.76,1.55,-2.19,1.94,1.39,39),
               (10.28,-2.47,2.86,1.47,-3.26,2.215,1.17,33),(12.04,-2.57,3.04,1.46,-3.34,2.20,1.18,34),
               (16.7,-2.63,3.09,1.42,-3.34,2.213,1.174,32),(19.15,-2.64,3.13,1.42,-3.35,2.252,1.147,34),
               (22,-2.68,3.12,1.45,-3.34,2.22,1.19,32)]
    else:
        start=cast[kind]['root'][0];p2=at(cast[kind]['root'],3);p3=at(cast[kind]['root'],6.4)
        setup_time=9.6 if kind=='timur' else 10.1
        ex,ey=(start[1]-.75*s,start[2]+1.49) if kind=='timur' else (start[1]+.81,start[2]-.82)
        first=[(0,ex,ey,1.61,start[1],start[2],1.34,38),
               (3,p2[0]-.80*s,p2[1]+1.28,1.57,p2[0],p2[1],1.33,44),
               (6.4,p3[0]-.91*s,p3[1]+1.06,1.54,p3[0],p3[1],1.38,45),
               (setup_time,x-.85*s,1.51,1.62,x-.02*s,.192,1.22,35),
               (11.54,x-.75*s,1.55,1.57,x-.028*s,.209,1.24,34),
               (15.15,x-.77*s,1.51,1.58,x-.031*s,.222,1.26,34),
               (17.82,x-.84*s,1.49,1.54,x-.063*s,.236,1.203,34),
               (20.36,x-.85*s,1.52,1.53,x-.040*s,.214,1.23,35),
               (22,x-.84*s,1.53,1.58,x-.043*s,.184,1.265,36)]
    # An opposing fixed geography: observe the survivor, the parked
    # microphone, and the receiving lamp rather than duplicating the speaker.
    x0,y0,_=cast[mate]['root'][0][1:]
    mx,my,_=at(cast[mate]['root'],5.7);dx=-.72*s
    second=[(0,x0+(1.01 if kind=='asya' and s<0 else -.53*s),y0-(.22 if kind=='asya' and s<0 else 1.40),1.59,x0,y0,1.43,36),
            (3.1,x0+(.72 if kind=='asya' and s<0 else -.51*s),y0+(.18 if kind=='asya' and s<0 else -1.39),1.60,x0-.12,y0,1.435,36),
            (5.70,mx+(.72 if kind=='asya' and s<0 else .10*s),my-(.74 if kind=='asya' and s<0 else 1.43),1.59,mx,my,1.42,38),
            (8.9,dx-.90*s,-.88,1.59,dx,.094,1.27,36),
            (11.56,dx-.94*s,1.55,1.54,dx,.335,1.202,32),
            (15.40,dx-.93*s,1.57,1.52,dx,.316,1.202,32),
            (18.12,dx-.90*s,1.57,1.53,dx,.323,1.190,31),
            (20.65,dx-.95*s,1.57,1.56,dx,.313,1.201,32),
            (22,dx-.96*s,1.52,1.56,dx,.270,1.243,33)]
    return dict(zip((seat,mate),(keys(*first),keys(*second))))

def source_clock(catalogue,seat,kind):
    line=VOICES[kind][HEROES.index(seat)];spoken=catalogue[f'E09.L{line}']
    assert spoken['speaker']==kind and spoken['bus']=='radio'
    full=spoken['durationMs'];a=spoken.get('speechStartMs',0);b=spoken.get('speechEndMs',full)
    assert 0<=a<b<=full and 11500+full<=D*1000
    announcement=catalogue['E09.L144' if seat=='denis' else 'E09.L145']
    return dict(at=11.5,file=full/1000,start=a/1000,end=b/1000,commonEnd=announcement['durationMs']/1000)

def create(root=ROOT, kinds=NAMES):
    root=Path(root);data={};beg=prologue(root);speech=load(root/'audio/catalog.json')
    for kind in kinds:
        for seat,variant,num in PAIRS[kind]:
            setpath=set_table(root,seat,kind)
            a,p=prepare(seat,kind,beg[seat],source_clock(speech,seat,kind))
            camera=cameras(seat,kind,a,p)
            for view,shot in zip(HEROES,(num,num+1)):
                k=f'E09.S06.P{shot:02}'
                fn=V+f'clips/e09_return_handoff_{shot:02}.json'
                props=p if view==seat else {**p,'handoff_signal':{**p['handoff_signal'],'visible':keys((0,0),(D,0))}}
                write(root/fn,dict(version=1,clock='shot',baked=True,duration=D,camera=camera[view],actors=a,props=props))
                rows=[]
                for person in a:
                    g={'role':person,'model':V+MODELS[person]+'.glb'}
                    if person in HEROES+NAMES:g['when']={'eq':['state.'+person,'healthy']}
                    rows.append(g)
                data[k]=dict(set='print_canopy',setup='measured',model=V+'e09_printworks.glb',
                             dressing={'model':setpath},cast=rows,clip=fn,variantOnly=True,performances={variant:{}})
    # Merge only these legal shots. The main integration worker has the other
    # E09 artists in parallel; never overwrite any other E09 unit row.
    return merge(root,'E09',{'schema':1,'shots':data},data,replace=True)

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=ROOT)
    parser.add_argument('--successor',choices=NAMES,action='append')
    options=parser.parse_args()
    create(options.root,options.successor or NAMES)
