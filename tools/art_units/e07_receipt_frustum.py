"""Small Vera-only optical clearance after the two-client review; material, dialogue and Denis are unchanged."""
from pathlib import Path
import math,json,sys
from e07_receipt_headroom import fix as reference_optics
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
def create(source,dest,dx=-.010,dy=.090,dz=.020):
    src=Path(source);out=Path(dest)
    for n in (2,4):
        path=f'assets/visual/clips/e07_receipt_p{n:02}.json'
        c=reference_optics(json.loads((src/path).read_bytes()),'vera')
        for r in c['camera']:
            t=r[0];w=smooth((t-2.00)/.66)*(1-smooth((t-6.08)/.63))
            if w<=0:continue
            r[1]=round(r[1]+w*dx,6);r[2]=round(r[2]+w*dy,6);r[3]=round(r[3]+w*dz,6);r[6]=round(r[6]+w*.027,6);r[7]=round(r[7]-w*.95,6)
        (out/path).parent.mkdir(parents=True,exist_ok=True);(out/path).write_text(json.dumps(c,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')
if __name__=='__main__':create(sys.argv[1] if len(sys.argv)>1 else '.',sys.argv[2] if len(sys.argv)>2 else '.',*map(float,sys.argv[3:]))
