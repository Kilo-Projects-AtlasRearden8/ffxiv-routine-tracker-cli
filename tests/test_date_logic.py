"""Tests for the date/reset logic in date_logic.py.

All tests pass offline and do not touch the system clock or the filesystem.
"""

from datetime import date, datetime

from ffxiv_routine_tracker.date_logic import (
    add_cooldown,
    cooldown_expired,
    is_daily_reset_due,
    is_weekly_reset_due,
)


def test_daily_due_when_never_done():
    assert is_daily_reset_due(None, date(2026, 11, 27)) is True


def test_daily_due_when_done_yesterday():
    assert is_daily_reset_due(date(2026, 11, 26), date(2026, 11, 27)) is True


def test_daily_not_due_when_done_today():
    assert is_daily_reset_due(date(2026, 11, 27), date(2026, 11, 27)) is False


def test_daily_not_due_when_done_tomorrow():
    assert is_daily_reset_due(date(2026, 11, 28), date(2026, 11, 27)) is False


def test_weekly_due_when_never_done():
    assert is_weekly_reset_due(None, date(2026, 11, 27)) is True


def test_weekly_due_before_reset_after_done_last_week():
    # Weekly reset is Tuesday. Done Monday Nov 23; today is Friday Nov 27,
    # still within the same reset week... Actually Nov 23 2026 is a Monday.
    # Most recent reset before Nov 27 is Tuesday Nov 24. Done Nov 23 is before
    # that reset, so it belongs to the previous week -> due.
    assert is_weekly_reset_due(date(2026, 11, 23), date(2026, 11, 27)) is True


def test_weekly_not_due_when_done_after_reset_today_week():
    # Done Tuesday Nov 24 (reset day), today Friday Nov 27: same week.
    assert is_weekly_reset_due(date(2026, 11, 24), date(2026, 11, 27)) is False


def test_weekly_due_after_new_reset():
    # Done Tuesday Nov 24, today Tuesday Dec 1 (after the next reset).
    assert is_weekly_reset_due(date(2026, 11, 24), date(2026, 12, 1)) is True


def test_cooldown_expired_when_none():
    assert cooldown_expired(None) is True


def test_cooldown_expired_when_past():
    then = datetime(2026, 11, 26, 10, 0, 0)
    now = datetime(2026, 11, 27, 10, 0, 1)
    assert cooldown_expired(then, now) is True


def test_cooldown_not_expired_when_future():
    then = datetime(2026, 11, 27, 10, 0, 0)
    now = datetime(2026, 11, 27, 9, 0, 0)
    assert cooldown_expired(then, now) is False


def test_add_cooldown_adds_hours():
    start = datetime(2026, 11, 27, 10, 0, 0)
    until = add_cooldown(start, 24)
    assert until == datetime(2026, 11, 28, 10, 0, 0)


def test_add_cooldown_handles_fractional_hours():
    start = datetime(2026, 11, 27, 10, 0, 0)
    until = add_cooldown(start, 1.5)
    assert until == datetime(2026, 11, 27, 11, 30, 0)
