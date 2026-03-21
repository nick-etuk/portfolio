
import sys
import sqlite3 as sl
from portfolio.cli.do_fetch import do_fetch
from portfolio.utils.config import db
from portfolio.utils.enums import RunMode
from portfolio.utils.init import info
from portfolio.utils.lib import named_tuple_factory
from portfolio.cli.match_product_name import match_product_name
# from portfolio.utils.models.actual_total import ActualTotal
# from pipeline1.lib.logging import log
from icecream import ic

def cli_command():
    # pylint: disable=too-many-branches, too-many-return-statements
    if len(sys.argv) < 2:
        do_fetch()
        return
    
    command = sys.argv[1].lower()
    args = sys.argv[2:]
    ic(sys.argv)
    ic(args)
    run_modes = [mode.value for mode in RunMode]
    transaction_commands = ['buy', 'sell', 'watch']
    all_commands = run_modes + transaction_commands
    if command not in all_commands:
        info(f"Invalid command {command}")
        return
    
    if command in run_modes:
        do_fetch([command] + args)
        return
    
    product = match_product_name(args)
    if not product:
        return
    
    sql = """
    select act.amount, act.units, act.price,
    ac.account_id, ac.descr as account
    from actual_total act
    inner join account ac
    on ac.account_id=act.account_id
    where act.product_id=?
    and act.seq=
        (select max(seq) from actual_total
        where account_id=act.account_id
        and product_id=act.product_id)
    and act.status='A'
    """
    with sl.connect(db) as conn:
        conn.row_factory = named_tuple_factory
        c = conn.cursor()
        rows = c.execute(sql, (product["product_id"],)).fetchall()

    if not rows:
        info(f"Not currently holding {product['product']}")
        return
    
    if len(rows) > 1:
        info(f"Multiple accounts holding {product['product']}:")
        for row in rows:
            info(f"{row.account_id} {row.account}")
        return
    
    info(f"{command.capitalize()}ing {rows[0].account} {product['product']} {rows[0].amount}")
    input("Press Enter to confirm or ctrl-c to cancel: ")
    return

    # account_id = rows[0].account_id
    # amount = rows[0].amount

    # insert_actual_total(ActualTotal(
    #     run_id=run_id,
    #     timestamp=timestamp,
    #     account_id=account_id,
    #     product_id=product["product_id"],
    #     amount=amount,
    #     units=rows[0].units,
    #     price=rows[0].price,
    #     status="I",
    # ))

    # insert_status(
    #     account_id=account_id,
    #     product_id=product["product_id"],
    #     status="CLOSED",
    #     run_id=run_id,
    # )

    # if command == "sell":
    #     amount = -amount

    # insert_trade(command, account_id, product["product_id"], amount)


if __name__ == "__main__":
    cli_command()