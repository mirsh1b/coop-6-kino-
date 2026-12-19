"""Independent acoustic comparison of this project's SYNTHETIC audition cast only.
Test three unrelated readings per character. No upload, reference-speaker list, raw embedding export,
identification of people, human-voice authentication, or claim to have listened.
"""
from __future__ import annotations
import argparse,hashlib,json,subprocess
from pathlib import Path
import numpy as np
from audio_master import ROOT
SHA='7bb2f06e9df17cdf1ef14ee8a15ab08ed28e8d0ef5054ee135741560df2ec068'
SOURCE='https://huggingface.co/Wespeaker/wespeaker-voxceleb-resnet34-LM/resolve/f0c48c298fd835726c27956a5d617bad7115627e/voxceleb_resnet34_LM.onnx'

def norm(x):return x/max(1e-10,np.linalg.norm(x))
def go(root,model,threads=1):
    import onnxruntime as ort,kaldi_native_fbank as knf
    if hashlib.sha256(model.read_bytes()).hexdigest()!=SHA:raise ValueError('unrecognized build-only measurement model')
    ort.disable_telemetry_events();op=ort.SessionOptions();op.intra_op_num_threads=threads;op.inter_op_num_threads=1;op.add_session_config_entry('session.intra_op.allow_spinning','0')
    sess=ort.InferenceSession(str(model),sess_options=op,providers=['CPUExecutionProvider']);opts=knf.FbankOptions();opts.frame_opts.dither=0;opts.frame_opts.samp_freq=16000;opts.frame_opts.frame_length_ms=25;opts.frame_opts.frame_shift_ms=10;opts.frame_opts.window_type='hamming';opts.mel_opts.num_bins=80;opts.use_energy=False
    def estimate(y):
        fb=knf.OnlineFbank(opts);fb.accept_waveform(16000,(y*32768).tolist());fb.input_finished();x=np.stack([fb.get_frame(n) for n in range(fb.num_frames_ready)]).astype(np.float32);x-=x.mean(axis=0);v=sess.run(['embs'],{'feats':x[None,:,:]})[0].reshape(-1);return norm(v)
    audio=root/'audio';vmap=json.loads((audio/'voices.json').read_text());manifest=json.loads((audio/'casting/manifest.json').read_text());assert set(vmap)==set(manifest) and len(set(vmap.values()))==len(vmap)
    keys=sorted(manifest);m=[]
    for key in keys:
        v=manifest[key];assert v['voiceId']==vmap[key] and [a['take'] for a in v['sections']]==['direct','comic','pressure'];f=audio/'casting/takes'/v['file'];assert hashlib.sha256(f.read_bytes()).hexdigest()==v['sha256'];wave=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(f),'-ac','1','-ar','16000','-f','f32le','-']),'<f4')
        m.append([estimate(wave[16*a['atMs']:16*a['endMs']]) for a in v['sections']]);
    m=np.asarray(m);issues=[];rows=[];wins=0
    for a in range(3):
        b,c=[z for z in range(3) if z!=a];ref=np.array([norm(v) for v in m[:,b]+m[:,c]]);dist=m[:,a]@ref.T
        for i,k in enumerate(keys):
            same=float(dist[i,i]);other=dist[i].copy();other[i]=-10;j=int(np.argmax(other));margin=same-float(other[j]);hit=bool(margin>0);wins+=int(hit);row={'role':k,'take':('direct','comic','pressure')[a],'same':round(same,4),'nearestOther':keys[j],'other':round(float(other[j]),4),'margin':round(margin,4),'top1':hit};rows.append(row)
            if not hit or margin<.05:issues.append(row)
    return {'actors':len(keys),'heldOutTakes':3*len(keys),'top1Matches':wins,'possibleConfusions':issues,'worstMargin':min(r['margin'] for r in rows),'modelSha256':SHA,'humanListening':False,'limits':'A synthetic-cast, fixed-phrase acoustic discriminability check. Not a blind listening test or a universal identity claim.','observations':rows}
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--root',type=Path,default=ROOT);a.add_argument('--model',type=Path,required=True);a.add_argument('--out',type=Path,required=True);a.add_argument('--threads',type=int,default=1);args=a.parse_args();d=go(args.root,args.model,args.threads);args.out.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');print({k:v for k,v in d.items() if k not in ('observations','possibleConfusions')});print('Ambiguous cases:',d['possibleConfusions'])
