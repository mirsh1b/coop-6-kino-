"""Existing private props, not a new text or clue. Metres; no external asset.
The screen/rear shell and paper leaves keep the original moving node, pivot,
contact footprint and printed route. Use genuine bevels rather than a flat icon.
"""
from math import sin,cos,pi

def profile(m,n,sideMat,topMat,levels):
    def ring(z,w,h,r):
        return [(sx*(w/2-r)+r*cos(ang),sy*(h/2-r)+r*sin(ang),z)
              for sx,sy,rot in [(1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,3*pi/2)]
              for ang in [rot+k*pi/12 for k in range(7)]]
    q=[ring(*l) for l in levels];m.mesh[n][sideMat].face(q[0][::-1]);m.mesh[n][topMat].face(q[-1])
    for a,b in zip(q,q[1:]):
        for i in range(len(a)):
            j=(i+1)%len(a);m.quad(n,sideMat,a[i],a[j],b[j],b[i])

def tablet(m,n):
    m.mat('case_edge','434b49',.69,.06);m.mat('lip_wear','78817a',.51,.19)
    m.mat('screen_bezel','20302e',.31,.11);m.mat('screen_lcd','7d9290',.26,.09)
    m.mat('screen_mark','526c69',.38,0);m.mat('screen_grid','687f7c',.41,0)
    profile(m,n,'rubber','case_edge',[(.002,.254,.166,.012),(.006,.266,.178,.018),(.019,.266,.178,.018),(.022,.262,.174,.017)])
    profile(m,n,'lip_wear','screen_bezel',[(.0215,.261,.173,.016),(.025,.258,.170,.015),(.026,.255,.167,.014)])
    profile(m,n,'screen_bezel','screen_lcd',[(.026,.231,.148,.005),(.0274,.227,.144,.004)])
    # Non-verbal row marks are recessed screen pixels, not six blue blocks.
    def ink(x,y,w,h,mat,z=.02747):
        m.quad(n,mat,(x,y,z),(x+w,y,z),(x+w,y+h,z),(x,y+h,z))
    for j in range(6):
        x=-.098+j*.032;ink(x,-.061,.014,.0023,'screen_mark')
    for j in range(4):ink(-.098,-.035+j*.019,.193,.0008,'screen_grid')
    ink(-.095,.045,.086,.0020,'screen_mark')
    for i in range(5):ink(.073+i*.004,.047,.002,.003+i*.001,'screen_mark')
    for side in (-1,1):
        for j in range(8):
            y=(j-3.5)*.010;m.box(n,'case_edge',(side*.132,y,.012),(.002,.0037,.008))
    for x in (-.118,.118):
        for y in (-.067,.067):
            m.tube(n,'frame',(x,y,.0256),(x,y,.0267),.0025,10)
            m.box(n,'gasket',(x,y,.0268),(.0029,.00065,.00025))
    m.box(n,'steel',(.131,.026,.015),(.004,.023,.004));m.box(n,'rubber',(.129,-.006,.015),(.004,.010,.005))

def chart(m,n,side):
    # Small dry pulp ridges, page attachment holes and fold scoring; preserve
    # every existing substantive chart line/blue mark in the original authoring.
    m.mat('paper_fibre','c6bda8',.93,0);m.mat('paper_score','beb8a7',.96,0)
    for i in range(6):
        y=side*(.014+i*.024)
        m.box(n,'paper_score',(-.015,y,.00165),(.294,.0007,.00025))
    for x in (-.161,.161):
        m.tube(n,'paperedge',(x,side*.018,.0015),(x,side*.018,.0021),.0028,12)
        m.tube(n,'paper_fibre',(x,side*.018,.0021),(x,side*.018,.0023),.0017,10)
    for i in range(2):
        k=side*(.005+i*.0013);m.box(n,'paper_fibre',(0,k,.0019),(.34,.00055,.00015))
