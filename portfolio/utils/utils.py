from typing import Optional

from portfolio.utils.config import config
import time
import random
from datetime import datetime
from pipeline1.lib.logging import log
import re


def random_pause():
    random.seed(datetime.now().timestamp())
    # log = logging.getLogger(__name__)
    # sleep for between 5 and ten seconds between each request
    pause_length = random.randint(10, 20)
    log.info(f"Sleeping randomly for {pause_length} seconds")
    for _ in range(pause_length):
        time.sleep(1)
        print(".", end="", flush=True)
    print("")

def long_pause():
    # log = logging.getLogger(__name__)
    # sleep for between 5 and ten minutes between each brand
    if config['debug_local_files_only']:
        return
    pause_length = random.randint(5 * 60, 10 * 60)
    mins = round(pause_length / 60, 1)
    log.info(f"Waiting for {mins} minutes")
    time.sleep(pause_length)


def first_number(number_string: str) -> Optional[str]:
    result = None
    # numbers = re.findall(r"\d+", str)
    numbers = re.findall(r"\d+\.?\d*", number_string)
    if numbers:
        result = numbers[0]

    return result


def short_pause():
    # log = logging.getLogger(__name__)
    # sleep for between 5 and ten seconds between each request
    if config['debug_local_files_only']:
        return
    pause_length = 10
    log.info(f"Sleeping for {pause_length} seconds")
    for _ in range(pause_length):
        time.sleep(1)
        print(".", end="", flush=True)
    print("")


if __name__ == "__main__":
    print(first_number(r"could not convert string to float: '13607\n+0.03%'"))
