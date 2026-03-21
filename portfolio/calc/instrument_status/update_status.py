# import sys
from portfolio.calc.instrument_status.open_instrument import open_instrument
from portfolio.calc.instrument_status.missing_instrument import missing_instrument
# from portfolio.calc.instrument_status.missing_again import missing_again
# from portfolio.calc.instrument_status.closed import closed
from portfolio.calc.instrument_status.report_status_changes import (
    report_instrument_status_changes,
)
from portfolio.utils.enums import RunMode
# from portfolio.utils.lib import get_last_run_id


def update_instrument_status(run_mode: str, run_id: int):
    if run_mode != RunMode.NORMAL:
        return
    open_instrument(run_mode, run_id)
    missing_instrument(run_mode, run_id)
    # missing_again(run_mode, run_id)
    # closed(run_mode, run_id)
    changes = report_instrument_status_changes(run_id)
    return changes


if __name__ == "__main__":
    pass
    # run_id = get_last_run_id() if len(sys.argv) == 1 else int(sys.argv[1])
    # update_instrument_status("dry_run", run_id)
