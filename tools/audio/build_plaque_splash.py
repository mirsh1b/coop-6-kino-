"""One original wet sign landing, followed by its physically smaller rebound.

These are two contacts of the same visible plaque, not the private glass
reference or a replay of the caller's recording. No samples or voice input.
"""
from pathlib import Path
import argparse
import json
import numpy as np
from scipy import signal
from audio_master import RATE, ROOT, pack, rms, write_json

KEY = 'FX.56'
DESC = 'wet-sign-flat-contact-and-short-edge-return'
DURATION_MS = 388
REBOUND_MS = 260

def render():
    t = np.arange(round(DURATION_MS * RATE / 1000), dtype=float) / RATE
    rng = np.random.default_rng(202112562)
    def noise(low, high):
        y = signal.sosfilt(signal.butter(3, [low, high], btype='bandpass',
                                        fs=RATE, output='sos'), rng.standard_normal(len(t)))
        return y / rms(y)
    def pulse(start, rise, decay):
        u = np.maximum(0., t - start)
        return (1. - np.exp(-u / rise)) * np.exp(-u / decay)
    def contact(at, weight, second=False):
        u = np.maximum(0., t - at)
        # Shallow water damps the ring. The board flexes, a broad splash
        # follows the first lip, and its spring-back meets the road at +260ms.
        phases = [(156., .52, .042), (248., .31, .035), (431., .20, .026)]
        body = sum(a * np.sin(2*np.pi*(f*u + 1.0*(1.-np.exp(-u/.026)))) *
                   pulse(at, .0014, d) for f,a,d in phases)
        edge = noise(350, 1550) * pulse(at + .002, .0017, .019)
        film = noise(970, 4850) * pulse(at + .002, .0035, .033 if not second else .018)
        drops = (.22 * noise(1650, 5300) * pulse(at + .026, .0018, .009) +
                 .13 * noise(1380, 4000) * pulse(at + .049, .0028, .011))
        return weight * (body + .32*edge + (.28 if not second else .12)*film +
                         (drops if not second else 0.))
    x = contact(.001, 1.) + contact(REBOUND_MS/1000+.001, .36, True)
    # First 30ms is the contact accent, not an alarm. The secondary bounce
    # stays meaningfully softer and completes before existing radio starts.
    x *= .041 / rms(x[:round(.030*RATE)])
    edge = np.clip((DURATION_MS/1000 - t)/.045, 0., 1.)
    return (x*edge*edge*(3-2*edge)).astype(np.float32)

def build(root):
    f = root/'audio/foley.json'; bank = json.loads(f.read_bytes())
    if KEY in bank and bank[KEY].get('description') != DESC:
        raise ValueError(f'{KEY} occupied')
    entry = pack(render(), assets=root/'assets/audio')
    assert entry['durationMs'] == DURATION_MS
    bank[KEY] = dict(entry, bus='ambience', loop=False, description=DESC)
    write_json(f, bank); print(KEY, entry)
if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('--root', type=Path, default=ROOT)
    build(p.parse_args().root.resolve())
