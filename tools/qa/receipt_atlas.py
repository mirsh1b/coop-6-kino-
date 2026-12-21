"""Locate real encoded images around independent, role-local ACK evidence.
A viewport stamp and an ACK receipt are separate observations. Never label this precise physical PTS.
No invented missing view or requested position. This script fails closed at sparse evidence.
"""
from pathlib import Path
import argparse,json,sys
def pick(rows,frames,rev,target,epoch,pos_tolerance=250,stamp_tolerance=250):
    matches=[r for r in rows if r[0]==rev and abs(r[1]-target)<=pos_tolerance]
    if not matches:raise ValueError('no sufficiently close reported scene position')
    options=[]
    for r in matches:
        start,end=r[2]-epoch,r[3]-epoch
        if not frames:continue
        point=min(frames,key=lambda q:(max(start-q[2],q[2]-end,0),abs(q[2]-(start+end)/2)))
        distance=max(start-point[2],point[2]-end,0)
        if distance<=stamp_tolerance:options.append((abs(r[1]-target),distance,-min(r[4],2),r,point))
    if not options:raise ValueError('no encoded viewport stamp close to observed receipt')
    _,distance,_,r,point=min(options)
    return dict(rev=rev,requestedPositionMs=target,reportedPositionMs=r[1],requests=r[4],firstObservedMs=r[2]-epoch,lastObservedMs=r[3]-epoch,sourceVideoFrame=point[0],sourceVideoPtsSeconds=point[1],decodedWallStampMs=point[2],outsideReceiptIntervalMs=distance)
def build(folder,scene,rev,positions,out):
    from clock_atlas import fetch,source_frames
    from PIL import Image,ImageDraw
    folder=Path(folder); out=Path(out);manifest=folder/'technical.json' if (folder/'technical.json').is_file() else folder/'capture-start.json';meta=json.loads(manifest.read_bytes());epoch=meta['captureReferenceEpochMs']
    if not (1<=len(positions)<=14 and meta.get('capture') and meta.get('initialScene')==scene):raise ValueError('targeted scene capture required')
    w,h=320,180;image=Image.new('RGB',(w*len(positions),2*(h+32)),'#202229');draw=ImageDraw.Draw(image);allrows=[]
    for y,role in enumerate(('denis','vera')):
        sub=folder/role;videos=list(sub.glob('page*.webm'))
        if len(videos)!=1:raise ValueError('one original game viewport required')
        if (sub/'reported-presentation.json').is_file():ledger=json.loads((sub/'reported-presentation.json').read_bytes())
        else:
            from presentation_receipts import recover_journal
            ledger=recover_journal(sub/'observed-ACK.jsonl')
        if ledger.get('schema')!=1:raise ValueError('unknown ledger')
        frames=source_frames(videos[0]);points=[pick(ledger['runs'],frames,rev,t,epoch) for t in positions]
        imgs=fetch(videos[0],[r['sourceVideoFrame'] for r in points],w,h)
        for x,r in enumerate(points):
            image.paste(imgs[r['sourceVideoFrame']],(w*x,(h+32)*y));draw.text((w*x+2,(h+32)*y+h+2),f"{role} ACK {r['reportedPositionMs']/1000:.03f}s | encoded PTS {r['sourceVideoPtsSeconds']:.02f}s",fill='white')
            allrows.append({'seat':role,**r})
    out.parent.mkdir(parents=True,exist_ok=True);image.save(out)
    out.with_suffix('.json').write_text(json.dumps({'build':meta['build'],'scene':scene,'evidence':'real decoded viewport near host-observed receipt; not a precise presentation, listening, or continuous viewing signoff','completedCaptureReportPresent':(folder/'technical.json').is_file(),'samples':allrows},indent=2))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('folder',type=Path);a.add_argument('scene');a.add_argument('rev',type=int);a.add_argument('positions',nargs='+',type=int);a.add_argument('--out',required=True,type=Path);s=a.parse_args();build(s.folder,s.scene,s.rev,s.positions,s.out)
