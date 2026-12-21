"""Original removable public address speaker and dry paperwork boxes.
Geometry is in metres. Only non-verbal, public markings live on these meshes.
This extends the chapter's shared vehicle dressing, not its fixed architecture.
"""
from math import sin,cos,pi
HOOK=(-3.52,10.66,1.455)
def add(m):
 for k,h,r,metal in [('body','495953',.64,.21),('heel','394440',.74,.19),('alloy','adb1a8',.36,.71),('rubber','353c39',.92,0),('seal','4d5960',.91,0),('ochre','d0a977',.57,.14),('green','8b9b80',.82,0),('insert','c4c0aa',.90,0),('blue','697f83',.76,.11),('pulp','d4cbb6',.93,0)]:
  m.mat('f7_'+k,h,r,metal)
 b,t=m.box,m.tube;x,y,z=HOOK;post='f7_weatherpost'
 # Braced self-standing station, outside the two circulation lanes; side-lit fittings are real depth.
 b(post,'f7_body',(x,y+.025,.081),(.52,.39,.042));b(post,'f7_heel',(x,y+.055,.804),(.073,.073,1.41))
 b(post,'f7_alloy',(x,y+.003,1.29),(.185,.050,.34))
 t(post,'f7_alloy',(x,y-.017,z),(x,y-.136,z),.014,16)
 t(post,'f7_alloy',(x,y-.136,z),(x,y-.136,z+.039),.014,16)
 for i in (-1,1):
  t(post,'f7_heel',(x,y+.055,.49),(x+.19*i,y+.16,.105),.012,10)
 # Speaker coordinates from centre of its handgrip at local (0,-.013,.111).
 n='f7_portable_monitor';b(n,'f7_body',(0,0,0),(.235,.126,.159))
 for x in (-.117,.117):b(n,'f7_rubber',(x,-.006,0),(.013,.134,.164))
 for z in (-.076,.076):b(n,'f7_heel',(0,-.066,z),(.235,.014,.017))
 b(n,'f7_heel',(0,-.066,0),(.223,.004,.132))
 for i in range(-8,9):
  for j in range(-4,5):
   if (i/8.9)**2+(j/5.3)**2<1:
    xx=i*.0122+(j%2)*.0032;zz=j*.0128
    t(n,'f7_alloy',(xx,-.069,zz),(xx,-.071,zz),.0025,6)
 for x in (-.061,.061):t(n,'f7_rubber',(x,-.008,.076),(x,-.013,.112),.006,10)
 t(n,'f7_rubber',(-.063,-.013,.112),(.063,-.013,.112),.009,14)
 # An actual open hanger behind, rather than a solid ring through the wall.
 for x in (-.035,.035):t(n,'f7_alloy',(x,.061,.041),(x,.091,.101),.006,10)
 t(n,'f7_alloy',(-.035,.091,.101),(.035,.091,.101),.006,10)
 b('f7_power_led','f7_ochre',(.083,-.071,.048),(.013,.003,.006))
 # These are the existing two cases from the car, with the same base mesh, serial tiles
 # and silhouette (not extra cases in the gallery). Two small side grips at their real scale.
 for key in ('a','b'):
  n='civic_crate_'+key
  for sign in (-1,1):
   for j in (-.078,.078):t(n,'f7_alloy',(sign*.188,j,.134),(sign*.207,j,.134),.008,10)
   t(n,'f7_rubber',(sign*.209,-.083,.134),(sign*.209,.083,.134),.011,12)
 # Two narrow copies can be laid on a board without changing narrative state.
 for i in (0,1):
  n='f7_time_leaf_'+str(i+1);b(n,'f7_pulp',(0,0,0),(.219,.145,.0015))
  for j in range(6):b(n,'f7_heel',(-.033,.048-j*.017,.001),(.123+(j%2)*.033,.0015,.0003))
  xx=.066-.02*i;b(n,'f7_blue',(xx,-.022,.0017),(.006,.045,.0004));b(n,'f7_blue',(xx,i*.009-.02,.0018),(.023,.002,.0004))
 return m
