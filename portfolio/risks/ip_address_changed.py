# import socket
from requests import get

# pylint: disable-next=unused-argument
def ip_address_changed(combined_total: float):
    """
    Binance API will fail if current IP address
    not in whitelist.
    165.120.110.243
    """
    whitelist = ['165.120.110.243', '109.157.236.110']
    # hostname = socket.gethostname()
    # local_ip = socket.gethostbyname(hostname)

    public_ip = get(url='https://api.ipify.org', timeout=5).content.decode('utf8')
    #print("Public IP address is: {public_ip}")

    if public_ip not in whitelist:
        return [f"Current public IP address: {public_ip}"]

    return []

