from dataclasses import dataclass
from typing import Dict

@dataclass
class AccountSnapshot:
    balance: float
    positions: Dict[str, float]
