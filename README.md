# ffxiv-routine-tracker

A small, local-first command-line tool for FFXIV players who want to track daily
routines (roulettes), weekly routines (hunts), and crafting cooldowns across
multiple characters. Data stays on your machine in a single JSON file -- no
account, no API key, no network calls.

Built by Asdale Dynamics, LLC (Indiana), makers of beginner-friendly AI
education, practical tools, and gaming helpers. Learn more at
dylanasdale.github.io.

## Usage

Install from source:

```bash
git clone <this-repo>
cd ffxiv-routine-tracker-cli
pip install .
```

Or install in editable mode for development:

```bash
pip install -e .
```

Run the CLI (the `ffxiv-routine` command is installed automatically):

```bash
ffxiv-routine list
```

Mark a daily roulette done for a character:

```bash
ffxiv-routine done "Myra" "Level 90 Roulette" --type daily
```

Mark a weekly hunt done:

```bash
ffxiv-routine done "Myra" "Weekly Hunt Bills" --type weekly
```

Set a crafting cooldown (e.g. 24 hours):

```bash
ffxiv-routine cooldown "Myra" "Crafting Cooldown" --hours 24
```

Check status for one character:

```bash
ffxiv-routine status "Myra"
```

Check status for all tracked characters:

```bash
ffxiv-routine status
```

Data is stored locally at `~/.ffxiv_routines.json`.

## Commands

| Command | Purpose |
|---------|---------|
| `ffxiv-routine list` | List tracked characters |
| `ffxiv-routine done <char> <name> --type daily\|weekly\|cooldown` | Mark a routine done |
| `ffxiv-routine cooldown <char> <name> --hours <n>` | Set a crafting cooldown |
| `ffxiv-routine status [<char>]` | Show routine status (all characters if omitted) |

## Tests

Run the test suite offline:

```bash
python -m pytest
```

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC. See LICENSE.

## Credit

Created by Asdale Dynamics, LLC -- Dylan Asdale, registered nurse turned AI
author and founder of Asdale Dynamics, LLC (Indiana, formed October 2026).
Beginner-friendly AI education, books, guides, and practical tools.
dylanasdale.github.io
