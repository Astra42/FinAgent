# Технические спецификации модулей (Specs) - FinAgent

## 1. Retriever: Механизм поиска категорий мерчантов (Dictionary/RAG)

*   **Назначение:** Определяет финансовую категорию («Еда», «Транспорт», «Здоровье») по неформальному названию мерчанта («Пятерочка», «Яндекс Go», «Аптека Ригла»).
*   **Источники данных:** Локальная база (или JSON-словарь) известных магазинов и заведений.
*   **Тип индекса:** В рамках PoC используется In-Memory словарь (Hash Map) с Fuzzy Search (например, библиотека `thefuzz` или `FuzzyWuzzy` в Python) или легковесная векторная БД (ChromaDB / FAISS) для эмбеддингов мерчантов, если словник становится большим.
*   **Ограничение (Fallback):** Если сходство с базой знаний ниже порога уверенности (Confidence Score < 0.7), возвращается категория «Разное» и флаг `needs_clarification=True`, чтобы агент мог уточнить у пользователя.

## 2. Tools & APIs (Инструменты Агента)

Набор детерминированных (не-LLM) функций для выполнения агентом.

### `save_transaction(amount: float, merchant: str, date: str = None)`
*   **Контракт:** Принимает сумму покупки и магазин. Возвращает статус успешности (JSON).
*   **Ошибки (Timeout):** БД заблокирована. Timeout операции = 2 секунды.
*   **Guardrails/Защита:** Вызывает модуль Audit Engine. Если сумма превышает $3\times$ средний чек по категории `merchant` $\rightarrow$ не сохраняет, а возвращает `PendingConfirmation` статус для LangGraph-стейта.

### `delete_transaction(transaction_id: int)`
*   **Контракт:** Удаляет ID траты из БД.
*   **Guardrails:** `require_human_confirmation=True`. Tool проверяет `Session_State` Агента. Если флаг "подтверждение" не установлен, инструмент выбрасывает `ActionForbiddenException` и требует запроса пользователя.
*   **Side-Effects:** Обновляет баланс аналитики.

### `get_category_stats(user_id: int, category: str, days: int = 30)`
*   **Контракт:** Вычисляет и возвращает агрегаты трат (`total`, `avg`, `max`) для выбранной категории за период.
*   **Ошибки:** Отсутствие данных (возвращает `{"total": 0, "avg": 0}`).

### `generate_excel_report(user_id: int)`
*   **Контракт:** Формирует `.xlsx` файл с использованием `pandas`.
*   **Side-Effects:** Выдача файла в файловую систему (temp) и вызов метода Telegram Bot API (`sendDocument`).
*   **Защита:** Ограничивает объем (берет только последние N строк) для защиты от OOM.

## 3. Memory / Context Handler (Память и состояние)

*   **Память:** `ConversationBufferWindowMemory` (или аналог из LangGraph).
*   **Budget Policy (Контекстный бюджет):** Сохранение 10 последних сообщений (системные промпты, `AI:`, `Human:`, вызовы `Tool:`). Старые сообщения отбрасываются (Sliding window), оставляя только системный промпт.
*   **Session State (State Machine):** Граф диалога имеет состояния:
    1.  `START` $\rightarrow$ Инициализация запроса.
    2.  `LLM_REASONING` $\rightarrow$ Агент "думает" над вызовом тулзов.
    3.  `TOOL_EXECUTION` $\rightarrow$ Выполнение функции (синхронно).
    4.  `WAITING_CONFIRMATION` $\rightarrow$ Ждет `Yes/No` от пользователя (для Аудитора или удаления).

## 4. Orcherstrator (Агентный цикл)

*   **Цикл (Workflow):** ReAct-паттерн или State-Graph (LangGraph).
    1.  Анализ намерения (Intent). Ввод $\rightarrow$ Парсер.
    2.  Выбор инструмента (Tool Selection).
    3.  Генерация аргументов (Function Calling API).
    4.  Анализ результата тулзы (Observing Tool output).
*   **Stop Condition:** Агент возвращает ответ в Telegram, если результат тулзы успешен (Success), либо требует ответа пользователя (Confirmation).
*   **Retry / Fallback:** Если модель галлюцинирует аргументы (несуществующий тулз или неверный тип `amount="сто рублей"` вместо `float`), тул-валидатор возвращает ошибку текстом обратно в контекст (например, `Error: amount must be a number`), что провоцирует LLM самоисправиться на следующей итерации. Ограничение $\le 3$ итераций.

## 5. Serving / Config / Secrets

*   **Фреймворк:** FastAPI (uvicorn) для приема Telegram-хуков.
*   **Секреты:** Управление через `pydantic-settings` (`.env` файл). 
    *   `TELEGRAM_BOT_TOKEN`, `OPENAI_API_KEY` (или `ANTHROPIC_API_KEY`), `DATABASE_URL`.
*   **Deployment (PoC):** Локальный запуск через `ngrok` (туннель для Webhook) или деплой на дешевый VPS через Docker-compose.

## 6. Observability & Evals (Наблюдаемость)
*   **Logging:** Стандартный Python `logging` (уровни `INFO`, `DEBUG`). Логируется каждое изменение состояния агента.
*   **Трассировка:** LangSmith (или Phoenix/Arize) для трейсинга агентов ("как агент думал, какие тулзы вызывал, сколько токенов съел").
*   **Метрики:**
    *   `agent.tool_call.success_rate` $\rightarrow$ как часто валидация аргументов проходит с первого раза.
    *   `agent.tokens.total_cost` $\rightarrow$ контроль бюджета за сессию.
    *   `system.latency.p95` $\rightarrow$ время ответа бота.