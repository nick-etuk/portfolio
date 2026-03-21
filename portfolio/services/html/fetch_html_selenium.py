import json
import os
import codecs
import sqlite3 as sl
from time import sleep
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import WebDriverException, TimeoutException
# from selenium.webdriver.common.by import By
# from selenium.webdriver.support.wait import WebDriverWait
# from portfolio.calc.changes.change_str import change_str

from portfolio.utils.config import db, data_dir
from portfolio.utils.lib import named_tuple_factory
from pipeline1.lib.logging import log
from portfolio.utils.utils import random_pause

# from icecream import ic

def sub_fetch_html_selenium(queue_item, run_mode):
    '''
    queu_item =    {
                "accountId": account_id,
                "account": account_descr,
                "queueId": queue_id,
                "url": url,
                "fileName": filename,
                "lastTotal": last_total,
                "timestamp": timestamp,
            }
    '''
    sql = """
    select act.amount, act.timestamp
    from actual_total act
    inner join account ac
    on ac.account_id=act.account_id
    where act.account_id=?
    and act.product_id=7
    and seq=
        (select max(seq) from actual_total
        where account_id=act.account_id
        and product_id=act.product_id)
    """
    # with sl.connect(db) as conn:
    #     conn.row_factory = named_tuple_factory
    #     c = conn.cursor()
    #     last_run = c.execute(sql, (queue_item['accountId'],)).fetchone()

    # # last_total = last_run.amount
    last_total = 0

    # url = html_url + queue_item.address
    timestamp = datetime.now()
    # timestamp_str = timestamp.strftime("%Y-%m-%d %H:%M:%S")
    timestamp_str = timestamp.strftime("%Y-%m-%d_%H_%M_%S")
    base_filename = f"{queue_item['account']}_{timestamp_str}"
    output_path = os.path.join(data_dir, 'inbound_selenium')

    sleep_time = 30 if run_mode in ["reload", "retry"] else 15

    new_total = 0
    status = "PARSING"

    chrome_options = Options()
    if run_mode not in ["reload", "retry", "normal"]:
        chrome_options.add_argument("--headless")
    chrome_options.add_argument("--disable-extensions")
    chrome_options.add_argument("--disable-gpu")
    # driver = webdriver.Chrome(options=chrome_options, service_args=["--verbose", f"--log-path={log_dir}"])
    driver = webdriver.Chrome(options=chrome_options)

    try:
        driver.get(queue_item['url'])
        # refresh_element = WebDriverWait(driver, timeout=30).until(lambda d: d.find_element(By.CLASS_NAME, "UpdateButton_updateTimeNumber__XnaER"))
        # log(f"Sleeping for {sleep_time} seconds")
        sleep(sleep_time)

        # refresh_element = driver.find_element(
        #     By.CSS_SELECTOR, "[class*='UpdateButton_updateTimeNumber']"
        # )
        # driver.find_element(By.CLASS_NAME, "UpdateButton_updateTimeNumber__2afUS")
        # refresh_text = refresh_element.text
        # log(f"Refresh button text: {refresh_text}")

        # total_div = driver.find_element(
        #     By.CSS_SELECTOR, "[class*='HeaderInfo_totalAsset']"
        # )
        # driver.find_element(By.CLASS_NAME, "HeaderInfo_totalAsset__3PC8b")
        # total_text = total_div.text
        # total_text = total_text.replace("$", "").replace(",", "")
        # new_total = float(first_number(total_text))

        # if (new_total + new_total * 0.2) < last_total:
        #     status = "INVALID"

        if run_mode in ["reload", "retry"] or status == "INVALID":
            driver.save_screenshot(os.path.join(output_path, base_filename + ".png"))

    except (WebDriverException, TimeoutException) as e:
        msg = f"{e}"
        print(msg)
        # print full message to stdout, write truncated version to log
        log.warn(msg[:130])
        status = "ERROR"

    # change, apr = change_str(
    #     amount=new_total,
    #     timestamp=timestamp_str2,
    #     previous_amount=last_total,
    #     previous_timestamp=last_run.timestamp,
    # )
    # log(f"Status: {status}. New total {round(new_total)}, last total {last_total}")

    sql = """
    update html_parse_queue
    set filename = ?,
    last_total = ?,
    new_total = ?,
    status = ?,
    timestamp = ?
    where queue_id = ?
    """
    with sl.connect(db) as conn:
        conn.row_factory = named_tuple_factory
        c = conn.cursor()
        c.execute(
            sql,
            (os.path.join(output_path, f"{base_filename}.html"), last_total, new_total, status, timestamp, queue_item["queueId"]),
        )

    page_source = driver.page_source
    with codecs.open(os.path.join(output_path, f"{base_filename}.html"), 'w', 'utf-8') as f:
        f.write(page_source)

    driver.close()
    random_pause()

    return status


def fetch_html_selenium(run_mode: str, run_id: int, queue_dir: str):
    queue_file = os.path.join(queue_dir, f'queue-{run_id}.json')

    updated_accounts = []
    with open(queue_file, "r") as f:
        data = f.read()
    queue_array = json.loads(data)
    # ic(queue_array)
    for item in queue_array:
        log.debug(f"Fetching html for account {item['account']} {item['url']}")
        status = sub_fetch_html_selenium(queue_item=item, run_mode=run_mode)
        item["status"] = status
        updated_accounts.append(item)

    with open(os.path.join(queue_dir, f'status-{run_id}.json'), "w") as f:
        f.write(json.dumps(updated_accounts))