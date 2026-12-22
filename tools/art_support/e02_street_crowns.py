"""Four original young, forked broadleaf trees for the existing four street trunks.
All wood/leaf cards occupy real 3D positions; the atlas contains individual,
project-original leaves on small twigs, not pictures of whole trees or cutout
canopy silhouettes. No external files, source photos or runtime requests.
"""
from io import BytesIO
from math import sin,cos,pi,sqrt,hypot
import random
from PIL import Image,ImageDraw

def leaf_atlas():
    S=384;im=Image.new('RGBA',(S,S),(88,104,64,0));g=ImageDraw.Draw(im)
    for cell in range(4):
        rr=random.Random(92113+cell);ox=(cell%2)*192;oy=(cell//2)*192
        curve=lambda t:(ox+92+10*sin(t*3+.4*cell),oy+181-158*t)
        p=[curve(k/20) for k in range(21)];g.line(p,fill=(79,74,47,255),width=2)
        for k in range(7):
            for side in (-1,1):
                t=.05+.117*k+rr.uniform(-.015,.028);x,y=curve(t)
                dx=side*rr.uniform(42,72)*(1-.32*t);dy=-rr.uniform(13,40)
                length=hypot(dx,dy);u=(dx/length,dy/length);normal=(-u[1],u[0]);wide=rr.uniform(9.0,13.8)
                base=(x+dx*.155,y+dy*.155);tip=(x+dx,y+dy);g.line([(x,y),base],fill=(90,91,60,255),width=2)
                left=[];right=[]
                for j in range(13):
                    f=j/12;w=(sin(pi*f)**.76)*wide*(.88 if j%2 else 1);bend=wide*.24*sin(pi*f);line=(base[0]+(tip[0]-base[0])*f,base[1]+(tip[1]-base[1])*f)
                    left.append((line[0]+normal[0]*(bend+w),line[1]+normal[1]*(bend+w)))
                    right.append((line[0]+normal[0]*(bend-w*.89),line[1]+normal[1]*(bend-w*.89)))
                c=rr.choice([(73,97,62),(93,114,70),(109,128,80),(119,134,85),(84,102,64),(132,138,88)])
                c2=tuple(min(255,v+rr.randrange(6,14)) for v in c);g.polygon(left+right[::-1],fill=(*c,255))
                mid=(base[0]+dx*.44+normal[0]*2,base[1]+dy*.44+normal[1]*2);g.polygon([base,mid,tip]+right[::-1],fill=(*c2,255))
                g.line([base,mid,tip],fill=(129,139,92,255),width=1)
    o=BytesIO();im.save(o,'PNG',optimize=True);return o.getvalue()

def crowns(w):
    name='city_e02_s03_yard_crowns';wood='e02_twig_cork';leaf='e02_leaf_clusters'
    w.mat(wood,'615a46',.88,0);w.mat(leaf,'ffffff',.90,0)
    add=lambda a,b:tuple(x+y for x,y in zip(a,b))
    sub=lambda a,b:tuple(x-y for x,y in zip(a,b))
    sc=lambda a,s:tuple(x*s for x in a)
    norm=lambda a:sc(a,1/sqrt(sum(x*x for x in a)))
    def shoot(base,angle,height,length,spread):return add(base,(cos(angle)*length,sin(angle)*length,height+spread))
    for k,(x,y) in enumerate([(-5.4,6.4),(4.5,6.1),(8.4,4.9),(-7.5,-4.6)]):
        R=random.Random(70237+k);origin=(x+.04,y,2.035);leader=(x+.09,y+.04,3.09+R.uniform(-.12,.15))
        w.tube(name,wood,origin,leader,.059,8,.021)
        for b in range(12):
            ang=b*2.399+R.uniform(-.20,.20);part=b/14;start=add(origin,sc(sub(leader,origin),part*.89))
            dist=(1.03-.36*part)*R.uniform(.84,1.14);rise=.27+part*.32+R.uniform(-.07,.15)
            bend=shoot(start,ang-.13,rise*.52,dist*.46,0);hub=shoot(start,ang,rise,dist,0)
            w.tube(name,wood,start,bend,.029*(1-part*.40),6,.017);w.tube(name,wood,bend,hub,.017,6,.007)
            for s in range(5):
                yaw=ang+(s-2)*.39+R.uniform(-.27,.27);on=add(bend,sc(sub(hub,bend),.36+s*.13))
                end=shoot(on,yaw,R.uniform(.12,.34),R.uniform(.18,.48),0)
                w.tube(name,wood,on,end,.009,5,.0029)
                for j in range(3):
                    a=yaw+R.uniform(-1.5,1.5);l=R.uniform(.30,.50);wid=R.uniform(.23,.39);axis=norm((cos(a)*.70,sin(a)*.70,R.uniform(.26,.94)))
                    side=norm((-sin(a),cos(a),R.uniform(-.26,.26)));base=add(on,sc(sub(end,on),.38+j*.28));mid=add(base,sc(axis,l*.52));tip=add(base,sc(axis,l));tip=add(tip,(0,0,-.045))
                    uvcell=(b+2*s+j+k)%4;u0=(uvcell%2)*.5+.008;v0=(uvcell//2)*.5+.008;u1=u0+.484;v1=v0+.484
                    # glTF texture uses top origin. Bend the shoot through the
                    # middle and narrow the tip, giving real parallax in a pan.
                    rings=[(add(p,sc(side,-width/2)),add(p,sc(side,width/2))) for p,width in ((base,wid*.85),(mid,wid),(tip,wid*.59))]
                    for row,(vbot,vtop) in enumerate(((v1,(v0+v1)/2),((v0+v1)/2,v0))):
                        a0,a1=rings[row];b0,b1=rings[row+1]
                        w.quad(name,leaf,a0,a1,b1,b0,[(u0,vbot),(u1,vbot),(u1,vtop),(u0,vtop)])
    return w
