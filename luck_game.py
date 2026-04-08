import random
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
import database

router = Router()

# 🎮 СТАРТ ИГРЫ
@router.message(F.text.lower() == "удача")
async def luck_start(message: Message):

    if message.chat.type == "private":
        return await message.answer("❌ Только в чатах")

    uid = message.from_user.id

    # 🔥 получаем сколько осталось
    remaining = await database.get_remaining_time(uid)

    if remaining > 0:
        mins = remaining // 60
        secs = remaining % 60

        return await message.answer(
            f"⏳ След игра через {mins}м {secs}с"
        )

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🎟 Билет 1", callback_data="luck:1", style="primary"),
                InlineKeyboardButton(text="🎟 Билет 2", callback_data="luck:2", style="success"),
                InlineKeyboardButton(text="🎟 Билет 3", callback_data="luck:3", style="danger"),
            ]
        ]
    )

    await message.answer(
        "🎰 <b>Игра Удача</b>\n\nВыбери билет 👇",
        parse_mode="HTML",
        reply_markup=kb
    )

# 🎯 ВЫБОР
@router.callback_query(F.data.startswith("luck:"))
async def luck_pick(call: CallbackQuery):

    if call.message.chat.type == "private":
        return await call.answer("❌ Только в чатах", show_alert=True)

    uid = call.from_user.id

    # 🔥 ВОТ СЮДА переносим кулдаун
    await database.update_last_play(uid)

    reward = random.choices(
        [2, 1, 0],
        weights=[20, 50, 30]
    )[0]

    # 💾 СОХРАНЕНИЕ В БАЗУ
    async with database.pool.acquire() as conn:
        await conn.execute("""
        INSERT INTO luck (user_id, points)
        VALUES ($1, $2)
        ON CONFLICT (user_id, date)
        DO UPDATE SET points = luck.points + $2
        """, uid, reward)

    await call.message.edit_text(
        f"🎰 Ты получил: <b>{reward} баллов</b>",
        parse_mode="HTML"
    )

    await call.answer()

# 📊 МОИ БАЛЛЫ
@router.message(F.text.lower() == "баллы")
async def my_points(message: Message):

    uid = message.from_user.id
    name = message.from_user.first_name

    async with database.pool.acquire() as conn:
        points = await conn.fetchval("""
            SELECT points FROM luck
            WHERE user_id=$1 AND date=CURRENT_DATE
        """, uid)

    points = points or 0

    await message.answer(
        f"👤 <a href='tg://user?id={uid}'>{name}</a>\n\n"
        f"💎 Ваши баллы: <b>{points}</b>",
        parse_mode="HTML"
    )

# 🏆 ТОП
@router.message(F.text.lower() == "топ")
async def top_players(message: Message):

    async with database.pool.acquire() as conn:
        rows = await conn.fetch("""
            SELECT l.user_id, l.points, u.first_name
            FROM luck l
            LEFT JOIN users u ON l.user_id = u.user_id
            WHERE l.date = CURRENT_DATE
            ORDER BY l.points DESC
            LIMIT 10
        """)

    text = "🏆 <b>Топ игроков</b>\n\n"

    for i, row in enumerate(rows, 1):
        uid = row["user_id"]
        pts = row["points"]

        name = row["first_name"] or "Игрок"

        text += (
            f"{i}. "
            f"<a href='tg://user?id={uid}'>{name}</a> "
            f"— <b>{pts}</b>\n"
        )

    await message.answer(text, parse_mode="HTML")