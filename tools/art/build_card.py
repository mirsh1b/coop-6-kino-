"""Generate artwork for the authorised private physical prop (not an overlay)."""
import os
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
root=Path(os.environ['PATROL_ART_OUTPUT']);root.mkdir(parents=True,exist_ok=True)
font=Path(os.environ.get('PATROL_ART_FONT','/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'))
f=lambda size:ImageFont.truetype(str(font),size)
im=Image.new('RGB',(480,648),'#efe9ce');d=ImageDraw.Draw(im)
d.rectangle((20,20,460,628),outline='#a89c70',width=2);d.rectangle((26,26,454,622),outline='#c1b893',width=1)
d.text((46,45),'МУНИЦИПАЛЬНАЯ СЛУЖБА',font=f(16),fill='#5b635b');d.text((47,73),'52',font=f(68),fill='#2d4748')
d.text((152,85),'ВЫПИСКА',font=f(27),fill='#3e4543');d.text((152,119),'№ 12   /   ПАТРУЛЬ',font=f(16),fill='#575c50')
d.line((47,174,433,174),fill='#68766e',width=3)
for y,txt,size in [(211,'КЛИМОВ Д.  •  ЗОРИНА В.',25),(271,'ЗА СПАСЕНИЕ',32),(311,'УТОПАЮЩЕГО',32),(411,'СЕГОДНЯ,  19:40',32),(463,'ПАРКОВКА ТЦ',21)]:d.text((47,y),txt,font=f(size),fill='#374340')
d.line((48,547,385,547),fill='#9d9a83',width=2);d.line([(232,548),(260,515),(249,556),(273,537),(290,542),(279,549),(301,523),(297,545),(324,535),(331,544),(367,536)],fill='#395c82',width=4)
im.save(root/'card01.png',optimize=True)
