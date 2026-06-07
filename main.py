from dotenv import load_dotenv
load_dotenv()

import bitrix
import asyncio
import logging
import os
from maxapi import Bot, Dispatcher
from maxapi.context import MemoryContext
from content import about, education, addresses, help
from forma import handlers as forma_handlers
from management import existing, menu
from db import init_db, init_users_table, close_pool

BOT_TOKEN  = os.getenv("MAX_BOT_TOKEN", "")
NGROK_URL  = os.getenv("NGROK_URL", "https://onstage-tidy-caravan.ngrok-free.dev")


async def main():
    logging.basicConfig(level=logging.INFO)

    await init_db()
    await init_users_table()

    bot = Bot(token=BOT_TOKEN)

    await bot.delete_webhook()
    await bot.subscribe_webhook(
        url=NGROK_URL,
        update_types=["message_created", "message_callback", "bot_started"]
    )
    subs = await bot.get_subscriptions()
    print("Подписки после регистрации:", subs)

    dp = Dispatcher(storage=MemoryContext)

    dp.include_routers(
    forma_handlers.router,
    help.router,
    about.router,
    education.router,
    addresses.router,
    existing.router,
    menu.router,
    )

    await dp.handle_webhook(
        bot=bot,
        host="0.0.0.0",
        port=8080,
        url=NGROK_URL,
    )


if __name__ == "__main__":
    asyncio.run(main())