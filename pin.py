from aiogram import Router, F
from aiogram.types import Message
from config import ADMINS

router = Router()

@router.message(F.text.lower() == "зак")
async def pin_message(message: Message):

    # только админ
    if message.from_user.id not in ADMINS:
        return

    # только в чатах (не в лс)
    if message.chat.type == "private":
        return

    # должно быть ответом на сообщение
    if not message.reply_to_message:
        return await message.answer("❌ Ответь на сообщение которое нужно закрепить")

    try:
        await message.bot.pin_chat_message(
            chat_id=message.chat.id,
            message_id=message.reply_to_message.message_id
        )

        await message.answer("📌 Закреплено")

    except Exception as e:
        print("PIN ERROR:", e)
        await message.answer("❌ Ошибка закрепления")