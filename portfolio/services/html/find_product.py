from datetime import datetime
from dateutil.parser import parse
from portfolio.calc.changes.days_ago import get_timespan_descr
from portfolio.utils.init import warn
from portfolio.utils.utils import first_number
from portfolio.utils.config import db
import sqlite3 as sl
from portfolio.utils.lib import named_tuple_factory
from portfolio.services.html.selectors.liquidity_pool_v2 import select_liquidity_pool
from portfolio.services.html.selectors.other import (
    subtotal,
    wallet,
    beefy_ape_usdt,
    beefy_baby_usdt,
    beefy_fantom,
    beefy_usd_plus,
    aave,
    spooky,
    quickswap_usdc_dai,
    yearn_dai,
    select_asset_summary,
)

# from icecream import ic


def find_product(html, row, account_id):
    """
    row = product_id, p.descr as product, p.chain,
    p.project, p.html_label, p.html_table_columns,
    """

    product_selector_func = {
        "Aave Avlanche USDC": aave,
        "Aave Avlanche USDT": aave,
        "Beefy Babyswap USDT BUSD": beefy_baby_usdt,
        "Beefy Apeswap USDT BUSD": beefy_ape_usdt,
        "Beefy Spiritswap DAI USDC": beefy_fantom,
        "Beefy Veladrome USD Plus": beefy_usd_plus,
        "HTML total": subtotal,
        "QuickSwap USDC + DAI": quickswap_usdc_dai,
        "SpookySwap USDC + DAI": spooky,
        "HTML Wallet Total": wallet,
        "Yearn DAI": yearn_dai,
        # "Curve aave": liquidity_pool_5_col,
        # "Beefy Spiritswap DAI USDC": asset_summary,
        # "Dystopia DAI": liquidity_pool_3_col,
        # "Grizzly Pancacke USDT": asset_summary,
        # "Penrose DAI": liquidity_pool_5_col,
        # "Stargate USDT": liquidity_pool_4_col,
        # "Tetu USDC": asset_summary,
    }

    prod_descr = row.product

    if prod_descr in product_selector_func:
        search_results = product_selector_func[prod_descr](
            html=html,
            product=row.product,
            chain=row.chain,
            project=row.project,
            html_label=row.html_label,
        )
    else:
        if row.html_table_columns:
            search_results = select_liquidity_pool(
                html=html,
                columns=row.html_table_columns,
                product=row.product,
                chain=row.chain,
                project=row.project,
                html_label=row.html_label,
            )
        else:
            search_results = select_asset_summary(
                html=html,
                product=row.product,
                chain=row.chain,
                project=row.project,
                html_label=row.html_label,
            )

    product_amount_str = ""
    if search_results:
        product_amount_str = first_number(
            search_results.replace("$", "").replace(",", "")
        )
    else:
        last_seen_sql = """
        select act.amount, act.timestamp,
        ac.descr as account, ac.address
        from actual_total act
        inner join product p
        on p.product_id=act.product_id
        inner join account ac
        on ac.account_id=act.account_id
        where act.seq=
            (select max(seq) from actual_total
            where account_id=act.account_id
            and product_id=act.product_id
            )
        and ac.account_id=?
        and p.product_id=?
        and act.status='A'
        """
        with sl.connect(db) as conn:
            conn.row_factory = named_tuple_factory
            c = conn.cursor()
            last_seen_row = c.execute(last_seen_sql, (account_id, row.product_id)).fetchone()

        # if last_seen_row and last_seen_row.amount:
        if last_seen_row:
            # info(f"{amount_row.account} {amount_row.address}")
            # product_amount_str = input(f"{row.product} ({amount_row.old_amount}):")
            warn(
                f"{row.product} not found in HTML. Last seen {get_timespan_descr(datetime.now(), parse(last_seen_row.timestamp))} ago - {last_seen_row.amount} {last_seen_row.account} {last_seen_row.address}"
            )

    return float(product_amount_str) if product_amount_str else 0
