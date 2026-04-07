from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
import database

class BanMiddleware(BaseMiddleware):
    async def __call__(self, handler, event, data):

        user = getattr(event, "from_user", None)

        if not user:
            return await handler(event, data)

        try:
            banned = await database.is_banned(user.id)
        except Exception as e:
            print("BAN CHECK ERROR:", e)
            return await handler(event, data)

        if banned:
            return  # ❌ блокируем

        return await handler(event, data)