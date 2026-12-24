# Pattern: ask a person before money

| | |
|---|---|
| Owner | the Night Desk team, Marcus Lee |
| Version | 1.0, 12 February 2027 |
| Test | `python checks/test_gate.py`: no key, no network, one second |
| Code | `rebooking/gate.py`, `rebooking/card.py` |
| Harness | Claude Agent SDK, a script before the tool |

**Use it when** an agent can do something that can't be undone, and the right
answer may take hours.

**Don't use it when** the question would come every few minutes. Then people
say yes without reading. Move the limit instead.

**How it works**
1. A script runs before the tool, on every call. A rule that allows the tool doesn't
   skip it.
2. Below the limit it says yes. The limit counts everything this booking has got so far.
3. Above it, the question goes into a file, with the evidence and a time limit. The
   call is put aside, and the process ends.
4. A person answers yes or no. No answer in time is a no.
5. A new process goes on with the same session. The script is asked again, and now
   it knows.
6. If the script breaks, the tool stays locked.

**What you have to change:** the limit, the evidence on the card, and who is asked.

**What went wrong before:** "no" without "this is final" made the agent try a second time.
