
from datetime import datetime
from portfolio.services.fetch_data import fetch_data
from portfolio.utils.init import init
from workstation1.lib.logging import log
from portfolio.utils.next_run_id import get_timestamp, next_run_id
from portfolio.utils.show_usage import show_usage


def do_fetch(args: list[str]) -> None:
    fetch_mode = "normal"
    args_len = len(args)

    if args_len >= 1:
        fetch_modes = ["retry", "reload", "dry_run", "report"]
        if args[0] not in fetch_modes:
            log.error(f"Invalid fetch mode: {args[0]}")
            show_usage()
            return

        fetch_mode = args[0]

    run_id, timestamp = next_run_id(fetch_mode)
    init(run_id)

    if args_len >= 2:
        run_id = int(args[1])
        timestamp = get_timestamp(run_id)

    if not timestamp:
        log.warn(f"No timestamp for {run_id}. Using current timestamp {timestamp}")
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
    account_to_reload = ""
    if args_len == 3:
        account_to_reload = args[2]

    fetch_data(fetch_mode, run_id, timestamp, account_to_reload)
    