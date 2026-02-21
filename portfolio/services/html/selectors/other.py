import re
from portfolio.utils.utils import first_number
from portfolio.services.html.selectors.liquidity_pool_v1 import select_liquidity_pool_v1
# from icecream import ic



def subtotal(html, product, chain, project, html_label):
    div = html.find("div", class_=re.compile("HeaderInfo_totalAsset.*"))
    result = div.text
    return result

def wallet(html, product, chain, project, html_label):
    """
    <div title="Wallet" class="ProjectCell_assetsItemNameText__l9fan view_ellipsis__Z0mvR">Wallet</div>
    <div class="ProjectCell_assetsItemWorth__EMwu2">$561</div>
    """
    result = ""
    div = html.find("div", title="Wallet")
    if div:
        # amount_class = "ProjectCell_assetsItemWorth"
        # d2 = div.select(f"div[class^={amount_class}]")
        next_div = div.find_next_sibling(
            "div", class_=re.compile("ProjectCell_assetsItemWorth.*")
        )
        if next_div:
            result = next_div.text
    return result

def beefy_separate_pool_links(html, protocol_label, pool):
    # non-standard selector
    child = html.find("div", id=re.compile(protocol_label, re.IGNORECASE))
    if not child:
        return ""
    parent = child.find_parent("div")
    if not parent:
        return ""
    pool_components = pool.split("+")
    for component in pool_components:
        link = parent.find_next(
            "a", text=re.compile(component.strip(), re.IGNORECASE)
        )
        if not link:
            print(f"Link not found for {component}")
            return ""
    amount = parent.find_next("span", text=re.compile(r"\$\d+(?:\.\d+)?"))
    if not amount:
        print("Amount not found in parent div")
        return ""
    return amount.text

def beefy_ape_usdt(html, product, chain, project, html_label):
    # result = beefy_v2("bsc_beefy", "USDT + BUSD")
    # result = beefy_separate_pool_links({chain}_{project}, html_label)
    result = beefy_separate_pool_links(html, "bsc_beefy", "USDT + BUSD")
    # prevent clash with Babyswap, which has the same silouette (bsc_beefy, "USDT + BUSD")
    # but Babyswap will have smaller balance of around $500
    if not result:
        return 0
    amount = first_number(result.replace("$", "").replace(",", ""))
    return "" if amount and float(amount) < 1500 else result

def beefy_fantom(html, product, chain, project, html_label):
    # return beefy_v2("ftm_beefy", "USDC + DAI")
    return beefy_separate_pool_links(html, "ftm_beefy", "USDC + DAI")

def beefy_usd_plus(html, product, chain, project, html_label):
    return beefy_separate_pool_links(html, "op_beefy", "USD+ + USDC")

def beefy_baby_usdt(html, product, chain, project, html_label):
    # result = beefy_v2("bsc_beefy", "USDT + BUSD")
    result = beefy_separate_pool_links(html, "bsc_beefy", "USDT + BUSD")
    # prevent clash with Apeswap, which has the same silouette (bsc_beefy, "USDT + BUSD")
    if not result:
        return result
    amount = first_number(result.replace("$", "").replace(",", ""))
    return "" if amount and float(amount) > 1500 else result

def aave(html, product, chain, project, html_label):
    aave_coin = product.split()[-1]
    div = html.find("div", id="avax_aave3")
    if not div:
        return ""
    d2 = div.find_next("div", text=aave_coin)
    if not d2:
        return ""
    d3 = d2.find_next("span", text=re.compile(r"\$\d+(?:\.\d+)?"))
    if not d3:
        return ""
    result = d3.text
    return result


def spooky(html, product, chain, project, html_label):
    spooky_pool = {
        "SpookySwap USDC + DAI": "USDC + DAI"
    }

    pool = spooky_pool[product]
    div = html.find("div", id="ftm_spookyswap")
    if not div:
        return ""
    d2 = div.find_next("div", text=pool)
    if not d2:
        return ""
    d3 = d2.find_next("span", text=re.compile(r"\$\d+(?:\.\d+)?"))
    if not d3:
        return ""
    result = d3.text
    return result

def quickswap_usdc_dai(html, product, chain, project, html_label):
    # return quickswap("USDC + DAI")
    return select_liquidity_pool_v1(html, "matic_quickswap", "USDC + DAI")

def yearn_dai(html, product, chain, project, html_label):
    # return quickswap("USDC + DAI")
    return select_liquidity_pool_v1(html, "ftm_yearn2", "DAI")

def select_asset_summary(html, product, chain, project, html_label):
    """
    <div title="Tetu" class="ProjectCell_assetsItemNameText__l9fan view_ellipsis__Z0mvR">Tetu</div>
    <div class="ProjectCell_assetsItemWorth__EMwu2">$24</div>
    """
    result = ""
    div = html.find("div", title=re.compile(project, re.IGNORECASE))
    if div:
        next_div = div.find_next_sibling(
            "div", class_=re.compile("ProjectCell_assetsItemWorth.*")
        )
        if next_div:
            result = next_div.text
    return result
