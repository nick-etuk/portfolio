import sqlite3 as sl
from typing import Optional
from portfolio.calc.changes.change_classes import Change
# from portfolio.calc.changes.change_str import change_str
# from portfolio.calc.debts_by_product import net_amount
from portfolio.utils.config import db
# from portfolio.utils.dict_to_object import AttrDict
from portfolio.utils.lib import named_tuple_factory
from portfolio.utils.models.actual_total import ActualTotal


def previous_by_seq(seq, account_id, product_id, amount, timestamp) -> Optional[ActualTotal]:
    sql = """
    select seq, run_id, timestamp, amount
    from actual_total act
    where seq=
        (select max(seq) from actual_total
        where account_id=act.account_id
        and product_id=act.product_id
        and seq<?)
    and account_id=?
    and product_id=?
    and act.status='A'
    """
    with sl.connect(db) as conn:
        conn.row_factory = named_tuple_factory
        c = conn.cursor()
        row = c.execute(
            sql,
            (
                seq,
                account_id,
                product_id,
            ),
        ).fetchone()

    if not row:
        # return row
        return None
    # change, _ = change_str(
    #     amount=amount,
    #     timestamp=timestamp,
    #     previous_amount=row.amount,
    #     previous_timestamp=row.timestamp,
    # )
    change = Change(
        old_value=row.amount,
        new_value=amount,
        from_date=row.timestamp,
        to_date=timestamp,
    )
    # amount = net_amount(row.amount, account_id, product_id)
    return ActualTotal(
        seq=row.seq,
        run_id=row.run_id,
        timestamp=row.timestamp,
        amount=row.amount,
        change=change.change_str,
    )