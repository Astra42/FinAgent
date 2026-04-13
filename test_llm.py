import asyncio
import os
from dotenv import load_dotenv

# Загружаем переменные из .env перед импортом настроек
load_dotenv()

from src.llm.provider import extract_transactions

async def main():
    print("🤖 Тестирование LLM Minimax-m2.5 (без Telegram)\n" + "="*40)
    
    test_phrases = [
        "Купил кофе за 350р в старбаксе",
        "Заправился на 2000 и помыл машину за 500",
        "Оплатил интернет", # Здесь бот должен попросить уточнить сумму
    ]
    
    for phrase in test_phrases:
        print(f"\n👤 Юзер: {phrase}")
        print("⏳ Ожидание ответа от LLM...")
        
        result = await extract_transactions(phrase)
        
        if not result:
            print("❌ Ошибка парсинга.")
            continue
            
        if result.clarification_needed:
            print(f"❓ Уточнение: {result.clarification_needed}")
        else:
            print("✅ Извлеченные транзакции:")
            for t in result.transactions:
                print(f"  - {t.description.capitalize()}: {t.amount} {t.currency} [Категория: {t.category}]")

if __name__ == "__main__":
    asyncio.run(main())
