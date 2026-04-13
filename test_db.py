import asyncio
import os
from dotenv import load_dotenv
import time

load_dotenv()

from src.core.config import settings
from src.db.database import init_db
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text

async def test_db():
    print(f"1. Текущий DATABASE_URL: {settings.DATABASE_URL}")
    print("2. Пытаюсь подключиться к БД...")
    
    start_time = time.time()
    try:
        engine = create_async_engine(settings.DATABASE_URL, echo=False)
        async with engine.begin() as conn:
            await conn.execute(text("SELECT 1"))
        print(f"✅ Успешное подключение к БД! (Заняло {time.time() - start_time:.2f} сек)")
    except Exception as e:
        print(f"❌ Ошибка при подключении к БД: {e}")
        return

    print("3. Пытаюсь создать таблицы (init_db)...")
    await init_db()
    print("✅ Создание таблиц завершено!")

if __name__ == "__main__":
    asyncio.run(test_db())
