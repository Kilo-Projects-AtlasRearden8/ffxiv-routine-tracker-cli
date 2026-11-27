"""Date and reset logic for FFXIV routines.

All functions are pure and accept an explicit "today"/"now" so they can be
tested deterministically without mocking the system clock.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta

# FFXIV weekly reset day: Tuesday (weekday() == 1).
DEFAULT_WEEKLY_RESET_WEEKDAY = 1


def days_between(start: date, end: date) -> int:
    """Return the number of calendar days between two dates."""
    return (end - start).days


def is_daily_reset_due(last_done: date | None, today: date) -> bool:
    """Return True if a daily routine is eligible to be done again today.

    A daily routine is due when it was never completed, or was completed on a
    previous calendar day.
    """
    if last_done is None:
        return True
    return last_done < today


def is_weekly_reset_due(
    last_done: date | None,
    today: date,
    reset_weekday: int = DEFAULT_WEEKLY_RESET_WEEKDAY,
) -> bool:
    """Return True if a weekly routine is eligible to be done again this week.

    The week is anchored to FFXIV's weekly reset (Tuesday by default). A
    routine is due when it was never completed, or was completed before the
    most recent reset.
    """
    if last_done is None:
        return True
    current_reset = _most_recent_reset(today, reset_weekday)
    return last_done < current_reset


def cooldown_expired(cooldown_until: datetime | None, now: datetime | None = None) -> bool:
    """Return True if a crafting cooldown has expired."""
    if cooldown_until is None:
        return True
    if now is None:
        now = datetime.now()
    return now >= cooldown_until


def add_cooldown(start: datetime, hours: float) -> datetime:
    """Return the datetime when a cooldown of ``hours`` expires."""
    return start + timedelta(hours=hours)


def _most_recent_reset(on: date, reset_weekday: int) -> date:
    """Most recent reset date on or before ``on`` for the given weekday."""
    offset = (on.weekday() - reset_weekday) % 7
    return on - timedelta(days=offset)
