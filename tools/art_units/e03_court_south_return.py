"""Physical south entry only in the reverse courtyard lens.

The front arch remains a true opening, looking across a sunken return to a
second modest building. The annex is the existing E03 court, not a reshoot.
"""
from argparse import ArgumentParser
from math import cos, sin, pi
from pathlib import Path

from e03_court_model import Model
from e03_court_entry import WORLD, build

SOUTH = 'assets/visual/e03_court_south_return.glb'


def return_entry():
    m = Model()
    for key, hexcode, rough, metallic in (
        ('wall', 'dfd6bf', .86, 0), ('brick', '997961', .91, 0),
        ('steel', '8a9693', .42, .66), ('edge', '77948b', .48, .46),
        ('annex_stone', 'a2947e', .89, 0), ('annex_roof', '5c6e66', .76, .2),
        ('annex_foundation', '85877b', .91, 0), ('annex_pane', '668289', .36, .34),
        ('annex_door', '52665e', .68, .16), ('annex_reveal', '3b4e47', .82, .05),
        ('entry_mortar', 'aa9c88', .91, 0), ('entry_keystone', 'ba9e7e', .88, 0),
    ):
        m.mat(key, hexcode, rough, metallic)
    front, back = -8.30, -8.92
    center, spring, inner, outer = 1.08, 1.48, 1.36, 1.65
    wall, arch, lee = ('e03_entry_south_'+s for s in ('border', 'masonry_arch', 'caretaker'))
    def box(node, mat, x0, x1, y0, y1, z0, z1):
        m.box(node, mat, ((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), (x1-x0, y1-y0, z1-z0))
    def prism(node, mat, xz, y0, y1):
        # A clockwise polygon in the X/Z elevation faces north (+Y).
        a, b = [[(x,y,z) for x,z in xz] for y in (y1,y0)]
        m.mesh[node][mat].face(a)
        m.mesh[node][mat].face(b[::-1])
        for i in range(len(xz)):
            j=(i+1)%len(xz)
            if a[i] != a[j]:m.quad(node,mat,a[i],b[i],b[j],a[j])
    # Plastered return spans the actual south edge, and its east end meets the
    # side annex; the low seam under the cornice is not a silhouette hole.
    for lo,hi in ((-11.66,center-outer),(center+outer,11.67)):
        box(wall,'wall',lo,hi,back,front,.12,3.14)
        box(wall,'brick',lo,hi,front-.065,front+.075,.12,.58)
        box(wall,'annex_foundation',lo,hi,back-.08,front+.12,0,.14)
    box(wall,'annex_stone',-11.66,11.67,back-.115,front+.145,3.135,3.29)
    for x in (-10.75,-7.85,-4.95,-2.14,4.12,7.19,10.2):
        box(wall,'brick',x-.15,x+.15,front-.15,front+.12,.12,3.135)
    box(wall,'wall',11.61,14.85,back,-7.69,0,4.54)
    box(wall,'annex_roof',11.44,14.94,back-.095,-7.69,4.54,4.70)
    box(wall,'brick',11.54,11.68,back,-7.68,.105,.52)
    for sign in (-1,1):
        x,y=sorted((center+sign*inner,center+sign*outer))
        box(arch,'brick',x,y,back-.035,front+.081,.12,spring+.015)
        box(arch,'annex_stone',x-.07,y+.07,back-.08,front+.15,spring-.092,spring+.015)
    def p(rad,t):return (center+rad*cos(t),spring+rad*sin(t))
    for j in range(18):
        a,b=j*pi/18,(j+1)*pi/18
        x0,z0=p(outer,a);x1,z1=p(outer,b)
        prism(wall,'wall',[(x1,z1),(x1,3.142),(x0,3.142),(x0,z0)],back,front)
        prism(arch,'entry_mortar',[p(inner+.022,a),p(inner+.022,b),p(outer,b),p(outer,a)],back-.015,front+.066)
        aa,bb=a+.004,b-.004
        prism(arch,'entry_keystone' if j in (8,9) else 'brick',
              [p(inner,aa),p(inner,bb),p(outer+.024,bb),p(outer+.024,aa)],back-.035,front+.105)
    box(arch,'annex_foundation',center-inner,center+inner,-10.80,front+.27,.001,.076)
    for x in (center-.92,center+.92):
        box(arch,'annex_stone',x-.072,x+.072,-10.49,front+.27,.076,.094)
    # A secondary pitched-roof caretaker building beyond the open arch gives
    # actual depth between the brick entrance and the far path. Side passage
    # continues around it. Sills, sunshade and glazing sit at different depths.
    lx,rx,ya,yb,eave,ridge = -6.5,10.79,-14.42,-11.88,3.63,4.39
    cy=(ya+yb)/2
    box(lee,'wall',lx,rx,ya,yb,.03,eave)
    box(lee,'brick',lx,rx,yb-.032,yb+.079,.032,.47)
    box(lee,'annex_stone',lx-.135,rx+.135,yb-.10,yb+.13,eave-.15,eave)
    m.quad(lee,'annex_roof',(lx-.15,yb+.25,eave),(lx-.15,cy,ridge),(rx+.15,cy,ridge),(rx+.15,yb+.25,eave))
    m.quad(lee,'annex_roof',(rx+.15,ya-.22,eave),(rx+.15,cy,ridge),(lx-.15,cy,ridge),(lx-.15,ya-.22,eave))
    for x,flip in ((lx-.02,True),(rx+.02,False)):
        ps=[(x,ya,eave),(x,yb,eave),(x,cy,ridge)]
        m.mesh[lee]['wall'].face(ps[::-1] if flip else ps)
    for x in (-5.36,-2.92,-.51,2.38,4.92,7.41,9.75):
        box(lee,'annex_reveal',x-.70,x+.70,yb+.004,yb+.055,1.27,2.83)
        box(lee,'annex_pane',x-.624,x+.624,yb+.054,yb+.079,1.34,2.76)
        for dx in (-.63,0,.63):box(lee,'edge',x+dx-.026,x+dx+.026,yb+.076,yb+.116,1.32,2.78)
        box(lee,'edge',x-.69,x+.69,yb+.080,yb+.117,2.16,2.216)
        box(lee,'annex_stone',x-.76,x+.76,yb+.025,yb+.224,1.223,1.297)
    for x in (.91,6.17):
        box(lee,'annex_door',x-.55,x+.55,yb+.012,yb+.097,.14,2.23)
        box(lee,'steel',x+.37,x+.43,yb+.092,yb+.14,1.02,1.118)
        box(lee,'annex_stone',x-.67,x+.67,yb+.01,yb+.57,.02,.146)
    return m


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[2])
    args=p.parse_args()
    build(args.root/WORLD,args.root/SOUTH,addition=return_entry)


if __name__=='__main__':
    main()
