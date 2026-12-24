"""Show the daylight-saving transitions for a few zones and what they do to local times."""
from datetime import datetime

from tzschedule import NonexistentTime, classify, local_to_utc, transitions

for zone in ("Europe/London", "America/New_York", "Africa/Cairo", "Asia/Riyadh"):
    changes = transitions(2026, zone)
    print(f"{zone}: {len(changes)} transition(s)")
    for change in changes:
        print(f"  {change['kind']:8} at {change['utc']:%Y-%m-%d %H:%M} UTC: "
              f"{change['offset_before']} -> {change['offset_after']}, "
              f"local {change['local_after']:%Y-%m-%d %H:%M}")
    print()

print("classifying wall-clock times in London:")
for local in (datetime(2026, 3, 29, 1, 30), datetime(2026, 10, 25, 1, 30), datetime(2026, 6, 1, 9, 0)):
    print(f"  {local:%Y-%m-%d %H:%M} -> {classify(local, 'Europe/London')}")

print()
print("converting a meeting time:")
for local, zone in ((datetime(2026, 7, 15, 9, 0), "Europe/London"),
                    (datetime(2026, 1, 15, 9, 0), "Europe/London"),
                    (datetime(2026, 3, 29, 1, 30), "Europe/London")):
    try:
        print(f"  {local:%Y-%m-%d %H:%M} {zone} = {local_to_utc(local, zone):%H:%M} UTC")
    except NonexistentTime as exc:
        print(f"  {local:%Y-%m-%d %H:%M} {zone}: {exc}")
