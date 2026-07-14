import asyncio
import traceback
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from config import BOT_TOKEN, ADMIN_IDS
from models import session, Subscription
from parser import get_price
from apscheduler.schedulers.asyncio import AsyncIOScheduler

# Используем то же зеркало, которое сработало в тесте
bot = Bot(token=BOT_TOKEN, base_url="https://telegram-bot-api.haqq.network/bot")
dp = Dispatcher()

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    try:
        await message.answer(
            "Hi! 👋 I'm Watcher — your personal price tracking bot.\n\n"
            "I work with:\n"
            "🟠 Ozon\n"
            "🟣 AliExpress\n"
            "🟡 Amazon\n"
            "…and more stores on request.\n\n"
            "Send me a product link and I'll keep an eye on it. "
            "When the price drops, you'll be the first to know!"
        )
    except Exception:
        print("❌ Error in /start handler:")
        traceback.print_exc()

@dp.message()
async def handle_url(message: types.Message):
    try:
        url = message.text
        valid_domains = [
            'ozon.ru',
            'aliexpress.com', 'aliexpress.ru',
            'amazon.com', 'amazon.de', 'amazon.co.uk',
            'wildberries.ru', 'wildberries.by',
            'ebay.com'
        ]
        if not any(domain in url for domain in valid_domains):
            await message.answer(
                "Please send a valid product link from Ozon, AliExpress, or Amazon."
            )
            return

        sub = Subscription(user_id=message.from_user.id, url=url)
        session.add(sub)
        session.commit()

        price = get_price(url)
        if price:
            sub.current_price = price
            session.commit()
            await message.answer(
                f"Got it! Current price: {price} ₽. I'm watching it for you."
            )
        else:
            await message.answer(
                "Couldn't fetch the price right now, but I'll keep trying."
            )
    except Exception:
        print("❌ Error in handle_url:")
        traceback.print_exc()
        try:
            await message.answer("Sorry, something went wrong. The developer has been notified.")
        except:
            pass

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
    print("✅ Bot started. Waiting for messages...")
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())