"""A breaker stops calling what is down, and tries it again with a single call."""
import clock

FAILURES = 5   # so many in a row open the breaker
REST = 20      # seconds until the next try
COUNTED = {"overload", "server error", "no connection"}  # a limit isn't an outage


class Breaker:
    """closed: all calls go through · open: none · half open: one, as a test."""

    def __init__(self):
        self.state = "closed"
        self.in_a_row = 0
        self.opened = 0

    def lets_through(self):
        """Ask before every call."""
        if self.state == "open" and clock.now() - self.opened >= REST:
            self.state = "half open"
            return True
        return self.state == "closed"

    def worked(self):
        if self.state != "open":  # else it is an old call that comes back late
            self.state = "closed"
            self.in_a_row = 0

    def failed(self, kind):
        """Count it. A failed test call opens the breaker again at once."""
        if kind not in COUNTED:
            return self._answered()
        self.in_a_row += 1
        if self.state == "half open" or self.in_a_row >= FAILURES:
            self.state = "open"
            self.opened = clock.now()

    def _answered(self):
        if self.state == "half open":  # it said no, but it is there again
            self.worked()

    async def until_it_may_work(self):
        """For those who can wait in the line instead of failing."""
        while self.state != "closed":
            if self.state == "open" and clock.now() - self.opened >= REST:
                return
            await clock.pause(1)


_breakers = {}


def of(model):
    """Each model has its own breaker: one can be down while the other works."""
    return _breakers.setdefault(model, Breaker())
