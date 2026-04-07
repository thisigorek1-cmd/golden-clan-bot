from aiogram import Router, F
from aiogram.types import CallbackQuery, Message, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command

router = Router()

def get_rules_text():
    return (
        "👉<b>Правила 𝙂𝙤𝙡𝙙𝙚𝙣 𝙘𝙡𝙖𝙣 ᴳᴼᴸᴰᴱᴺ</b>👈\n\n"

        "Для участия в наших раздачах ×2 gram 🎰, получение эксклюзивных подарков 🎁 "
        "с эмблемой 𝙂𝙤𝙡𝙙𝙚𝙣, вип в iris боте 👑, и завышенной выплатой за ежедневный топ дня "
        "по активу в нашем чате <a href='https://t.me/Golden_Gram_chat'>@Golden_Gram_chat</a> "
        "вы должны сделать следующее действия 👇\n\n"

        "1. Поставить себе в ник нашу приписку ᴳᴼᴸᴰᴱᴺ\n\n"
        "2. Поставить ссылку на наш чат "
        "<a href='https://t.me/Golden_Gram_chat'>@Golden_Gram_chat</a> ❤️ себе в описание 📝\n\n"

        "3. Состоять в нашем клановом чате 👇\n"
        "<a href='https://t.me/+1OXIGzUO-z05NGUy'>Вступить</a>\n\n"

        "4. Подписаться на наш канал "
        "<a href='https://t.me/top_kanal_Maks777'>@top_kanal_Maks777</a> 📢\n\n"

        "5. Состоять в нашем чате 👇\n"
        "🏆 <a href='https://t.me/Golden_Gram_chat'>@Golden_Gram_chat</a> 🏆\n\n"

        "6. Зайти в нашего бота "
        "<a href='https://t.me/golden_clan_bot'>@golden_clan_bot</a> и написать /start\n\n"

        "😀<b>ЗАПРЕЩЕНО</b>😀\n\n"
        "Уберать приписку ᴳᴼᴸᴰᴱᴺ"
    )

# --------------- ПРАВИЛА (КНОПКА) ----------------
@router.callback_query(F.data == "rules")
async def rules_callback(call: CallbackQuery):

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="⬅ Назад",
                    callback_data="back_menu",
                    style="danger"
                )
            ]
        ]
    )

    await call.message.edit_caption(
        caption=get_rules_text(),
        parse_mode="HTML",
        reply_markup=kb
    )

    await call.answer()

# ---------------- ПРАВИЛА (СООБЩЕНИЕ) ----------------
@router.message(F.text.casefold() == "правила")
async def rules_message(message: Message):
    await message.answer(get_rules_text(), parse_mode="HTML")

# ---------------- /rules ----------------
@router.message(Command("rules"))
async def rules_cmd(message: Message):
    await message.answer(get_rules_text(), parse_mode="HTML")

# ================= ПИНГ / БОТ =================
def get_ping_text():
    return "🟢 Golden Clan в сети"

# "бот"
@router.message(F.text.casefold() == "бот")
async def bot_check(message: Message):
    await message.answer(get_ping_text(), parse_mode="HTML")

# "пинг"
@router.message(F.text.casefold() == "пинг")
async def ping_check(message: Message):
    await message.answer(get_ping_text(), parse_mode="HTML")

# /ping
@router.message(Command("ping"))
async def ping_cmd(message: Message):
    await message.answer(get_ping_text(), parse_mode="HTML")