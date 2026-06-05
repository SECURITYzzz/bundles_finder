from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from core.bot.texts import BUNDLE_BUTTON_TEMPLATE

NOOP_CALLBACK = "noop"

main_menu_keyboard = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="💸 Bundles", callback_data="bundles:0")],
        [InlineKeyboardButton(text="⚙️ Settings", callback_data="settings")],
    ]
)


def bundles_keyboard(
    bundles: list[dict], page: int = 1, items_per_page: int = 10
) -> InlineKeyboardMarkup:
    keyboard: list[list[InlineKeyboardButton]] = []
    total_pages = max(1, (len(bundles) + items_per_page - 1) // items_per_page)

    start = (page - 1) * items_per_page
    end = min(start + items_per_page, len(bundles))

    for i in range(start, end):
        bundle = bundles[i]
        text = BUNDLE_BUTTON_TEMPLATE.format(
            symbol=bundle["symbol"],
            buy_exchange=bundle["buy_exchange"],
            sell_exchange=bundle["sell_exchange"],
            spread=bundle["spread_percent"],
        )
        keyboard.append(
            [InlineKeyboardButton(text=text, callback_data=f"bundle:{i}:{page}")]
        )

    has_prev = page > 1
    has_next = page < total_pages
    keyboard.append(
        [
            InlineKeyboardButton(
                text="⏮", callback_data="bundles:1" if has_prev else NOOP_CALLBACK
            ),
            InlineKeyboardButton(
                text="⬅", callback_data=f"bundles:{page - 1}" if has_prev else NOOP_CALLBACK
            ),
            InlineKeyboardButton(
                text="➡", callback_data=f"bundles:{page + 1}" if has_next else NOOP_CALLBACK
            ),
            InlineKeyboardButton(
                text="⏭", callback_data=f"bundles:{total_pages}" if has_next else NOOP_CALLBACK
            ),
        ]
    )

    keyboard.append(
        [
            InlineKeyboardButton(text="🔄 Refresh", callback_data="bundles:0"),
            InlineKeyboardButton(text="🔙 Back", callback_data="start"),
        ]
    )

    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def bundle_detail_keyboard(return_page: int = 1) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔙 Back", callback_data=f"bundles:{return_page}")]
        ]
    )
