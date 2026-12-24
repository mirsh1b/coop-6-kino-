"""One finite High sample lane. Logs expose only counts and encrypted review sheets."""
import base64, io, json, os, subprocess, sys, tempfile, zipfile
from pathlib import Path
from PIL import Image,ImageDraw
root=Path(__file__).resolve().parents[2]; group=int(sys.argv[1]); count=4
catalog=json.loads((root/'qa/U24_PAIRED_WIRE.json').read_text())['scenes']
scene_ids=sorted(catalog)[group::count]; failures=[]
with tempfile.TemporaryDirectory() as td:
 tmp=Path(td); launcher=tmp/'chrome-high';launcher.write_text('#!/bin/sh\nexec /usr/bin/google-chrome "$@" --use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader --no-sandbox\n');launcher.chmod(0o700)
 for gid in scene_ids:
  out=tmp/gid; cmd=[sys.executable,'-B',str(root/'tools/qa/playable_slices.py'),'--root',str(root),'--out',str(out),'--browser',str(launcher),'--scenes',gid,'--width','640','--height','360']
  try:
   subprocess.run(cmd,check=False,timeout=145,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
   d=json.loads((out/(gid+'.json')).read_text());sheet=Image.new('RGB',(960,294));pen=ImageDraw.Draw(sheet)
   for i,role in enumerate(('denis','vera')):
    seat=d['seats'][role]
    for j,s in enumerate(seat.get('images',[])[:4]):
     original=Image.open(out/s['file']).convert('RGB');original.thumbnail((239,135));sheet.paste(original,(j*240,i*147));pen.text((j*240,i*147+134),str(seat['sceneTimesMs'][j]),fill='white')
   buf=io.BytesIO();sheet.save(buf,'JPEG',quality=78,optimize=True)
   bundle=io.BytesIO()
   with zipfile.ZipFile(bundle,'w',zipfile.ZIP_DEFLATED) as z:
    z.writestr(gid+'.json',json.dumps(d));z.writestr(gid+'.jpg',buf.getvalue())
   proc=subprocess.run(['openssl','cms','-encrypt','-aes-256-gcm','-binary','-outform','DER',str(root/'qa/scene-review.pem')],input=bundle.getvalue(),capture_output=True,check=True)
   payload=base64.b64encode(proc.stdout).decode()
   for n in range(0,len(payload),6000):print('P52SEALED',gid,n//6000,payload[n:n+6000],flush=True)
   print('P52RESULT',gid,'two-native' if d['bothSampled'] else 'incomplete',flush=True)
   if not d['bothSampled']:failures.append(gid)
  except (subprocess.SubprocessError,OSError,ValueError,KeyError) as e:
   print('P52RESULT',gid,type(e).__name__,flush=True);failures.append(gid)
 print('P52TOTAL',len(scene_ids)-len(failures),len(scene_ids),flush=True)
