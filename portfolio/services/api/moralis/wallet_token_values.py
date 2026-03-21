import re
import sqlite3 as sl
from typing import Any
from portfolio.calc.instrument_status.insert_actual_total import insert_actual_total
# from portfolio.services.api.moralis.wallet_chains import get_wallet_chains
from portfolio.utils.config import db
from portfolio.utils.enums import RunMode
from portfolio.utils.lib import named_tuple_factory
from portfolio.utils.models.actual_total import ActualTotal
# from portfolio.utils.next_seq import get_next_seq
from portfolio.services.api.moralis.moralis_config import (
    moralis_wallet_chains,
    spam_indicators,
    excluded_symbols,
    swap_symbol_names,
    existing_moralis_products,
    stable_coins,
)
from portfolio.services.api.moralis.call_api import call_moralis_api, save_response
from portfolio.services.api.moralis.load_last_response import load_last_response

from portfolio.services.api.moralis.add_cmc_prices import add_cmc_prices
from portfolio.utils.init import init
from pipeline1.lib.logging import log


def insert_product(symbol_name, chain):
    if symbol_name in existing_moralis_products:
        return

    existing_moralis_products.append(symbol_name)
    exists_sql = """
    select 1 as product_exists from product where product_id=?
    """
    with sl.connect(db) as conn:
        conn.row_factory = named_tuple_factory
        c = conn.cursor()
        row = c.execute(exists_sql, (symbol_name,)).fetchone()
        if row:
            return

    insert_sql = """
    insert into product (product_id, descr, data_source, chain, cash, volatile) 
    values (?, ?, ?, ?, 'Y', ?)
    """

    volatile = "N" if symbol_name in stable_coins else "Y"
    with sl.connect(db) as conn:
        conn.row_factory = named_tuple_factory
        c = conn.cursor()
        c.execute(
            insert_sql,
            (symbol_name, symbol_name, "MORALIS_TOKEN_API", chain, volatile),
        )
        conn.commit()


def insert_transaction(run_id, timestamp, account_id, symbol: dict):
    symbol_name = symbol["symbol"]
    value = symbol["value"]

    log.bold(f"Amount from API MORALIS_TOKEN_API: {account_id} {symbol_name} {round(value)}")

    insert_actual_total(ActualTotal(
        run_id=run_id,
        timestamp=timestamp,
        account_id=account_id,
        product_id=symbol_name,
        amount=value,
        units=symbol["units"],
        price=symbol["price"],
    ))


def save_balances(run_mode, run_id, timestamp, account_id, account, symbols: dict):
    if run_mode != RunMode.NORMAL:
        return
    for symbol_name in symbols:
        symbol = symbols[symbol_name]
        if "value" not in symbol:
            log.warn(f"Symbol {symbol_name} has no value")
            continue
        if account == "Old Personal Medium" and symbol_name == "BUSD":
            # Incorrect values returned by Moralis for Old Personal Medium 	 BUSD bsc 	 13006
            continue
        value = symbol["value"]
        if value < 1:
            # print(f"Skipping {symbol_name} with value {value}")
            continue
        # log.info(
        #     f"Moralis API token: {account} \t {symbol_name} {symbol['chain']} \t {round(value)}"
        # )

        insert_product(symbol_name, symbol["chain"])
        insert_transaction(
            run_id=run_id, timestamp=timestamp, account_id=account_id, symbol=symbol
        )


def extract_token_units(response: Any, chain: str):
    amount_str = response["balance"]
    if amount_str and "decimals" in response:
        decimals = response["decimals"]
        # insert decimal point into amount_str at position len(amount_str) - decimals
        # amount = float(
        #     amount_str[: len(amount_str) - decimals] + "." + amount_str[-decimals:]
        # )
        units = int(amount_str) / 10**decimals

        symbol_name = response["symbol"]

        if any(spam in symbol_name.lower() for spam in spam_indicators):
            # log(f"Spam: {symbol_name}")
            return None
        valid_symbol_name = re.match(r"^[\w-]+$", symbol_name) is not None
        # valid_symbol_name = True
        if not valid_symbol_name or symbol_name in excluded_symbols:
            # log(f"Invalid symbol {symbol}")
            return None

        if symbol_name in swap_symbol_names:
            symbol_name = swap_symbol_names[symbol_name]

        # my_chain = moralis_chain_reverse_lookup(chain)
        return {"symbol": symbol_name, "units": units, "chain": chain}


def moralis_wallet_token_values(run_mode, run_id, timestamp):

    account_sql = """
    select ac.account_id, ac.address, ac.descr as account
    from account ac
    where ac.address <> ' '
    """
    with sl.connect(db) as conn:
        conn.row_factory = named_tuple_factory
        c = conn.cursor()
        account_rows = c.execute(account_sql).fetchall()

    for account_row in account_rows:
        symbols = {}
        # for chain in moralis_chain.values():
        # chains = get_wallet_chains()
        if account_row.account_id not in moralis_wallet_chains:
            continue
        for chain in moralis_wallet_chains[account_row.account_id]:
            if run_mode == "dry_run":
                response = load_last_response(api_name='MORALIS_TOKEN_API', account=f"tokens_{account_row.account}", category=chain)
                if not response:
                    continue
            else:
                response = call_moralis_api(
                    "tokens", wallet_address=account_row.address, chain=chain
                )
                if not response:
                    continue
                save_response(response, f"tokens_{account_row.account}", chain)

            for response_row in response:
                if "balance" in response_row:
                    token_obj = extract_token_units(response_row, chain)
                    if not token_obj:
                        continue
                    # ic(token_obj)
                    symbol_name = token_obj["symbol"]
                    if symbol_name in symbols:
                        # print(f"Duplicate entry for {symbol_name} on {chain}")
                        symbols[symbol_name]["units"] += token_obj["units"]
                        # print(f"Incrementing existing units by {token_obj['units']} to {symbols[symbol_name]['units']}")
                        continue
                    symbols[symbol_name] = token_obj

        # ic(symbols)
        symbols_with_prices = add_cmc_prices(symbols)
        # ic(symbols_with_prices)
        save_balances(
            run_mode=run_mode,
            run_id=run_id,
            timestamp=timestamp,
            account_id=account_row.account_id,
            account=account_row.account,
            symbols=symbols_with_prices,
        )


if __name__ == "__main__":
    init()
    # print(cmc_get_value(account_id=2, product_id='GHNY', product=''))
    # print(cmc_get_value(account_id=6, product_id='FTT', product=''))
