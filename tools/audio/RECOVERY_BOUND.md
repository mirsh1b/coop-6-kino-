# Recheck known catch-up ceiling (QA workstation, not the player)
The real server can authorize **only** a finite interval to one seat while the other holds.
The two renderers must never play the next syllable before the next grant even if the JS
thread receives no further film tick. This experiment isolates that audio component;
it does not simulate or certify an actual 35/54-minute playthrough or network latency.

Prepare a legal clean E02.S02 checkpoint using `server/tests/prepare_checkpoint.py` and
the existing route recipe that grants E02.L008 to both seats. Keep role profiles private.
On a workstation with Chromium, Playwright, FFmpeg and the project's QA NumPy/SciPy:

    python tools/audio/recovery_duet.py --baseline CLEAN_GIT --candidate PATCHED_GIT --checkpoint PRIVATE_SEED --browser CHROMIUM --out NEW_PRIVATE_DIR
    python tools/audio/analyze_recovery_duet.py --capture NEW_PRIVATE_DIR --baseline CLEAN_GIT --out REPORT.json

The baseline and the candidate play the same projected natural utterance through two real
independent browser processes. No capture-device access, synthesized test tones or raw
other-role tickets. Read the resulting waveform and held-offset report; do not infer
listening quality or full native scene acceptance from a component-level A/B. The
−180 dBFS display floor represents digital silence in the selected window, not a room
noise-floor measurement. For final acceptance also replay the actual normal two-client route.
