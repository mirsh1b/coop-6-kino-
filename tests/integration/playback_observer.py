"""Bounded QA-only summaries of waits observed in ordered server snapshots.

A span between same-state samples is not a displayed-frame duration. No story
IDs, network addresses, dialogue or player details are retained here.
"""


def wait_kind(state):
    phase = state.get('phase')
    if phase not in ('loading', 'playing', 'choice'):
        return None
    # An explicit manual pause or backgrounded player is not a rendering stall.
    reasons = state.get('pauseReasons') or ()
    for reason in ('manual', 'background', 'connection', 'media', 'drift', 'recovery', 'loading'):
        if reason in reasons:
            return reason
    if phase == 'loading':
        return 'loading'
    if state.get('paused'):
        return 'otherPause'
    if phase == 'playing' and state.get('endBarrier'):
        return 'terminalAck'
    if phase == 'choice':
        decision = state.get('decision') or {}
        if decision.get('waitPeerAudio'):
            return 'partnerAudio'
        if (state.get('self') or {}).get('submitted') or not decision:
            return 'partnerDecision'
    return None


class WaitRuns:
    def __init__(self):
        self.samples = 0
        self.last = self.key = self.since = None
        self.max_gap_ms = 0
        self.buckets = {}

    def cut(self):
        # Never charge an intentionally scripted offline interval to gameplay.
        self.key = self.last = self.since = None

    def observe(self, state):
        tick = state.get('serverTimeMs')
        if type(tick) not in (int, float) or not 0 <= tick < 10**14:
            return
        if self.last is not None and tick < self.last:
            return  # buffered old response
        self.samples += 1
        delta = 0 if self.last is None else round(tick - self.last)
        self.max_gap_ms = max(self.max_gap_ms, delta)
        self.last = tick
        kind = wait_kind(state)
        if not kind:
            self.key = self.since = None
            return
        key = (kind, state.get('sceneRev'))
        bucket = self.buckets.setdefault(kind, {'runs': 0, 'observedMs': 0, 'longestMs': 0})
        if key != self.key:
            self.key, self.since = key, tick
            bucket['runs'] += 1
        else:
            bucket['observedMs'] += delta
            bucket['longestMs'] = max(bucket['longestMs'], round(tick - self.since))

    def result(self):
        return {'samples': self.samples, 'maxSampleGapMs': self.max_gap_ms,
                'byKind': {kind: dict(bucket) for kind, bucket in self.buckets.items()}}
