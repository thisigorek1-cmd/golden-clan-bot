from aiogram import Router, F
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery, FSInputFile

router = Router()

# 🔥 КНОПКИ
def get_menu_kb():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="👤 Профиль",
                    callback_data="profile",
                    style="success"
                ),
                InlineKeyboardButton(
                    text="🎁 Помочь проекту",
                    callback_data="donate",
                    style="success"
                )
            ],
            [
                InlineKeyboardButton(
                    text="📜 Правила",
                    callback_data="rules",
                    style="primary"
                )
            ]
        ]
    )

# 🔥 СТАРТОВОЕ МЕНЮ (ВОТ ЭТО ТЕБЕ НУЖНО)
async def start_menu(message: Message):

    uid = message.from_user.id
    name = message.from_user.first_name

    text = (
        f'👋 Добро пожаловать в <b>𝙂𝙤𝙡𝙙𝙚𝙣 𝙘𝙡𝙖𝙣 ᴳᴼᴸᴰᴱᴺ</b>\n\n'

        f'🔥 <b>Что вас ждёт:</b>\n\n'

        f'👉 1. Не обычные раздачи gram — <b>x2 выплаты</b> 🔥\n'
        f'👉 2. ВИП в Iris боте на месяц в чате\n'
        f'🏆 <a href="https://t.me/Golden_Gram_chat">@Golden_Gram_chat</a> 🏆\n'
        f'👉 3. Лотереи с различными призами 🎁\n'
        f'👉 4. Ежедневный бонус за актив дня в нашем чате\n'
        f'<a href="https://t.me/Golden_Gram_chat">@Golden_Gram_chat</a>\n\n'

        f'🥇 <b>1 место:</b> 75k Gram\n'
        f'🥈 <b>2 место:</b> 45k Gram\n'
        f'🥉 <b>3 место:</b> 30k Gram\n\n'

        f'🚀 <b>Участвуй и зарабатывай больше вместе с нами!</b>'
    )

    await message.answer_photo(
        photo=FSInputFile("assets/start.jpg"),
        caption=text,
        parse_mode="HTML",
        reply_markup=get_menu_kb()
    )

# (опционально)
@router.message(F.text == "menu")
async def show_menu(message: Message):
    await start_menu(message)