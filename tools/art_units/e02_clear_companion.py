"""Reblock the rising carrier's upper body while the other passes. Room coordinates
and contacts in the two cameras are shared; do not change another performer's hands.
Original stage levels from the loading choreography (seconds / seat height / angles).
"""
from pathlib import Path
import bisect
import json
import sys
LEVELS = [(0,0,0,3),(.96,0,0,3),(1.2,-.3195,10.86,15.14),(1.44,-.61,20.74,25),
          (3.12,-.61,20.74,25),(3.6,-.5476,18.62,23.81),(4.08,-.5169,17.57,22.64),
          (5.04,-.33,11.22,15.54),(5.76,-.2623,8.92,12.97),(6.72,-.0463,1.57,4.76),
          (7.2,-.005,.17,3.19),(16,0,0,3)]
def smooth(x):
    x = max(0.,min(x,1.))
    return x*x*(3-2*x)
def rebuild(root):
    times=[x[0] for x in LEVELS]
    # Continue sampling to the next true mark to retain the original curved easing on exit.
    marks=sorted(set(times+[round(3.60+.08*i,5) for i in range(156) if 3.60+.08*i<16]))
    for number in (1,2):
        file=root/f'assets/visual/clips/ce02s02p0{number}.json'
        doc=json.loads(file.read_bytes()); actor=doc['actors']['porterb']
        for field,column,amount in [('drop',1,-.17),('spine',2,26.),('neck',3,9.1)]:
            keys=[]
            for t in marks:
                i=max(0,bisect.bisect_right(times,t)-1); j=min(i+1,len(times)-1)
                u=(t-times[i])/(times[j]-times[i]) if j>i else 0
                w=smooth((t-3.85)/1.1)*(1-smooth((t-7.7)/1.15))
                value=LEVELS[i][column]+(LEVELS[j][column]-LEVELS[i][column])*(u if field=='drop' else smooth(u))
                keys.append([t,round(value+amount*w,6)] if field=='drop' else [t,round(value,6),0,round(amount*w,6)])
            actor[field]=keys
        file.write_text(json.dumps(doc,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
if __name__=='__main__':
    rebuild(Path(sys.argv[1] if len(sys.argv)>1 else '.'))
