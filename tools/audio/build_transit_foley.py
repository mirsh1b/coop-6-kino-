"""Original finite civilian transport cues, kept below dialogue and never looped."""
from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import build_foley as b
from audio_master import ROOT, pack, write_json


def smooth(x):
    p = np.clip(x, 0, 1)
    return p*p*(3-2*p)


def boat():
    t = b.t
    # An idle electric launch leaves a berth: quiet drive under an irregular
    # wash and a brief echo of water against the side of the landing.
    raise_drive = smooth((t-0.8)/2.2)
    distance = 1-.7*smooth((t-3.1)/2.1)
    pitch = 57.4+5.6*raise_drive+.22*np.sin(t*5.2)
    drive = .018*(b.tone(pitch)+.43*b.tone(2.003*pitch)+.18*b.tone(3.017*pitch))
    water = b.band(185,1100); spray = b.band(1050,3200)
    lapping = np.zeros_like(t)
    for at, strength, tail in ((.21,.65,.38),(1.06,.77,.31),(1.91,.56,.42),(2.87,1.,.51),(3.98,.70,.46),(4.77,.48,.56)):
        lapping += strength*(.026*water*b.decay(at,.083,tail)+.008*spray*b.decay(at+.12,.073,.25))
    return (distance*drive+lapping+.003*water)*smooth(t/.35)*smooth((6-t)/.8)


def airliner():
    t = b.t
    # Heard at a distance behind a window: a broad wake below the midrange of
    # speech. No alarm, hard hit, sharp whistle or real aircraft recording.
    passby = np.exp(-.5*((t-3.24)/1.21)**2)
    bend = smooth((t-1.6)/3.35)
    f = 118.2-15.5*bend+.11*np.sin(t*2.7)
    motor = .015*(b.tone(f)+.53*b.tone(2.016*f,.6)+.19*b.tone(2.84*f,1.1))
    body = .023*b.band(105,480)+.009*b.band(430,1150)
    return (motor+body)*passby*smooth(t/.61)*smooth((6.8-t)/.98)


ROWS = [('FX.21',6.0,boat,'passenger-launch-leaves-berth'),
        ('FX.22',6.8,airliner,'distant-civil-airliner-behind-glass')]


def build(root: Path):
    target = root/'audio/foley.json'
    catalog = json.loads(target.read_text(encoding='utf-8'))
    for cue, seconds, fn, description in ROWS:
        mono = b.finish(b.render(cue,seconds,fn),loop=False)
        asset = pack(mono,assets=root/'assets/audio')
        catalog[cue] = dict(asset,bus='ambience',loop=False,description=description)
        print(cue,asset['durationMs'],asset['url'])
    write_json(target,catalog)


if __name__ == '__main__':
    build(ROOT)
