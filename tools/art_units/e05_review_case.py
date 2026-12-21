"""Original blue municipal case for E05.S03/S04. Blender metres.
Body bottom pivot at local (0,0,0). Lid is separate, pivot EXACTLY (0,+.120,+.108) from body.
Closed lid rotation XYZ=(0,0,0); opening toward +Y: local rotation X=-84 degrees, pivot fixed.
Outer size .340 x .240 x .135; handle contacts (±.192,0,.081)."""
def review_case_model(w,node='review_blue_case',lid='review_blue_lid'):
 for n,h,r,m in [('review_cloth','344c5e',.86,0),('review_spine','263a46',.8,.02),('review_blueedge','5c7681',.71,.08),('review_pin','97988a',.40,.64),('review_strap','493f36',.88,0),('review_linen','c6bda8',.88,0)]:w.mat(n,h,r,m)
 B=lambda m,p,s:w.box(node,m,p,s)
 T=lambda m,a,b,r:w.tube(node,m,a,b,r,10)
 # Hollow basin, dry kraft card supported on real interior base.
 B('review_spine',(0,0,.003),(.337,.238,.006)); B('review_linen',(0,0,.0073),(.317,.218,.0025))
 for side in (-1,1):
  B('review_cloth',(side*.166,0,.055),(.006,.236,.102))
  B('review_cloth',(0,side*.115,.055),(.338,.006,.102))
  B('review_spine',(side*.167,0,.105),(.006,.24,.006));B('review_spine',(0,side*.117,.105),(.334,.006,.006))
  xx=side*.192
  for yy in (-.033,.033):B('review_blueedge',(side*.170,yy,.083),(.005,.021,.029));T('review_pin',(side*.171,yy,.084),(xx,yy,.081),.0042)
  T('review_strap',(xx,-.034,.081),(xx,.034,.081),.0070)
 for x in (-.121,.121):
  for xx in (x-.012,x+.012):T('review_pin',(xx-.006,.119,.108),(xx+.006,.119,.108),.0035)
  B('review_pin',(x,-.121,.098),(.021,.004,.014))
 # Lid vertices are LOCAL TO HINGE. The blank label contains no clue.
 L=lambda m,p,s:w.box(lid,m,(p[0],p[1]-.120,p[2]-.108),s)
 L('review_blueedge',(0,0,.133),(.337,.237,.004))
 for side in (-1,1):
  L('review_cloth',(side*.167,0,.119),(.006,.240,.025));L('review_cloth',(0,side*.117,.119),(.336,.006,.025))
 for x in (-.121,.121):
  L('review_spine',(x,.115,.118),(.029,.006,.020));L('review_pin',(x,-.120,.114),(.021,.005,.012))
  w.tube(lid,'review_pin',(x-.006,-.001,0),(x+.006,-.001,0),.0034,10)
 L('review_linen',(.034,.074,.135),(.048,.019,.0008))
 return node,lid
HINGE=(0,.120,.108)
