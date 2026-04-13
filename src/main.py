import asyncio
import logging
from aiogram import Bot, Dispatcher
from src.core.config import settings
from src.bot.handlers import router
from src.db.database import init_db

logging.basicConfig(level=logging.INFO)

async def main():
    # Инициализация базы данных SQLite перед запуском бота
    await init_db()
    
    if settings.TELEGRAM_TOKEN == "YOUR_TOKEN":
        print("❗ ПОЖАЛУЙСТА, ЗАПОЛНИТЕ .env: Введите ваш TELEGRAM_TOKEN и OPENROUTER_API_KEY")
        return
        
    bot = Bot(token=settings.TELEGRAM_TOKEN)
    dp = Dispatcher()
    dp.include_router(router)
    
    print("🤖 Бот успешно запущен (OpenRouter - Minimax Mode)!")
    await dp.start_polling(bot)

# Этот блок будет работать при вызове `python run.py`, либо `python -m src.main`
if __name__ == "__main__":
    asyncio.run(main())
