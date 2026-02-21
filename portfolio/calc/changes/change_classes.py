from typing import Any, TypedDict
from dateutil.parser import parse
from portfolio.calc.changes.apr import calc_apr
from portfolio.calc.changes.days_ago import get_timespan_descr


class Change:
    def __init__(self, old_value: float, new_value: float, from_date: Any, to_date: Any):
        if isinstance(from_date, str):
            from_date = parse(from_date)
        if isinstance(to_date, str):
            to_date = parse(to_date)
        self.timespan = get_timespan_descr(new_timestamp=to_date, old_timestamp=from_date)

        self.change = new_value - old_value
        change_str = ""
        if self.change >= -0.5 and self.change <= 0.5:
            self.change = 0
            change_str = f"No change in {self.timespan}"
        else:
            change_str = "{:+.0f}".format(self.change)

        self.days = (to_date - from_date).days
        
        self.percent = self.change / old_value if old_value else 0
        self.daily_change = self.change / self.days if self.days else 0

        self.apr = 0
        if old_value and self.change > 0:
            self.apr = calc_apr(principal=old_value, change=self.change, days=self.days)
            # apr_new = self.daily_change * 365 / old_value if old_value else 0

        if self.apr >= -0.1 and self.change <= 0.1:
            self.apr = 0

        if self.apr != 0 and self.days > 30:
            change_str += f"  {round(self.apr,1)}% apr over {self.timespan}"
        self.change_str = change_str


class ChangeOverTime(TypedDict):
    last_run: str
    weekly: str
    monthly: str
    alltime: str
    alltime_apr: float
