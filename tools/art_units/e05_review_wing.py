"""Original archive listening area and enclosed evidence displays. At runtime the host only issues the current role lens.
The broadcaster face is an original editorial illustration of a fictional actor, not a photograph or a claimed likeness.
No external image, archive voice or unlicensed performer was imported."""
from pathlib import Path
from math import sin,cos,pi
from io import BytesIO
from PIL import Image,ImageDraw,ImageFont
import json,tempfile
from e09_print_set import model,painted,top
from e05_witness_set import cat_glb,ROOT,public as witness_bench
from e05_review_case import review_case_model
from e05_review_station import review_station_model
UNIT={'denis':-1.40,'vera':.08}
def west(w,k,m,x,y,z,width,height):
 w.quad(k,m,(x,y+width/2,z-height/2),(x,y-width/2,z-height/2),(x,y-width/2,z+height/2),(x,y+width/2,z+height/2),[(0,1),(1,1),(1,0),(0,0)])
def art(w,n,kind):
 if kind in ('actor','cuff'):
  size=(456,286);im=Image.new('RGB',size,'#263738');d=ImageDraw.Draw(im);W,H=size
  for x in range(W):
   forz=round(34+18*(1-abs(x-167)/350));d.line((x,0,x,H),fill=(max(16,forz-8),forz+7,forz+6))
  if kind=='actor':
   d.polygon([(17,285),(28,221),(89,196),(138,184),(229,175),(286,212),(310,286)],fill='#37444a');d.polygon([(97,217),(119,186),(205,174),(241,196),(209,245),(170,281)],fill='#424f50');d.line([(116,197),(148,229),(164,276)],fill='#85908c',width=3)
   d.polygon([(119,78),(125,36),(173,21),(210,37),(229,69),(222,120),(207,147),(206,185),(193,211),(164,224),(144,208),(145,176),(124,158)],fill='#926f59')
   d.polygon([(136,64),(153,40),(185,39),(207,54),(216,80),(212,125),(194,146),(166,150),(136,123)],fill='#c29b79')
   d.polygon([(112,83),(113,57),(124,37),(149,23),(197,21),(216,37),(226,57),(224,79),(213,65),(191,53),(161,59),(147,68),(134,72),(126,106)],fill='#534137')
   d.polygon([(123,122),(136,121),(146,134),(165,140),(186,137),(208,128),(204,153),(177,176),(157,175),(135,158)],fill='#614b3f')
   d.line([(154,146),(168,149),(178,146),(188,146)],fill='#aa8771',width=3)
   for xx in (145,185):d.rounded_rectangle((xx-14,84,xx+13,102),radius=6,outline='#454e4a',width=3);d.ellipse((xx-2,91,xx+2,95),fill='#484749');d.line((xx-9,86,xx-2,85),fill='#6c5244',width=2)
   d.line([(158,89),(166,87),(172,89)],fill='#535e59',width=3);d.line([(167,94),(163,112),(170,116)],fill='#9a745d',width=3)
   d.arc((108,18,231,124),179,352,fill='#73827f',width=6);d.rounded_rectangle((112,71,126,113),radius=5,fill='#465457');d.arc((122,102,173,139),39,143,fill='#6b7774',width=3)
   text='АКТЁРСКИЙ ОБРАЗ'
  else:
   d.rounded_rectangle((20,22,436,215),radius=9,fill='#4e656a');d.polygon([(21,207),(29,135),(74,100),(158,63),(212,56),(243,95),(190,124),(139,147),(99,184),(69,213)],fill='#61777d')
   d.polygon([(27,192),(52,140),(105,103),(175,74),(187,83),(149,124),(102,140),(68,189)],fill='#45595e')
   d.polygon([(182,62),(209,47),(241,94),(213,111),(195,96)],fill='#374d55')
   d.polygon([(190,82),(199,65),(206,69),(216,83),(219,99),(211,103),(201,95)],fill='#263c47');d.line([(198,68),(205,74),(213,84)],fill='#82969a',width=3)
   d.polygon([(211,55),(232,44),(265,49),(292,69),(290,82),(280,86),(254,75),(246,83),(234,87)],fill='#b29478')
   d.rounded_rectangle((295,65,338,95),radius=12,fill='#243539',outline='#9da6a0',width=2)
   for xx in range(303,331,5):d.line((xx,72,xx,88),fill='#62777a',width=2)
   d.line([(336,82),(369,89),(400,117)],fill='#2d4043',width=5);text='АРХИВ  /  ЗАПИСЬ'
  font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',22);d.rectangle((0,235,W,H),fill='#263c40');d.text((20,245),text,fill='#d4cbb1',font=font)
 elif kind in ('wave','packet'):
  W,H=600,280;im=Image.new('RGB',(W,H),'#263b3b');d=ImageDraw.Draw(im);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',30);small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',21)
  d.rectangle((15,18,585,262),outline='#a9b5a5',width=2);d.text((33,27),'СПРАВКА  /  АРХИВ',font=font,fill='#e9d8a8');d.line((30,77,565,77),fill='#738984',width=2)
  if kind=='wave':
   d.text((34,92),'НАЧАЛО ЗВУКОВОЙ ВОЛНЫ',font=small,fill='#bfceb2');d.line((37,186,559,186),fill='#829c8c',width=2)
   for i in range(97):
    dx=37+i*5.3;spread=1 if i<9 else (.22+abs(sin(i*.23))*.6)*min(48,(i-8)*3.1);h=spread*abs(cos(i*1.77));d.line((dx,186-h,dx,186+h),fill='#bbd3a8',width=3)
  else:
   d.text((33,92),'КОНЕЦ ПАКЕТА ОЦИФРОВКИ',font=small,fill='#bfceb2');d.text((33,156),'ВЕРСИЯ  2.4',font=font,fill='#e8ca85')
   for i in range(16):d.rectangle((36+i*32,218,58+i*32,228),fill='#8ca494'if i<15 else '#d6ae6b')
 out=BytesIO();im.save(out,format='PNG');w.maps[n]=('image/png',out.getvalue());w.mat(n,'ffffff',.67,.02,n)
def equip(w):
 witness_bench(w);review_case_model(w);review_station_model(w)
 for role,y in UNIT.items():
  n='review_console_'+role[0];B=lambda m,p,s:w.box(n,m,p,s);T=lambda m,a,b,r,k=10:w.tube(n,m,a,b,r,k)
  dark='review_spine';B('darkmetal',(4.136,y,1.255),(.085,.36,.326));B('rubber',(4.082,y,1.253),(.030,.309,.251))
  # Both inactive screens share only a neutral menu; private inserts are separate grants.
  public='review_public_menu'
  if public not in w.maps:painted(w,public,[('СПРАВКА',41),('записи читального зала',23)],('304844','e5d6b1'),(350,137))
  west(w,n,public,4.063,y,1.263,.283,.178)
  for dy in (-.127,.127):B('steel',(4.168,y+dy,1.039),(.12,.015,.27))
  B('oak',(4.062,y,.959),(.29,.397,.036));B('darkmetal',(4.160,y,.871),(.085,.11,.15))
  # Hooks, ear cushions and wire are outside the monitor, not embedded in it. Headsets remain hung.
  h='review_headset_'+role[0];hc=(4.025,y-.248,1.338)
  B('steel',(4.105,y-.248,1.393),(.193,.024,.021));B('rubber',(4.016,y-.248,1.397),(.022,.032,.029))
  for i in range(15):
   a=pi*i/15;b=pi*(i+1)/15;w.tube(h,'darkmetal',(hc[0],hc[1]+.074*cos(a),hc[2]+.066*sin(a)),(hc[0],hc[1]+.074*cos(b),hc[2]+.066*sin(b)),.006,9)
  for side in (-1,1):w.tube(h,'rubber',(hc[0],hc[1]+side*.073,hc[2]-.005),(hc[0],hc[1]+side*.085,hc[2]-.005),.033,16);w.tube(h,'plaster',(hc[0],hc[1]+side*.086,hc[2]-.005),(hc[0],hc[1]+side*.088,hc[2]-.005),.023,12)
  for i in range(13):
   p0=(4.02+.008*sin(i*1.4),hc[1]-.079+.006*cos(i*1.4),1.31-i*.024);p1=(4.02+.008*sin((i+1)*1.4),hc[1]-.079+.006*cos((i+1)*1.4),1.31-(i+1)*.024);w.tube(h,'ink',p0,p1,.0026,7)
 # Existing grille by a dark interior transom, with back panel and real slots. No private contents.
 n='review_speaker';w.box(n,'ink',(4.16,-.64,1.60),(.068,.58,.41));w.box(n,'window',(4.116,-.64,1.63),(.025,.53,.32))
 for a in range(3):w.box(n,'steel',(4.096,-.84+.20*a,1.63),(.014,.013,.32))
 w.box(n,'darkmetal',(4.04,-.66,1.269),(.14,.213,.137))
 for j in range(9):w.box(n,'steel',(3.971,-.743+j*.020,1.268),(.003,.007,.084))
def local(w,role,phase):
 y=UNIT[role];n='review_monitor_'+role[0];key=('actor'if role=='denis'else 'cuff')if phase=='cart'else ('wave'if role=='denis'else 'packet')
 art(w,'review_'+key,key);west(w,n,'review_'+key,4.059,y,1.263,.282,.177)
 if role=='vera'and phase=='cart':
  w.box('review_rec_lamp','red',(4.059,y+.129,1.146),(.009,.015,.008));w.box('review_rec_lamp','amber',(4.055,y+.129,1.146),(.005,.010,.005))
def emit(root=ROOT):
 for phase in ('cart','help'):
  for role in UNIT:
   w=model();equip(w);local(w,role,phase)
   base=(root/'assets/visual/e05_ledger_end_neutral.glb').read_bytes()
   with tempfile.TemporaryDirectory()as td:
    q=Path(td)/'common.glb';w.emit(q);raw=cat_glb(base,q.read_bytes())
   (root/('assets/visual/e05_review_'+phase+'_'+role[0]+'.glb')).write_bytes(raw)
if __name__=='__main__':emit()
