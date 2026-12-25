"""Opt-in Chromium transport stress on the second QA browser, not game logic.

Vary minimum request latency, then briefly take this one client offline. CDP's
packetLoss is WebRTC-only and is deliberately NOT used to claim TCP loss.
"""
import asyncio
import time

SCHEDULE = ((35, .9, False), (240, 1.25, False), (65, .85, False),
            (300, 1.1, False), (0, .45, True), (160, 1.1, False), (45, .8, False))


async def exercise(cdp, sleep=asyncio.sleep):
    async def set_link(delay, offline):
        await cdp.send('Network.emulateNetworkConditions', dict(offline=offline, latency=delay,
                        downloadThroughput=-1, uploadThroughput=-1))
    events=[]
    try:
        for delay, seconds, offline in SCHEDULE:
            await set_link(delay, offline); start=time.monotonic()
            await sleep(seconds)
            events.append({'minLatencyMs': delay, 'offline': offline,
                           'observedWindowMs': round((time.monotonic()-start)*1000)})
    finally:
        try:await set_link(0,False)
        finally:await cdp.detach()
    return {'seat':'vera','layer':'Chromium network emulation','events':events,
            'note':'one simulated offline burst; not packet-level loss or physical VPN evidence'}
