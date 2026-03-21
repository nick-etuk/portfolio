import os
import platform
import subprocess
import sys

# from icecream import ic
from portfolio.calc.instrument_status.update_status import update_instrument_status
# from portfolio.calc.targets import targets
from portfolio.calc.totals.show_totals import show_totals
from portfolio.calc.changes.report_changes import report_changes
from portfolio.interactive.manual_balances.manual_balances import get_manual_balances
from portfolio.reports.wallet_totals import get_wallet_totals
from portfolio.risks.risks import check_risks
# from portfolio.services.api.fetch_api import fetch_api

from portfolio.services.api.fetch_api import fetch_api
from portfolio.services.api.moralis.check_moralis_for_new_protocols import check_moralis_for_new_protocols
from portfolio.services.api.moralis.wallet_token_values import moralis_wallet_token_values
from portfolio.services.html.fetch_html_cypress import fetch_html_cypress
from portfolio.services.html.fetch_html_selenium import fetch_html_selenium
from portfolio.services.queue.file_based_queue import queue_html_accounts
from portfolio.services.html.html_report import create_html_report
from portfolio.services.html.parse_html import parse_html

from portfolio.utils.init import error
from portfolio.utils.config import webdriver, cypress_data_dir, data_dir
from pipeline1.lib.logging import log



def fetch_html(run_mode: str, run_id: int):
    if webdriver == "cypress":
        queue_html_accounts(run_id=run_id, run_mode=run_mode, queue_dir=os.path.join(cypress_data_dir, "queue"))
        fetch_html_cypress(run_id, run_mode)
    elif webdriver == "selenium":
        queue_html_accounts(run_id=run_id, run_mode=run_mode, queue_dir=os.path.join(data_dir, "queue"))
        fetch_html_selenium(run_mode=run_mode, run_id=run_id, queue_dir=os.path.join(data_dir, "queue"))
    else:
        error(f"Unknown webdriver {webdriver}")



def fetch_data(run_mode: str, run_id: int, timestamp: str, reload_account: str = ""):
    if run_mode in ['normal', 'fetch']:
        log.info(f"Fetching data for run_id {run_id} with timestamp {timestamp} and run_mode {run_mode}")
        get_manual_balances(run_id, timestamp)
        fetch_api(run_mode=run_mode, run_id=run_id, timestamp=timestamp)
        moralis_wallet_token_values(run_mode=run_mode, run_id=run_id, timestamp=timestamp)
        check_moralis_for_new_protocols()
        fetch_html(run_id=run_id, run_mode=run_mode)

    parse_html(run_mode, run_id, reload_account)
    instrument_status_changes = update_instrument_status(run_mode, run_id)
    changes = report_changes(run_id)
    totals = show_totals(run_id, timestamp, "total")
    wallet_totals = get_wallet_totals()
    # my_targets = targets(totals) # todo: fix this # pylint: disable=fixme
    risk_violations = check_risks(totals.combined)

    html_file = create_html_report(
        changes=changes,
        totals_table=totals.totals_table,
        wallet_totals=wallet_totals,
        targets=None,
        bitquery_balances="",
        instrument_status_changes=instrument_status_changes,
        risk_violations=risk_violations,
    )

    if platform.system() == "Windows":
        subprocess.Popen([r"pwsh.exe", "-c", html_file], shell=True)
    else:
        subprocess.Popen([r"open", html_file])

    # if status == "ERROR":        sys.exit(1)


if __name__ == "__main__":
    # init(415)
    # changes = report_changes(415)
    # ic(changes)



    # instrument_status_changes = update_instrument_status(run_mode, run_id)
    # ic(instrument_status_changes)
    # moralis_wallet_token_values(run_mode="dry_run", run_id=run_id, timestamp=timestamp)

    # fetch_data()
    # if any ERROR messages for the current run_id, exit with error status
    pass