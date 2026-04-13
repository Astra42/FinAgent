import json
from openai import AsyncOpenAI
from typing import Optional

from src.core.config import settings
from src.core.models import ExtractionResult

client = AsyncOpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=settings.OPENROUTER_API_KEY,
)

SYSTEM_PROMPT = """Ты - умный Telegram AI-ассистент (FinAgent) для учета расходов. Твоя задача — извлекать сущности трат из текста.
Пользователь может перечислить несколько трат. 
Внимательно извлекай: Сумму (как `amount`), Валюту (`currency`, по умолчанию RUB, если не сказано иное), Описание покупки ('кофе', 'такси') и угадай Категорию (Еда, Машина, Транспорт, Развлечения, Шоппинг, Быт, Подарки, Здоровье, Другое).
Если суммы нет (или нет описания за что заплатил), оставь массив транзакций пустым и заполни поле `clarification_needed` уточняющим вопросом на русском языке.

ТЫ ОБЯЗАН ВЕРНУТЬ ТОЛЬКО ВАЛИДНЫЙ JSON, БЕЗ МАРКДАУНА, БЕЗ СЛОВ.
Формат JSON:
{
  "transactions": [
    {
      "amount": float,
      "currency": "string",
      "description": "string",
      "category": "string"
    }
  ],
  "clarification_needed": "string или null"
}"""

async def extract_transactions(text: str) -> Optional[ExtractionResult]:
    try:
        response = await client.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": text}
            ],
            temperature=0.1
        )
        content = response.choices[0].message.content
        
        if not content:
            print(f"Empty content from LLM. Raw response: {response}")
            return None
            
        # Убираем возможные маркдаун артефакты (e.g., ```json ... ```)
        if content.startswith("```json"):
            content = content[7:-3]
        elif content.startswith("```"):
            content = content[3:-3]
            
        data = json.loads(content.strip())
        return ExtractionResult(**data)
    except Exception as e:
        print(f"Error parsing LLM response: {e}")
        return None
