from aiogram import Router, F, types
from aiogram.filters import CommandStart, Command
from src.llm.provider import extract_transactions
from src.db.crud import get_or_create_user, add_transaction, get_user_stats

router = Router()

@router.message(CommandStart())
async def cmd_start(msg: types.Message):
    # Регистрируем пользователя
    await get_or_create_user(msg.from_user.id)
    await msg.answer("Привет! Я твой Telegram-ассистент FinAgent. 🤖\nНапиши мне о своих тратах (например: 'Купил кофе за 300р и заправился на 1500')!")

@router.message(Command("stats"))
async def cmd_stats(msg: types.Message):
    wait_msg = await msg.answer("📊 Собираем статистику...")
    user = await get_or_create_user(msg.from_user.id)
    
    stats = await get_user_stats(user.id)
    
    if not stats:
        return await wait_msg.edit_text("🤷 У тебя пока нет добавленных расходов. Напиши мне что-нибудь!")
        
    lines = ["**Твои траты по категориями:**\n"]
    total_spent = 0
    for stat in stats:
        lines.append(f"• _{stat.category}_: {stat.total} RUB")
        total_spent += stat.total
        
    lines.append(f"\n💰 **Всего потрачено**: {total_spent} RUB")
    await wait_msg.edit_text("\n".join(lines), parse_mode="Markdown")

@router.message(F.text)
async def process_expenses(msg: types.Message):
    wait_msg = await msg.answer("⏳ Анализирую транзакции...")
    
    result = await extract_transactions(msg.text)
    
    if not result:
        return await wait_msg.edit_text("❌ Произошла ошибка при обращении к LLM (Minimax). Попробуйте позже.")
        
    if result.clarification_needed:
        return await wait_msg.edit_text(f"❓ {result.clarification_needed}")
        
    if not result.transactions:
        return await wait_msg.edit_text("Траты не распознаны. Попробуй уточнить, что и за сколько куплено.")
        
    user = await get_or_create_user(msg.from_user.id)
    
    response_lines = ["✅ **Сохранено:**"]
    for t in result.transactions:
        # Сохранение транзакции в SQLite
        await add_transaction(user.id, t.amount, t.currency, t.description, t.category)
        
        response_lines.append(f"• *{t.description.capitalize()}*: {t.amount} {t.currency} _(Категория: {t.category})_")
        
    await wait_msg.edit_text("\n".join(response_lines), parse_mode="Markdown")
