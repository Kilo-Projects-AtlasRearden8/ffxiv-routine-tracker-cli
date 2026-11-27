"""Command line interface for the FFXIV routine tracker."""

from __future__ import annotations

import argparse
import sys
from datetime import date, datetime

from .date_logic import (
    add_cooldown,
    cooldown_expired,
    is_daily_reset_due,
    is_weekly_reset_due,
)
from .storage import CharacterData, RoutineEntry, Storage


DAILY_TYPES = {"daily", "roulette"}
WEEKLY_TYPES = {"weekly", "hunt"}


def _normalize_kind(kind: str) -> str:
    lowered = kind.lower()
    if lowered in DAILY_TYPES:
        return "daily"
    if lowered in WEEKLY_TYPES:
        return "weekly"
    if lowered == "cooldown":
        return "cooldown"
    raise SystemExit(f"Unknown activity type: {kind} (use daily/weekly/cooldown)")


def _today() -> str:
    return datetime.now().date().isoformat()


def _now() -> datetime:
    return datetime.now()


def cmd_done(args: argparse.Namespace, storage: Storage) -> int:
    store = storage.load()
    char = store.characters.setdefault(args.character, _character_data(args.character))
    kind = _normalize_kind(args.type)
    now = _now()

    entry = char.routines.get(args.name)
    if entry is None:
        entry = RoutineEntry(name=args.name, kind=kind)

    if kind == "cooldown":
        if args.hours is None:
            raise SystemExit("--hours is required for cooldown activities")
        entry.last_done = _now().isoformat()
        entry.cooldown_hours = args.hours
    else:
        entry.last_done = _today()
        entry.cooldown_hours = None

    char.routines[args.name] = entry
    storage.save(store)

    if kind == "cooldown":
        print(f"Marked {args.name} cooldown for {args.character}: expires {add_cooldown(_now(), args.hours).isoformat()}")
    else:
        print(f"Marked {args.name} ({kind}) done for {args.character} on {_today()}")
    return 0


def cmd_status(args: argparse.Namespace, storage: Storage) -> int:
    store = storage.load()
    today = datetime.now().date()
    now = _now()

    characters = (
        [args.character] if args.character else list(store.characters.keys())
    )
    if not characters:
        print("No characters tracked yet. Use 'done' to record a routine.")
        return 0

    for name in characters:
        char = store.characters.get(name)
        if char is None:
            print(f"{name}: not tracked yet")
            continue
        print(f"== {name} ==")
        if not char.routines:
            print("  (no routines recorded)")
            continue
        for routine_name, entry in sorted(char.routines.items()):
            status_line = _routine_status(entry, today, now)
            print(f"  {routine_name} [{entry.kind}]: {status_line}")
        print()
    return 0


def _routine_status(entry, today, now) -> str:
    last_done = None
    if entry.last_done:
        if entry.kind == "cooldown":
            last_done = datetime.fromisoformat(entry.last_done)
        else:
            last_done = date.fromisoformat(entry.last_done)

    if entry.kind == "daily":
        due = is_daily_reset_due(last_done, today)  # type: ignore[arg-type]
        return "due today" if due else "done today"
    if entry.kind == "weekly":
        due = is_weekly_reset_due(last_done, today)  # type: ignore[arg-type]
        return "due this week" if due else "done this week"
    if entry.kind == "cooldown":
        cooldown_until = add_cooldown(last_done, entry.cooldown_hours or 0)  # type: ignore[arg-type]
        if cooldown_expired(cooldown_until, now):
            return "cooldown expired"
        remaining = cooldown_until - now
        hours, remainder = divmod(int(remaining.total_seconds()), 3600)
        minutes = remainder // 60
        return f"cooldown active ({hours}h {minutes}m left)"
    return "unknown"


def cmd_list(args: argparse.Namespace, storage: Storage) -> int:
    store = storage.load()
    if not store.characters:
        print("No characters tracked yet.")
        return 0
    for name in sorted(store.characters):
        print(name)
    return 0


def cmd_cooldown(args: argparse.Namespace, storage: Storage) -> int:
    args.type = "cooldown"
    args.hours = args.hours
    return cmd_done(args, storage)


def _character_data(name: str):
    from .storage import CharacterData

    return CharacterData(name=name)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ffxiv-routine",
        description="Track FFXIV daily roulettes, weekly hunts, and crafting cooldowns locally.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_done = sub.add_parser("done", help="Mark a routine as done for a character")
    p_done.add_argument("character", help="Character name")
    p_done.add_argument("name", help="Routine name (e.g. 'Level 90 Roulette')")
    p_done.add_argument(
        "--type",
        choices=["daily", "weekly", "cooldown", "roulette", "hunt"],
        default="daily",
        help="Routine type (default: daily)",
    )
    p_done.add_argument("--hours", type=float, help="Cooldown hours (required for cooldown type)")
    p_done.set_defaults(func=cmd_done)

    p_status = sub.add_parser("status", help="Show routine status for character(s)")
    p_status.add_argument("character", nargs="?", help="Character name (omits to show all)")
    p_status.set_defaults(func=cmd_status)

    p_list = sub.add_parser("list", help="List tracked characters")
    p_list.set_defaults(func=cmd_list)

    p_cool = sub.add_parser("cooldown", help="Set a crafting cooldown for a character")
    p_cool.add_argument("character", help="Character name")
    p_cool.add_argument("name", help="Craft name (e.g. 'Crafting - Blacksmith')")
    p_cool.add_argument("--hours", type=float, required=True, help="Cooldown hours")
    p_cool.set_defaults(func=cmd_cooldown)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    storage = Storage(Storage.default_path())
    return args.func(args, storage)


if __name__ == "__main__":
    sys.exit(main())
