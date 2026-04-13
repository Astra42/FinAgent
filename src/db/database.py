from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base
from src.core.config import settings

# Создаем асинхронный движок
engine = create_async_engine(settings.DATABASE_URL, echo=False)

# Фабрика сессий
async_session = async_sessionmaker(engine, expire_on_commit=False)

# Базовый класс для моделей
Base = declarative_base()

async def init_db():
    try:
        from src.db.models import User, Transaction # Lazy import
        async with engine.begin() as conn:
            # Создаем таблицы, если их нет
            await conn.run_sync(Base.metadata.create_all)
        print("🗄️ База данных успешно инициализирована!")
    except Exception as e:
        print(f"❌ Ошибка инициализации БД: {e}")
