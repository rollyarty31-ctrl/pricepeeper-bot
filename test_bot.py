import asyncio
from aiogram import Bot
from config import BOT_TOKEN

async def main():
    bot = Bot(token=BOT_TOKEN)
    try:
        info = await bot.get_me()
        print(f"✅ Бот подключён! Имя: @{info.username}, ID: {info.id}")
    except Exception as e:
        print(f"❌ Ошибка при подключении: {e}")
    finally:
        await bot.session.close()

asyncio.run(main())