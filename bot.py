import asyncio
import traceback
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    InlineKeyboardMarkup, InlineKeyboardButton,
    ReplyKeyboardMarkup, KeyboardButton
)
from config import BOT_TOKEN, ADMIN_IDS
from models import session, Subscription
from parser import get_price
from apscheduler.schedulers.asyncio import AsyncIOScheduler

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# --- FSM states ---
class StoreSelection(StatesGroup):
    waiting_for_store = State()
    waiting_for_url = State()

# --- Persistent keyboard with "Start Tracking" button ---
def main_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="🔍 Start Tracking")]],
        resize_keyboard=True,
        one_time_keyboard=False
    )

# --- Inline keyboard for store selection (including Cancel) ---
def store_keyboard():
    buttons = [
        [InlineKeyboardButton(text="🔵 Ozon", callback_data="store_ozon")],
        [InlineKeyboardButton(text="🔴 AliExpress", callback_data="store_aliexpress")],
        [InlineKeyboardButton(text="🟠 Amazon", callback_data="store_amazon")],
        [InlineKeyboardButton(text="🟣 Wildberries", callback_data="store_wildberries")],
        [InlineKeyboardButton(text="❌ Cancel", callback_data="cancel_selection")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

# --- /start command ---
@dp.message(Command("start"))
@dp.message(F.text == "🔍 Start Tracking")
async def cmd_start(message: types.Message, state: FSMContext):
    await state.set_state(StoreSelection.waiting_for_store)
    await message.answer(
        "🐾 Alright! Which store should I sniff around today?\n"
        "Pick a marketplace and send me a product link – I'll track the price for you.",
        reply_markup=store_keyboard()
    )
    # Show the persistent keyboard separately so it doesn't overwrite inline buttons
    await message.answer(
        "Use the button below to start a new search anytime.",
        reply_markup=main_keyboard()
    )

# --- Store selection handler ---
@dp.callback_query(F.data.startswith("store_"))
async def store_chosen(callback: types.CallbackQuery, state: FSMContext):
    store_code = callback.data.split("_", 1)[1]
    store_names = {
        "ozon": "Ozon",
        "aliexpress": "AliExpress",
        "amazon": "Amazon",
        "wildberries": "Wildberries"
    }
    store_name = store_names.get(store_code, "Unknown")
    await state.update_data(chosen_store=store_code)
    await state.set_state(StoreSelection.waiting_for_url)

    # Remove the inline keyboard, persistent keyboard stays
    await callback.message.edit_text(
        f"✅ You chose {store_name}. Now send me a product link from that store.",
        reply_markup=None
    )
    await callback.answer()

# --- Cancel selection handler ---
@dp.callback_query(F.data == "cancel_selection")
async def cancel_selection(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text(
        "Selection cancelled. Press the button below to start again.",
        reply_markup=None
    )
    await callback.answer()

# --- URL handler (when user sent a link after choosing a store) ---
@dp.message(StoreSelection.waiting_for_url)
async def handle_url(message: types.Message, state: FSMContext):
    url = message.text
    data = await state.get_data()
    chosen_store = data.get("chosen_store")

    # Validate domain against chosen store
    store_domains = {
        "ozon": "ozon.ru",
        "aliexpress": "aliexpress.com",
        "amazon": "amazon.com",
        "wildberries": "wildberries.ru"
    }
    expected_domain = store_domains.get(chosen_store, "")
    if expected_domain not in url:
        await message.answer(
            f"⚠️ Please send a link from {chosen_store.capitalize()} ({expected_domain}).\n"
            "Press the button below to choose a different store.",
            reply_markup=main_keyboard()
        )
        return

    # Save subscription
    try:
        sub = Subscription(user_id=message.from_user.id, url=url)
        session.add(sub)
        session.commit()

        price = get_price(url)
        if price:
            sub.current_price = price
            session.commit()
            await message.answer(
                f"✅ Got it! Current price: {price} ₽. I'm watching it for you.\n\n"
                "Press the button below to track another product.",
                reply_markup=main_keyboard()
            )
        else:
            await message.answer(
                "⏳ Couldn't fetch the price right now, but I'll keep trying.\n"
                "Press the button below to start another search.",
                reply_markup=main_keyboard()
            )
    except Exception:
        print("❌ Error in handle_url:")
        traceback.print_exc()
        await message.answer(
            "Sorry, something went wrong. The developer has been notified.",
            reply_markup=main_keyboard()
        )
    finally:
        await state.clear()

# --- Background price checker (unchanged) ---
async def check_prices():
    try:
        subs = session.query(Subscription).all()
        for sub in subs:
            price = get_price(sub.url)
            if price and sub.current_price and price < sub.current_price:
                await bot.send_message(
                    sub.user_id,
                    f"🎉 Price dropped! {sub.url}\n"
                    f"New price: {price} ₽ (was {sub.current_price} ₽)"
                )
                sub.current_price = price
                session.commit()
            elif price:
                sub.current_price = price
                session.commit()
    except Exception:
        print("❌ Error in check_prices:")
        traceback.print_exc()

async def main():
    scheduler = AsyncIOScheduler()
    scheduler.add_job(check_prices, 'interval', minutes=60)
    scheduler.start()
    print("✅ Bot started with store selection and 'Start Tracking' button.")
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())