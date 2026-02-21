import sqlite3 as sl
from portfolio.utils.config import db
from portfolio.utils.lib import (
    named_tuple_factory,
)
from portfolio.utils.models.actual_total import ActualTotal
from portfolio.utils.next_seq import get_next_seq


# def insert_actual_total(
#     run_id, timestamp, account_id, product_id, amount, units=0, price=0, status="A"
# ):
def insert_actual_total(actual_total: ActualTotal):

    next_seq = get_next_seq()
    insert_sql = """
    insert into actual_total (seq, account_id, product_id, run_id, timestamp, amount, units, price, status, dummy)
    values(?,?,?,?,?,?,?,?,?,?)
    """
    with sl.connect(db) as conn:
        conn.row_factory = named_tuple_factory # todo: remove this line
        c = conn.cursor()
        c.execute(insert_sql,
            (
                next_seq,
                actual_total.account_id,
                actual_total.product_id,
                actual_total.run_id,
                actual_total.timestamp,
                float(actual_total.amount),
                actual_total.units,
                actual_total.price,
                actual_total.status,
                "N",
            ))
        conn.commit()
