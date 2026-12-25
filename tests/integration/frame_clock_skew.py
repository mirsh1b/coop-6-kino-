"""Compare local browser render receipts on a shared 50 ms grid (same host only).

Never compare separate scene generations, interpolate over missed observations,
substitute host elapsed time, or claim physical monitor/pixel synchronisation.
"""
from math import ceil
from statistics import median


def _summary(values):
    if not values:
        return {'pairs': 0}
    ordered = sorted(values)
    return {'pairs': len(values), 'p50Ms': median(ordered),
            'p95Ms': ordered[ceil(.95 * len(ordered)) - 1], 'maxMs': ordered[-1],
            'over100Ms': sum(x > 100 for x in ordered)}


def compare(left, right, step=50):
    traces = [t.get('samples', []) for t in (left, right)]
    rows = {k: [] for k in ('active', 'heldOrRecovering', 'ballot')}
    counts = dict(gridTicks=0, missingFreshSample=0, notBothVisible=0, differentRevision=0,
                  pairsWithOldDraw=0, maxUnmatchedGridMs=0)
    offsets = []; ages = []; miss_streak = 0
    if all(traces):
        start = ceil(max(t[0][0] for t in traces) / step) * step
        end = min(t[-1][0] for t in traces)
        idx = [0, 0]
        for tick in range(start, end + 1, step):
            counts['gridTicks'] += 1
            for i, t in enumerate(traces):
                while idx[i] + 1 < len(t) and t[idx[i] + 1][0] <= tick:
                    idx[i] += 1
            a, b = [t[j] for t, j in zip(traces, idx)]
            age = max(tick - a[0], tick - b[0])
            if age > step:
                counts['missingFreshSample'] += 1; miss_streak += step
                counts['maxUnmatchedGridMs'] = max(counts['maxUnmatchedGridMs'], miss_streak)
                continue
            miss_streak = 0
            if not (a[3] and b[3]):
                counts['notBothVisible'] += 1; continue
            if a[1] != b[1]:
                counts['differentRevision'] += 1; continue
            k = 'heldOrRecovering' if 2 in (a[3], b[3]) else 'ballot' if 3 in (a[3], b[3]) else 'active'
            rows[k].append(abs(a[2] - b[2])); offsets.append(abs(a[0] - b[0])); ages.append(age)
            if a[4] or b[4]:counts['pairsWithOldDraw'] += 1
    return {'gridMs': step, 'coverage': counts, 'droppedSamples': [int(t.get('overflow',0)) for t in (left, right)],
            'localSampleOffset': _summary(offsets), 'sampleAgeAtGrid': _summary(ages),
            'storyCursorSkew': {k:_summary(v) for k,v in rows.items()}}
