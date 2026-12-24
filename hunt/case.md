# The hunt: ten minutes, from the alarm to the failed step

It is the morning of 20 March 2027. This is what Marcus found on his phone:

> **00:52 FastFire, wake Marcus.** The desk breaks its promise 14 times as fast as the
> budget allows. The old alarm for failed calls says: all quiet.

The release notes of the night have one line: *00:20, new version of the desk, small savings.*
Find out **who** is hit, **since when**, and **which step** fails first. Everything in this
night is made up; the two traces behind it are copies of two real cases.

## Start

    python view.py                  # one window: the viewer for traces
    python alarms/start.py          # a second window: the numbers and the boards
    python hunt/send_traces.py      # a third one: puts the traces of the night into the viewer

- The board of the night: http://localhost:3000/d/hunt?kiosk
- The cases as a table: `python traces/query.py <question> hunt/night.db`.
  `python traces/query.py` lists the questions. Write your own as a file in `traces/queries`.
- One trace: `http://localhost:16686/trace/<trace number>`

## Write down

1. Since when? Which alarm saw it, which one didn't, and why not?
2. Which group of cases is hit? Which group only looks guilty?
3. In one trace of the group: which step fails, and what happened just before it?
4. What would you change, and which check would have stopped this release?
