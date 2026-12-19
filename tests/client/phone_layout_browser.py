"""Measure the actual game DOM and stylesheet in Chromium, separately from
watching the true motion in each shot. No camera, secret, or gameplay shortcut."""
import os
from playwright.sync_api import sync_playwright
from player_browser import host
with host() as (url,_),sync_playwright() as pw:
 kw={'headless':True,'args':['--disable-dev-shm-usage']}
 if os.getenv('P52_BROWSER'):kw['executable_path']=os.environ['P52_BROWSER']
 b=pw.chromium.launch(**kw)
 try:
  for w,h in [(1920,1080),(960,540),(640,360),(390,844)]:
   p=b.new_page(viewport={'width':w,'height':h});p.goto(url);p.wait_for_load_state('networkidle');v=p.evaluate('''async()=>{const {Inserts}=await import('/core/inserts.mjs');document.querySelector('#screen').hidden=false;document.querySelector('#lobby').hidden=true;const f=document.querySelector('#frame'),group=new Inserts(f),nodes=[];
   for(const z of [null,[.04,.17,.22,.38],[.1,.1,.14,.12]]){const input={kind:'phone',title:'Район / сегодня',lines:['Короткая городская заметка.','Здесь есть ещё одна запись с источником.','Последняя строка остаётся целой.']};if(z)input.safeZone=z;if(z?.[2]===.14)input.lines.push('Проверяем крупный шрифт и длинный текст без перекрытия лица и без обрезки.');
    group.draw({frame:'phone',insert:input},false);const R=n=>{const r=n.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]};nodes.push({mode:f.dataset.insertLayout,frame:R(f),picture:R(f.querySelector('.picture')),card:R(group.el),clipped:group.el.scrollWidth>group.el.clientWidth+1,last:group.el.lastElementChild.textContent});}group.clear();return{nodes,cleared:!f.dataset.insertLayout};}''')
   assert v['cleared']
   for i,r in enumerate(v['nodes']):
    a=r['picture'];c=r['card'];f=r['frame'];assert not r['clipped'] and r['last'];assert all(c[n]>=f[n]-.5 for n in (0,1)) and all(c[n]<=f[n]+.5 for n in (2,3)),(w,r)
    if i!=1:assert r['mode']=='rail',(w,r)
    if r['mode']=='rail':assert (a[2]+1<=c[0] or a[3]+1<=c[1]) and abs((a[2]-a[0])/(a[3]-a[1])-16/9)<.004,(w,r)
    else:assert c[2]<=f[0]+(f[2]-f[0])*.26+1 and c[3]<=f[1]+(f[3]-f[1])*.55,(w,r)
   print(w,h,[r['mode'] for r in v['nodes']]);p.close()
 finally:b.close()
