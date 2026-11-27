# STATUS

## What was built

A small, local-first Python CLI for FFXIV players to track daily and weekly
routines: roulettes (daily), hunts (weekly), and crafting cooldowns, across
multiple characters. Data is stored locally in a single JSON file
(`~/.ffxiv_routines.json`). No account, API key, or network access required.

Files:
- `src/ffxiv_routine_tracker/cli.py` — argparse CLI: `done`, `cooldown`,
  `status`, `list`
- `src/ffxiv_routine_tracker/date_logic.py` — pure, clock-injected date logic:
  daily reset, weekly reset (FFXIV Tuesday reset), cooldown expiry
- `src/ffxiv_routine_tracker/storage.py` — JSON read/write of `StoreData`
- `src/ffxiv_routine_tracker/__init__.py` — package marker
- `tests/test_date_logic.py` — 13 tests for date logic, run offline
- `pyproject.toml` — packaging, `ffxiv-routine` entry point, pytest config
- `README.md` — Usage section with copy-paste commands, credits Asdale Dynamics, LLC
- `LICENSE` — MIT, Copyright (c) 2026 Asdale Dynamics, LLC
- `idea.md` — product idea record, VERDICT: BUILD
- `STATUS.md` — this file

## How to run it

```bash
pip install -e .
ffxiv-routine list
ffxiv-routine done "Myra" "Level 90 Roulette" --type daily
ffxiv-routine done "Myra" "Weekly Hunt Bills" --type weekly
ffxiv-routine cooldown "Myra" "Blacksmith Crafting" --hours 24
ffxiv-routine status "Myra"
```

## Verification results

- `python3 -m pytest`: 13 passed, 0 failed (offline, no network)
- CLI end-to-end smoke test: `list`, `done` (daily/weekly), `cooldown`, and
  `status` all ran successfully against `~/.ffxiv_routines.json`, and status
  correctly reported "done today", "done this week", and "cooldown active".

## Known gaps

- Weekly reset is modeled as calendar date anchored on Tuesday; time-of-day
  within reset day is not tracked.
- No `--data` flag to override the storage path; path is fixed at
  `~/.ffxiv_routines.json`.
- No "undo" or "edit last entry" command.
- No tests for CLI I/O/storage layer (date logic only, per scope).
- No packaging to PyPI; install from source only.
