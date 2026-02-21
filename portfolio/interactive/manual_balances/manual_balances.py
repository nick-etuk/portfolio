import os
import sys
import sqlite3 as sl
from datetime import datetime
from portfolio.interactive.manual_balances.get_manual_balance import get_manual_balance
from portfolio.utils.config import db, data_dir
from portfolio.utils.lib import named_tuple_factory
from workstation1.lib.logging import log

# from icecream import ic

def ok_to_proceed() -> bool:
    last_run_file = f"{data_dir}/manual_balances_last_run.txt"
    current_dtm = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if not os.path.exists(last_run_file):
        with open(last_run_file, "w") as f:
            f.write(current_dtm)
        return True
    with open(last_run_file, "r") as f:
        last_run_dtm = f.read().strip()
    
    last_run_dt = datetime.strptime(last_run_dtm, "%Y-%m-%d %H:%M:%S")
    delta = datetime.now() - last_run_dt
    if delta.days < 7:
        log.info(f"Manual balances entered less than 7 days ago on {last_run_dtm}.")
        log.info('Skipping manual balances entry')
        return False
    with open(last_run_file, "w") as f:
        f.write(current_dtm)
    return True


def get_manual_balances(run_id: int, timestamp: str) -> None:
    if not ok_to_proceed():
        log.info("No need to enter manual balances. Less than one week since last entered.")
        return
    
    input("Check Defi Lama. Press Enter to continue...")
    log.info("Enter manual balances")
    
    if not timestamp:
        timestamp = datetime.now().isoformat()

    account_sql = """
    select ac.account_id, ac.descr as account, ac.address
    from account ac
    where ac.address <> ''
    """

    with sl.connect(db) as conn:
        conn.row_factory = named_tuple_factory
        c = conn.cursor()
        rows = c.execute(account_sql).fetchall()

    for row in rows:
        get_manual_balance(row.account_id, run_id, timestamp)
    sys.exit(0)


if __name__ == "__main__":
    # init()
    # get_manual_balances(0, 0)
    pass
