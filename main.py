import os
import logging

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import (
    Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton,
    PreCheckoutQuery, LabeledPrice, SuccessfulPayment
)
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage

# ================== НАСТРОЙКИ (ВШИТЫ В КОД) ==================
BOT_TOKEN = "9109757875:AAFLm8PjuGbNwU2eXDD4xHfcrm497bbU9CQ"
ADMIN_ID = 8136039285
CARD_NUMBER = "2200396157161809"
GRAM_WALLET = "UQAMuEENN3TqprdRLsd4LjGrnLqkm2fhDXWJ9M3C61kH_kZz"
# =============================================================

logging.basicConfig(level=logging.INFO)

PACKAGES = {
    "p100":  {"name": "100 голды",  "rub": 60,   "gram": "1",     "stars": 40},
    "p500":  {"name": "500 голды",  "rub": 350,  "gram": "5.70",  "stars": 175},
    "p1000": {"name": "1000 голды", "rub": 650,  "gram": "10.50", "stars": 325},
    "p3000": {"name": "3000 голды", "rub": 1400, "gram": "23",    "stars": 800},
}

bot = Bot(BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

class Order(StatesGroup):
    menu = State()
    choosing_package = State()
    entering_id = State()
    choosing_payment = State()
    waiting_payment = State()

# ================== КЛАВИАТУРЫ ==================

def main_menu_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Купить голду", callback_data="catalog")],
        [InlineKeyboardButton(text="Промокод", callback_data="promo")],
        [InlineKeyboardButton(text="Информация", callback_data="info")],
    ])

def packages_kb(back_to="back_main"):
    rows = []
    for key, p in PACKAGES.items():
        rows.append([
            InlineKeyboardButton(
                text=f"{p['name']} — {p['rub']} ₽ / {p['gram']} GRAM / {p['stars']} ⭐",
                callback_data=f"pkg:{key}"
            )
        ])
    rows.append([InlineKeyboardButton(text="⬅️ Назад", callback_data=back_to)])
    return InlineKeyboardMarkup(inline_keyboard=rows)

def payment_kb(pkg_key: str):
    p = PACKAGES[pkg_key]
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"💳 Рубли — {p['rub']} ₽", callback_data=f"pay:rub:{pkg_key}")],
        [InlineKeyboardButton(text=f"💠 GRAM — {p['gram']} GRAM", callback_data=f"pay:gram:{pkg_key}")],
        [InlineKeyboardButton(text=f"⭐ Звёзды — {p['stars']} ⭐", callback_data=f"pay:stars:{pkg_key}")],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="catalog")],
    ])

def paid_kb(pkg_key: str):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Я оплатил", callback_data=f"paid:{pkg_key}")],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data=f"pkg:{pkg_key}")],
    ])

def admin_kb(order_id: str):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Принять", callback_data=f"adm:accept:{order_id}")],
        [InlineKeyboardButton(text="❌ Отклонить", callback_data=f"adm:reject:{order_id}")],
        [InlineKeyboardButton(text="🚫 Оплата не поступала", callback_data=f"adm:nopay:{order_id}")],
    ])

# ================== ТЕКСТЫ ==================

def main_menu_text():
    return (
        "✨ <b>INT team</b> ✨\n\n"
        "<b>Добро пожаловать в магазин голды Standoff 2</b>\n\n"
        "<blockquote>"
        "Быстрая выдача\n"
        "Оплата: рубли, GRAM, звёзды\n"
        "Промокоды и бонусы"
        "</blockquote>\n\n"
        "Выберите действие ниже 👇"
    )

def catalog_text():
    return (
        "<b>Каталог товаров</b>\n\n"
        "<blockquote>"
        "Выберите нужный пакет голды.\n"
        "Оплата: рубли, GRAM или звёзды."
        "</blockquote>\n\n"
        "👇 Нажмите на пакет:"
    )

def package_text(key: str):
    p = PACKAGES[key]
    return (
        f"<b>{p['name']}</b>\n\n"
        "<blockquote>"
        f"💳 Рубли: <b>{p['rub']} ₽</b>\n"
        f"💠 GRAM: <b>{p['gram']} GRAM</b>\n"
        f"⭐ Звёзды: <b>{p['stars']} ⭐</b>"
        "</blockquote>\n\n"
        "Выберите способ оплаты:"
    )

# ================== ХЕНДЛЕРЫ ==================

@dp.message(Command("start"))
async def start(m: Message, state: FSMContext):
    await state.clear()
    await m.answer(main_menu_text(), reply_markup=main_menu_kb(), parse_mode="HTML")
    await state.set_state(Order.menu)

@dp.callback_query(F.data == "back_main")
async def back_main(c: CallbackQuery, state: FSMContext):
    await state.set_state(Order.menu)
    await c.message.edit_text(main_menu_text(), reply_markup=main_menu_kb(), parse_mode="HTML")
    await c.answer()

@dp.callback_query(F.data == "info")
async def info(c: CallbackQuery):
    await c.message.edit_text(
        "📋 <b>Информация</b>\n\n"
        "<blockquote>"
        "• Выдача голды — вручную после подтверждения оплаты.\n"
        "• Оплата: рубли на карту, GRAM на кошелёк, звёзды внутри бота.\n"
        "• После оплаты нажмите «Я оплатил» и отправьте чек."
        "</blockquote>\n\n"
        "⬅️ Вернитесь в меню.",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="⬅️ Назад", callback_data="back_main")]
        ])
    )
    await c.answer()

@dp.callback_query(F.data == "promo")
async def promo(c: CallbackQuery):
    await c.message.edit_text(
        "🎁 <b>Промокод</b>\n\n"
        "<blockquote>"
        "Промокоды временно недоступны.\n"
        "Следите за обновлениями!"
        "</blockquote>",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="⬅️ Назад", callback_data="back_main")]
        ])
    )
    await c.answer()

@dp.callback_query(F.data.in_({"buy", "catalog"}))
async def catalog(c: CallbackQuery, state: FSMContext):
    await state.set_state(Order.choosing_package)
    await c.message.edit_text(
        catalog_text(),
        parse_mode="HTML",
        reply_markup=packages_kb()
    )
    await c.answer()

@dp.callback_query(F.data.startswith("pkg:"))
async def choose_pkg(c: CallbackQuery, state: FSMContext):
    key = c.data.split(":", 1)[1]
    p = PACKAGES.get(key)
    if not p:
        await c.answer("Пакет не найден", show_alert=True)
        return
    await state.update_data(pkg=key, name=p["name"])
    await state.set_state(Order.entering_id)
    await c.message.edit_text(
        f"Вы выбрали: <b>{p['name']}</b>\n\n"
        "<blockquote>Введите ваш <b>игровой ID Standoff 2</b> (только цифры)</blockquote>",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="⬅️ Назад", callback_data="catalog")]
        ])
    )
    await c.answer()

@dp.message(Order.entering_id)
async def enter_id(m: Message, state: FSMContext):
    if not m.text or not m.text.strip().isdigit():
        await m.answer("⚠️ ID должен состоять только из цифр. Попробуйте ещё раз.")
        return
    game_id = m.text.strip()
    data = await state.get_data()
    pkg_key = data.get("pkg")
    p = PACKAGES.get(pkg_key)
    if not p:
        await state.clear()
        await m.answer("Ошибка: пакет не найден. /start")
        return
    await state.update_data(game_id=game_id)
    await state.set_state(Order.choosing_payment)
    await m.answer(
        package_text(pkg_key) + f"\n\n🆔 Ваш ID: <b>{game_id}</b>",
        parse_mode="HTML",
        reply_markup=payment_kb(pkg_key)
    )

@dp.callback_query(F.data.startswith("pay:"))
async def choose_payment(c: CallbackQuery, state: FSMContext):
    _, method, pkg_key = c.data.split(":")
    p = PACKAGES.get(pkg_key)
    data = await state.get_data()
    game_id = data.get("game_id", "—")
    if not p:
        await c.answer("Пакет не найден", show_alert=True)
        return

    await state.update_data(method=method, pkg=pkg_key, game_id=game_id)

    if method == "stars":
        await state.set_state(Order.waiting_payment)
        await c.message.answer_invoice(
            title=f"{p['name']} — Standoff 2",
            description=f"Покупка {p['name']} за {p['stars']} звёзд. ID: {game_id}",
            payload=f"stars:{pkg_key}:{game_id}",
            provider_token="",
            currency="XTR",
            prices=[LabeledPrice(label=p["name"], amount=p["stars"])]
        )
        await c.message.edit_text(
            f"⭐ <b>Оплата звёздами</b>\n\n"
            "<blockquote>"
            f"Пакет: <b>{p['name']}</b>\n"
            f"Сумма: <b>{p['stars']} ⭐</b>\n"
            f"🆔 ID: <b>{game_id}</b>\n\n"
            "Счёт на оплату отправлен выше."
            "</blockquote>\n\n"
            "Нажмите «Оплатить» в сообщении со счётом.",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="⬅️ Назад", callback_data="catalog")]
            ])
        )
        await c.answer()
        return

    await state.set_state(Order.waiting_payment)

    if method == "rub":
        text = (
            f"💳 <b>Оплата рублями</b>\n\n"
            "<blockquote>"
            f"Пакет: <b>{p['name']}</b>\n"
            f"Сумма: <b>{p['rub']} ₽</b>\n"
            f"🆔 ID: <b>{game_id}</b>\n\n"
            "Переведите сумму на карту:\n"
            f"<code>{CARD_NUMBER}</code>"
            "</blockquote>\n\n"
            "После перевода нажмите «Я оплатил»."
        )
    else:
        text = (
            f"💠 <b>Оплата GRAM</b>\n\n"
            "<blockquote>"
            f"Пакет: <b>{p['name']}</b>\n"
            f"Сумма: <b>{p['gram']} GRAM</b>\n"
            f"🆔 ID: <b>{game_id}</b>\n\n"
            "Отправьте GRAM на кошелёк:\n"
            f"<code>{GRAM_WALLET}</code>"
            "</blockquote>\n\n"
            "После перевода нажмите «Я оплатил»."
        )

    await c.message.edit_text(text, parse_mode="HTML", reply_markup=paid_kb(pkg_key))
    await c.answer()

@dp.pre_checkout_query()
async def pre_checkout(q: PreCheckoutQuery):
    await q.answer(ok=True)

@dp.message(F.successful_payment)
async def successful_payment(m: Message, state: FSMContext):
    sp: SuccessfulPayment = m.successful_payment
    payload = sp.invoice_payload or ""
    parts = payload.split(":")
    pkg_key = parts[1] if len(parts) > 1 else None
    game_id = parts[2] if len(parts) > 2 else "—"
    p = PACKAGES.get(pkg_key)

    await state.clear()
    await m.answer(
        "✅ <b>Оплата звёздами прошла успешно!</b>\n\n"
        "<blockquote>"
        f"Пакет: <b>{p['name'] if p else 'неизвестно'}</b>\n"
        f"Сумма: <b>{sp.total_amount} ⭐</b>\n"
        f"🆔 ID: <b>{game_id}</b>\n\n"
        "Заявка передана администратору."
        "</blockquote>",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="⬅️ В меню", callback_data="back_main")]
        ])
    )

    order_id = str(m.from_user.id)
    if ADMIN_ID:
        await bot.send_message(
            ADMIN_ID,
            f"⭐ <b>Оплата звёздами подтверждена</b>\n\n"
            "<blockquote>"
            f"👤 Пользователь: @{m.from_user.username or '—'} (id {m.from_user.id})\n"
            f"🆔 Игровой ID: <b>{game_id}</b>\n"
            f"Пакет: <b>{p['name'] if p else payload}</b>\n"
            f"💰 Сумма: <b>{sp.total_amount} ⭐</b>\n"
            f"Charge ID: <code>{sp.telegram_payment_charge_id}</code>"
            "</blockquote>",
            parse_mode="HTML",
            reply_markup=admin_kb(order_id)
        )

@dp.callback_query(F.data.startswith("paid:"))
async def paid(c: CallbackQuery, state: FSMContext):
    pkg_key = c.data.split(":", 1)[1]
    data = await state.get_data()
    p = PACKAGES.get(pkg_key)
    method = data.get("method", "—")
    game_id = data.get("game_id", "—")

    if not p:
        await c.answer("Ошибка", show_alert=True)
        return

    method_names = {"rub": "Рубли", "gram": "GRAM"}
    amount = {
        "rub": f"{p['rub']} ₽",
        "gram": f"{p['gram']} GRAM",
    }.get(method, "—")

    order_id = str(c.from_user.id)

    await c.message.edit_text(
        "✅ <b>Заявка отправлена!</b>\n\n"
        "<blockquote>"
        "Администратор проверит оплату и выдаст голду.\n"
        "Ожидайте сообщения."
        "</blockquote>",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="⬅️ В меню", callback_data="back_main")]
        ])
    )

    await c.bot.send_message(
        ADMIN_ID,
        f"🆕 <b>Новая заявка</b>\n\n"
        "<blockquote>"
        f"👤 Пользователь: @{c.from_user.username or '—'} (id {c.from_user.id})\n"
        f"🆔 Игровой ID: <b>{game_id}</b>\n"
        f"Пакет: <b>{p['name']}</b>\n"
        f"💳 Оплата: <b>{method_names.get(method, method)}</b>\n"
        f"💰 Сумма: <b>{amount}</b>"
        "</blockquote>",
        parse_mode="HTML",
        reply_markup=admin_kb(order_id)
    )
    await state.clear()
    await c.answer()

@dp.callback_query(F.data.startswith("adm:"))
async def admin_action(c: CallbackQuery):
    if c.from_user.id != ADMIN_ID:
        await c.answer("Нет доступа", show_alert=True)
        return
    _, action, user_id = c.data.split(":")
    if action == "accept":
        status = "✅ <b>Принято</b>"
    elif action == "reject":
        status = "❌ <b>Отклонено</b>"
    else:
        status = "🚫 <b>Оплата не поступала</b>"

    await c.message.edit_text(
        c.message.html_text + f"\n\n{status}",
        parse_mode="HTML"
    )
    await c.answer("Готово")

@dp.message(Command("cancel"))
async def cancel(m: Message, state: FSMContext):
    await state.clear()
    await m.answer("Отменено.", reply_markup=main_menu_kb())

if __name__ == "__main__":
    dp.run_polling(bot)
