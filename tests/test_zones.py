from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import pytest

from tzschedule import NonexistentTime, classify, local_to_utc, transitions


def test_london_has_two_transitions():
    changes = transitions(2026, "Europe/London")
    assert len(changes) == 2
    assert [change["kind"] for change in changes] == ["forward", "backward"]
    assert changes[0]["offset_before"] == timedelta(0)
    assert changes[0]["offset_after"] == timedelta(hours=1)
    assert changes[0]["local_after"].month == 3
    assert changes[1]["local_after"].month == 10


def test_new_york_transitions_in_march_and_november():
    changes = transitions(2026, "America/New_York")
    assert len(changes) == 2
    assert {change["local_after"].month for change in changes} == {3, 11}


def test_a_zone_without_daylight_saving():
    assert transitions(2026, "Asia/Riyadh") == []


def test_gap_and_overlap_are_classified():
    assert classify(datetime(2026, 3, 29, 1, 30), "Europe/London") == "nonexistent"
    assert classify(datetime(2026, 10, 25, 1, 30), "Europe/London") == "ambiguous"
    assert classify(datetime(2026, 6, 1, 12, 0), "Europe/London") == "normal"


def test_local_to_utc_refuses_a_missing_time():
    with pytest.raises(NonexistentTime):
        local_to_utc(datetime(2026, 3, 29, 1, 30), "Europe/London")
    assert local_to_utc(datetime(2026, 3, 29, 3, 30), "Europe/London") == \
        datetime(2026, 3, 29, 2, 30, tzinfo=timezone.utc)


def test_utc_conversion_round_trip():
    for zone in ("Europe/London", "America/New_York", "Asia/Tokyo"):
        local = datetime(2026, 7, 15, 9, 0)
        back = local_to_utc(local, zone).astimezone(ZoneInfo(zone)).replace(tzinfo=None)
        assert back == local


def test_validation():
    with pytest.raises(ValueError):
        transitions(2026, "Mars/Olympus")
    with pytest.raises(ValueError):
        transitions(1800, "Europe/London")
    with pytest.raises(ValueError):
        classify(datetime(2026, 1, 1, tzinfo=ZoneInfo("Europe/London")), "Europe/London")
