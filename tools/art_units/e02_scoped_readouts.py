"""One display per private plan; never put the other number in the shared model.
Author coordinates are metres (Blender Z-up). All segment geometry is original.
Run after the yard/camera reel generators. No network or new dialogue.
"""
from pathlib import Path
import json
from e03_court_model import Model
ROOT=Path(__file__).resolve().parents[2]
A='assets/visual/'
N=A+'e02_s03_neutral_yard.glb'
O=A+'set06.glb'
CITY=A+'e02_s01_city_context.glb'
D=A+'e02_s01_intercom_elapsed.glb'
V=A+'e02_s01_truck_clock.glb'
def read(p):return json.loads(p.read_bytes())
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')
def make(root=ROOT):
    root=Path(root)
    for seat,p,text,x,y,z,w,h,ss,glow in [
      ('d',D,'+02:08',-2.70,2.550,1.578,.175,.094,.023,'ffb055'),
      ('v',V,'18:37',2.175,1.249,1.257,.318,.131,.039,'a2f5c4')]:
        m=Model();m.mat('reader_gasket','1a2526',.72);m.mat('reader_face','102322',.39);m.mat('emissive_marks',glow,.45);m.mat('cast_bracket','536365',.61,.38)
        obj='e02_private_'+('elapsed' if seat=='d' else 'clock')
        box=lambda mat,X,Y,Z,W,H,T:m.box(obj,mat,(X,Y,Z),(W,T,H))
        if seat=='v':
            for dx in [-.121,.121]:box('cast_bracket',x+dx,y+.035,z,.030,.12,.064)
        box('reader_gasket',x,y,z,w,h,.014)
        box('reader_face',x,y-.008,z,w-.009,h-.009,.003)
        # One snapshot from the original two instruments, with no executable or text payload.
        seg={'0':'abcdef','1':'bc','2':'abged','3':'abgcd','7':'abc','8':'abcdefg'}
        widths=[.34 if c==':' else .66 for c in text];advance=lambda width:ss*(width+.17);total=sum(map(advance,widths))-.17*ss;cursor=x-total/2
        for c,ww in zip(text,widths):
            gx=cursor+ss*ww/2;cursor+=advance(ww);th=ss*.094
            pix=lambda dx,dz,W,H:box('emissive_marks',gx+dx*ss,y-.0104,z+dz*ss,W*ss,H*ss,.0008)
            if c==':':pix(0,.29,.12,.13);pix(0,-.29,.12,.13);continue
            if c=='+':pix(0,0,.49,.1);pix(0,0,.1,.53);continue
            for s in seg[c]:
                if s in 'agd':pix(0,{'a':.56,'g':0,'d':-.56}[s],.45,.094)
                else:pix((.26 if s in 'bc' else -.26),(.28 if s in 'bf' else -.28),.091,.43)
        m.emit(root/p)
def mount(root=ROOT):
    root=Path(root)
    for rel in ['art/catalog.json','art/units/E02.json']:
        p=root/rel;d=read(p)
        for sid,row in d['shots'].items():
            if sid.startswith('E02.') and row.get('model') in (O,N):
                row['model']=N;row.pop('lite',None)
                if sid in ('E02.S01.P05','E02.S01.P06'):row['dressing']={'model':D if sid.endswith('05') else V}
        write(p,d)
if __name__=='__main__':make();mount()
