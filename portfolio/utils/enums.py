from enum import Enum


class RUN_MODE(Enum):
    """
    normal or no args   Fetch html, call APIs, generate next run_id.
    failed              Try again to parse failed runs. Does not fetch html.
    reload              Parse the last run_id. Does not fetch html.
    reload <run_id>     Parse the given run_id. Does not fetch html.
    report              Generate reports only. No fetching of html, no APIs calls.
    """
    NORMAL, FAILED, RELOAD, REPORT = range(4)


class INSTRUMENT_STATUS(Enum):
    OPEN, PENDING_CLOSE, CLOSED = range(3)
