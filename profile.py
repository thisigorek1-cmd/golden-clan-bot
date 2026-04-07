from aiogram import Router, F
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, InputMediaPhoto, FSInputFile
import database

router = Router()

# 👤 ПРОФИЛЬ
@router.callback_query(F.data == "profile")
async def profile_handler(call: CallbackQuery):

    user = call.from_user
    uid = user.id
    name = user.first_name

    async with database.pool.acquire() as conn:
        total = await conn.fetchval("SELECT COUNT(*) FROM users")

    text = (
        f"👤 <b>Профиль</b>\n"
        f"━━━━━━━━━━━━\n\n"

        f"🧑‍💻 Имя: "
        f"<a href='tg://user?id={uid}'>{name}</a>\n"

        f"🆔 ID: <code>{uid}</code>\n\n"

        f"👥 Участников в клане: <b>{total}</b>\n\n"

        f"━━━━━━━━━━━━\n"
        f"🚀 <i>Ты часть Golden Clan</i>"
    )

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="⬅️ Назад",
                    callback_data="back_menu",
                    style="danger"
                )
            ]
        ]
    )

    media = InputMediaPhoto(
        media=FSInputFile("assets/start.jpg"),
        caption=text,
        parse_mode="HTML"
    )

    try:
        await call.message.edit_media(media=media, reply_markup=kb)
    except:
        await call.message.answer_photo(
            photo=FSInputFile("assets/start.jpg"),
            caption=text,
            parse_mode="HTML",
            reply_markup=kb
        )

    await call.answer()

# 🔙 НАЗАД (ВОЗВРАТ В СТАРТ)
@router.callback_query(F.data == "back_menu")
async def back_menu(call: CallbackQuery):

    from menu import start_menu  # 👈 ВАЖНО

    await call.message.delete()
    await start_menu(call.message)

    await call.answer()