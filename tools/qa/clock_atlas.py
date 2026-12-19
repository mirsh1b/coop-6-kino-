"""Private diagnostic: recover the per-frame QA stamp before selecting real viewport frames.
Never invent intermediates, correct the film speed, play audio, or promote a still to QA acceptance.
"""
from pathlib import Path
import argparse, csv, io, json, statistics, subprocess, sys
from PIL import Image,ImageDraw
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mux_capture import decode
def source_frames(video):
 timing=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','frame=best_effort_timestamp_time','-of','csv=p=0',str(video)]).decode()
 pts=[float(v.split(',')[0]) for v in timing.splitlines() if v and v[0].isdigit()]
 raw=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-threads','1','-i',str(video),'-an','-filter_threads','1','-vf','crop=152:8:0:ih-8,format=gray','-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','-'])
 width=152*8
 if len(raw)!=len(pts)*width:raise ValueError('frame clocks do not correspond')
 rows=[];prev=-1
 for n,t in enumerate(pts):
  v=decode(raw[n*width:(n+1)*width])
  if v is not None and v>=prev:
   rows.append((n,t,v));prev=v
 if len(rows)<4:raise ValueError('clock strip unavailable')
 return rows
def fetch(video,ids,w,h):
 unique=sorted(set(ids));expr='+'.join('eq(n,%d)'%i for i in unique)
 raw=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-threads','1','-i',str(video),'-an','-filter_threads','1','-vf',"select='"+expr+"',scale="+str(w)+':'+str(h),'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'])
 size=w*h*3
 if len(raw)!=len(unique)*size:raise ValueError('wrong number of selected frames')
 return {i:Image.frombytes('RGB',(w,h),raw[j*size:(j+1)*size]) for j,i in enumerate(unique)}
def atlas(folder,scene,positions,out):
 if len(positions) not in range(1,17):raise ValueError('1–16 timestamps per sheet')
 meta=json.loads((folder/'technical.json').read_text());epoch=meta['captureReferenceEpochMs']
 w,h=320,180;image=Image.new('RGB',(w*len(positions),(h+24)*2),(24,24,24));pen=ImageDraw.Draw(image);allrows=[]
 for j,seat in enumerate(('denis','vera')):
  sub=folder/seat;videos=[f for f in sub.glob('*.webm') if f.name!='game-mix.webm']
  if len(videos)!=1:raise ValueError('one recorded viewport per role is required')
  video=videos[0];clock=source_frames(video);trace=json.loads((sub/'actual-frames.json').read_text())['frames']
  trace=[v for v in trace if v.get('visible') and v.get('scene')==scene]
  if not trace:raise ValueError('requested scene missing from actual submitted trace')
  wanted=[]
  for t in positions:
   moment=min(trace,key=lambda r:abs(r['pos']-t))
   goal=moment['nextBeatEpochMs']-epoch;row=min(clock,key=lambda r:abs(r[2]-goal))
   if abs(row[2]-goal)>250 or abs(moment['pos']-t)>250:raise ValueError('recorded evidence too distant')
   wanted.append((row,moment));allrows.append({'seat':seat,'requestMs':t,'submittedPositionMs':moment['pos'],'decodedSourceFrame':row[0],'sourcePtsS':row[1],'stampDistanceMs':round(row[2]-goal)})
  pics=fetch(video,[r[0] for r,_ in wanted],w,h)
  for i,(r,m) in enumerate(wanted):
   x=i*w;y=j*(h+24);image.paste(pics[r[0]],(x,y));pen.text((x+3,y+h+3),f"{seat} | {scene} | submitted {m['pos']/1000:.03f}s",fill='white')
 out.parent.mkdir(parents=True,exist_ok=True);image.save(out)
 out.with_suffix('.json').write_text(json.dumps({'build':meta['build'],'evidence':'discrete diagnostic samples, not a continuous viewing or listening signoff','frames':allrows},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('scene');p.add_argument('positions',nargs='+',type=int);p.add_argument('--out',required=True,type=Path);a=p.parse_args();atlas(a.folder,a.scene,a.positions,a.out)
