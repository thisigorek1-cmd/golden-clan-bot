import database
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State

from config import ADMINS

router = Router()

print("ADMIN FILE LOADED")

# 🔥 КАСТОМНЫЕ ПОДАРКИ (твои)
CUSTOM_ADMIN_GIFTS = [
    {"id": "5893356958802511476", "price": 50, "emoji": "5316983759407452675"},
    {"id": "5866352046986232958", "price": 50, "emoji": "5289670279960762852"},
    {"id": "5800655655995968830", "price": 50, "emoji": "5224509179334529299"},
    {"id": "5956217000635139069", "price": 50, "emoji": "5379850046122527013"},
]

# FSM
class AdminState(StatesGroup):
    ban = State()
    unban = State()
    gift_user = State()
    remove_top = State()

# МЕНЮ
def admin_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🚫 Бан", callback_data="adm_ban")],
        [InlineKeyboardButton(text="✅ Разбан", callback_data="adm_unban")],
        [InlineKeyboardButton(text="🎁 Выдать подарок", callback_data="adm_gift")],
        [InlineKeyboardButton(text="📊 Статистика", callback_data="adm_stats")],
        [InlineKeyboardButton(text="❌ Удалить из топа", callback_data="adm_remove_top")],
    ])

# СТАРТ АДМИНКИ
from aiogram.filters import Command

@router.message(Command("aura"))
async def admin_panel(message: Message):

    if message.chat.type != "private":
        return

    if message.from_user.id not in ADMINS:
        return

    await message.answer(
        "🔧 Админ панель:",
        reply_markup=admin_menu()
    )

# ---------------- БАН ----------------
@router.callback_query(F.data == "adm_ban")
async def ban_start(call: CallbackQuery, state: FSMContext):

    await state.set_state(AdminState.ban)
    await call.message.answer("Введи ID для бана")
    await call.answer()

@router.message(AdminState.ban)
async def ban_process(message: Message, state: FSMContext):

    if not message.text.isdigit():
        return await message.answer("ID должен быть числом")

    uid = int(message.text)

    async with database.pool.acquire() as conn:
        await conn.execute("""
            INSERT INTO bans (user_id)
            VALUES ($1)
            ON CONFLICT (user_id) DO NOTHING
        """, uid)

    await message.answer(f"🚫 Пользователь {uid} забанен")

    try:
        await message.bot.send_message(uid, "⛔ Вы забанены")
    except:
        pass

    await state.clear()

# ---------------- РАЗБАН ----------------
@router.callback_query(F.data == "adm_unban")
async def unban_start(call: CallbackQuery, state: FSMContext):

    await state.set_state(AdminState.unban)
    await call.message.answer("Введи ID для разбана")
    await call.answer()

@router.message(AdminState.unban)
async def unban_process(message: Message, state: FSMContext):

    if not message.text.isdigit():
        return await message.answer("ID должен быть числом")

    uid = int(message.text)

    async with database.pool.acquire() as conn:
        await conn.execute("DELETE FROM bans WHERE user_id=$1", uid)

    await message.answer(f"✅ Пользователь {uid} разбанен")

    try:
        await message.bot.send_message(uid, "✅ Вы разбанены")
    except:
        pass

    await state.clear()

# ---------------- ВЫДАЧА ПОДАРКА ----------------
@router.callback_query(F.data == "adm_gift")
async def gift_start(call: CallbackQuery, state: FSMContext):

    await state.set_state(AdminState.gift_user)
    await call.message.answer("Введи ID игрока")
    await call.answer()

# ---------------- УДАЛИТЬ ИЗ ТОПА ----------------
@router.callback_query(F.data == "adm_remove_top")
async def remove_top_start(call: CallbackQuery, state: FSMContext):

    await state.set_state(AdminState.remove_top)
    await call.message.answer("Введи ID игрока")
    await call.answer()

@router.message(AdminState.gift_user)
async def gift_choose(message: Message, state: FSMContext):

    if not message.text.isdigit():
        return await message.answer("ID должен быть числом")

    uid = int(message.text)
    await state.update_data(target_uid=uid)

    kb = InlineKeyboardMarkup(inline_keyboard=[])

    # 🔥 1. ТВОИ КАСТОМНЫЕ
    for g in CUSTOM_ADMIN_GIFTS:
        kb.inline_keyboard.append([
            InlineKeyboardButton(
                text=f"{g['price']}⭐️",
                callback_data=f"adm_sendgift:{g['id']}",
                icon_custom_emoji_id=g["emoji"]
            )
        ])

    # 🔥 2. ОБЫЧНЫЕ TELEGRAM
    gifts = await message.bot.get_available_gifts()

    for g in gifts.gifts:
        emoji_id = None

        if getattr(g, "sticker", None):
            emoji_id = getattr(g.sticker, "custom_emoji_id", None)

        if not emoji_id:
            emoji_id = getattr(g, "custom_emoji_id", None)

        kb.inline_keyboard.append([
            InlineKeyboardButton(
                text=f"{g.star_count}⭐️",
                callback_data=f"adm_sendgift:{g.id}",
                icon_custom_emoji_id=emoji_id
            )
        ])

    await message.answer("Выбери подарок:", reply_markup=kb)

@router.callback_query(F.data.startswith("adm_sendgift:"))
async def send_gift(call: CallbackQuery, state: FSMContext):

    data = await state.get_data()
    uid = data.get("target_uid")

    if not uid:
        return await call.answer("Ошибка", show_alert=True)

    gift_id = call.data.split(":")[1]

    try:
        await call.bot.send_gift(
            user_id=uid,
            gift_id=gift_id
        )

        await call.message.answer(f"🎁 Подарок отправлен {uid}")

        try:
            await call.bot.send_message(uid, "🎁 Вам выдали подарок!")
        except:
            pass

    except Exception as e:
        print("GIFT ERROR:", e)
        await call.message.answer("❌ Ошибка")

    await state.clear()
    await call.answer()

@router.message(AdminState.remove_top)
async def remove_top_process(message: Message, state: FSMContext):

    if not message.text.isdigit():
        return await message.answer("ID должен быть числом")

    uid = int(message.text)

    async with database.pool.acquire() as conn:
        await conn.execute("""
            DELETE FROM luck WHERE user_id=$1 AND date=CURRENT_DATE
        """, uid)

    await message.answer(f"❌ Игрок {uid} удален из топа")
    await state.clear()

# ---------------- СТАТИСТИКА ----------------
@router.callback_query(F.data == "adm_stats")
async def stats(call: CallbackQuery):

    async with database.pool.acquire() as conn:

        total = await conn.fetchval("SELECT COUNT(*) FROM users")

        top = await conn.fetch("""
            SELECT user_id, first_name
            FROM users
            ORDER BY created_at DESC
            LIMIT 25
        """)

    text = f"📊 <b>Статистика</b>\n\n"
    text += f"👥 Пользователей: <b>{total}</b>\n\n"

    text += "🏆 <b>Топ 25:</b>\n\n"

    for i, u in enumerate(top, 1):
        name = u["first_name"] or "NoName"
        uid = u["user_id"]

        text += f"{i}. <a href='tg://user?id={uid}'>{name}</a> | <code>{uid}</code>\n"

    await call.message.answer(text)
    await call.answer()