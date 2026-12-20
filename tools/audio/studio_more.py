"""Reviewed offline studio backends. Models never enter the game or receive player input."""
from __future__ import annotations
import hashlib,json,math,re
from types import SimpleNamespace
import numpy as np
from scipy.signal import resample_poly
from audio_master import RATE,ROOT
def verify(path,h):
    with open(path,'rb') as f:actual=hashlib.file_digest(f,'sha256').hexdigest()
    if actual!=h:raise ValueError('wrong synthesis model '+path.name)
def ort_session(path,threads):
    import onnxruntime as ort
    opts=ort.SessionOptions();opts.intra_op_num_threads=threads;opts.inter_op_num_threads=1
    opts.add_session_config_entry('session.intra_op.allow_spinning','0')
    return ort.InferenceSession(str(path),sess_options=opts,providers=['CPUExecutionProvider'])
def resample(y,sr):
    n=math.gcd(RATE,sr)
    return resample_poly(np.asarray(y).reshape(-1),RATE//n,sr//n).astype(np.float32)
class Other:
    def __init__(self,dir,threads):
        import onnxruntime as ort
        ort.disable_telemetry_events()
        self.dir=dir;self.threads=threads;self.instances={};self.words=set()
    def speak(self,group,name,text):
        instances=self.instances
        if group=='super':
            if group not in instances:
                from supertonic import TTS
                instances[group]=TTS(model='supertonic-3',model_dir=self.dir/'super',auto_download=False,
                    intra_op_num_threads=self.threads,inter_op_num_threads=1)
            t=instances[group]
            wav,_=t.synthesize(text.replace('+',''),voice_style=t.get_voice_style(name),lang='ru',speed=1.,total_steps=8)
            return resample(wav,t.sample_rate)
        if group=='piper':
            from piper_tts import PiperVoice
            from piper_tts.config import PiperConfig,SynthesisConfig
            k=group+':'+name
            if k not in instances:
                d=self.dir/'piper';path=d/(name+'.onnx');verify(path,{'denis':'879bc365cb14d1380e3f5ed6044162ccf54c99f6161871569b7f830aec3ce841','dmitri':'9ed9941bac7373f2ec1be36627e0e71a349a59ca5522d4363fd50701db05193a'}[name])
                instances[k]=PiperVoice(session=ort_session(path,self.threads),
                    config=PiperConfig.from_dict(json.loads((d/(name+'.onnx.json')).read_text())))
            v=instances[k]; words=text.replace('+','')
            chunks=[c.audio_float_array for c in v.synthesize(words,SynthesisConfig(normalize_audio=False))]
            return resample(np.concatenate(chunks),v.config.sample_rate)
        if group=='tinyru':
            if name!='M':raise ValueError('unapproved tinyru speaker '+name)
            if group not in instances:
                from tiny_voca_ru.infer import OnnxSynthesizer
                graph=self.dir/'tinyru'/'onnx'/'model.onnx'
                verify(graph,'52427c7cba5cd0ae92634d93fd52ed7fb42935617bb3393f0d89a9d069210f42')
                synth=OnnxSynthesizer(graph,providers=['CPUExecutionProvider'])
                # Keep the pinned frontend and identical graph/input schema, but bound
                # the offline synthesis session instead of using the default machine-wide pool.
                synth.session=ort_session(graph,self.threads)
                instances[group]=synth
            result=instances[group].synthesize(text,voice='M',stress='none',speed=1.,pitch_shift=0.,seed=0)
            return resample(result.audio,result.sample_rate)
        if group=='utrobin':
            if group not in instances:
                d=self.dir/'utral';verify(d/'model.onnx','03ee7618a7c7930dde43489153a6e21f6619eec6a5497aed551ddd29b10eb15c')
                instances[group]=(ort_session(d/'model.onnx',self.threads),json.loads((d/'vocab.json').read_text()))
            session,vocab=instances[group]; chars=[vocab.get(c,vocab['<unk>']) for c in text.lower()]
            # VitsTokenizer with add_blank=True intersperses token 0 at odd gaps and both ends.
            ids=np.zeros((1,2*len(chars)+1),dtype=np.int64);ids[0,1::2]=chars
            y=session.run(None,{'input_ids':ids,'attention_mask':np.ones_like(ids),'sid':np.array([int(name)],dtype=np.int64)})[0]
            return resample(y,16000)
        if group=='vosk':
            from vosk_tts import Synth
            from tokenizers.implementations import BertWordPieceTokenizer
            if group not in instances:
                d=self.dir/'vosk'/'vosk-model-tts-ru-0.9-multi'
                verify(d/'model.onnx','0fa5a36b22a8bf7fe7179a3882c6371d2c01e5317019e717516f892d329c24b9')
                # Keep only actually requested vocabulary in memory. Same most probable pronunciation
                # as the reference Vosk loader. User-provided + stresses still take precedence.
                words=self.words|set(re.findall(r'[а-яё]+',text.lower()))
                dic={};prob={}
                with (d/'dictionary').open(encoding='utf-8') as f:
                    for l in f:
                        word,score,phones=l.split(maxsplit=2)
                        if word in words and float(score)>prob.get(word,-1):
                            dic[word]=phones;prob[word]=float(score)
                model=SimpleNamespace(config=json.loads((d/'config.json').read_text()),dic=dic,
                    onnx=ort_session(d/'model.onnx',self.threads),bert_onnx=ort_session(d/'bert/model.onnx',self.threads),
                    tokenizer=BertWordPieceTokenizer(vocab=str(d/'bert/vocab.txt'),unk_token='[UNK]',lowercase=False))
                instances[group]=Synth(model)
            y=instances[group].synth_audio(text.replace('«','').replace('»',''),speaker_id=int(name)).astype(np.float32)/32768.
            return resample(y,22050)
        raise ValueError(f'Unsupported voice {group}:{name}')
