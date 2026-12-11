from dataclasses import dataclass

@dataclass
class ActualTotal:
    run_id: int
    amount: float
    account_id: str = ''
    product_id: str = ''
    seq: int = 0
    change: str = ""
    units: int = 0
    price: float = 0
    status: str = 'A'
    timestamp: str = ''
