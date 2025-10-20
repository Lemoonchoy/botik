from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command

from database import db
from keyboards import kb_menu
from config import config

cmd_router = Router()


@cmd_router.message(Command('start'))
async def react_cmd_start(message: Message):
    """ Функция для обработки команды /start """

    user_id = message.from_user.id
    username = message.from_user.username

    is_admin = user_id in config.ADMIN_IDS

    await db.add_user(user_id, username, is_admin)

    text = '''
👋 Добро пожаловать в магазин!

Вы можете:
• 📂 Просматривать категории
• 🛒 Просматривать товары
'''
    if is_admin:
        text += '\n\n⚡ Вы вошли как администратор. Доступны функции управления.'

    await message.answer(text, reply_markup=kb_menu(is_admin))