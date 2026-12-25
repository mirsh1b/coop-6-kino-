// One serialized state request at a time. Cadence is measured between sends,
// not from the end of one response to the next send: a healthy 925 ms poll
// plus a further 270 ms sleep would exceed the player's 1100 ms safety lease.
const NORMAL = 270, HANDOFF = 90, YIELD = 48, BURST = 1500;

function transition(state) {
  // A real pause, a still-loading local device, or waiting for human input
  // is not a reason to burn CPU by polling the host faster.
  if (!state?.scene || state.self?.needsLoad ||
      state.pauseReasons?.some(reason => reason !== 'loading')) return null;
  if (state.phase === 'loading')
    return state.startPlan?.stage === 'go' ? 'go' :
      state.startPlan?.stage === 'offer' ? 'offer' : 'peer-ready';
  if (state.phase === 'playing' && !state.paused &&
      (state.endBarrier || state.scene.durationMs - state.elapsedMs <= 450))
    return 'tail';
  return null;
}

export class PollCadence {
  constructor() { this.key = null; this.since = 0; }

  next(state, sent, now, offline = false) {
    if (!state || state.phase === 'lobby' || state.phase === 'finished' || offline) {
      this.key = null;
      return state && state.phase !== 'lobby' && offline ? NORMAL : 530;
    }
    const edge = transition(state);
    const key = edge && state.sceneRev + ':' + edge;
    if (key !== this.key) { this.key = key; this.since = now; }
    // A seat already at the boundary polls promptly for a short window;
    // a partner that truly needs longer never starts a perpetual fast loop.
    const period = key && now - this.since < BURST ? HANDOFF : NORMAL;
    return Math.max(YIELD, period - Math.max(0, now - sent));
  }
}
