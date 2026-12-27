# Playground

Sample use cases for manually exercising the Switcher Client.

## Setup

Remote use cases need an API key. Create a `.env` file (loaded via `python-dotenv`) with:

```
SWITCHER_API_KEY=<your-api-key>
SWITCHER_URL=<your-switcher-url>
```

## Usage

Run from the repository root:

```
python tests/playground/index.py -u <use_case> [--once | --loop]
python tests/playground/index.py --list
```

| Option | Description |
| --- | --- |
| `-u`, `--use-case` | Use case to run (required unless `--list`) |
| `--list` | List available use cases with descriptions |
| `--once` | Run once and exit |
| `--loop` | Keep running until interrupted (Ctrl+C) |

`--once` and `--loop` are mutually exclusive. Without either, `uc_load_snapshot_from_remote` and `uc_check_switchers` run once, and the other use cases loop.

## Use cases

```
# Check Switcher using remote API (loop by default)
python tests/playground/index.py -u uc_simple_api_call

# Check Switcher using remote API with throttle (loop by default)
python tests/playground/index.py -u uc_simple_api_call_with_throttle

# Load snapshot from remote API (once by default)
python tests/playground/index.py -u uc_load_snapshot_from_remote

# Auto update snapshot (loop by default)
python tests/playground/index.py -u uc_auto_update_snapshot

# Check switchers (once by default)
python tests/playground/index.py -u uc_check_switchers

# Watch snapshot file for changes (loop by default)
python tests/playground/index.py -u uc_watch_snapshot
```

Append `--once` or `--loop` to any of them to override the default.

## Adding a use case

Define a function named `uc_<name>(once=False)` in `index.py` with a docstring; it is discovered automatically. For monitoring-style samples, call `start_monitor(switcher, once=once)`. To make a use case run once by default, add it to `ONCE_BY_DEFAULT`.
