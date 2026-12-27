import argparse
import threading
import time
import os
from typing import Optional

from dotenv import load_dotenv

from util import monitor_run
from switcher_client.lib.globals.global_context import DEFAULT_ENVIRONMENT
from switcher_client import Client, ContextOptions, WatchSnapshotCallback, LoadSnapshotOptions

load_dotenv()
API_KEY = os.getenv('SWITCHER_API_KEY')
SWITCHER_URL = os.getenv('SWITCHER_URL')
SWITCHER_KEY = 'CLIENT_PYTHON_FEATURE'

def start_monitor(switcher, details=False, once=False):
    """ Runs the monitor once in the foreground, or in a background thread otherwise """
    if once:
        monitor_run(switcher, details, once=True)
        return

    threading.Thread(target=monitor_run, args=(switcher, details), daemon=True).start()

def setup_context(options: Optional[ContextOptions] = None, environment = DEFAULT_ENVIRONMENT):
    Client.build_context(
        domain='Switcher API',
        url=SWITCHER_URL,
        api_key=API_KEY,
        component='switcher-client-python',
        environment=environment,
        options=options
    )

# Use cases

def uc_simple_api_call(once=False):
    """ Use case: Check Switcher using remote API """
    setup_context(ContextOptions(
        local=False
    ))

    switcher = Client.get_switcher(SWITCHER_KEY)
    start_monitor(switcher, once=once)

def uc_simple_api_call_with_throttle(once=False):
    """ Use case: Check Switcher using remote API with throttle """
    setup_context(ContextOptions(
        local=False
    ))

    switcher = Client.get_switcher(SWITCHER_KEY)
    switcher.throttle(period=5000)  # 5 seconds
    start_monitor(switcher, details=True, once=once)

def uc_load_snapshot_from_remote(once=False):
    """ Use case: Load snapshot from remote API """
    setup_context(ContextOptions(
        local=True,
        snapshot_location='tests/playground/snapshots/temp'
    ))

    Client.load_snapshot(LoadSnapshotOptions(
        fetch_remote=True
    ))

    print(f"Snapshot version: {Client.snapshot_version()}")

def uc_auto_update_snapshot(once=False):
    """ Use case: Auto update snapshot """
    setup_context(ContextOptions(
        local=True,
        snapshot_location='tests/playground/snapshots/temp',
        snapshot_auto_update_interval=10
    ))

    Client.load_snapshot(LoadSnapshotOptions(
        fetch_remote=True
    ))

    print(f"Initial snapshot version: {Client.snapshot_version()}")
    Client.schedule_snapshot_auto_update(
        callback=lambda _, updated: (
            print(f"Snapshot updated to version: {Client.snapshot_version()}") if updated else None
        )
    )

def uc_check_switchers(once=False):
    """ Use case: Check switchers """
    setup_context()

    try:
        Client.check_switchers([SWITCHER_KEY, 'NON_EXISTENT_SWITCHER'])
    except Exception as e:
        print(f"❌ Configuration error: {e}")

def uc_watch_snapshot(once=False):
    """ Use case: Watch snapshot file for changes """
    setup_context(
        environment='default_load_1',
        options=ContextOptions(
            local=True,
            snapshot_location='tests/snapshots'
    ))

    ver = Client.load_snapshot()
    Client.watch_snapshot(WatchSnapshotCallback(
        success=lambda: print("✅ Snapshot loaded successfully"),
        reject=lambda e: print(f"❌ Error loading snapshot: {e}")
    ))

    switcher = Client.get_switcher('FF2FOR2030')
    start_monitor(switcher, details=True, once=once)

# Use cases that run to completion by default; the others keep running until interrupted
ONCE_BY_DEFAULT = {'uc_load_snapshot_from_remote', 'uc_check_switchers'}

def get_use_cases():
    return {name: fn for name, fn in globals().items() if name.startswith('uc_') and callable(fn)}

def main():
    use_cases = get_use_cases()
    parser = argparse.ArgumentParser(description='Switcher Client playground')
    parser.add_argument('-u', '--use-case', choices=sorted(use_cases), help='Use case to run')
    parser.add_argument('--list', action='store_true', help='List available use cases')

    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--once', action='store_true', help='Run once and exit')
    mode.add_argument('--loop', action='store_true', help='Keep running until interrupted (Ctrl+C)')

    args = parser.parse_args()
    if args.list:
        for name, fn in use_cases.items():
            print(f"{name}: {(fn.__doc__ or '').strip()}")
        return

    if not args.use_case:
        parser.error('-u/--use-case is required (use --list to see the options)')

    once = args.once or (not args.loop and args.use_case in ONCE_BY_DEFAULT)

    try:
        use_cases[args.use_case](once=once)
        while not once:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping...")

if __name__ == '__main__':
    main()
