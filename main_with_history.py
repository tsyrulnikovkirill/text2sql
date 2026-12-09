import json
import uuid

from langchain_core.callbacks import BaseCallbackHandler
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from wren_langchain import WrenToolkit

# === НОВЫЙ ИМПОРТ: хранилище состояния для истории ===
from langgraph.checkpoint.memory import InMemorySaver


# ==================== 1. Callback для перехвата SQL ====================
class SQLCaptureCallback(BaseCallbackHandler):
    def __init__(self, toolkit: WrenToolkit):
        self.toolkit = toolkit
        self.logical_sql = None
        self.dialect_sql = None
        self.all_logical_sqls = []

    def on_tool_start(self, serialized: dict, input_str: str, *, inputs: dict = None, **kwargs) -> None:
        if serialized.get("name") != "wren_query":
            return
        try:
            args = None
            if isinstance(inputs, dict) and inputs:
                args = inputs
            else:
                try:
                    args = json.loads(input_str)
                except json.JSONDecodeError:
                    import ast
                    args = ast.literal_eval(input_str)

            logical_sql = args.get("sql") if isinstance(args, dict) else None
            if not logical_sql:
                return
            self.logical_sql = logical_sql
            self.all_logical_sqls.append(logical_sql)
            self.dialect_sql = self.toolkit.dry_plan(logical_sql)
        except Exception as e:
            print(f"[SQLCaptureCallback] Не удалось получить SQL: {e}")


# ==================== 2. Подключение к Wren-проекту ====================
toolkit = WrenToolkit.from_project("./")
tools = toolkit.get_tools()
system_prompt = toolkit.system_prompt()

# ==================== 3. Настройка локальной модели через Ollama ====================
llm = ChatOpenAI(
    model="qwen3.5:4b",
    base_url="http://localhost:11434/v1",
    api_key="ollama",
    temperature=0,
)

# ==================== 4. Создание агента С ПАМЯТЬЮ ====================
# InMemorySaver хранит историю в RAM. Для продакшена используйте
# PostgresSaver или SqliteSaver (см. примечание ниже).
checkpointer = InMemorySaver()

agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=system_prompt,
    checkpointer=checkpointer,
)


# ==================== 5. Главный цикл с управлением чатами ====================
def main():
    print("Text2SQL готов.")
    print("Команды: 'new' — начать новый чат, 'exit' — выход.\n")

    # Каждый запуск скрипта создаёт новый thread_id по умолчанию.
    # Все вопросы в рамках этого запуска попадают в один чат.
    thread_id = str(uuid.uuid4())
    print(f"Текущий чат: {thread_id[:8]}...\n")

    while True:
        question = input("Вопрос> ").strip()

        if question.lower() in ("exit", "quit"):
            break

        if question.lower() == "new":
            thread_id = str(uuid.uuid4())
            print(f"\n--- Начат новый чат: {thread_id[:8]}... ---\n")
            continue

        sql_callback = SQLCaptureCallback(toolkit)

        # Конфиг с thread_id связывает вызов с конкретным чатом.
        # Все сообщения (пользователя, агента, результаты инструментов)
        # автоматически сохраняются в checkpointer под этим thread_id.
        config = {
            "configurable": {"thread_id": thread_id},
            "callbacks": [sql_callback],
        }

        try:
            result = agent.invoke(
                {"messages": [{"role": "user", "content": question}]},
                config=config,
            )

            final_message = result["messages"][-1]
            print("\n" + "=" * 60)
            print("ОТВЕТ АГЕНТА:")
            print("=" * 60)
            print(final_message.content)

            if sql_callback.logical_sql:
                print("\n" + "-" * 60)
                print("ЛОГИЧЕСКИЙ SQL (в терминах MDL):")
                print("-" * 60)
                print(sql_callback.logical_sql)

                print("\n" + "-" * 60)
                print("SQL, ОТПРАВЛЕННЫЙ В CLICKHOUSE:")
                print("-" * 60)
                print(sql_callback.dialect_sql or "(не удалось получить)")
            else:
                print("\n[Примечание] Не удалось перехватить SQL из вызова wren_query.")
            print("=" * 60 + "\n")

        except Exception as e:
            print(f"❌ Ошибка: {e}\n")


if __name__ == "__main__":
    main()
    