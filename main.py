import asyncio

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from loguru import logger

from core.bot.handlers import (
    bundle_selection_cb,
    bundles_cb,
    noop_cb,
    settings_cb,
    start_cb,
    start_cmd,
)
from core.bot.keyboards import NOOP_CALLBACK
from core.finder.finder import bundles_finder
from core.settings import settings

bot = Bot(settings.bots.bot_token)
dp = Dispatcher()


async def main() -> None:
    dp.message.register(start_cmd, CommandStart())
    dp.callback_query.register(bundles_cb, F.data.startswith("bundles"))
    dp.callback_query.register(bundle_selection_cb, F.data.startswith("bundle:"))
    dp.callback_query.register(start_cb, F.data == "start")
    dp.callback_query.register(settings_cb, F.data == "settings")
    dp.callback_query.register(noop_cb, F.data == NOOP_CALLBACK)

    await asyncio.gather(
        dp.start_polling(bot, skip_updates=True),
        bundles_finder.mainloop(),
    )


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Stopped by user")
