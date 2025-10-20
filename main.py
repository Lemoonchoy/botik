import asyncio
from aiogram import Bot, Dispatcher

from config import config
from handlers import main_router
from command import cmd_router
from database import db


async def main():
    bot = Bot(token=config.BOT_TOKEN)
    dp = Dispatcher()

    dp.include_routers(
        cmd_router,
        main_router
    )

    await db.create_tables()

    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == '__main__':
    print('🛍️ Telegram Shop Bot запускается...')
    asyncio.run(main())