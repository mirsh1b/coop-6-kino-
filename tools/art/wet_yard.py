"""Original meter-scale E02 yard, accessible doors and truck; Blender helper supplied by locations."""
from math import pi,cos,sin
def build(k):
 from locations import street_shell,surface_mats,pivot,surf
 surface_mats(k);street_shell(k,True,False)
 from source_modules import yard
 yard(k)
 cu,cy,ba,le,sp=k['cube'],k['cylinder'],k['bar'],k['letter'],k['sphr']
 # The two door holes are real negatives in the wall and lead into actual rooms.
 for x,w in [(-3.71,2.38),(-.08,2.55),(3.66,2.48)]:
  cu('Brick return',(x,3.55,1.66),(w,.20,3.32),'sage',.017)
  cu('Splash plinth',(x,3.425,.38),(w,.07,.63),'purplebrick',.012)
 for x,w in [(-1.85,1.31),(1.72,1.20)]:
  cu('Header',(x,3.55,2.72),(w,.24,1.20),'custard',.018)
 for x in (-4.95,4.90):cu('Side wall',(x,4.76,1.65),(.20,2.70,3.30),'wall',.018)
 cu('Room back',(0,5.91,1.63),(10,.17,3.26),'custard',.018)
 cu('Reception partition',(.68,4.77,1.5),(.17,2.53,3.0),'sage',.012)
 cu('Room floor',(2.10,4.79,.035),(3.04,2.50,.13),'tilelight',.010)
 for i in range(9):cu('Indoor grout',(1.0+i*.31,4.84,.104),(.006,2.31,.003),'tile')
 cu('Store floor',(-1.93,4.76,.209),(2.93,2.45,.42),'tile',.014)
 # The approach climbs three separate risers to .43 m; no person walks inside a slab.
 for i in range(3):
  z=.144*(i+1);y=1.86+i*.55
  cu('Door step',(-1.85,y,z*.5),(1.72,.588,z),'wall',.016)
  cu('Dry tread',(-1.85,y,z+.004),(1.72,.57,.010),'tilelight',.004)
  cu('Tread edge',(-1.85,y-.282,z+.011),(1.71,.029,.012),'mark',.001)
 cu('Landing',(-1.85,3.36,.213),(1.75,.46,.426),'wall',.018)
 for x in (-2.72,-.98):
  for y,z in ((1.63,.88),(2.72,1.18),(3.39,1.38)):
   ba('Step rail post',(x,y,z-.75),(x,y,z),.023,'steel')
  ba('Step rail',(x,1.53,.81),(x,3.42,1.42),.027,'steel')
 for x in (-3.35,-.32):
  ba('Canopy post',(x,2.22,0),(x,2.22,2.51),.038,'darkmetal')
 cu('Rain canopy',(-1.83,2.91,2.59),(3.14,1.65,.14),'body',.025)
 cu('Canopy lower trim',(-1.83,2.10,2.51),(3.16,.058,.11),'yellow',.009)
 for j in range(8):cu('Canopy seam',(-3.16+j*.38,2.91,2.668),(.015,1.62,.017),'steel',.003)
 for name,x,floor,hinge in [('leftentry',-1.85,.43,-2.36),('rightentry',1.72,.10,2.23)]:
  w=.985;half=.495;g=name
  for xx in (x-half-.036,x+half+.036):cu('Deep jamb',(xx,3.51,floor+1.00),(.073,.22,2.00),'trim',.009)
  cu('Green entry door',(x,3.52,floor+.97),(w,.075,1.94),'lower',.022,g=g)
  cu('Door upper light',(x,3.468,floor+1.43),(.63,.039,.65),'glass',.028,g=g)
  cu('Glass top bar',(x,3.443,floor+1.37),(.65,.016,.028),'trim',.003,g=g)
  cu('Pull',(x+(.315 if hinge<x else -.315),3.431,floor+1.01),(.091,.06,.021),'steel',.007,g=g)
  cu('Kick sheet',(x,3.468,floor+.22),(.91,.018,.25),'darkmetal',.007,g=g)
  pivot(k,name,(hinge,3.52,floor))
 for x in (-2.46,-1.23):cy('Yellow threshold post',(x,2.43,.67),.046,.48,'yellow',v=18)
 # Door intercom, offset from the wet display inside the truck; no shared overlay.
 bx,by,bz=-2.70,2.63,1.40
 ba('Intercom stem',(bx,by,.02),(bx,by,bz),.041,'darkmetal')
 cu('Intercom plate',(bx,by,bz),(.24,.079,.32),'darkmetal',.018)
 cu('Intercom face',(bx,by-.047,bz+.035),(.179,.023,.20),'steel',.009)
 for i in range(7):cu('Speaker slit',(bx,by-.064,bz+.081-i*.014),(.112,.007,.004),'ink')
 cy('Door bell',(bx,by-.066,bz-.072),.026,.018,'blue','y',v=20)
 cu('Phone top screen',(bx,by-.066,bz+.178),(.184,.015,.11),'screen',.005,g='intercom_screen');pivot(k,'intercom_screen',(bx,by-.075,bz+.178))
 # Public counter at the correct recipient, not the other similarly painted door.
 cx,yy=2.65,4.59
 cu('Counter body',(cx,yy+.15,.62),(.72,.60,1.02),'lower',.034)
 cu('Counter surface',(cx,yy+.15,1.158),(.82,.66,.062),'oak',.024)
 cu('Received paper',(cx,yy,1.195),(.19,.132,.007),'paper',.002,g='ticket')
 for i in range(4):cu('Ticket marks',(cx-.011,yy-.038+i*.022,1.200),(.126,.003,.001),'blue',g='ticket')
 pivot(k,'ticket',(cx,yy,1.195))
 cu('Reception bench',(1.11,4.38,.54),(.48,.74,.075),'upholstery',.027)
 for y in (4.11,4.65):ba('Bench stretcher',(1.11,y,.11),(1.11,y,.52),.027,'steel')
 cu('Reception sign',(2.84,5.80,2.07),(1.10,.035,.43),'blue',.018);le('Club name','ПРИЁМНАЯ',(2.84,5.772,2.07),.13,'white')
 # Red theatre chair, velvet tufts, real curved back and separate wheeled cart.
 x,y,z=-1.85,3.72,.43
 cu('Velvet seat',(x,y,z+.44),(.65,.67,.15),'russet',.075,g='chair')
 cu('Tufted high back',(x,y+.260,z+.89),(.60,.17,.80),'russet',.071,(-.10,0,0),'chair')
 for m in (-1,0,1):
  for n in range(3):sp('Tuft',(x+m*.151,y+.155,z+.66+n*.14),(.023,.011,.021),'ochre','chair',12)
 for sx in (-1,1):
  cu('Polished chair arm',(x+sx*.385,y+.012,z+.65),(.105,.61,.09),'oak',.034,g='chair')
  for sy in (-.200,.204):
   ba('Turned arm support',(x+sx*.331,y+sy,z+.45),(x+sx*.365,y+sy,z+.64),.034,'oak','chair')
   ba('Rear chairs legs',(x+sx*.255,y+sy-.065,z+.020),(x+sx*.253,y+sy,z+.42),.039,'veneer','chair')
 pivot(k,'chair',(x,y,z));x,y,z=-2.75,1.06,0
 cu('Handtruck bed',(x,y,z+.17),(.69,.78,.062),'body',.026,g='trolley')
 for sx in (-1,1):
  for sy in (-1,1):
   cy('Cart wheel',(x+sx*.275,y+sy*.27,.088),.085,.040,'rubber','x','trolley',16)
   cy('Cart hub',(x+sx*.301,y+sy*.27,.088),.041,.010,'steel','x','trolley',12)
  ba('Cart handle',(x+sx*.265,y+.31,.19),(x+sx*.265,y+.46,.85),.022,'steel','trolley')
 ba('Handtruck grip',(x-.265,y+.46,.85),(x+.265,y+.46,.85),.025,'grip','trolley');pivot(k,'trolley',(x,y,z))
 # Open-backed short truck, looking into a genuinely hollow bed. Nose points +X.
 tx,ty=2.85,2.05;grp='truck'
 cu('Truck chassis',(tx,ty,.565),(3.12,1.40,.218),'darkmetal',.065,g=grp)
 cu('Truck bed',(tx-.20,ty,.688),(2.45,1.45,.080),'veneer',.021,g=grp)
 for s in (-1,1):
  cu('Sideboard',(tx-.20,ty+s*.711,1.06),(2.43,.070,.69),'yellow',.033,g=grp)
  cu('Sideboard bead',(tx-.20,ty+s*.754,1.07),(2.43,.022,.053),'steel',.007,g=grp)
  for xx in (-.97,1.05):
   cy('Truck tyre',(tx+xx,ty+s*.682,.37),.366,.168,'rubber','y',grp,28)
   cy('Truck wheel',(tx+xx,ty+s*.782,.37),.177,.023,'steel','y',grp,24)
 cu('Cab nose',(tx+1.45,ty,.87),(.92,1.43,.43),'yellow',.095,g=grp)
 for sy in (-.67,.67):
  cu('Cab door',(tx+1.22,ty+sy,1.0),(.71,.079,.55),'yellow',.039,g=grp)
  surf('Cab window',[(tx+.92,ty+sy,1.25),(tx+1.57,ty+sy,1.25),(tx+1.44,ty+sy,1.75),(tx+.95,ty+sy,1.77)],'clear_glass',grp,k)
  ba('Windshield pillar',(tx+1.60,ty+sy,1.22),(tx+1.41,ty+sy,1.75),.032,'yellow',grp)
 cu('Cab top',(tx+1.16,ty,1.79),(.95,1.47,.113),'yellow',.061,g=grp)
 cu('Clock equipment',(2.17,2.07,1.43),(.10,.43,.22),'darkmetal',.016,g=grp)
 cu('Readout',(2.106,2.07,1.44),(.024,.394,.153),'screen',.010,g=grp)
 le('Clock on truck','18:37',(2.087,2.07,1.44),.103,'mint','left',grp)
 cu('Second reader',(1.39,1.30,1.42),(.072,.245,.152),'darkmetal',.012,g=grp)
 le('Timer on truck','+ 02:08',(1.342,1.30,1.42),.049,'amber','left',grp)
 pivot(k,grp,(tx,ty,0))
 sx,sy,sz=-.70,-.51,.07
 cu('Fallen blue sign',(sx,sy,sz),(.64,.39,.042),'blue',.020,g='fallen')
 le('Directional mark','ВХОД  2',(sx,sy,sz+.025),.092,'paper','flat','fallen')
 pivot(k,'fallen',(sx,sy,sz))
 ba('Signal standard',(2.92,-.73,.02),(2.92,-.73,2.28),.046,'darkmetal')
 cu('Signal head',(2.92,-.73,2.10),(.182,.147,.374),'ink',.026)
 for i,(z,m) in enumerate([(2.19,'danger'),(2.07,'amber'),(1.95,'tealmail')]):cy('Signal lens',(2.92,-.829,z),.044,.023,m,'y',v=22)
 cu('Office wall map',(3.61,5.805,1.54),(.64,.025,.5),'paper',.007)
 for i in range(5):cu('Map mark',(3.40+i*.081,5.786,1.54),(.011,.005,.35),'tealmail')
 # Per-story handled paper and ribbon use actual roots. Cameras reveal opposite
 # sides at different times; opaque ticketing, not this model, chooses the picture.
 for name,loc,mat,dim in [('ledger',(1.57,1.76,.755),'paper',(.22,.31,.014)),('receipt_bag',(1.86,3.94,1.06),'greycloth',(.25,.056,.19)),('ribbon',(-.72,1.48,.04),'russet',(.32,.038,.012)),('phone',(-2.87,2.83,1.11),'ink',(.071,.018,.137))]:
  cu(name,loc,dim,mat,.004,g=name);pivot(k,name,loc)
