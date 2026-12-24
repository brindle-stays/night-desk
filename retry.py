"""Send again when that helps, and stop when it hurts."""
import breaker
import clock
import dice
import failures

TRIES = 4           # the first one and three more
FIRST_WAIT = 2      # seconds at most, and twice as long each time
LONGEST_WAIT = 30


class Budget:
    """All guests share it: one extra try for every ten calls that worked."""

    def __init__(self, start=20):
        self.most = self.left = start

    def earn(self):
        self.left = min(self.most, self.left + 0.1)

    def take(self):
        if self.left < 1:
            return False
        self.left -= 1
        return True


budget = Budget()


async def with_retry(send, request, trouble):
    """Send a request until it works, or until trying again makes no sense."""
    fuse = breaker.of(request["model"])
    for number in range(1, TRIES + 1):
        if not fuse.lets_through():
            raise failures.Failed("overload")
        try:
            reply = await send(request)
        except failures.ERRORS as error:
            kind = failures.of_error(error)
            fuse.failed(kind)
            again = failures.PASSES[kind] and number < TRIES and budget.take()
            wait = wait_after(error, number) if again else None
            trouble.append({"kind": kind, "try": number, "wait": round(wait or 0, 1)})
            if not again:
                raise failures.Failed(kind) from error
            await clock.pause(wait)
        else:
            fuse.worked()
            budget.earn()
            return reply


def wait_after(error, number):
    """Longer each time, and spread out: else everybody comes back together."""
    longest = min(LONGEST_WAIT, FIRST_WAIT * 2 ** (number - 1))
    return asked_for(error) + dice.between(0, longest)


def asked_for(error):
    """The seconds in the `retry-after` header, if there is one."""
    response = getattr(error, "response", None)
    return float(response.headers.get("retry-after", 0)) if response else 0
