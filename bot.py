import asyncio
import logging

from aiogram import Bot, Dispatcher, F
from aiogram.types import Message
from aiogram.filters import CommandStart
from aiogram.client.default import DefaultBotProperties
from middlewares.ban import BanMiddleware
from aiogram.enums import ParseMode
from scheduler import daily_reset

from config import *
import admin
import database
import menu
import profile
import menu
import shop
import pin
import rules
import luck_game

# ---------------- БОТ ----------------
bot = Bot(
    token=TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)

# ---------------- ДИСПЕТЧЕР ----------------
dp = Dispatcher()


# 🔴 1. СНАЧАЛА MIDDLEWARE
from middlewares.ban import BanMiddleware

dp.message.middleware(BanMiddleware())
dp.callback_query.middleware(BanMiddleware())

# 🟢 2. ПОТОМ ROUTERS
dp.include_router(admin.router)
dp.include_router(menu.router)
dp.include_router(profile.router)
dp.include_router(shop.router)
dp.include_router(pin.router)
dp.include_router(rules.router)
dp.include_router(luck_game.router)

# ---------------- СТАРТ ----------------
from menu import start_menu

@dp.message(CommandStart(), F.chat.type == "private")
async def start(message: Message):

    uid = message.from_user.id
    username = message.from_user.username
    name = message.from_user.first_name

    await database.add_user(uid, username, name)

    await start_menu(message)
    
# ---------------- MAIN ----------------
async def main():

    await database.connect()

    asyncio.create_task(daily_reset(bot))

    print("🚀 Бот запущен")

    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())