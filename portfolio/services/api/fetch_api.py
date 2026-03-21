import sqlite3 as sl
from datetime import datetime
from dateutil.parser import parse
from portfolio.calc.changes.change_classes import Change
# from portfolio.calc.changes.change_str import change_str
from portfolio.calc.instrument_status.insert_actual_total import insert_actual_total
from portfolio.calc.previous.previous_by_run_id import previous_by_run_id
from portfolio.services.api.exchange_rate import get_exchange_rate
from portfolio.utils.config import db
from portfolio.utils.lib import named_tuple_factory
from portfolio.utils.init import init
from pipeline1.lib.logging import log

# from changes import change_str, get_last_run_id
# from portfolio.services.api.ftx import ftx_balance
from portfolio.services.api.binance import binance_balance
from portfolio.services.api.moralis.defi_balances import moralis_defi_balance
from portfolio.services.api.coin_market_cap import cmc_get_value
# from icecream import ic

from portfolio.utils.models.actual_total import ActualTotal


def fetch_api(run_mode, run_id, timestamp):
    if not timestamp:
        log.info("Fetch API: No timestamp, using current date and time")
        timestamp = datetime.now().isoformat()

    sql = """
        select ac.account_id, ac.address, ac.descr as account,
        act.dummy, 
        p.product_id, p.descr as product, p.data_source
        from actual_total act
        inner join account ac
        on ac.account_id=act.account_id
        inner join product p
        on p.product_id=act.product_id
        where act.seq=
            (select max(seq) from actual_total
            where account_id=act.account_id
            and product_id=act.product_id
            )
        /* and p.data_source in ('CMC', 'MORALIS_API', 'BINANCE_API') */
        and p.data_source in ('CMC', 'MORALIS_API', 'EXCHANGE_RATE_API')
        and act.status='A'
        """
    api = {
        "BINANCE_API": binance_balance,
        "CMC": cmc_get_value,
        "MORALIS_API": moralis_defi_balance,
        "EXCHANGE_RATE_API": get_exchange_rate,
    }

    with sl.connect(db) as conn:
        conn.row_factory = named_tuple_factory
        c = conn.cursor()
        rows = c.execute(sql).fetchall()

    for row in rows:
        # log.debug(f"{row.data_source}: {row.account} {row.product}")
        handler = api.get(row.data_source)
        if handler is None:
            log.warn(f"Unsupported data source: {row.data_source}")
            continue

        try:
            result = handler(
                run_mode=run_mode,
                account_id=row.account_id,
                product_id=row.product_id,
                product_descr=row.product)
        except (ConnectionError, TimeoutError, ValueError, TypeError, KeyError) as e:
            msg = f"{e}"
            log.warn(msg[:130])
            log.info(f"Error row: {row.data_source}, {row.account}, {row.product}")
            continue

        if not result["value"]:
            log.warn(f"No value returned by {row.data_source} API for {row.account}, {row.product}")
            continue

        # log.bold(f"Amount from API {row.data_source}: {row.account} {row.product} {round(result['value'])}")
        insert_actual_total(ActualTotal(
            run_id=run_id,
            timestamp=timestamp,
            account_id=row.account_id,
            product_id=row.product_id,
            amount=result["value"],
            units=result["units"],
            price=result["price"],
        ))

        previous = previous_by_run_id(
            run_id=run_id,
            account_id=row.account_id,
            product_id=row.product_id,
        )

        change = ""
        if previous:
            # change, _ = change_str(
            #     amount=result["value"],
            #     timestamp=timestamp,
            #     previous_amount=previous.amount,
            #     previous_timestamp=previous.timestamp,
            # )
            change = Change(
                old_value=previous.amount,
                new_value=result["value"],
                from_date=parse(previous.timestamp),
                to_date=timestamp,
            )

        log.bold(f"{row.data_source} {row.account} {row.product}: {round(result['value'])}  {change.change_str if change else ''}")


if __name__ == "__main__":
    init()
    # run_id, timestamp = get_last_run_id()
    # print(f"last run_id, timestamp: {run_id}, {timestamp}")
    # fetch_api(run_id, timestamp)
