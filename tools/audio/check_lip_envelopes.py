"""Read-only timing QA for the original soundtrack and shipped character GLBs.

Compares actual speech levels to the production animation envelope. This is not a
phoneme, perceptual, live playback, or visual lip-sync certification.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

import numpy as np
from all_branch_speech import ROOT, decoder

HZ = 25
LAGS = (-2, -1, 0, 1, 2)


def envelope(pcm, rate, speech_range=None):
    if rate % HZ or not len(pcm):
        raise ValueError('unsupported rate or empty sound')
    samples = np.asarray(pcm, dtype=np.float64)
    if speech_range is not None:
        start, end = speech_range
        t = np.arange(len(samples)) * (1000.0 / rate)
        samples = np.where((t >= start) & (t < end), samples, 0.)
    width = rate // HZ
    samples = np.pad(samples, (0, -len(samples) % width))
    rms = np.sqrt(np.mean(samples.reshape(-1, width) ** 2, axis=1))
    db = 20 * np.log10(1.e-8 + rms / max(.015, np.percentile(rms, 92)))
    return np.rint(255 * np.clip((db + 37) / 39, 0, 1) ** 1.3)


def compare(authored, measured):
    a, e = np.asarray(authored, dtype=float), np.asarray(measured, dtype=float)
    n = min(len(a), len(e))
    if n < 6 or abs(len(a) - len(e)) > 1:
        raise ValueError('envelope length')
    a, e = a[:n], e[:n]
    if not (np.isfinite(a).all() and np.isfinite(e).all() and np.std(a) and np.std(e)):
        raise ValueError('nonfinite or flat envelope')
    def correlation(offset):
        x, y = a[max(offset, 0):n+min(offset, 0)], e[max(-offset, 0):n+min(-offset, 0)]
        return float(np.corrcoef(x, y)[0, 1]) if np.std(x) and np.std(y) else -1.
    scores = {lag: correlation(lag) for lag in LAGS}
    best = max(scores, key=lambda x: (scores[x], -abs(x)))
    return scores[0], float(np.abs(a-e).mean()), best, n


def measure_morph(header, file, binary_offset, index):
    # Both dense and glTF sparse POSITION deltas occur in this cast. Read actual
    # values, not the optional accessor bounds or the names alone.
    acc = header['accessors'][index]
    if acc['componentType'] != 5126 or acc['type'] != 'VEC3':
        raise ValueError('unsupported morph accessor')
    def vector_rows(view, count, offset=0):
        v = header['bufferViews'][view]
        stride = v.get('byteStride',12)
        length = 0 if not count else stride*(count-1)+12
        if stride < 12 or offset+length > v['byteLength']:
            raise ValueError('morph beyond view')
        file.seek(binary_offset+v.get('byteOffset',0)+offset)
        return np.ndarray((count,3), dtype='<f4', buffer=file.read(length), strides=(stride,4))
    if 'bufferView' in acc:
        rows = vector_rows(acc['bufferView'],acc['count'],acc.get('byteOffset',0))
    else:
        rows = np.zeros((acc['count'],3),dtype=float)
    sparse = acc.get('sparse')
    if sparse:
        rows = rows.copy()
        idx = sparse['indices']; typ = {5121:'<u1',5123:'<u2',5125:'<u4'}[idx['componentType']]
        n = sparse['count']; v = header['bufferViews'][idx['bufferView']]
        nbytes = n*np.dtype(typ).itemsize; off = idx.get('byteOffset',0)
        if off+nbytes > v['byteLength']:
            raise ValueError('morph indices beyond view')
        file.seek(binary_offset+v.get('byteOffset',0)+off)
        inds = np.frombuffer(file.read(nbytes),typ)
        val = sparse['values']
        rows[inds] = vector_rows(val['bufferView'],n,val.get('byteOffset',0))
    if not np.isfinite(rows).all():
        raise ValueError('nonfinite morph vector')
    mm = np.linalg.norm(rows,axis=1)*1000
    return int(np.count_nonzero(mm>.1)), round(float(mm.max(initial=0)),4)


def cast_shapes(root):
    paths = set()
    for path in [root/'art/catalog.json', *sorted((root/'art/units').glob('*.json'))]:
        for shot in json.loads(path.read_bytes()).get('shots', {}).values():
            paths.update(c['model'] for c in shot.get('cast', []) if c.get('model'))
    results = {}
    for path in sorted(paths):
        with (root/path).open('rb') as f:
            header = f.read(20)
            if len(header) != 20 or header[:4] != b'glTF' or header[16:] != b'JSON':
                raise ValueError(f'not a GLB JSON chunk: {path}')
            doc = json.loads(f.read(struct.unpack_from('<I', header, 12)[0]))
            binary_header = f.read(8)
            if binary_header[4:] != b'BIN\0':
                raise ValueError(f'no GLB binary chunk: {path}')
            base = f.tell(); shape = {}
            for mesh in doc.get('meshes',[]):
                names = mesh.get('extras',{}).get('targetNames',[])
                if not {'jawOpen','lipRound'} <= set(names):
                    continue
                for target in ('jawOpen','lipRound'):
                    channels = {v['targets'][names.index(target)]['POSITION'] for v in mesh['primitives']
                                if 'POSITION' in v['targets'][names.index(target)]}
                    for ix in channels:
                        num, peak = measure_morph(doc,f,base,ix)
                        old = shape.get(target,(0,0))
                        shape[target] = max(num,old[0]), max(peak,old[1])
            results[path] = shape
    return results

def run(root):
    decode, impl = decoder()
    cat = json.loads((root/'audio/catalog.json').read_bytes())
    cache, errors = {}, []
    lowest, highest, frames, shifted = 1., 0., 0, 0
    for line, row in sorted(cat.items()):
        try:
            if row.get('envelopeHz') != HZ:
                raise ValueError('unsupported envelope rate')
            rng = (row['speechStartMs'],row['speechEndMs']) if row.get('radioFinish') else None
            key = row['sha256'], rng
            if key not in cache:
                source = root/row['url'].lstrip('/')
                if hashlib.sha256(source.read_bytes()).hexdigest() != row['sha256']:
                    raise ValueError('source digest mismatch')
                pcm, duration = decode(source)
                rate = round(len(pcm) * 1000 / duration)
                if rate not in (24000, 48000):
                    raise ValueError('expected mono dialogue at 24/48 kHz')
                cache[key] = envelope(pcm, rate, rng)
            corr, error, lag, n = compare(row['envelope'], cache[key])
            frames += n
            lowest, highest = min(lowest, corr), max(highest, error)
            shifted += int(lag != 0)
            if corr < .95 or error > 8 or lag:
                errors.append([line, 'waveform mismatch', round(corr, 6), round(error, 4), lag*40])
        except (ValueError, KeyError) as err:
            errors.append([line, str(err)])
    cast = cast_shapes(root)
    good = {p for p, shapes in cast.items()
            if all(shapes.get(k,(0,0))[0] >= 30 and shapes.get(k,(0,0))[1] >= 1 for k in ('jawOpen','lipRound'))}
    errors += [[p, 'missing/immobile lip or jaw'] for p in sorted(cast.keys()-good)]
    return dict(decoder=impl, authoredLineIds=len(cat), uniqueSourceFiles=len({k[0] for k in cache}),
                comparedFrames=frames, envelopeHz=HZ, minimumCorrelation=round(lowest,6),
                maximumMeanByteError=round(highest,5), testedOffsetsMs=[x*40 for x in LAGS],
                nonzeroBestOffsets=shifted, modelsWithJawAndLips=len(good),
                fewestMovedVertices={k:min((v[k][0] for v in cast.values() if k in v),default=0) for k in ('jawOpen','lipRound')},
                smallestPeakDisplacementMm={k:min((v[k][1] for v in cast.values() if k in v),default=0) for k in ('jawOpen','lipRound')},
                castModels=len(cast), errors=errors,
                scope='Original source amplitude vs authored jaw envelope and bundled model morph targets; not visible phonemes, realtime synchronization or subjective listening.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    result = run(args.root)
    doc = json.dumps(result, indent=2, allow_nan=False) + '\n'
    if args.output:
        args.output.write_text(doc, encoding='utf-8')
    print(doc, end='')
    raise SystemExit(bool(result['errors']))
