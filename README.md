# dst-boundary-scheduler

Find daylight-saving transitions in a year with zoneinfo, and deal with the two hours they break: a wall-clock time that never happens in spring, and one that happens twice in autumn. Times are classified as normal, nonexistent or ambiguous before anything is scheduled.

## Layout

```
tzschedule/zones.py    transitions, classify, local_to_utc
tests/test_zones.py   7 tests
demo.py               the run below
```

## Run it

```
pip install -r requirements.txt
python demo.py
python -m pytest -q
```

## Real output

`python demo.py`:

```
Europe/London: 2 transition(s)
  forward  at 2026-03-29 01:00 UTC: 0:00:00 -> 1:00:00, local 2026-03-29 02:00
  backward at 2026-10-25 01:00 UTC: 1:00:00 -> 0:00:00, local 2026-10-25 01:00

America/New_York: 2 transition(s)
  forward  at 2026-03-08 07:00 UTC: -1 day, 19:00:00 -> -1 day, 20:00:00, local 2026-03-08 03:00
  backward at 2026-11-01 06:00 UTC: -1 day, 20:00:00 -> -1 day, 19:00:00, local 2026-11-01 01:00

Africa/Cairo: 2 transition(s)
  forward  at 2026-04-23 22:00 UTC: 2:00:00 -> 3:00:00, local 2026-04-24 01:00
  backward at 2026-10-29 21:00 UTC: 3:00:00 -> 2:00:00, local 2026-10-29 23:00

Asia/Riyadh: 0 transition(s)

classifying wall-clock times in London:
  2026-03-29 01:30 -> nonexistent
  2026-10-25 01:30 -> ambiguous
  2026-06-01 09:00 -> normal

converting a meeting time:
  2026-07-15 09:00 Europe/London = 08:00 UTC
  2026-01-15 09:00 Europe/London = 09:00 UTC
  2026-03-29 01:30 Europe/London: 2026-03-29T01:30:00 does not exist in Europe/London
```

`python -m pytest -q`:

```
.......                                                                  [100%]
7 passed in 0.03s
```

## What the numbers say

- Europe/London in 2026 has two transitions: forward at 01:00 UTC on 29 March (0 to +1) and back at 01:00 UTC on 25 October.
- America/New_York: 8 March 07:00 UTC and 1 November 06:00 UTC.
- Africa/Cairo: 23 April 22:00 UTC and 29 October 21:00 UTC, so the zone still observes DST.
- Asia/Riyadh reports none, which is the control case.
- 01:30 on 29 March in London is classified nonexistent and refused; 01:30 on 25 October is ambiguous; 09:00 in July converts to 08:00 UTC and in January to 09:00 UTC.

## Limits

- Transitions are found by scanning hourly and bisecting to the second, so they are accurate to one second but the scan is O(hours in a year) per zone. Fine for a handful of zones, wasteful for thousands.
- Needs tzdata on the machine. Without it zoneinfo raises and this raises with it.
- Ambiguous times are resolved by `fold=0`, which means the first of the two occurrences. The caller has to ask for the second one deliberately.
- No leap seconds, and no support for fixed-offset zones expressed as a raw offset rather than an IANA name.
- The gap check assumes offsets change by whole hours or less; a 30-minute shift still works because of the bisection, but zones that change more than once in a day are only tested by the generic scan.
