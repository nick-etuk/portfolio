
from datetime import datetime
from typing import Optional
from portfolio.services.fetch_data import fetch_data
from portfolio.utils.init import init
from pipeline1.lib.logging import log
from portfolio.utils.next_run_id import get_timestamp, next_run_id
from portfolio.utils.show_usage import show_usage
from portfolio.utils.enums import RunMode
# from icecream import ic

fetch_modes = [mode.value for mode in RunMode]

def do_fetch(args: Optional[list[str]] = None) -> None:
    if args is None:
        args = []
    args_len = len(args)
    if args_len == 0:
        run_mode: str = RunMode.NORMAL.value
    else:
        run_mode = args[0]
    log.debug(f"Run mode from args: {run_mode}")
    if args_len >= 1:
        if run_mode not in fetch_modes:
            log.error(f"Invalid run mode: {run_mode}")
            show_usage()
            return


    run_id, timestamp = next_run_id(run_mode)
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

    fetch_data(run_mode, run_id, timestamp, account_to_reload)
    