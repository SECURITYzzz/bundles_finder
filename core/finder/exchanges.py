import asyncio
import sys

import aiohttp
import ccxt.pro
from loguru import logger

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())


class mexc:
    """Direct REST client for MEXC — ccxt.pro websocket support is unstable for this venue."""

    def __init__(self) -> None:
        self.id = "mexc"
        self.rateLimit = 3000
        self.session: aiohttp.ClientSession | None = None

    async def __aenter__(self) -> "mexc":
        self.session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=15))
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        if self.session is not None:
            await self.session.close()

    async def fetch_tickers(self) -> dict:
        url = "https://api.mexc.com/api/v3/ticker/bookTicker"
        try:
            async with self.session.get(url) as resp:
                if resp.status != 200:
                    logger.warning(f"MEXC tickers HTTP {resp.status}")
                    return {}
                data = await resp.json()
        except (aiohttp.ClientError, asyncio.TimeoutError) as exc:
            logger.error(f"MEXC tickers request failed | {exc}")
            return {}

        tickers: dict[str, dict] = {}
        for ticker in data:
            tickers[ticker["symbol"]] = {
                "bid": ticker.get("bidPrice"),
                "bidVolume": ticker.get("bidQty"),
                "ask": ticker.get("askPrice"),
                "askVolume": ticker.get("askQty"),
            }
        return tickers


class ExchangeFactory:
    @staticmethod
    def create_exchange(exchange_name: str, config: dict | None = None):
        if exchange_name in globals():
            return globals()[exchange_name]()
        if hasattr(ccxt.pro, exchange_name):
            return getattr(ccxt.pro, exchange_name)(config or {})
        raise ValueError(f"Unsupported exchange: {exchange_name}")
