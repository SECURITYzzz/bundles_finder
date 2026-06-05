# Bundles Finder

[Русская версия](README.ru.md)

Telegram bot that scans 14 spot crypto exchanges in real time and surfaces inter-exchange arbitrage opportunities (price spread > configurable threshold).

## Features

- Concurrent ticker fetch from 14 venues via `ccxt.pro` (websocket where available, REST otherwise)
- Custom REST adapter for MEXC (drop-in replacement for ccxt's WebSocket client)
- Arbitrage scan: pairwise compare best bid/ask across exchanges, filter by minimum spread
- Telegram UI with paginated bundle list and per-bundle trade instructions
- All runtime config via `.env`

## Project Structure

```
.
├── main.py                       # Entry point — runs bot and finder concurrently
├── core/
│   ├── settings.py               # .env loader (dataclass-based config)
│   ├── bot/                      # Telegram UI layer
│   │   ├── handlers.py           # /start + inline-button handlers
│   │   ├── keyboards.py          # Main menu + paginated bundles keyboard
│   │   ├── texts.py              # User-facing strings and templates
│   │   └── message_utils.py      # edit_message helper + instruction formatter
│   └── finder/                   # Domain layer
│       ├── finder.py             # Ticker aggregator + arbitrage scanner
│       ├── exchanges.py          # MEXC REST client + ExchangeFactory
│       └── models.py             # Bundle dataclass
├── requirements.txt
└── .env.example
```

## Installation

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env              # then fill in BOT_TOKEN
```

## Usage

```bash
python main.py
```

The bot starts polling and the finder begins ticker collection in parallel. Open the bot in Telegram and press **/start**.

## Configuration

| Variable             | Description                                     | Default |
|----------------------|-------------------------------------------------|---------|
| `BOT_TOKEN`          | Telegram bot token from @BotFather              | —       |
| `ADMINS`             | Comma-separated admin user IDs                  | empty   |
| `MIN_SPREAD_PERCENT` | Minimum spread (%) to flag a bundle             | `1.0`   |
| `SCAN_INTERVAL_SEC`  | Arbitrage scan interval in seconds              | `5.0`   |
