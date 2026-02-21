from dateutil.parser import parse
import sqlite3 as sl
from portfolio.utils.config import db
from portfolio.utils.lib import named_tuple_factory
from portfolio.calc.changes.change_classes import Change, ChangeOverTime
from portfolio.calc.previous.first_entry import first_entry
from portfolio.calc.previous.previous_by_days_elapsed import previous_by_days_elapsed
from portfolio.calc.previous.previous_by_run_id import previous_by_run_id
from portfolio.utils.init import init
# from icecream import ic

# from portfolio.utils.lib import get_last_run_id
from workstation1.lib.logging import log


def get_change_overtime(run_id, account_id, product_id, amount, timestamp_str) -> ChangeOverTime:
    account = ""
    product = ""
    
    prod_sql = """
    select descr as product
    from product where product_id=?
    """
    with sl.connect(db) as conn:
        conn.row_factory = named_tuple_factory
        c = conn.cursor()
        prod_row = c.execute(prod_sql, (product_id,)).fetchone() 

    if prod_row:
        product = prod_row.product

    account_sql = """
    select descr as account
    from account where account_id=?
    """
    with sl.connect(db) as conn:
        conn.row_factory = named_tuple_factory
        c = conn.cursor()
        account_row = c.execute(account_sql, (account_id,)).fetchone()

    if account_row:
        account = account_row.account

    last_run_change = None
    weekly_change = None
    monthly_change = None
    alltime_change = None
    timestamp = parse(timestamp_str)

    # net_amount = net_trades(as_of_date=timestamp_str, account_id=account_id, product_id=product_id)
    # if net_amount: amount = net_amount

    previous = previous_by_run_id(
        run_id=run_id, account_id=account_id, product_id=product_id
    )
    if previous:
        last_run_change = Change(
            old_value=previous.amount,
            new_value=amount,
            from_date=parse(previous.timestamp),
            to_date=timestamp,
        )

    previous = previous_by_days_elapsed(
        account_id=account_id, product_id=product_id, days=7
    )
    if previous:
        weekly_change = Change(
            old_value=previous.amount,
            new_value=amount,
            from_date=parse(previous.timestamp),
            to_date=timestamp,
        )

    previous = previous_by_days_elapsed(
        account_id=account_id, product_id=product_id, days=30
    )
    # if not previous:
    #     previous = first_entry(account_id=account_id, product_id=product_id)
    if previous:
        monthly_change = Change(
            old_value=previous.amount,
            new_value=amount,
            from_date=parse(previous.timestamp),
            to_date=timestamp,
        )

    previous = first_entry(account_id=account_id, product_id=product_id)
    if previous:
        # alltime_change, _ = change_str(
        #     amount=amount,
        #     timestamp=timestamp,
        #     previous_amount=previous.amount,
        #     previous_timestamp=previous.timestamp,
        # )
        alltime_change = Change(
            old_value=previous.amount,
            new_value=amount,
            from_date=parse(previous.timestamp),
            to_date=timestamp,
        )
        if round(amount) == round(previous.amount):
            alltime_change_str = f"No change in {alltime_change.timespan}"
        else:
            alltime_change_str = alltime_change.change_str
            if not alltime_change_str:
                log.warn(f"First entry exists, but all time change is blank for {account} {product}")
                log.info(f"Previous value: {previous}")
                log.info(f"Amount: {amount}, Timestamp: {timestamp}")
        days = (timestamp - parse(previous.timestamp)).days
        if days > 30 and alltime_change.change > 0:
            apr = alltime_change.apr
            alltime_change_str += f"  {round(apr,1)}% apr over {alltime_change.timespan}"

    return {
        "last_run": last_run_change.change_str if last_run_change else "",
        "weekly": weekly_change.change_str if weekly_change else "",
        "monthly": monthly_change.change_str if monthly_change else "",
        "alltime": alltime_change.change_str if alltime_change else "",
        "alltime_apr": alltime_change.apr if alltime_change else 0.0,
    }

if __name__ == "__main__":
    # from datetime import datetime
    init(421)
    # run_id, timestamp = get_last_run_id()
    # account_id = 1
    # product_id = 1
    # amount = 100
    # changes = get_change_overtime(run_id=run_id, account_id=account_id, product_id=product_id, amount=amount, timestamp_str=timestamp)
