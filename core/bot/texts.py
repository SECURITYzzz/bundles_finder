WELCOME_TEXT = "Welcome to Bundles Finder!"
NO_BUNDLES_TEXT = "No arbitrage bundles found yet."
SETTINGS_TEXT = "Settings — coming soon."
BUNDLE_NOT_FOUND_TEXT = "Bundle not found."

BUNDLE_INSTRUCTION_TEMPLATE = (
    "<b>Arbitrage instruction for {symbol}</b>\n"
    "1. Buy {symbol} on <b>{buy_exchange}</b> at <code>{buy_price}</code>.\n"
    "2. Sell {symbol} on <b>{sell_exchange}</b> at <code>{sell_price}</code>.\n"
    "Volume: {volume}\n"
    "Estimated profit: {profit}\n"
    "Spread: {spread:.2f}%"
)

BUNDLE_BUTTON_TEMPLATE = "{symbol} — {buy_exchange} → {sell_exchange} ({spread:.2f}%)"
