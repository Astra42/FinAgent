# C4 Context (Контекстная диаграмма) - FinAgent

```mermaid
graph TD
    User([Пользователь Telegram])
    BOT([FinAgent Telegram Bot])
    LLM_API["LLM Provider (OpenAI / Anthropic)"]
    TELEGRAM_API["Telegram API"]
    KNOWLEDGE_BASE["База мерчантов (Локальная/RAG)"]
    DB[(База Транзакций)]

    User -- "Текст (Траты, Вопросы)" --> TELEGRAM_API
    TELEGRAM_API -- "Webhooks" --> BOT
    BOT -- "Chat Context + Tools + Prompt" --> LLM_API
    LLM_API -- "Function Calling / Answer" --> BOT
    BOT -- "Поиск категории" --> KNOWLEDGE_BASE
    BOT -- "Чтение истории (Аудитор) / Запись / Отчеты" --> DB
    BOT -- "Ответ (Текст/Excel)" --> TELEGRAM_API
    TELEGRAM_API -- "Сообщение в чате" --> User
```

# Workflow / Graph Diagram (Граф выполнения запроса)

```mermaid
stateDiagram-v2
    [*] --> Idle: Получено сообщение
    
    Idle --> ParseIntent: Агент (LLM) анализирует ввод
    
    ParseIntent --> ExecuteTool: Извлечена трата (Tool: save_transaction)
    ParseIntent --> ReplyToUser: Вопрос (например, "Что ты умеешь?")
    ParseIntent --> QueryAnalytics: Запрос статистики / Excel (Tool)
    ParseIntent --> DeleteState: Запрос удаления
    
    ExecuteTool --> AuditCheck: Внутренняя сверка суммы
    AuditCheck --> SaveDB: Сумма в норме
    AuditCheck --> WaitConfirmAction: Сумма аномальная (> 3x)
    
    SaveDB --> ReplyToUser: "Записано"
    
    WaitConfirmAction --> Confirmed: Юзер ответил "Да"
    WaitConfirmAction --> Cancelled: Юзер ответил "Нет"
    
    Confirmed --> SaveDB
    Cancelled --> Idle: "Отменено"
    
    DeleteState --> WaitConfirmAction: "Удалить 3 записи?"
    Confirmed --> ExecuteDelete: SQL DELETE
    ExecuteDelete --> ReplyToUser: "Удалено"
    
    QueryAnalytics --> ReplyToUser: "Вы потратили X" / "Файл Excel отправлен"
    
    ReplyToUser --> Idle: Ожидание
```

# C4 Container Diagram (Контейнеры)

```mermaid
graph TD
    subgraph Telegram
        UserChat[Chat UI]
    end

    subgraph "VPS Docker Compose"
        App[FastAPI / Bot Gateway]
        Agent[LangGraph / Orchestrator]
        State[State / Memory Redis или Dict]
        Tools[Tool Executor]
        Audit[Audit & Validation Engine]
        DB[(PostgreSQL / SQLite)]
    end

    subgraph External APIs
        LLM[LLM API]
    end

    UserChat -- Webhook JSON --> App
    App -- Context + State --> Agent
    Agent <--> State
    Agent <--> LLM
    Agent -- "Executes" --> Tools
    Tools -- "Validates" --> Audit
    Tools <--> DB
    Audit <--> DB
    Tools -- ".xlsx file" --> App
    App -- return JSON --> UserChat
```