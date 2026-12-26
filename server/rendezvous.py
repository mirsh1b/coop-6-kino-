"""One negotiated cold start for two prepared browsers; no film or story logic."""
from __future__ import annotations
import secrets


class ColdStart:
    # Both seats have decoded, shown frame zero and armed. Leave time for
    # several startup polls, without charging the movie for a fixed 1.5 s wait.
    LEAD_MS = 160

    def __init__(self, eligible=False):
        self.eligible = bool(eligible)
        self.ready = {}
        self.plan = None
        self.armed = set()
        self.deadline = None
        self.released = False
        self.finished_id = None

    def invalidate(self, seat=None):
        """A not-yet-released offer is revocable; an already shown cut is not."""
        if not self.eligible or self.released:
            return False
        if seat is not None:
            self.ready.pop(seat,None)
        was_offered = self.plan is not None
        self.plan = self.deadline = None
        self.armed.clear()
        return was_offered

    def propose(self, rev):
        if not self.eligible or self.plan or set(self.ready)!={"denis","vera"} or not all(self.ready.values()):
            return False
        self.plan={"id":secrets.token_urlsafe(12),"rev":rev,"stage":"offer","fromMs":0}
        return True

    def arm(self, role, now, wall):
        if role in self.armed:
            return False
        self.armed.add(role)
        if self.armed=={"denis","vera"}:
            self.deadline=now+self.LEAD_MS
            self.plan={**self.plan, "stage":"go","atServerMs":wall+self.LEAD_MS}
        return True
