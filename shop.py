from aiogram import Router, F
from aiogram.types import (
    Message, InlineKeyboardMarkup, InlineKeyboardButton,
    CallbackQuery, LabeledPrice, PreCheckoutQuery
)
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State

router = Router()

# ---------------- FSM ----------------
class DonateState(StatesGroup):
    waiting_amount = State()

# ---------------- КНОПКА ИЗ МЕНЮ ----------------
# (будет ловить callback_data="donate")

@router.callback_query(F.data == "donate")
async def donate_start(call: CallbackQuery, state: FSMContext):

    uid = call.from_user.id
    name = call.from_user.first_name

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="❌ Отмена", callback_data="donate_cancel",style="danger")]
        ]
    )

    await state.set_state(DonateState.waiting_amount)

    await call.message.answer(
        f'👋 <a href="tg://user?id={uid}">{name}</a>\n\n'
        f'Я рад, что ты хочешь поддержать наш клан! 🏆\n\n'
        f'Укажи сумму в звездах ✨',
        reply_markup=kb
    )

    await call.answer()

# ---------------- ОТМЕНА ----------------
@router.callback_query(F.data == "donate_cancel")
async def donate_cancel(call: CallbackQuery, state: FSMContext):

    await state.clear()
    await call.message.answer("❌ Отменено")
    await call.answer()

# --------------- ВВОД СУММЫ ----------------
@router.message(DonateState.waiting_amount)
async def donate_amount(message: Message, state: FSMContext):

    if not message.text.isdigit():
        return await message.answer("❌ Введи число")

    amount = int(message.text)

    if amount <= 0:
        return await message.answer("❌ Сумма должна быть больше 0")

    payload = f"donate:{message.from_user.id}:{amount}"

    prices = [
        LabeledPrice(label="Поддержка проекта", amount=amount)
    ]

    await message.answer_invoice(
        title="🎁 Поддержка проекта",
        description=f"Донат на {amount} ⭐",
        payload=payload,
        provider_token="",  # ДЛЯ STARS ПУСТО
        currency="XTR",
        prices=prices
    )

    await state.clear()

# ---------------- ПРОВЕРКА ----------------
@router.pre_checkout_query()
async def pre_checkout(pre_checkout_query: PreCheckoutQuery):
    await pre_checkout_query.answer(ok=True)

# ---------------- УСПЕШНАЯ ОПЛАТА ----------------
@router.message(F.successful_payment)
async def successful_payment(message: Message):

    payload = message.successful_payment.invoice_payload

    if payload.startswith("donate:"):
        await message.answer(
            "💎 Спасибо тебе за помощь проекту, мы ценим Вас!\n\n"
            "Нажми /start чтобы открыть главное меню бота"
        )