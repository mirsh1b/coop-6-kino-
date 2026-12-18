"""Align game-only audio and video using a common in-game QA clock, not file mtimes."""
from __future__ import annotations
import argparse, json, statistics, subprocess
from pathlib import Path
N=38
def decode(frame):
 if len(frame)!=N*4*8:return None
 bit=[int(frame[4*N*4+4*i+1]>125) for i in range(N)]
 if bit[:4]!=[1,0,1,1] or bit[-3:]!=[0,1,0] or (sum(bit[4:34])%2)!=bit[34]:return None
 return int(''.join(map(str,bit[4:34])),2)
def align_root(folder):
 data=json.loads((folder/'technical.json').read_text(encoding='utf-8'));aligned={}
 for seat in ('denis','vera'):
  sub=folder/seat;media=[p for p in sub.glob('*.webm') if p.name!='game-mix.webm']
  if len(media)!=1:raise ValueError('one game-area recording required per seat')
  video=media[0];audio=sub/'game-mix.webm';clock=data['captureReferenceEpochMs']
  audioEvents=[json.loads(line) for line in (sub/'audio-clock.jsonl').read_text().splitlines()]
  starts=[e['t0EpochMs'] for e in audioEvents if e['kind']=='start'];end=[e['seq'] for e in audioEvents if e['kind']=='stop']
  if len(starts)!=1 or len(end)!=1:raise ValueError('capture not finalized')
  # Probe a few actual samples early and later; do not infer synchronization
  # merely because recording was enabled. ffmpeg reports original frame PTS.
  duration=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=nw=1:nk=1',str(video)]).decode())
  from_pts=[]
  probes=sorted(set([0,max(0,duration*.5-0.8),max(0,duration-2.0)]))
  for at in probes:
   # Seek and crop only the QA strip; interleaved stdout/stderr are kept on local disk.
   args=['ffmpeg','-hide_banner','-loglevel','info','-copyts','-ss',str(at),'-i',str(video),'-t','2','-an','-vf','crop=152:8:0:ih-8,format=gray,showinfo','-vsync','0','-f','rawvideo','-pix_fmt','gray','-']
   proc=subprocess.run(args,capture_output=True,check=True)
   import re
   times=[float(m.group(1)) for m in re.finditer(rb'pts_time:\s*([0-9.]+)',proc.stderr)]
   size=152*8
   amount=min(len(times),len(proc.stdout)//size)
   for i in range(amount):
    ref=decode(proc.stdout[i*size:(i+1)*size])
    if ref is not None:from_pts.append(ref/1000-times[i])
  if len(from_pts)<4:raise ValueError('no trustworthy common clock in video')
  # B-frames / clocks may repeat a frame under overload; retain range as evidence.
  median=statistics.median(from_pts);zero=clock/1000+median;offset=starts[0]/1000-zero
  dest=sub/'game-area-with-sound.mkv'
  subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(video),'-itsoffset',str(round(offset,6)),'-i',str(audio),'-map','0:v:0','-map','1:a:0','-c','copy',str(dest)],check=True)
  aligned[seat]={'matchedFrames':len(from_pts),'p50AudioOffsetS':round(offset,3),'videoClockSpanMs':round((max(from_pts)-min(from_pts))*1000),'clockQuality':'inspect capture jitter' if max(from_pts)-min(from_pts)>.1 else 'within 100 ms in sampled frames','durationS':round(duration,3),'file':dest.name}
 (folder/'alignment.json').write_text(json.dumps(aligned,indent=2),encoding='utf-8');return aligned
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('local_capture',type=Path);print(align_root(p.parse_args().local_capture))
