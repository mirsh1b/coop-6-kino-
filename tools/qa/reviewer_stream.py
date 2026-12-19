"""One seat only: segment the actual recorded page and game bus for live review.
Copy encoded packets; do not capture another window, request a microphone, slow
the game, synthesize a missing frame, combine clocks, or infer artistic approval.
The complete originals remain intact. Each completed CSV row names a closed clip.
"""
from pathlib import Path
import asyncio,json,shutil,time,tempfile,os
PATTERNS={'viewport':'page*.webm','game-mix':'game-mix.webm'}
async def copy_stream(source,folder,kind,closed,segment_seconds=6):
 folder.mkdir(parents=True,exist_ok=True)
 end_tries=0
 while True:
  found=list(source.glob(PATTERNS[kind]))
  if len(found)>1:raise RuntimeError('ambiguous source in one role folder')
  if found and found[0].stat().st_size>0:break
  if closed.is_set():
   end_tries+=1
   if end_tries>4:raise RuntimeError('missing real '+kind)
  await asyncio.sleep(.2)
 out=folder/kind;out.mkdir(exist_ok=True)
 cmd=['ffmpeg','-hide_banner','-v','error','-nostdin','-threads','1','-i','pipe:0','-map','0:v:0' if kind=='viewport' else '0:a:0','-c','copy','-f','segment','-segment_format','webm','-segment_time',str(segment_seconds),'-segment_list','closed.csv','-segment_list_type','csv','-segment_list_flags','+live','-reset_timestamps','1','clip-%06d.webm']
 total=0;idle=0
 with (out/'decoder.log').open('wb') as log:
  proc=await asyncio.create_subprocess_exec(*cmd,cwd=out,stdin=asyncio.subprocess.PIPE,stdout=asyncio.subprocess.DEVNULL,stderr=log)
  try:
   with found[0].open('rb') as f:
    while True:
     chunk=f.read(131072)
     if chunk:
      proc.stdin.write(chunk);await proc.stdin.drain();total+=len(chunk);idle=0
     else:
      if proc.returncode is not None:raise RuntimeError('technical streaming reader stopped')
      if closed.is_set():idle+=1
      if idle>=4:break
      await asyncio.sleep(.18)
  finally:
   if not proc.stdin.is_closing():proc.stdin.close()
   try:rc=await asyncio.wait_for(proc.wait(),10)
   except asyncio.TimeoutError:proc.kill();await proc.wait();raise RuntimeError('review segment writer timeout')
 if rc or not (out/'closed.csv').exists():raise RuntimeError('cannot confirm closed '+kind+' clips')
 return {'kind':kind,'copiedInputBytes':total,'closedSegments':len((out/'closed.csv').read_text().splitlines())}
async def follow(run,seat,closed,segment_seconds=6):
 if seat not in ('denis','vera'):raise ValueError('seat')
 run=Path(run).resolve();src=run/seat;dst=run/'role-inputs'/seat/'view'
 if not shutil.which('ffmpeg'):return {'available':False,'reason':'FFmpeg not installed in test environment'}
 dst.mkdir(parents=True,exist_ok=True)
 (dst/'READ_ME.txt').write_text('Только ваш ракурс и ваш игровой звук. Открывайте готовые отрезки из viewport/closed.csv и game-mix/closed.csv. Строки появляются после закрытия. Это две отдельные записи; их временные метки не служат измерением липсинка без скорректированных часов. Если источник недоступен, не ставьте «проверено».\n',encoding='utf-8')
 results=await asyncio.gather(*(copy_stream(src,dst,k,closed,segment_seconds) for k in PATTERNS),return_exceptions=True)
 r={'seat':seat,'copiedRealPackets':True,'audioVisuallyAligned':False,'available':all(isinstance(x,dict) for x in results),'streams':[x if isinstance(x,dict) else {'error':type(x).__name__} for x in results]}
 (dst/'technical.json').write_text(json.dumps(r,indent=2)+'\n');return r
