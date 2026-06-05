import asyncio
import json
import sys
import time
from collections import defaultdict
from dataclasses import asdict

from ccxt import RequestTimeout
from loguru import logger

from core.finder import exchanges
from core.finder.models import Bundle
from core.settings import settings

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())


class BundlesFinder:
    EXCHANGE_METHODS: dict[str, str] = {
        "binance": "watch_tickers",
        "bybit": "fetch_tickers",
        "kucoin": "fetch_tickers",
        "mexc": "fetch_tickers",
        "okx": "fetch_tickers",
        "huobi": "fetch_tickers",
        "lbank": "fetch_tickers",
        "poloniex": "watch_tickers",
        "gateio": "fetch_tickers",
        "bitget": "fetch_tickers",
        "bitmart": "fetch_tickers",
        "coinex": "fetch_tickers",
        "probit": "fetch_tickers",
        "bitfinex": "fetch_tickers",
    }

    SNAPSHOT_PATH = "best_bids_and_asks.json"

    def __init__(self) -> None:
        self.best_bids_and_asks: dict[str, dict[str, dict]] = defaultdict(lambda: defaultdict(dict))
        self.bundles: list[Bundle] = []

    def _normalize_symbol(self, symbol: str) -> str:
        # Some exchanges report "BTCUSDT" while others report "BTC/USDT" — unify to slashed form
        for known in self.best_bids_and_asks:
            if known.replace("/", "") == symbol:
                return known
        return symbol

    async def run_exchanges(self) -> None:
        config = {
            "enableRateLimit": True,
            "rateLimit": 1000,
            "options": {"defaultType": "spot"},
        }
        for exchange_name, method_name in self.EXCHANGE_METHODS.items():
            try:
                exchange = exchanges.ExchangeFactory.create_exchange(exchange_name, config)
            except ValueError as exc:
                logger.error(f"Skip exchange | {exchange_name} | {exc}")
                continue
            asyncio.create_task(self._process_exchange(exchange, method_name))

    async def _process_exchange(self, exchange, method_name: str) -> None:
        async with exchange as ex:
            while True:
                start_time = time.time()
                try:
                    data = await getattr(ex, method_name)()
                except RequestTimeout:
                    logger.warning(f"Request timeout | {ex.id} | retry in 10s")
                    await asyncio.sleep(10)
                    continue
                except Exception as exc:
                    logger.error(f"Fetch failed | {ex.id} | {method_name} | {exc}")
                    break

                if not data:
                    logger.warning(f"Empty tickers payload | {ex.id}")
                    await asyncio.sleep(ex.rateLimit / 1000)
                    continue

                symbols = self._update_snapshot(ex.id, data)
                if symbols == 0:
                    logger.info(f"No bids/asks parsed | {ex.id} | stopping worker")
                    break

                logger.info(
                    f"Fetched | {ex.id} | symbols={symbols} | took={time.time() - start_time:.2f}s"
                )
                await asyncio.sleep(ex.rateLimit / 1000)

    def _update_snapshot(self, exchange_id: str, data: dict) -> int:
        symbols = 0
        for symbol, item in data.items():
            bid = item.get("bids") if "bids" in item else [item.get("bid"), item.get("bidVolume")]
            ask = item.get("asks") if "asks" in item else [item.get("ask"), item.get("askVolume")]
            if not bid or not ask:
                continue
            normalized = self._normalize_symbol(symbol)
            self.best_bids_and_asks[normalized][exchange_id] = {"bid": bid, "ask": ask}
            symbols += 1
        return symbols

    async def log_best_bids_and_asks(self, log_interval: float = 1.0) -> None:
        while True:
            await asyncio.sleep(log_interval)
            if not self.best_bids_and_asks:
                continue
            try:
                with open(self.SNAPSHOT_PATH, "w", encoding="utf-8") as f:
                    json.dump(self.best_bids_and_asks, f, indent=4)
            except OSError as exc:
                logger.error(f"Snapshot write failed | {self.SNAPSHOT_PATH} | {exc}")

    async def find_bundles(self) -> None:
        min_spread = settings.finder.min_spread_percent
        interval = settings.finder.scan_interval_sec

        while True:
            await asyncio.sleep(interval)
            self.bundles = self._scan_arbitrage(min_spread)

    def _scan_arbitrage(self, min_spread: float) -> list[Bundle]:
        opportunities: list[Bundle] = []

        for symbol, exchange_quotes in self.best_bids_and_asks.items():
            exchange_ids = list(exchange_quotes.keys())
            for sell_id in exchange_ids:
                for buy_id in exchange_ids:
                    if sell_id == buy_id:
                        continue
                    bundle = self._build_bundle(
                        symbol, sell_id, buy_id, exchange_quotes, min_spread
                    )
                    if bundle is not None:
                        opportunities.append(bundle)

        return opportunities

    @staticmethod
    def _build_bundle(
        symbol: str,
        sell_id: str,
        buy_id: str,
        exchange_quotes: dict,
        min_spread: float,
    ) -> Bundle | None:
        sell_bid = exchange_quotes[sell_id].get("bid")
        buy_ask = exchange_quotes[buy_id].get("ask")
        if not sell_bid or not buy_ask:
            return None

        try:
            sell_price = float(sell_bid[0])
            buy_price = float(buy_ask[0])
        except (TypeError, ValueError, IndexError):
            return None

        if buy_price <= 0 or sell_price <= buy_price:
            return None

        spread = (sell_price - buy_price) / buy_price * 100
        if spread <= min_spread:
            return None

        volume = BundlesFinder._min_volume(sell_bid, buy_ask)
        profit = (sell_price - buy_price) * volume if volume is not None else None

        return Bundle(
            symbol=symbol,
            buy_exchange=buy_id,
            sell_exchange=sell_id,
            buy_price=buy_price,
            sell_price=sell_price,
            volume=volume,
            profit=profit,
            spread_percent=spread,
        )

    @staticmethod
    def _min_volume(sell_bid, buy_ask) -> float | None:
        try:
            sell_volume = float(sell_bid[1])
            buy_volume = float(buy_ask[1])
        except (TypeError, ValueError, IndexError):
            return None
        return min(sell_volume, buy_volume)

    async def mainloop(self) -> None:
        await asyncio.gather(self.run_exchanges(), self.find_bundles())

    def get_bundles(self) -> list[dict]:
        return [asdict(b) for b in self.bundles]


bundles_finder = BundlesFinder()
