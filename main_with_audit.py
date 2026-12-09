"""
Text2SQL на LangChain (WrenToolkit + Ollama/Qwen)
Сохранение:
  - состояние графа (история чата) → PostgresSaver (таблицы LangGraph)
  - аудит каждого вызова инструмента → query_audit (плоская таблица)
"""
import json
import ast
import uuid
from datetime import datetime

from langchain_core.callbacks import BaseCallbackHandler
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from wren_langchain import WrenToolkit

import psycopg
from psycopg.rows import dict_row
from langgraph.checkpoint.postgres import PostgresSaver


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
            args = inputs if isinstance(inputs, dict) and inputs else None
            if args is None:
                try:
                    args = json.loads(input_str)
                except json.JSONDecodeError:
                    args = ast.literal_eval(input_str)

            logical_sql = args.get("sql") if isinstance(args, dict) else None
            if not logical_sql:
                return
            self.logical_sql = logical_sql
            self.all_logical_sqls.append(logical_sql)
            self.dialect_sql = self.toolkit.dry_plan(logical_sql)
        except Exception as e:
            print(f"[SQLCaptureCallback] Не удалось получить SQL: {e}")


# ==================== 2. Callback для аудита в PostgreSQL ====================

class AuditCallback(BaseCallbackHandler):
    def __init__(self, db_uri: str, thread_id: str, user_question: str):
        self.db_uri = db_uri
        self.thread_id = thread_id
        self.user_question = user_question
        self.start_time = None
        self.tool_name = None
        self.logical_sql = None

    def on_tool_start(self, serialized: dict, input_str: str, *, inputs: dict = None, **kwargs):
        self.start_time = datetime.now()
        self.tool_name = serialized.get("name")
        self.logical_sql = None

        if self.tool_name == "wren_query":
            args = inputs if isinstance(inputs, dict) and inputs else None
            if args is None:
                try:
                    args = json.loads(input_str)
                except json.JSONDecodeError:
                    try:
                        args = ast.literal_eval(input_str)
                    except Exception:
                        args = None
            if isinstance(args, dict):
                self.logical_sql = args.get("sql")

    def on_tool_end(self, output, **kwargs):
        duration = int((datetime.now() - self.start_time).total_seconds() * 1000) if self.start_time else None
        reached_db = False
        error_msg = None

        output_str = str(output)
        if "error" in output_str.lower() or "exception" in output_str.lower():
            error_msg = output_str[:500]
        else:
            reached_db = True

        try:
            with psycopg.connect(self.db_uri) as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """INSERT INTO query_audit
                           (thread_id, user_question, logical_sql, dialect_sql,
                            reached_database, error_message, tool_name, duration_ms)
                           VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                        (self.thread_id, self.user_question, self.logical_sql, None,
                         reached_db, error_msg, self.tool_name, duration)
                    )
                conn.commit()
        except Exception as e:
            print(f"[AuditCallback] Ошибка записи в БД: {e}")


# ==================== 3. Подключение к Wren ====================
toolkit = WrenToolkit.from_project("./")
tools = toolkit.get_tools()
system_prompt = toolkit.system_prompt()

# ==================== 4. Модель ====================
llm = ChatOpenAI(
    model="qwen3.5:4b",
    base_url="http://localhost:11434/v1",
    api_key="ollama",
    temperature=0,
)

# ==================== 5. PostgreSQL: строка подключения ====================
DB_URI = "postgresql://audit:audit@localhost:5433/text2sql"

# ==================== 6. Главный цикл ====================
def main():
    print("Text2SQL (LangChain + Wren + Ollama) готов.")
    print("Команды: 'new' — новый чат, 'exit' — выход.\n")

    thread_id = str(uuid.uuid4())
    print(f"Текущий чат: {thread_id[:8]}...\n")

    # PostgresSaver: соединение с autocommit=True и dict_row
    # (требуется для корректной работы checkpointer)
    with psycopg.connect(DB_URI, autocommit=True, row_factory=dict_row) as conn:
        checkpointer = PostgresSaver(conn)
        checkpointer.setup()  # создаёт таблицы LangGraph при первом запуске

        agent = create_agent(
            model=llm,
            tools=tools,
            system_prompt=system_prompt,
            checkpointer=checkpointer,
        )

        while True:
            question = input("Вопрос> ").strip()

            if question.lower() in ("exit", "quit"):
                break
            if question.lower() == "new":
                thread_id = str(uuid.uuid4())
                print(f"\n--- Новый чат: {thread_id[:8]}... ---\n")
                continue

            sql_callback = SQLCaptureCallback(toolkit)
            audit_callback = AuditCallback(DB_URI, thread_id, question)

            config = {
                "configurable": {"thread_id": thread_id},
                "callbacks": [sql_callback, audit_callback],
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
                    print("ЛОГИЧЕСКИЙ SQL (MDL):")
                    print("-" * 60)
                    print(sql_callback.logical_sql)
                    print("\n" + "-" * 60)
                    print("SQL В CLICKHOUSE:")
                    print("-" * 60)
                    print(sql_callback.dialect_sql or "(не удалось)")
                else:
                    print("\n[Примечание] SQL не перехвачен (агент мог не вызывать wren_query).")
                print("=" * 60 + "\n")

            except Exception as e:
                print(f"❌ Ошибка: {e}\n")


if __name__ == "__main__":
    main()
