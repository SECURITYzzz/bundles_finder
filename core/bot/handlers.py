from aiogram import types
from aiogram.fsm.context import FSMContext

from core.bot.keyboards import bundle_detail_keyboard, bundles_keyboard, main_menu_keyboard
from core.bot.texts import (
    BUNDLE_INSTRUCTION_TEMPLATE,
    BUNDLE_NOT_FOUND_TEXT,
    NO_BUNDLES_TEXT,
    SETTINGS_TEXT,
    WELCOME_TEXT,
)
from core.finder.finder import bundles_finder

ITEMS_PER_PAGE = 10


async def start_cmd(message: types.Message) -> None:
    await message.answer(WELCOME_TEXT, reply_markup=main_menu_keyboard)


async def bundles_cb(callback_query: types.CallbackQuery, state: FSMContext) -> None:
    parts = callback_query.data.split(":")
    page = int(parts[1]) if len(parts) > 1 else 0

    if page == 0:
        page = 1
        bundles = bundles_finder.get_bundles()
        await state.set_data({"bundles": bundles})
    else:
        state_data = await state.get_data()
        bundles = state_data.get("bundles") or bundles_finder.get_bundles()
        if "bundles" not in state_data:
            await state.set_data({"bundles": bundles})

    if not bundles:
        await callback_query.message.edit_text(NO_BUNDLES_TEXT, reply_markup=main_menu_keyboard)
        return

    total_pages = max(1, (len(bundles) + ITEMS_PER_PAGE - 1) // ITEMS_PER_PAGE)
    page = min(page, total_pages)

    await callback_query.message.edit_text(
        f"[{page}/{total_pages}]",
        reply_markup=bundles_keyboard(bundles, page, ITEMS_PER_PAGE),
    )


async def settings_cb(callback_query: types.CallbackQuery) -> None:
    await callback_query.message.edit_text(SETTINGS_TEXT, reply_markup=main_menu_keyboard)


async def bundle_selection_cb(callback_query: types.CallbackQuery, state: FSMContext) -> None:
    parts = callback_query.data.split(":")
    bundle_index = int(parts[1])
    return_page = int(parts[2]) if len(parts) > 2 else 1

    state_data = await state.get_data()
    bundles = state_data.get("bundles") or bundles_finder.get_bundles()

    if not (0 <= bundle_index < len(bundles)):
        await callback_query.message.edit_text(BUNDLE_NOT_FOUND_TEXT)
        return

    await callback_query.message.edit_text(
        _format_bundle(bundles[bundle_index]),
        reply_markup=bundle_detail_keyboard(return_page),
        parse_mode="html",
    )


async def start_cb(callback_query: types.CallbackQuery) -> None:
    await callback_query.message.edit_text(WELCOME_TEXT, reply_markup=main_menu_keyboard)


async def noop_cb(callback_query: types.CallbackQuery) -> None:
    await callback_query.answer()


def _format_bundle(bundle: dict) -> str:
    volume = bundle.get("volume")
    profit = bundle.get("profit")
    return BUNDLE_INSTRUCTION_TEMPLATE.format(
        symbol=bundle["symbol"],
        buy_exchange=bundle["buy_exchange"],
        sell_exchange=bundle["sell_exchange"],
        buy_price=bundle["buy_price"],
        sell_price=bundle["sell_price"],
        volume=f"{volume:.6f}" if volume is not None else "N/A",
        profit=f"{profit:.6f}" if profit is not None else "N/A",
        spread=bundle["spread_percent"],
    )
