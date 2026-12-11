from enum import Enum


class RunMode(Enum):
    """
    normal or no args   Fetch html, call APIs, generate next run_id.
    failed              Try again to parse failed runs. Does not fetch html, no APIs calls.
    reload              Parse the last run_id. Does not fetch html, no APIs calls..
    reload <run_id>     Parse the given run_id. Does not fetch html, no APIs calls..
    report              Generate reports only. No fetching of html, no APIs calls.
    """
    NORMAL = "normal"
    FAILED = "failed"
    RELOAD = "reload"
    # REPORT = "report"


class InstrumentStatus(Enum):
    OPEN, PENDING_CLOSE, CLOSED = range(3)
