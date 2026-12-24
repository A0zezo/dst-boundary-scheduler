"""Find daylight-saving transitions in a year and deal with the two hours they break.

Local time is not a bijection onto UTC: in the spring a range of local times never happens, and in the
autumn a range happens twice. This module finds the transitions by scanning the year hour by hour with
zoneinfo and bisecting to the second, then classifies a wall-clock time as normal, nonexistent or
ambiguous so a scheduler can decide instead of silently picking one.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


class NonexistentTime(ValueError):
    pass


def _zone(name: str) -> ZoneInfo:
    try:
        return ZoneInfo(name)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        raise ValueError(f"unknown time zone {name!r}") from exc


def _offset(moment: datetime, zone: ZoneInfo) -> timedelta:
    return moment.astimezone(zone).utcoffset()


def transitions(year: int, zone_name: str) -> list[dict]:
    """Every UTC instant in `year` where the zone's offset changes."""
    if not 1900 <= year <= 2200:
        raise ValueError("year out of range")
    zone = _zone(zone_name)
    start = datetime(year, 1, 1, tzinfo=timezone.utc)
    end = datetime(year + 1, 1, 1, tzinfo=timezone.utc)
    found = []
    moment = start
    step = timedelta(hours=1)
    while moment < end:
        following = min(moment + step, end)
        before = _offset(moment, zone)
        after = _offset(following, zone)
        if before != after:
            low, high = moment, following
            while high - low > timedelta(seconds=1):
                middle = (low + (high - low) / 2).replace(microsecond=0)
                if middle == low:
                    break
                if _offset(middle, zone) == before:
                    low = middle
                else:
                    high = middle
            change = high
            found.append({
                "utc": change,
                "offset_before": before,
                "offset_after": after,
                "local_before": change.astimezone(zone) - (after - before),
                "local_after": change.astimezone(zone),
                "kind": "forward" if after > before else "backward",
            })
        moment = following
    return found


def classify(local: datetime, zone_name: str) -> str:
    """'normal', 'nonexistent' (in a spring-forward gap) or 'ambiguous' (in an autumn overlap)."""
    if local.tzinfo is not None:
        raise ValueError("pass a naive local datetime")
    zone = _zone(zone_name)
    first = local.replace(tzinfo=zone, fold=0).astimezone(timezone.utc)
    second = local.replace(tzinfo=zone, fold=1).astimezone(timezone.utc)
    if first == second:
        return "normal"
    back_first = first.astimezone(zone).replace(tzinfo=None)
    back_second = second.astimezone(zone).replace(tzinfo=None)
    if back_first != local and back_second != local:
        return "nonexistent"
    return "ambiguous"


def local_to_utc(local: datetime, zone_name: str) -> datetime:
    """Convert wall-clock time to UTC, refusing times that do not exist."""
    state = classify(local, zone_name)
    if state == "nonexistent":
        raise NonexistentTime(f"{local.isoformat()} does not exist in {zone_name}")
    zone = _zone(zone_name)
    return local.replace(tzinfo=zone).astimezone(timezone.utc)
