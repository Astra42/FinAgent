from sqlalchemy.future import select
from sqlalchemy import func
from src.db.models import User, Transaction
from src.db.database import async_session

async def get_or_create_user(tg_id: int) -> User:
    """Ищет пользователя по tg_id. Если его нет — создает нового."""
    async with async_session() as session:
        result = await session.execute(select(User).where(User.tg_id == tg_id))
        user = result.scalars().first()
        
        if not user:
            user = User(tg_id=tg_id)
            session.add(user)
            await session.commit()
            await session.refresh(user)
            
        return user

async def add_transaction(user_id: int, amount: float, currency: str, description: str, category: str) -> Transaction:
    """Добавляет новую транзакцию в базу данных."""
    async with async_session() as session:
        new_tx = Transaction(
            user_id=user_id,
            amount=amount,
            currency=currency,
            description=description,
            category=category
        )
        session.add(new_tx)
        await session.commit()
        await session.refresh(new_tx)
        return new_tx

async def get_user_stats(user_id: int) -> list:
    """Возвращает общую сумму трат пользователя по категориям за все время."""
    async with async_session() as session:
        result = await session.execute(
            select(Transaction.category, func.sum(Transaction.amount).label("total"))
            .where(Transaction.user_id == user_id)
            .group_by(Transaction.category)
        )
        return result.all()
