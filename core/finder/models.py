from dataclasses import dataclass


@dataclass(frozen=True)
class Bundle:
    symbol: str
    buy_exchange: str
    sell_exchange: str
    buy_price: float
    sell_price: float
    volume: float | None
    profit: float | None
    spread_percent: float
