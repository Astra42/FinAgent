from pydantic import BaseModel, Field
from typing import List, Optional

class Transaction(BaseModel):
    amount: float = Field(..., description="Сумма траты. Только число.")
    currency: str = Field("RUB", description="Валюта (RUB, USD, EUR и т.д.)")
    description: str = Field(..., description="Прямое пояснение из текста, например 'старбакс', 'бензин', 'штраф'")
    category: str = Field(..., description="Категория (Еда, Машина, Транспорт, Здоровье, Развлечения, Быт, Другое)")

class ExtractionResult(BaseModel):
    transactions: List[Transaction] = Field(default_factory=list, description="Список извлеченных трат из текста.")
    clarification_needed: Optional[str] = Field(None, description="Человекопонятный ёмкий вопрос, если ничего не сказано про сумму или что купил.")
