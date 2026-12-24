"""The line in front of Claude: who comes next, and who has to wait?"""
import asyncio
from collections import deque

LONGEST = {"guest": 320, "machine": 80}  # what we can answer in two minutes
MACHINE_TURN = 5  # every fifth turn is kept for machines


class Line:
    """At most `at_once` messages are worked on. The others wait here."""

    def __init__(self, at_once):
        self.at_once = at_once
        self.busy = 0
        self.turns = 0
        self.lanes = {"guest": {}, "machine": {}}  # in each lane: owner -> tickets

    async def turn(self, message):
        """Wait for a turn. False, at once: the lane is full."""
        lane = message["sender"]
        owner = message["owner"]
        full = self.waiting(lane) >= LONGEST[lane]
        if full and owner in self.lanes[lane]:
            return False  # an owner with nobody in the line still gets a place
        ticket = asyncio.get_running_loop().create_future()
        self.lanes[lane].setdefault(owner, deque()).append(ticket)
        self._let_in()
        await ticket
        return True

    def done(self):
        """One message is finished: the next one may come in."""
        self.busy -= 1
        self._let_in()

    def waiting(self, lane):
        return sum(len(tickets) for tickets in self.lanes[lane].values())

    def _let_in(self):
        while self.busy < self.at_once and (ticket := self._next()):
            self.busy += 1
            ticket.set_result(True)

    def _next(self):
        """People first, but machines keep their share, so they never starve."""
        self.turns += 1
        order = ["guest", "machine"]
        if self.turns % MACHINE_TURN == 0:
            order.reverse()
        for name in order:
            if self.lanes[name]:
                return self._next_owner(self.lanes[name])
        return None

    @staticmethod
    def _next_owner(lane):
        """The owners take turns, however many messages one of them has."""
        owner = next(iter(lane))
        tickets = lane.pop(owner)
        ticket = tickets.popleft()
        if tickets:
            lane[owner] = tickets  # back to the end of the round
        return ticket
