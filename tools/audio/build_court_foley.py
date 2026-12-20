"""Original physics-inspired court effects; no voices, samples, music or runtime synthesis."""
from pathlib import Path
import argparse,json
import numpy as np
from audio_master import ROOT,pack,write_json
import build_foley as b

def chair_handoff():
    t=b.t;fib=b.band(420,2600);trim=b.band(1700,5500);body=b.tone(173)+.43*b.tone(384)+.17*b.tone(721)
    # Webbing rubs along the grip, then two nested steel tubes quietly seat against their rivets.
    x=.042*fib*b.decay(.04,.035,.15)+.025*trim*b.decay(.24,.05,.22)+.032*fib*b.decay(.59,.04,.12)
    for at,v in ((.93,.84),(1.035,1), (1.094,.30)):
        x+=v*(.068*body*b.decay(at,.0018,.055)+.048*trim*b.decay(at,.0012,.015))
    return x
def rubber_contact():
    t=b.t;concrete=b.band(300,1700);scuff=b.band(670,3300);tube=b.tone(201)+.33*b.tone(468)
    # The bundle slows before touching ground: padded foot, muted secondary tube, no broad crash.
    return (.098*b.tone(86+29*np.exp(-np.maximum(t-.14,0)*90))+.050*concrete)*b.decay(.14,.0019,.045)+.028*tube*b.decay(.184,.002,.071)+.030*scuff*b.decay(.222,.022,.066)
def court_air():
    t=b.t;leaf=b.band(980,4350);shelter=b.band(105,560);distance=b.band(230,1100)
    # Slightly changing air around the open-sided hard court; no voices or new implied dramatic action.
    gust=.5+.5*np.sin(t*.63+.58*np.sin(t*.27));x=.0056*(.6+.40*gust)*shelter+.0042*(.49+.51*gust**2)*leaf+.0021*distance
    for at,v in ((2.34,.66),(6.92,1),(11.46,.75)):x+=.007*v*leaf*b.decay(at,.28,.59)
    return x
def checked_latch():
    t=b.t;slide=b.band(570,2450);contact=b.band(1850,6300);metal=b.tone(493)+.36*b.tone(1242)+.18*b.tone(2231)
    # Slider motion precedes contact; the tongue seats against its stop exactly 100ms from cue origin.
    return .025*slide*b.decay(.018,.014,.033)+(.084*metal+.115*contact)*b.decay(.100,.0009,.025)+.025*b.band(230,690)*b.decay(.105,.0017,.064)
def bare_wedge():
    t=b.t;grain=b.band(500,2900);chip=b.band(1800,5500)
    x=np.zeros_like(t)
    for at,v,f in ((.100,1.,498),(.220,.52,573),(.305,.14,622)):
        wood=b.tone(f)+.38*b.tone(f*1.72)+.11*b.tone(f*3.12)
        x+=v*((.086*wood+.078*grain)*b.decay(at,.0011,.024)+.024*chip*b.decay(at+.002,.0012,.013))
    return x+.016*grain*b.decay(.285,.017,.05)
ROWS=[('FX.27',1.50,chair_handoff,False,'court-folded-tubes-and-webbing-handoff'),('FX.28',.69,rubber_contact,False,'court-padded-bundle-ground-contact'),('FX.29',15.84,court_air,True,'open-sided-court-air-and-leaves'),('FX.30',.44,checked_latch,False,'court-muted-metal-latch-at-stop'),('FX.31',.58,bare_wedge,False,'court-wooden-wedge-on-asphalt')]
def build(root):
    cat=root/'audio/foley.json';j=json.loads(cat.read_bytes())
    for k,sec,fn,loop,desc in ROWS:
        if k in j and j[k].get('description')!=desc:raise ValueError('occupied Foley ID: '+k)
        r=pack(b.finish(b.render(k,sec,fn),loop),assets=root/'assets/audio')
        j[k]=dict(r,bus='ambience',loop=loop,description=desc);print(k,r['durationMs'],r['url'])
    write_json(cat,j)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT);build(p.parse_args().root)
