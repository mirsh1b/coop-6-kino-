"""Original close foley and quiet room bed for a public reading room; no voice or music."""
import json
import numpy as np
import build_foley as b
from audio_master import ROOT, pack, write_json


def room():
    # Ventilation returned through a small grille; the glass reflects a diffuse low street bed.
    # No chiming clock or signature footstep to call attention to the loop.
    t = b.t
    humm = b.tone(88.1+.08*np.sin(.43*t))+.24*b.tone(176.5)
    air = b.band(140,650); road = b.band(66,220); glass = b.band(710,1700)
    return .0041*humm+.0065*air+.0043*road*(.78+.22*np.sin(.31*t))+.0015*glass


def box():
    # Offset broad, low contacts for the two corners; no heavy cinematic hit.
    t = b.t
    rasp=b.band(420,2150); flex=b.band(160,610); grain=b.band(2000,5100)
    sound=.012*rasp*b.decay(.04,.04,.16)+.009*grain*b.decay(.08,.013,.055)
    for at,v in ((.24,1),(.296,.54)):
        sound+=v*(.050*b.tone(139+22*np.exp(-np.maximum(t-at,0)*26))+.058*flex)*b.decay(at,.003,.075)
    return sound+.011*rasp*b.decay(.42,.038,.16)


def mitten():
    # Fabrics slide over one another then settle; no zip or invented dialogue.
    coarse=b.band(360,1800); fine=b.band(1300,5100); sound=np.zeros_like(b.t)
    for at,v,a,r in ((.08,.67,.087,.17),(.40,.98,.054,.21),(.79,.48,.054,.14)):
        sound+=v*(.033*coarse+.011*fine)*b.decay(at,a,r)
    return sound


def thimble():
    # Thin, dull copper rolls on soft card. Angular ticks only; the hand damps
    # the last vibration. It never has a hard second impact on the tabletop.
    t=b.t;paper=b.band(380,1720);soft=b.band(250,980)
    dry=.009*paper*np.sin(np.pi*np.clip((t-.05)/.95,0,1))**1.4
    for at,v in ((.11,.65),(.23,1),(.39,.92),(.57,.74),(.79,.62),(.99,.33)):
        mode=b.tone(1025,.5)+.37*b.tone(1616,.2)+.18*b.tone(2441,.64)
        dry+=v*(.021*mode*b.decay(at,.0018,.031)+.019*paper*b.decay(at,.003,.022))
    damping=np.clip((1.07-t)/.043,0,1)
    return dry*damping+.015*soft*b.decay(1.039,.012,.043)


ROWS=[('FX.23',17.32,room,True,'public-reading-room-air-and-distant-street'),
      ('FX.24',1.06,box,False,'soft-cardboard-base-set-down'),
      ('FX.25',1.30,mitten,False,'knitted-pair-folded-into-cloth'),
      ('FX.26',1.31,thimble,False,'small-metal-roll-on-card-caught-in-hand')]


def build(root=ROOT):
    target=root/'audio/foley.json'; catalog=json.loads(target.read_text(encoding='utf-8'))
    for cue,seconds,fn,loop,description in ROWS:
        wave=b.finish(b.render(cue,seconds,fn),loop)
        asset=pack(wave,assets=root/'assets/audio')
        catalog[cue]=dict(asset,bus='ambience',loop=loop,description=description)
        print(cue,asset['durationMs'],asset['url'])
    write_json(target,catalog)


if __name__=='__main__':build()
