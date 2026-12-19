"""Private, read-only replay recipes. Output contains no save files, credentials or runtime API."""
import json
from pathlib import Path
from route_oracle import *
from test_e10 import A,B,C,D,both
DIR=Path(__file__).with_name('routes')
def recipes():
 out={k.lower():r for k,r in zip('ABCD',(A,B,C,D))}; common={'E09.C03':both('LISTEN','CHECK')}
 anchors={
 'k1':({'E06.C02':both('D2','V1')},'E01.C04',both('D2','V1'),both('D2','V2')),
 'k2':({'E02.C04':both('D1','V2')},'E02.C04.R',both('D1','V2'),both('D2','V2')),
 'k3':({'E08.C02':both('D3','V2')},'E03.C03',both('D1','V1'),both('D1','V2')),
 'k4':({'E08.C03':both('D2','V2')},'E04.C02',both('D2','V1'),both('D2','V2')),
 'k5':({'E07.C03':both('D1','V1'),'E10.C01':both('D1','V1')},'E05.C04',both('D1','V1'),both('D2','V1'))}
 for key,(route,g,d,v) in anchors.items():
  out[key+'a']={**common,**route,g:d};out[key+'b']={**common,**route,g:v}
 # Explicit field/desk continuity and the inverse original lead. Both cookies retain real choices.
 h={'E06.C03':both('D2','V2'),'E09.C01':both('D1','V1'),'E09.C03':both('LISTEN','CREW'),'E09.C04':both('RETURN','MOVE')}
 out['h1']=h;out['h2']={**h,'E08.C03':both('D2','V2'),'E09.C03':both('HELP','CREW')};out['h3']={**h,'E08.C03':both('D2','V2')}
 return {k:play(v)[0].choices for k,v in out.items()}
if __name__=='__main__':
 DIR.mkdir(exist_ok=True)
 for k,r in recipes().items():(DIR/(k+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
